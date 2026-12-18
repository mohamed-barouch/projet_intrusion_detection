"""Ecran 2 : liste des evenements (filtres, export CSV) et ajout d'un evenement."""
import datetime as dt

import pandas as pd
import streamlit as st
from sqlalchemy.exc import IntegrityError

from core import auth, db, detection, graphiques, ui

auth.exiger()
ui.titre("Événements", "Journal des événements de sécurité remontés par le réseau")

equipements = db.lire("SELECT id_equipement, nom_equipement FROM EQUIPEMENT WHERE etat = 'actif' "
                      "ORDER BY nom_equipement")
types = db.lire("SELECT id_type, libelle FROM TYPE_EVENEMENT ORDER BY libelle")

noms_onglets = ["Liste"]
if auth.peut("administrateur", "analyste"):
    noms_onglets += ["Ajouter un événement", "Créer une alerte"]
if auth.peut("administrateur"):
    noms_onglets += ["Modifier / supprimer"]
onglets = st.tabs(noms_onglets)

# ---------------- Onglet 1 : liste + filtres ----------------
with onglets[0]:
    bornes = db.lire("SELECT MIN(DATE(date_heure)) AS d1, MAX(DATE(date_heure)) AS d2 FROM EVENEMENT")[0]
    d1 = bornes["d1"] or dt.date.today()
    d2 = bornes["d2"] or dt.date.today()

    recherche = st.text_input("Recherche", placeholder="adresse IP, description ou nom d'équipement")
    c1, c2, c3, c4 = st.columns(4)
    f_grav = c1.selectbox("Gravité", ["Toutes", "faible", "moyenne", "elevee", "critique"])
    f_equ = c2.selectbox("Équipement", ["Tous"] + [e["nom_equipement"] for e in db.lire(
        "SELECT nom_equipement FROM EQUIPEMENT ORDER BY nom_equipement")])
    f_type = c3.selectbox("Type", ["Tous"] + [t["libelle"] for t in types])
    f_periode = c4.date_input("Période", value=(d1, d2))

    conditions, valeurs = ["1 = 1"], {}        # les valeurs passent par des :nom (jamais collees au SQL)
    if f_grav != "Toutes":
        conditions.append("e.gravite = :grav"); valeurs["grav"] = f_grav
    if f_equ != "Tous":
        conditions.append("q.nom_equipement = :equ"); valeurs["equ"] = f_equ
    if f_type != "Tous":
        conditions.append("t.libelle = :typ"); valeurs["typ"] = f_type
    if recherche.strip():                       # LIKE : le mot cherché peut être n'importe où dans le texte
        conditions.append("(e.adresse_source LIKE :motif OR e.description LIKE :motif "
                          "OR q.nom_equipement LIKE :motif)")
        valeurs["motif"] = f"%{recherche.strip()}%"
    if isinstance(f_periode, (tuple, list)) and len(f_periode) == 2:
        conditions.append("e.date_heure >= :debut AND e.date_heure < DATE_ADD(:fin, INTERVAL 1 DAY)")
        valeurs["debut"], valeurs["fin"] = f_periode

    lignes = db.lire(
        f"""SELECT e.id_evenement AS n, e.date_heure AS date, q.nom_equipement AS equipement, t.libelle AS type,
                   e.gravite, e.adresse_source AS source, e.resultat, a.id_alerte AS alerte
            FROM EVENEMENT e
              JOIN EQUIPEMENT q ON q.id_equipement = e.EQUIPEMENT_id_equipement
              JOIN TYPE_EVENEMENT t ON t.id_type = e.TYPE_EVENEMENT_id_type
              LEFT JOIN ALERTE a ON a.EVENEMENT_id_evenement = e.id_evenement
            WHERE {' AND '.join(conditions)}
            ORDER BY e.date_heure DESC LIMIT 300""", valeurs)

    a, b = st.columns([3, 1])
    a.caption(f"{len(lignes)} événement(s) affiché(s) (300 maximum)")
    if lignes:
        df = pd.DataFrame(lignes)
        b.download_button("Exporter en CSV", df.to_csv(index=False).encode("utf-8"),
                          "evenements.csv", "text/csv")
        df["alerte"] = df["alerte"].apply(lambda x: f"n°{int(x)}" if pd.notna(x) else "")
        couleur = lambda g: f"color: {graphiques.GRAVITE.get(g, '')}; font-weight: 600"
        st.dataframe(df.style.map(couleur, subset=["gravite"]), hide_index=True, height=460, column_config={
            "n": "N°", "type": "Type", "source": "Source", "date": st.column_config.DatetimeColumn("Date", format="YYYY-MM-DD HH:mm"),
            "equipement": "Équipement", "gravite": "Gravité", "resultat": "Résultat", "alerte": "Alerte"})
    else:
        st.info("Aucun événement pour ces filtres.")

# ---------------- Onglet 2 : ajout ----------------
if auth.peut("administrateur", "analyste"):
    with onglets[1]:
        st.caption("L'événement est enregistré dans MySQL, puis les règles de détection sont appliquées.")
        # heure proposee fixee une seule fois : sinon elle ecrase le choix a chaque minute
        if "heure_evt" not in st.session_state:
            st.session_state["heure_evt"] = dt.datetime.now().time().replace(second=0, microsecond=0)
        with st.form("nouvel_evenement"):
            a, b, c = st.columns(3)
            equ = a.selectbox("Équipement", equipements, format_func=lambda e: e["nom_equipement"])
            typ = b.selectbox("Type d'événement", types, format_func=lambda t: t["libelle"])
            grav = c.selectbox("Gravité", ["faible", "moyenne", "elevee", "critique"], index=1)
            jour = a.date_input("Date")
            heure = b.time_input("Heure", key="heure_evt")
            res = c.text_input("Résultat", value="echec", max_chars=40)
            src = a.text_input("Adresse IP source", placeholder="203.0.113.7")
            desc = b.text_input("Description", max_chars=255)
            if st.form_submit_button("Enregistrer", type="primary"):
                try:
                    import ipaddress
                    ipaddress.IPv4Address(src)           # verifie le format de l'adresse IP
                except ValueError:
                    st.error("Adresse IP invalide (exemple : 203.0.113.7).")
                else:
                    id_evt, alertes = detection.ajouter_evenement(
                        dt.datetime.combine(jour, heure), desc, grav, src, res,
                        equ["id_equipement"], typ["id_type"])
                    ui.flash(f"Événement n°{id_evt} enregistré" +
                             (f" : alerte n°{alertes[0]} créée automatiquement." if alertes else "."))
                    st.rerun()

    # ---------------- Onglet 3 : alerte creee a la main ----------------
    with onglets[2]:
        st.caption("Pour un événement qui n'a pas déclenché de règle : l'analyste ouvre lui-même une alerte.")
        sans_alerte = db.lire(
            """SELECT e.id_evenement AS n, e.date_heure AS date, q.nom_equipement AS equipement, t.libelle AS type
               FROM EVENEMENT e
                 JOIN EQUIPEMENT q ON q.id_equipement = e.EQUIPEMENT_id_equipement
                 JOIN TYPE_EVENEMENT t ON t.id_type = e.TYPE_EVENEMENT_id_type
                 LEFT JOIN ALERTE a ON a.EVENEMENT_id_evenement = e.id_evenement
               WHERE a.id_alerte IS NULL ORDER BY e.date_heure DESC LIMIT 50""")
        if not sans_alerte:
            st.info("Tous les événements ont déjà une alerte.")
        else:
            with st.form("alerte_manuelle"):
                evt_choisi = st.selectbox("Événement sans alerte (les 50 plus récents)", sans_alerte,
                                          format_func=lambda e: f"n°{e['n']} - {e['equipement']} - {e['type']} - {ui.formater(e['date'])}")
                prio = st.selectbox("Priorité", ["haute", "moyenne", "basse"], index=1)
                note = st.text_input("Commentaire (facultatif)", max_chars=230)
                if st.form_submit_button("Créer l'alerte", type="primary"):
                    id_alerte = detection.creer_alerte_manuelle(evt_choisi["n"], prio, note)
                    ui.flash(f"Alerte n°{id_alerte} créée." if id_alerte else "Cet événement a déjà une alerte.")
                    st.rerun()

# ---------------- Onglet 4 : modifier / supprimer (administrateur) ----------------
if auth.peut("administrateur"):
    with onglets[-1]:
        st.caption("UPDATE modifie un événement ; DELETE le supprime. Un événement qui a une alerte "
                   "ne peut pas être supprimé : la clé étrangère protège la cohérence de la base.")
        recents = db.lire(
            """SELECT e.id_evenement AS n, e.date_heure AS date, e.description, e.gravite, e.resultat,
                      q.nom_equipement AS equipement, t.libelle AS type, a.id_alerte AS alerte
               FROM EVENEMENT e
                 JOIN EQUIPEMENT q ON q.id_equipement = e.EQUIPEMENT_id_equipement
                 JOIN TYPE_EVENEMENT t ON t.id_type = e.TYPE_EVENEMENT_id_type
                 LEFT JOIN ALERTE a ON a.EVENEMENT_id_evenement = e.id_evenement
               ORDER BY e.date_heure DESC LIMIT 100""")
        if not recents:
            st.info("Aucun événement.")
        else:
            ch = st.selectbox("Événement (les 100 plus récents)", recents,
                              format_func=lambda e: f"n°{e['n']} - {e['equipement']} - {e['type']} - "
                                                    f"{ui.formater(e['date'])}" + (" (alerte)" if e["alerte"] else ""))
            niveaux = ["faible", "moyenne", "elevee", "critique"]
            with st.form("modifier_evenement"):
                a, b, c = st.columns(3)
                desc = a.text_input("Description", value=ch["description"] or "", key=f"d{ch['n']}", max_chars=255)
                grav = b.selectbox("Gravité", niveaux, index=niveaux.index(ch["gravite"]), key=f"g{ch['n']}")
                res = c.text_input("Résultat", value=ch["resultat"] or "", key=f"r{ch['n']}", max_chars=40)
                if st.form_submit_button("Enregistrer les modifications", type="primary"):
                    db.ecrire("""UPDATE EVENEMENT SET description = :d, gravite = :g, resultat = :r
                                 WHERE id_evenement = :id""", {"d": desc, "g": grav, "r": res, "id": ch["n"]})
                    ui.flash(f"Événement n°{ch['n']} modifié.")
                    st.rerun()

            st.markdown("**Supprimer cet événement**")
            sur = st.checkbox("Je confirme la suppression", key=f"s{ch['n']}")
            if st.button("Supprimer"):
                if not sur:
                    st.warning("Cochez d'abord la confirmation.")
                else:
                    try:
                        db.ecrire("DELETE FROM EVENEMENT WHERE id_evenement = :id", {"id": ch["n"]})
                        ui.flash(f"Événement n°{ch['n']} supprimé.")
                        st.rerun()
                    except IntegrityError:        # clé étrangère : l'événement a une alerte
                        st.error(f"Impossible : l'événement n°{ch['n']} a l'alerte n°{ch['alerte']}. "
                                 "Supprimez d'abord l'alerte, ou gardez l'historique.")


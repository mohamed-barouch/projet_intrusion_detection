"""Ecran 3 : liste des alertes, fiche detaillee, historique des actions, traitement et cloture."""
import html

import streamlit as st

from core import auth, db, ui

auth.exiger()
ui.titre("Alertes", "Suivi et traitement des alertes de sécurité")

# ---------------- Filtres ----------------
c1, c2 = st.columns([2, 1])
f_statut = c1.radio("Statut", ["Toutes", "ouverte", "en_cours", "cloturee"], horizontal=True)
f_prio = c2.selectbox("Priorité", ["Toutes", "haute", "moyenne", "basse"])

conditions, valeurs = ["1 = 1"], {}
if f_statut != "Toutes":
    conditions.append("a.statut = :statut"); valeurs["statut"] = f_statut
if f_prio != "Toutes":
    conditions.append("a.niveau_priorite = :prio"); valeurs["prio"] = f_prio

alertes = db.lire(
    f"""SELECT a.id_alerte AS n, a.date_alerte AS date, q.nom_equipement AS equipement, t.libelle AS type,
               a.niveau_priorite AS priorite, a.statut
        FROM ALERTE a
          JOIN EVENEMENT e ON e.id_evenement = a.EVENEMENT_id_evenement
          JOIN EQUIPEMENT q ON q.id_equipement = e.EQUIPEMENT_id_equipement
          JOIN TYPE_EVENEMENT t ON t.id_type = e.TYPE_EVENEMENT_id_type
        WHERE {' AND '.join(conditions)} ORDER BY (a.statut = 'cloturee'), FIELD(a.niveau_priorite, 'haute', 'moyenne', 'basse'),
                 a.date_alerte DESC""", valeurs)

ui.tableau(alertes[:25], [("n", "N°"), ("date", "Date"), ("equipement", "Équipement"), ("type", "Type"),
                          ("priorite", "Priorité"), ("statut", "Statut")], badges=("priorite", "statut"))
if len(alertes) > 25:
    st.caption(f"{len(alertes)} alertes au total : les 25 premières (non clôturées et plus urgentes d'abord) sont affichées.")
if not alertes:
    st.stop()

# ---------------- Fiche d'une alerte ----------------
st.divider()
choix = st.selectbox("Ouvrir la fiche de l'alerte", alertes,
                     format_func=lambda a: f"n°{a['n']} - {a['equipement']} - {a['type']}")
id_alerte = int(choix["n"])
f = db.lire(
    """SELECT a.statut, a.niveau_priorite, a.commentaire, a.date_cloture, a.EVENEMENT_id_evenement AS id_evt,
              e.date_heure, e.gravite, e.adresse_source, e.resultat, e.description,
              q.nom_equipement, q.adresse_ip, z.nom_reseau, t.libelle AS type
       FROM ALERTE a
         JOIN EVENEMENT e ON e.id_evenement = a.EVENEMENT_id_evenement
         JOIN EQUIPEMENT q ON q.id_equipement = e.EQUIPEMENT_id_equipement
         JOIN ZONE_RESEAU z ON z.id_reseau = q.ZONE_RESEAU_id_reseau
         JOIN TYPE_EVENEMENT t ON t.id_type = e.TYPE_EVENEMENT_id_type
       WHERE a.id_alerte = :id""", {"id": id_alerte})[0]

st.markdown(f"### Alerte n°{id_alerte}  {ui.badge(f['niveau_priorite'])} {ui.badge(f['statut'])}",
            unsafe_allow_html=True)
g1, g2 = st.columns(2)
with g1, st.container(border=True):
    st.markdown("**Événement déclencheur**")
    st.markdown(f"{ui.badge(f['gravite'])} &nbsp; {f['type']}", unsafe_allow_html=True)
    st.write(f"{ui.formater(f['date_heure'])} - {f['description'] or ''}")
    st.write(f"Équipement : **{f['nom_equipement']}** ({f['adresse_ip']}), zone {f['nom_reseau']}")
    st.write(f"Source : {f['adresse_source']} - résultat : {f['resultat']}")
with g2, st.container(border=True):
    st.markdown("**Règle déclenchée**")
    regles = db.lire(
        """SELECT r.nom_regle, r.condition_detection, r.seuil
           FROM DETECTE d JOIN REGLE_DETECTION r ON r.id_regle = d.REGLE_DETECTION_id_regle
           WHERE d.EVENEMENT_id_evenement = :evt""", {"evt": f["id_evt"]})
    for r in regles:
        st.write(f"**{r['nom_regle']}** - seuil {r['seuil']}")
        st.code(r["condition_detection"])
    if not regles:
        st.write("Aucune règle enregistrée pour cet événement.")
    if f["statut"] == "cloturee":
        st.success(f"Clôturée le {ui.formater(f['date_cloture'])} : {f['commentaire']}")

st.markdown("**Historique des actions**")
actions = db.lire(
    """SELECT x.date_action, CONCAT(u.prenom, ' ', u.nom) AS qui, x.type_action, x.commentaire
       FROM ACTION_DE_TRAITEMENT x JOIN UTILISATEUR u ON u.id_utilisateur = x.UTILISATEUR_id_utilisateur
       WHERE x.ALERTE_id_alerte = :id ORDER BY x.date_action""", {"id": id_alerte})
if actions:
    corps = "".join(f'<div class="pt"><b>{html.escape(a["type_action"])}</b> - {html.escape(a["commentaire"] or "")}'
                    f'<div class="qui">{ui.formater(a["date_action"])} par {html.escape(a["qui"])}</div></div>' for a in actions)
    st.markdown(f'<div class="chrono">{corps}</div>', unsafe_allow_html=True)
else:
    st.caption("Aucune action pour le moment.")

# ---------------- Traitement ----------------
if f["statut"] != "cloturee" and auth.peut("administrateur", "analyste"):
    moi = auth.utilisateur()["id_utilisateur"]
    t1, t2 = st.tabs(["Ajouter une action", "Clôturer l'alerte"])
    with t1, st.form("ajout_action", clear_on_submit=True):
        a, b = st.columns([1, 2])
        type_action = a.selectbox("Type", ["Prise en charge", "Investigation", "Blocage IP",
                                           "Isolation de l'equipement", "Mot de passe reinitialise"])
        comm = b.text_input("Commentaire", max_chars=255)
        if st.form_submit_button("Ajouter l'action", type="primary"):
            db.ecrire("""INSERT INTO ACTION_DE_TRAITEMENT (type_action, commentaire, ALERTE_id_alerte,
                         UTILISATEUR_id_utilisateur) VALUES (:type, :comm, :alerte, :moi)""",
                      {"type": type_action, "comm": comm, "alerte": id_alerte, "moi": moi})
            db.ecrire("UPDATE ALERTE SET statut = 'en_cours' WHERE id_alerte = :id AND statut = 'ouverte'",
                      {"id": id_alerte})
            ui.flash("Action enregistrée : l'alerte est « en cours ».")
            st.rerun()
    with t2, st.form("cloture"):
        final = st.text_input("Commentaire final (obligatoire)", max_chars=255)
        if st.form_submit_button("Clôturer"):
            if not final.strip():
                st.error("Écrivez un commentaire final.")
            else:
                db.ecrire("""UPDATE ALERTE SET statut = 'cloturee', date_cloture = NOW(), commentaire = :comm
                             WHERE id_alerte = :id""", {"comm": final, "id": id_alerte})
                db.ecrire("""INSERT INTO ACTION_DE_TRAITEMENT (type_action, commentaire, ALERTE_id_alerte,
                             UTILISATEUR_id_utilisateur) VALUES ('Cloture', :comm, :alerte, :moi)""",
                          {"comm": final, "alerte": id_alerte, "moi": moi})
                ui.flash(f"Alerte n°{id_alerte} clôturée.")
                st.rerun()
elif f["statut"] != "cloturee":
    st.info("Votre rôle (lecteur) permet seulement de consulter les alertes.")


"""Ecran 4 : inventaire des equipements par zone, ajout et changement d'etat."""
import ipaddress

import pandas as pd
import streamlit as st
from sqlalchemy.exc import IntegrityError

from core import auth, db, graphiques, ui

auth.exiger()
ui.titre("Équipements", "Inventaire du parc réseau par zone")

zones = db.lire("SELECT id_reseau, nom_reseau FROM ZONE_RESEAU ORDER BY nom_reseau")
est_admin = auth.peut("administrateur")
onglets = st.tabs(["Inventaire"] + (["Ajouter / modifier"] if est_admin else []))

# ---------------- Inventaire ----------------
with onglets[0]:
    c1, c2, c3 = st.columns([1, 1, 2])
    f_zone = c1.selectbox("Zone", ["Toutes"] + [z["nom_reseau"] for z in zones])
    f_etat = c2.selectbox("État", ["Tous", "actif", "inactif"])
    conditions, valeurs = ["1 = 1"], {}
    if f_zone != "Toutes":
        conditions.append("z.nom_reseau = :zone"); valeurs["zone"] = f_zone
    if f_etat != "Tous":
        conditions.append("q.etat = :etat"); valeurs["etat"] = f_etat
    lignes = db.lire(
        f"""SELECT q.id_equipement AS n, q.nom_equipement AS nom, q.type_equipement AS type,
                   q.adresse_ip AS ip, q.systeme_exploitation AS systeme, z.nom_reseau AS zone, q.etat,
                   (SELECT COUNT(*) FROM EVENEMENT e WHERE e.EQUIPEMENT_id_equipement = q.id_equipement) AS evenements
            FROM EQUIPEMENT q JOIN ZONE_RESEAU z ON z.id_reseau = q.ZONE_RESEAU_id_reseau
            WHERE {' AND '.join(conditions)} ORDER BY q.id_equipement""", valeurs)
    c3.caption(f"{len(lignes)} équipement(s)")
    ui.tableau(lignes, [("n", "N°"), ("nom", "Nom"), ("type", "Type"), ("ip", "Adresse IP"),
                        ("systeme", "Système"), ("zone", "Zone"), ("etat", "État"),
                        ("evenements", "Événements")], badges=("etat",))
    st.subheader("Équipements par zone")
    df = pd.DataFrame(db.lire(
        """SELECT z.nom_reseau AS zone, COUNT(q.id_equipement) AS equipements
           FROM ZONE_RESEAU z LEFT JOIN EQUIPEMENT q ON q.ZONE_RESEAU_id_reseau = z.id_reseau
           GROUP BY z.nom_reseau ORDER BY equipements DESC"""))
    with st.container(border=True, key="carte_zones"):
        graphiques.barres(df, "zone", "equipements")

# ---------------- Ajout / modification (administrateur) ----------------
if est_admin:
    with onglets[1]:
        with st.form("form_equipement", clear_on_submit=True):
            st.markdown("**Ajouter un équipement**")
            a, b, c = st.columns(3)
            nom = a.text_input("Nom", max_chars=80)
            genre = b.selectbox("Type", ["serveur", "routeur", "pare-feu", "switch", "poste", "imprimante",
                                         "stockage", "point d'acces"])
            ip = c.text_input("Adresse IP", placeholder="192.168.1.50")
            systeme = a.text_input("Système d'exploitation", max_chars=60)
            zone = b.selectbox("Zone", zones, format_func=lambda z: z["nom_reseau"])
            if st.form_submit_button("Ajouter", type="primary"):
                try:
                    ipaddress.IPv4Address(ip)
                    if not nom.strip():
                        raise ValueError("nom")
                    db.ecrire("""INSERT INTO EQUIPEMENT (nom_equipement, type_equipement, adresse_ip,
                                 systeme_exploitation, ZONE_RESEAU_id_reseau)
                                 VALUES (:nom, :genre, :ip, :os, :zone)""",
                              {"nom": nom, "genre": genre, "ip": ip, "os": systeme, "zone": zone["id_reseau"]})
                    ui.flash(f"Équipement « {nom} » ajouté.")
                    st.rerun()
                except ValueError:
                    st.error("Nom vide ou adresse IP invalide.")
                except IntegrityError:    # contrainte UNIQUE sur adresse_ip
                    st.error(f"L'adresse IP {ip} est déjà utilisée par un autre équipement.")

        st.markdown("**Changer l'état d'un équipement**")
        liste = db.lire("SELECT id_equipement, nom_equipement, etat FROM EQUIPEMENT ORDER BY nom_equipement")
        a, b = st.columns([2, 1])
        choix = a.selectbox("Équipement", liste, format_func=lambda e: f"{e['nom_equipement']} ({e['etat']})")
        b.write("")
        if b.button("Activer / désactiver"):
            db.ecrire("UPDATE EQUIPEMENT SET etat = IF(etat = 'actif', 'inactif', 'actif') "
                      "WHERE id_equipement = :id", {"id": choix["id_equipement"]})
            ui.flash(f"État de « {choix['nom_equipement']} » modifié.")
            st.rerun()


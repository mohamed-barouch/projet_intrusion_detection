"""Ecran 9 (administrateur) : zones du reseau et types d'evenements (catalogues de reference)."""
import streamlit as st
from sqlalchemy.exc import IntegrityError

from core import auth, db, ui

auth.exiger("administrateur")
ui.titre("Zones et types", "Catalogues utilisés par les équipements et les événements")

onglets = st.tabs(["Zones du réseau", "Types d'événements"])

# ---------------- Zones ----------------
with onglets[0]:
    zones = db.lire(
        """SELECT z.id_reseau AS n, z.nom_reseau AS nom, z.description,
                  COUNT(q.id_equipement) AS equipements
           FROM ZONE_RESEAU z LEFT JOIN EQUIPEMENT q ON q.ZONE_RESEAU_id_reseau = z.id_reseau
           GROUP BY z.id_reseau, z.nom_reseau, z.description ORDER BY z.id_reseau""")
    ui.tableau(zones, [("n", "N°"), ("nom", "Zone"), ("description", "Description"),
                       ("equipements", "Équipements")])
    with st.form("nouvelle_zone", clear_on_submit=True):
        st.markdown("**Ajouter une zone**")
        a, b = st.columns(2)
        nom = a.text_input("Nom de la zone", max_chars=80)
        desc = b.text_input("Description", max_chars=255)
        if st.form_submit_button("Ajouter la zone", type="primary"):
            if not nom.strip():
                st.error("Le nom de la zone est obligatoire.")
            else:
                db.ecrire("INSERT INTO ZONE_RESEAU (nom_reseau, description) VALUES (:nom, :desc)",
                          {"nom": nom.strip(), "desc": desc})
                ui.flash(f"Zone « {nom.strip()} » ajoutée.")
                st.rerun()

# ---------------- Types d'evenements ----------------
with onglets[1]:
    types = db.lire(
        """SELECT t.id_type AS n, t.libelle, t.categorie, t.description,
                  COUNT(e.id_evenement) AS evenements
           FROM TYPE_EVENEMENT t LEFT JOIN EVENEMENT e ON e.TYPE_EVENEMENT_id_type = t.id_type
           GROUP BY t.id_type, t.libelle, t.categorie, t.description ORDER BY t.id_type""")
    ui.tableau(types, [("n", "N°"), ("libelle", "Type"), ("categorie", "Catégorie"),
                       ("description", "Description"), ("evenements", "Événements")])
    with st.form("nouveau_type", clear_on_submit=True):
        st.markdown("**Ajouter un type d'événement**")
        a, b, c = st.columns(3)
        libelle = a.text_input("Libellé", max_chars=80)
        categorie = b.text_input("Catégorie", placeholder="Reconnaissance", max_chars=40)
        desc = c.text_input("Description", max_chars=255)
        if st.form_submit_button("Ajouter le type", type="primary"):
            if not libelle.strip():
                st.error("Le libellé est obligatoire.")
            else:
                try:
                    db.ecrire("""INSERT INTO TYPE_EVENEMENT (libelle, categorie, description)
                                 VALUES (:lib, :cat, :desc)""",
                              {"lib": libelle.strip(), "cat": categorie, "desc": desc})
                    ui.flash(f"Type « {libelle.strip()} » ajouté.")
                    st.rerun()
                except IntegrityError:        # libelle UNIQUE : pas de doublon dans le catalogue
                    st.error(f"Le type « {libelle.strip()} » existe déjà.")


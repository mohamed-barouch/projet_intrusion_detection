"""Point d'entree : python -m streamlit run Home.py

Home.py joue le role de « routeur » : style, connexion, puis menu par sections selon le role.
Chaque ecran est un fichier du dossier pages/.
"""
import streamlit as st

from core import auth, db, ui

st.set_page_config(page_title="Intrusion Detection", page_icon=":material/shield:", layout="wide")
ui.charger_style()
db.JOURNAL.clear()                       # le journal SQL repart de zero a chaque rechargement

if "user" not in st.session_state:
    try:                                 # message clair si MySQL est arrete ou la base non importee
        db.lire("SELECT 1 FROM UTILISATEUR LIMIT 1")
    except Exception:
        st.error("Base de données inaccessible. Démarrez MySQL dans XAMPP, puis importez "
                 "sql/intrusion_detection.sql dans phpMyAdmin et rechargez la page.")
        st.stop()
    auth.page_connexion()                # affiche le formulaire puis st.stop()

menu = {
    "Supervision": [
        st.Page("pages/tableau_de_bord.py", title="Tableau de bord", icon=":material/dashboard:", default=True),
        st.Page("pages/evenements.py", title="Événements", icon=":material/list_alt:"),
        st.Page("pages/alertes.py", title="Alertes", icon=":material/notifications_active:"),
    ],
    "Gestion": [
        st.Page("pages/equipements.py", title="Équipements", icon=":material/dns:"),
        st.Page("pages/regles.py", title="Règles", icon=":material/rule:"),
    ],
}
if auth.peut("administrateur", "analyste"):
    menu["Gestion"].append(st.Page("pages/simulation.py", title="Simulation", icon=":material/play_circle:"))
if auth.peut("administrateur"):
    menu["Administration"] = [
        st.Page("pages/zones_types.py", title="Zones et types", icon=":material/lan:"),
        st.Page("pages/utilisateurs.py", title="Utilisateurs", icon=":material/group:"),
        st.Page("pages/base.py", title="Base de données", icon=":material/storage:"),
    ]

st.logo("assets/logo.svg", size="large")
page = st.navigation(menu)
auth.encart_utilisateur()
ui.afficher_flash()
page.run()

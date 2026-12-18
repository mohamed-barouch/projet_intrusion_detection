"""Ecran 8 (administrateur) : contenu reel des tables MySQL et journal des requetes SQL."""
import pandas as pd
import streamlit as st

from core import auth, db, ui

auth.exiger("administrateur")
ui.titre("Base de données", "Ce que contient réellement MySQL, et ce que l'application lui demande")

# Liste fixe : on n'accepte jamais un nom de table saisi par l'utilisateur
TABLES = ["ZONE_RESEAU", "EQUIPEMENT", "TYPE_EVENEMENT", "EVENEMENT", "REGLE_DETECTION",
          "DETECTE", "ALERTE", "ACTION_DE_TRAITEMENT", "ROLE", "UTILISATEUR"]

onglets = st.tabs(["Contenu des tables", "Vue d'ensemble"])

with onglets[0]:
    c1, c2 = st.columns([2, 1])
    table = c1.selectbox("Table", TABLES, index=3)
    colonnes = "id_utilisateur, nom, prenom, email, login, actif, ROLE_id_role" if table == "UTILISATEUR" else "*"
    nombre = db.lire(f"SELECT COUNT(*) AS n FROM {table}")[0]["n"]
    c2.metric("Lignes", nombre)
    st.dataframe(pd.DataFrame(db.lire(f"SELECT {colonnes} FROM {table} ORDER BY 1 DESC LIMIT 200")),
                 hide_index=True, height=420)
    if st.button("Rafraîchir"):
        st.rerun()

with onglets[1]:
    lignes = [{"table": t, "lignes": db.lire(f"SELECT COUNT(*) AS n FROM {t}")[0]["n"]} for t in TABLES]
    ui.tableau(lignes, [("table", "Table"), ("lignes", "Nombre de lignes")])


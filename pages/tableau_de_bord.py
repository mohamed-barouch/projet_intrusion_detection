"""Ecran 1 : tableau de bord. Les compteurs et les dernieres alertes se rafraichissent seuls."""
import pandas as pd
import streamlit as st

from core import auth, db, graphiques, ui

auth.exiger()
ui.titre("Tableau de bord", "Vue d'ensemble de la sécurité du réseau")


@st.fragment(run_every="10s")            # seule cette zone est rechargee, toutes les 10 secondes
def synthese():
    c1, c2, c3, c4 = st.container(key="compteurs").columns(4)
    c1.metric("Événements", db.lire("SELECT COUNT(*) AS n FROM EVENEMENT")[0]["n"])
    c2.metric("Alertes ouvertes", db.lire("SELECT COUNT(*) AS n FROM ALERTE WHERE statut = 'ouverte'")[0]["n"])
    c3.metric("Alertes en cours", db.lire("SELECT COUNT(*) AS n FROM ALERTE WHERE statut = 'en_cours'")[0]["n"])
    c4.metric("Équipements actifs", db.lire("SELECT COUNT(*) AS n FROM EQUIPEMENT WHERE etat = 'actif'")[0]["n"])

    st.subheader("Dernières alertes")
    ui.tableau(db.lire(
        """SELECT a.id_alerte AS n, a.date_alerte AS date, q.nom_equipement AS equipement, t.libelle AS type,
                  a.niveau_priorite AS priorite, a.statut
           FROM ALERTE a
             JOIN EVENEMENT e ON e.id_evenement = a.EVENEMENT_id_evenement
             JOIN EQUIPEMENT q ON q.id_equipement = e.EQUIPEMENT_id_equipement
             JOIN TYPE_EVENEMENT t ON t.id_type = e.TYPE_EVENEMENT_id_type
           ORDER BY a.date_alerte DESC LIMIT 6"""),
        [("n", "N°"), ("date", "Date"), ("equipement", "Équipement"), ("type", "Type"),
         ("priorite", "Priorité"), ("statut", "Statut")], badges=("priorite", "statut"))


synthese()

g1, g2 = st.columns(2)
with g1, st.container(border=True, key="carte_jour", height="stretch"):
    st.subheader("Événements par jour")
    df = pd.DataFrame(db.lire("SELECT DATE(date_heure) AS jour, COUNT(*) AS evenements "
                              "FROM EVENEMENT GROUP BY DATE(date_heure) ORDER BY jour"))
    if not df.empty:
        graphiques.courbe_jours(df.assign(jour=pd.to_datetime(df["jour"])))
with g2, st.container(border=True, key="carte_gravite", height="stretch"):
    st.subheader("Événements par gravité")
    df = pd.DataFrame(db.lire("SELECT gravite, COUNT(*) AS evenements FROM EVENEMENT "
                              "GROUP BY gravite ORDER BY FIELD(gravite, 'faible', 'moyenne', 'elevee', 'critique')"))
    if not df.empty:
        graphiques.gravites(df)

g3, g4 = st.columns(2)
with g3, st.container(border=True, key="carte_type", height="stretch"):
    st.subheader("Événements par type")
    df = pd.DataFrame(db.lire(
        """SELECT t.libelle AS type, COUNT(*) AS evenements
           FROM EVENEMENT e JOIN TYPE_EVENEMENT t ON t.id_type = e.TYPE_EVENEMENT_id_type
           GROUP BY t.libelle ORDER BY evenements DESC"""))
    if not df.empty:
        graphiques.barres(df, "type", "evenements")
with g4, st.container(border=True, key="carte_top", height="stretch"):
    st.subheader("Équipements les plus touchés")
    ui.tableau(db.lire(
        """SELECT q.nom_equipement AS equipement, z.nom_reseau AS zone, COUNT(*) AS evenements
           FROM EVENEMENT e
             JOIN EQUIPEMENT q ON q.id_equipement = e.EQUIPEMENT_id_equipement
             JOIN ZONE_RESEAU z ON z.id_reseau = q.ZONE_RESEAU_id_reseau
           GROUP BY q.nom_equipement, z.nom_reseau ORDER BY evenements DESC LIMIT 6"""),
        [("equipement", "Équipement"), ("zone", "Zone"), ("evenements", "Événements")])


"""Ecran 6 : simulation d'une attaque. Le site ajoute les evenements un par un (comme le ferait un IDS)
et la detection cree l'alerte toute seule. C'est l'ecran de la demonstration."""
import datetime as dt
import random
import time

import streamlit as st

from core import auth, db, detection, ui

auth.exiger("administrateur", "analyste")
ui.titre("Simulation", "Rejouer une attaque pour voir la détection automatique à l'œuvre")

# scenario -> (type d'evenement, gravite, description, resultat)
SCENARIOS = {
    "Brute force (échecs de connexion)": ("Echec de connexion", "moyenne", "Echec d'authentification", "echec"),
    "Scan de ports": ("Scan de ports", "moyenne", "Sondage de ports detecte", "detecte"),
    "Accès non autorisé": ("Acces non autorise", "moyenne", "Acces refuse a une ressource protegee", "bloque"),
    "Injection SQL": ("Injection SQL", "elevee", "Requete SQL suspecte", "bloque"),
    "Malware répété": ("Malware detecte", "elevee", "Malware detecte par l'antivirus", "quarantaine"),
    "Exfiltration de données": ("Transfert volumineux", "elevee", "Volume sortant anormal", "alerte"),
    "Élévation de privilège": ("Elevation de privilege", "critique", "Droits eleves obtenus par un compte", "detecte"),
}

c1, c2 = st.columns(2)
nom_scenario = c1.selectbox("Scénario", list(SCENARIOS))
equipement = c2.selectbox("Équipement visé", db.lire(
    "SELECT id_equipement, nom_equipement FROM EQUIPEMENT WHERE etat = 'actif' ORDER BY nom_equipement"),
    format_func=lambda e: e["nom_equipement"])
type_evt, gravite, description, resultat = SCENARIOS[nom_scenario]

# le nombre d'evenements = le seuil de la regle active qui surveille ce type
regle = db.lire(
    """SELECT nom_regle, seuil, condition_detection FROM REGLE_DETECTION
       WHERE active = 1 AND condition_detection LIKE :motif LIMIT 1""", {"motif": f"type={type_evt};%"})
if regle:
    nombre = int(regle[0]["seuil"])
    st.info(f"Règle « {regle[0]['nom_regle']} » : {nombre} événements attendus ({regle[0]['condition_detection']}).")
else:
    nombre = 3
    st.warning("Aucune règle active pour ce type : des événements seront ajoutés, mais sans alerte.")

if st.button("Lancer la simulation", type="primary"):
    id_type = db.lire("SELECT id_type FROM TYPE_EVENEMENT WHERE libelle = :l", {"l": type_evt})[0]["id_type"]
    source = f"203.0.113.{random.randint(2, 250)}"
    barre = st.progress(0, text="Démarrage...")
    alertes = []
    with st.status("Simulation en cours...", expanded=True) as etat:
        for i in range(nombre):
            id_evt, creees = detection.ajouter_evenement(dt.datetime.now(), description, gravite, source,
                                                         resultat, equipement["id_equipement"], id_type)
            st.write(f"Événement n°{id_evt} enregistré ({i + 1}/{nombre}) depuis {source}")
            if creees:
                alertes += creees
                st.write(f"**Alerte n°{creees[0]} créée automatiquement.**")
            barre.progress((i + 1) / nombre, text=f"{i + 1} / {nombre} événements")
            time.sleep(0.7)
        etat.update(label="Simulation terminée", state="complete")
    if alertes:
        st.toast(f"Alerte n°{alertes[0]} créée")
        st.success(f"L'alerte n°{alertes[0]} a été créée. Ouvrez la page Alertes pour la traiter.")
    else:
        st.warning("Aucune nouvelle alerte : règle inactive, ou cette attaque a déjà été rejouée sur cet "
                   "équipement pendant la fenêtre de temps. Choisissez un autre équipement.")


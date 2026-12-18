"""Ecran 7 (administrateur) : comptes utilisateurs, creation et activation."""
import pandas as pd
import streamlit as st
from sqlalchemy.exc import IntegrityError

from core import auth, db, ui

auth.exiger("administrateur")
ui.titre("Utilisateurs", "Comptes de l'application et rôles")

roles = db.lire("SELECT id_role, nom_role, description FROM ROLE ORDER BY id_role")
onglets = st.tabs(["Comptes", "Créer un compte", "Rôles"])

with onglets[0]:
    lignes = db.lire(     # le mot de passe (meme hache) n'est jamais selectionne
        """SELECT u.id_utilisateur AS n, u.nom, u.prenom, u.login, u.email, r.nom_role AS role,
                  IF(u.actif = 1, 'actif', 'inactif') AS etat
           FROM UTILISATEUR u JOIN ROLE r ON r.id_role = u.ROLE_id_role ORDER BY u.id_utilisateur""")
    ui.tableau(lignes, [("n", "N°"), ("nom", "Nom"), ("prenom", "Prénom"), ("login", "Identifiant"),
                        ("email", "Email"), ("role", "Rôle"), ("etat", "État")], badges=("etat",))
    a, b = st.columns([2, 1])
    choix = a.selectbox("Compte", lignes, format_func=lambda u: f"{u['prenom']} {u['nom']} ({u['login']})")
    b.write("")
    if b.button("Activer / désactiver"):
        if choix["n"] == auth.utilisateur()["id_utilisateur"]:
            st.error("Vous ne pouvez pas désactiver votre propre compte.")
        else:
            db.ecrire("UPDATE UTILISATEUR SET actif = 1 - actif WHERE id_utilisateur = :id", {"id": choix["n"]})
            ui.flash(f"Compte « {choix['login']} » modifié.")
            st.rerun()

with onglets[1]:
    with st.form("form_user", clear_on_submit=True):
        a, b, c = st.columns(3)
        nom, prenom, email = a.text_input("Nom", max_chars=60), b.text_input("Prénom", max_chars=60), c.text_input("Email", max_chars=120)
        login, mdp = a.text_input("Identifiant", max_chars=40), b.text_input("Mot de passe", type="password")
        role = c.selectbox("Rôle", roles, format_func=lambda r: r["nom_role"])
        if st.form_submit_button("Créer le compte", type="primary"):
            if not (nom and prenom and email and login and mdp):
                st.error("Tous les champs sont obligatoires.")
            else:
                try:
                    db.ecrire("""INSERT INTO UTILISATEUR (nom, prenom, email, login, mot_de_passe, ROLE_id_role)
                                 VALUES (:nom, :prenom, :email, :login, :mdp, :role)""",
                              {"nom": nom, "prenom": prenom, "email": email, "login": login,
                               "mdp": auth.hacher(mdp), "role": role["id_role"]})
                    ui.flash("Compte créé (mot de passe haché).")
                    st.rerun()
                except IntegrityError:
                    st.error("Identifiant ou email déjà utilisé.")

with onglets[2]:
    ui.tableau(roles, [("nom_role", "Rôle"), ("description", "Description")])
    st.caption("administrateur : tout. analyste : événements, alertes, simulation. lecteur : consultation seule.")


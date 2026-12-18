"""Mots de passe haches, connexion, droits par role."""
import hashlib
import hmac
import os

import streamlit as st

from core import db


# ---------------- Mots de passe : jamais en clair, seulement une empreinte ----------------
def hacher(mot_de_passe):
    """'admin123' -> 'pbkdf2$<sel>$<empreinte>'. Le sel (aleatoire) rend chaque empreinte unique."""
    sel = os.urandom(16).hex()
    empreinte = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), bytes.fromhex(sel), 100_000).hex()
    return f"pbkdf2${sel}${empreinte}"


def mot_de_passe_correct(mot_de_passe, stocke):
    """On ne dechiffre rien : on re-hache ce qui est tape (meme sel) et on compare."""
    try:
        _, sel, empreinte = stocke.split("$")
    except ValueError:
        return False
    essai = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), bytes.fromhex(sel), 100_000).hex()
    return hmac.compare_digest(essai, empreinte)


# ---------------- Connexion et droits ----------------
def verifier(login, mot_de_passe):
    """Renvoie (utilisateur, message d'erreur). Un seul message pour login/mot de passe faux."""
    lignes = db.lire(
        """SELECT u.id_utilisateur, u.nom, u.prenom, u.mot_de_passe, u.actif, r.nom_role AS role
           FROM UTILISATEUR u JOIN ROLE r ON r.id_role = u.ROLE_id_role WHERE u.login = :login""",
        {"login": login})
    if not lignes or not mot_de_passe_correct(mot_de_passe, lignes[0]["mot_de_passe"]):
        return None, "Identifiant ou mot de passe incorrect."
    if not lignes[0]["actif"]:
        return None, "Ce compte est désactivé."
    return lignes[0], ""


def peut(*roles):
    """True si l'utilisateur connecte a l'un de ces roles."""
    u = st.session_state.get("user")
    return bool(u) and u["role"] in roles


def utilisateur():
    return st.session_state["user"]


def exiger(*roles):
    """A mettre en haut de chaque ecran : bloque l'acces si personne n'est connecte ou si le role ne convient pas."""
    u = st.session_state.get("user")
    if not u:
        st.warning("Connectez-vous d'abord depuis la page d'accueil.")
        st.stop()
    if roles and u["role"] not in roles:
        st.error("Accès refusé : votre rôle ne permet pas de voir cet écran.")
        st.stop()


def page_connexion():
    """Page affichee tant que personne n'est connecte (puis st.stop())."""
    st.markdown("<style>[data-testid='stSidebar'],[data-testid='stSidebarCollapsedControl']"
                "{display:none}</style><div style='height:7vh'></div>", unsafe_allow_html=True)
    _, centre, _ = st.columns([1, 1.1, 1])
    with centre, st.container(key="connexion_bloc"):
        st.markdown('<div class="marque">INTRUSION DETECTION</div>'
                    '<div class="marque-sous">Gestion de la détection d\'intrusion sur un réseau local</div>',
                    unsafe_allow_html=True)
        with st.form("connexion"):
            login = st.text_input("Identifiant")
            mdp = st.text_input("Mot de passe", type="password")
            if st.form_submit_button("Se connecter", type="primary"):
                trouve, erreur = verifier(login, mdp)
                if trouve:
                    st.session_state["user"] = trouve
                    st.rerun()
                st.error(erreur)
        with st.expander("Comptes de démonstration"):
            st.markdown("| Identifiant | Mot de passe | Rôle |\n|---|---|---|\n"
                        "| admin | admin123 | administrateur |\n"
                        "| analyste | analyste123 | analyste |\n"
                        "| lecteur | lecteur123 | lecteur |")
        db.JOURNAL.clear()
    st.stop()


def encart_utilisateur():
    """Bloc en bas du menu de gauche : qui est connecte + deconnexion."""
    u = utilisateur()
    with st.sidebar:
        st.markdown(f"**{u['prenom']} {u['nom']}**  \n{u['role']}")
        if st.button("Se déconnecter"):
            st.session_state.clear()
            st.rerun()

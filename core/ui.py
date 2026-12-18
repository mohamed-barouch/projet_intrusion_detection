"""Interface : style, titres, badges colores, tableaux, messages, encadre SQL."""
import datetime as dt
import html

import streamlit as st

from core import db

# valeur -> (couleur du texte, fond) ; rouge/orange/vert reserves aux etats
COULEURS = {
    "faible": ("#1B5E20", "#E3F2E5"), "moyenne": ("#8A5300", "#FFF1D6"),
    "elevee": ("#B23C00", "#FFE5D6"), "critique": ("#FFFFFF", "#B71C1C"),
    "basse": ("#1B5E20", "#E3F2E5"), "haute": ("#B71C1C", "#FDE3E3"),
    "ouverte": ("#B71C1C", "#FDE3E3"), "en_cours": ("#8A5300", "#FFF1D6"), "cloturee": ("#1B5E20", "#E3F2E5"),
    "actif": ("#1B5E20", "#E3F2E5"), "inactif": ("#4A5568", "#E8ECF1"),
    "ON": ("#1B5E20", "#E3F2E5"), "OFF": ("#4A5568", "#E8ECF1"),
}

CSS = """
.block-container{padding-top:4rem;max-width:1400px}
footer{visibility:hidden}
[data-testid="stDeployButton"]{display:none}
[data-testid="stMetric"]{background:#fff;border:1px solid #E1E6EE;border-radius:10px;
  padding:14px 18px;box-shadow:0 1px 2px rgba(15,27,45,.05)}
[data-testid="stMetricLabel"]{color:#5B6878}
[data-testid="stMetricValue"]{font-weight:600;color:#0F1B2D}
.entete{border-bottom:1px solid #E1E6EE;margin-bottom:1.3rem;padding-bottom:.7rem}
.entete h1{margin:0;padding:0;font-size:1.75rem;font-weight:650;color:#0F1B2D;letter-spacing:-.01em}
.entete p{margin:.2rem 0 0;color:#5B6878;font-size:.93rem}
.badge{display:inline-block;padding:2px 10px;border-radius:999px;font-size:.76rem;font-weight:600;white-space:nowrap}
.tbl{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border:1px solid #E1E6EE;
  border-radius:10px;overflow:hidden;font-size:.9rem;margin-bottom:.8rem}
.tbl th{background:#EEF2F8;color:#3A4757;text-align:left;padding:9px 12px;font-weight:600;
  font-size:.75rem;text-transform:uppercase;letter-spacing:.04em}
.tbl td{padding:8px 12px;border-top:1px solid #EDF0F5;color:#1B2430}
.tbl tr:hover td{background:#F7F9FC}
.marque{font-size:1.5rem;font-weight:700;color:#0F1B2D;letter-spacing:.06em}
.marque-sous{color:#5B6878;margin-bottom:1.2rem}
.chrono{border-left:2px solid #C9D3E3;margin-left:6px;padding-left:14px}
.chrono .pt{margin-bottom:.9rem;position:relative}
.chrono .pt:before{content:"";position:absolute;left:-21px;top:5px;width:10px;height:10px;
  border-radius:50%;background:#1F6FEB}
.chrono .qui{color:#5B6878;font-size:.82rem}
/* --- habillage general --- */
[data-testid="stAppDeployButton"]{display:none}
.entete{background:linear-gradient(120deg,#0F1B2D,#1F4E9B);border:0;border-radius:14px;padding:20px 26px}
.entete h1{color:#fff}
.entete p{color:#C9D8F2}
h3{font-size:1.1rem!important;color:#0F1B2D}
[data-testid="stMetric"]{transition:box-shadow .15s}
[data-testid="stMetric"]:hover{box-shadow:0 6px 16px rgba(15,27,45,.10)}
.stButton button,.stFormSubmitButton button,.stDownloadButton button{border-radius:8px;font-weight:600}
[data-testid="stForm"],[data-testid="stExpander"] details{background:#fff;border-radius:12px;border-color:#E1E6EE}
[class*="st-key-carte"]{background:#fff;border-radius:12px}
[data-testid="stSidebarNav"] a{border-radius:8px}
/* --- theme : fond, menu, connexion --- */
.stApp{background:radial-gradient(1200px 500px at 80% -10%,#E3EDFD 0%,#F5F7FA 60%)}
[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0F1B2D,#162B4D)}
[data-testid="stSidebarNav"] a[aria-current="page"]{background:#1F6FEB}
[data-testid="stSidebarNav"] a[aria-current="page"] span{color:#fff}
.entete{box-shadow:0 8px 20px rgba(31,78,155,.22)}
[data-testid="stMetricValue"]{font-size:2.3rem}
[class*="st-key-carte"]{box-shadow:0 2px 10px rgba(15,27,45,.06);border-color:#E1E6EE}
.tbl{box-shadow:0 2px 10px rgba(15,27,45,.06)}
.tbl tr:nth-child(even) td{background:#FAFBFD}
.badge::before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:currentColor;margin-right:6px;vertical-align:middle}
.st-key-connexion_bloc{background:#fff;border:1px solid #E1E6EE;border-top:5px solid #1F6FEB;border-radius:18px;padding:28px;box-shadow:0 18px 45px rgba(15,27,45,.12)}
.st-key-connexion_bloc .marque,.st-key-connexion_bloc .marque-sous{text-align:center}
"""


def charger_style():
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


def titre(texte, sous_titre=""):
    st.markdown(f'<div class="entete"><h1>{html.escape(texte)}</h1><p>{html.escape(sous_titre)}</p></div>',
                unsafe_allow_html=True)


def badge(valeur):
    fg, bg = COULEURS.get(str(valeur), ("#3A4757", "#E8ECF1"))
    return (f'<span class="badge" style="color:{fg};background:{bg}">'
            f'{html.escape(str(valeur).replace("_", " "))}</span>')


def formater(valeur):
    if valeur is None:
        return "-"
    if isinstance(valeur, dt.datetime):
        return valeur.strftime("%Y-%m-%d %H:%M")
    return str(valeur)


def tableau(lignes, colonnes, badges=()):
    """Tableau HTML : colonnes = [(cle, titre)] ; les cles dans `badges` s'affichent en badge colore."""
    if not lignes:
        st.info("Aucun résultat.")
        return
    tete = "".join(f"<th>{html.escape(t)}</th>" for _, t in colonnes)
    corps = ""
    for ligne in lignes:
        cases = ""
        for cle, _ in colonnes:
            v = ligne.get(cle)
            cases += f"<td>{badge(v) if cle in badges and v is not None else html.escape(formater(v))}</td>"
        corps += f"<tr>{cases}</tr>"
    st.markdown(f'<table class="tbl"><thead><tr>{tete}</tr></thead><tbody>{corps}</tbody></table>',
                unsafe_allow_html=True)


def flash(message):
    """Memorise un message a afficher (en toast) apres le prochain rechargement."""
    st.session_state["flash"] = message


def afficher_flash():
    if "flash" in st.session_state:
        st.toast(st.session_state.pop("flash"))


def afficher_sql():
    """Montre les requetes SQL executees : c'est l'interaction avec la base."""
    with st.expander(f"Requêtes SQL exécutées ({len(db.JOURNAL)})"):
        for requete in db.JOURNAL:
            st.code(requete, language="sql")

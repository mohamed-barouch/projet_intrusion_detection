"""Connexion a MySQL (XAMPP) avec SQLAlchemy + PyMySQL : deux fonctions, lire() et ecrire().

Toutes les pages passent par ici. Chaque requete envoyee est aussi notee dans JOURNAL
pour pouvoir l'afficher a l'ecran (« Requetes SQL executees »).
"""
import re

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# --- A modifier si besoin (au laboratoire : root, mot de passe vide) ---
HOTE = "localhost"
PORT = 3306
UTILISATEUR = "root"
MOT_DE_PASSE = ""
BASE = "intrusion_detection"

engine = create_engine(
    URL.create("mysql+pymysql", username=UTILISATEUR, password=MOT_DE_PASSE,
               host=HOTE, port=PORT, database=BASE, query={"charset": "utf8mb4"}),
    pool_pre_ping=True,
)

JOURNAL = []  # requetes executees pendant le rechargement courant


def _noter(sql, params):
    """Ajoute la requete au journal, valeurs a la place de :nom (AFFICHAGE seulement)."""
    texte = " ".join(sql.split())
    texte = re.sub(r":(\w+)", lambda m: "'***'" if m.group(1) == "mdp" else repr(params[m.group(1)]) if m.group(1) in params else m.group(0), texte)
    JOURNAL.append(texte)
    del JOURNAL[:-60]          # on garde les 60 dernieres


def lire(sql, params=None):
    """SELECT : renvoie une liste de dictionnaires (une ligne = un dictionnaire).

    Les valeurs sont envoyees a part (:nom dans le SQL, {"nom": valeur} ici) :
    elles ne sont jamais collees dans la phrase SQL, ce qui empeche l'injection SQL.
    """
    params = params or {}
    _noter(sql, params)
    with engine.connect() as conn:
        return [dict(ligne) for ligne in conn.execute(text(sql), params).mappings().all()]


def ecrire(sql, params=None):
    """INSERT / UPDATE : enregistre (commit automatique) et renvoie l'id cree (0 sinon)."""
    params = params or {}
    _noter(sql, params)
    with engine.begin() as conn:       # begin() = commit a la fin, rollback si erreur
        return conn.execute(text(sql), params).lastrowid or 0

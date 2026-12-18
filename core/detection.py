"""Detection automatique : chaque nouvel evenement est compare aux regles actives.

Regle « type=Echec de connexion;fenetre=10 » avec seuil 5 : on compte les evenements de CE type,
sur CET equipement, dans les 10 dernieres minutes. Si le compteur atteint EXACTEMENT 5,
on cree UNE alerte (« = » et non « >= » : pas de doublons).
"""
from core import db

PRIORITE = {"faible": "basse", "moyenne": "moyenne", "elevee": "haute", "critique": "haute"}


def lire_condition(condition):
    """'type=Scan de ports;fenetre=5' -> {'type': 'Scan de ports', 'fenetre': '5'}"""
    return dict(morceau.split("=", 1) for morceau in condition.split(";"))


def detecter(id_evenement):
    """Renvoie la liste des alertes creees (vide si aucune regle n'est declenchee)."""
    evt = db.lire(
        """SELECT e.date_heure, e.gravite, e.EQUIPEMENT_id_equipement AS equip, t.libelle AS type
           FROM EVENEMENT e JOIN TYPE_EVENEMENT t ON t.id_type = e.TYPE_EVENEMENT_id_type
           WHERE e.id_evenement = :id""", {"id": id_evenement})[0]
    regles = db.lire("SELECT id_regle, nom_regle, condition_detection, seuil FROM REGLE_DETECTION WHERE active = 1")

    declenchees = []                 # noms des regles dont le seuil est atteint par cet evenement
    for r in regles:
        cond = lire_condition(r["condition_detection"])
        if cond["type"] != evt["type"]:
            continue
        compteur = db.lire(
            """SELECT COUNT(*) AS n
               FROM EVENEMENT e JOIN TYPE_EVENEMENT t ON t.id_type = e.TYPE_EVENEMENT_id_type
               WHERE t.libelle = :type AND e.EQUIPEMENT_id_equipement = :equip
                 AND e.date_heure <= :fin
                 AND e.date_heure > DATE_SUB(:fin, INTERVAL :fenetre MINUTE)""",
            {"type": evt["type"], "equip": evt["equip"], "fin": evt["date_heure"],
             "fenetre": int(cond["fenetre"])})[0]["n"]

        if compteur == r["seuil"]:   # seuil atteint : on enregistre le lien regle <-> evenement
            db.ecrire("INSERT IGNORE INTO DETECTE (EVENEMENT_id_evenement, REGLE_DETECTION_id_regle) "
                      "VALUES (:evt, :regle)", {"evt": id_evenement, "regle": r["id_regle"]})
            declenchees.append(r["nom_regle"])

    alertes = []
    if declenchees:                  # une seule alerte, meme si plusieurs regles ont detecte l'evenement
        commentaire = "Détectée par : " + ", ".join(declenchees)
        id_alerte = db.ecrire(
            """INSERT IGNORE INTO ALERTE (date_alerte, niveau_priorite, statut, commentaire, EVENEMENT_id_evenement)
               VALUES (:date, :priorite, 'ouverte', :comm, :evt)""",       # IGNORE : alerte deja existante (UNIQUE)
            {"date": evt["date_heure"], "priorite": PRIORITE[evt["gravite"]], "comm": commentaire[:255],
             "evt": id_evenement})
        if id_alerte:
            alertes.append(id_alerte)
    return alertes


def creer_alerte_manuelle(id_evenement, priorite, commentaire=""):
    """Alerte creee a la main par un analyste (cahier des charges 6.4). Renvoie son numero, ou 0 si elle existe deja."""
    return db.ecrire(
        """INSERT IGNORE INTO ALERTE (date_alerte, niveau_priorite, statut, commentaire, EVENEMENT_id_evenement)
           VALUES (NOW(), :priorite, 'ouverte', :comm, :evt)""",
        {"priorite": priorite, "comm": ("Créée manuellement. " + commentaire).strip()[:255], "evt": id_evenement})


def ajouter_evenement(date_heure, description, gravite, source, resultat, id_equipement, id_type):
    """Enregistre un evenement dans MySQL puis lance la detection. Renvoie (id_evenement, alertes)."""
    cible = db.lire("SELECT adresse_ip FROM EQUIPEMENT WHERE id_equipement = :id",
                    {"id": id_equipement})[0]["adresse_ip"]
    id_evt = db.ecrire(
        """INSERT INTO EVENEMENT (date_heure, description, gravite, adresse_source, adresse_cible, resultat,
                                  EQUIPEMENT_id_equipement, TYPE_EVENEMENT_id_type)
           VALUES (:date, :desc, :grav, :src, :cible, :res, :equ, :typ)""",
        {"date": date_heure, "desc": description, "grav": gravite, "src": source, "cible": cible,
         "res": resultat, "equ": id_equipement, "typ": id_type})
    return id_evt, detecter(id_evt)

"""Ecran 5 : regles de detection (consultation pour tous, ajout et modification pour l administrateur)."""
import streamlit as st

from core import auth, db, detection, ui

auth.exiger()
ui.titre("Règles de détection", "Conditions qui transforment des événements en alertes")

regles = db.lire(
    """SELECT r.id_regle, r.nom_regle, r.description, r.condition_detection, r.seuil, r.active,
              COUNT(d.EVENEMENT_id_evenement) AS declenchements
       FROM REGLE_DETECTION r LEFT JOIN DETECTE d ON d.REGLE_DETECTION_id_regle = r.id_regle
       GROUP BY r.id_regle, r.nom_regle, r.description, r.condition_detection, r.seuil, r.active
       ORDER BY r.id_regle""")
for r in regles:
    r["etat"] = "ON" if r["active"] else "OFF"
    r["fenetre"] = detection.lire_condition(r["condition_detection"])["fenetre"] + " min"
    r["type"] = detection.lire_condition(r["condition_detection"])["type"]

ui.tableau(regles, [("id_regle", "N°"), ("nom_regle", "Règle"), ("type", "Type d'événement"),
                    ("fenetre", "Fenêtre"), ("seuil", "Seuil"), ("declenchements", "Déclenchements"),
                    ("etat", "État")], badges=("etat",))
st.caption("Une alerte est créée quand le nombre d'événements du même type, sur le même équipement, "
           "atteint le seuil dans la fenêtre de temps.")

if auth.peut("administrateur"):
    st.subheader("Ajouter une règle")
    types = db.lire("SELECT libelle FROM TYPE_EVENEMENT ORDER BY libelle")
    with st.form("nouvelle_regle", clear_on_submit=True):
        a, b = st.columns(2)
        nom = a.text_input("Nom de la règle", placeholder="Force brute", max_chars=80)
        type_evt = b.selectbox("Type d'événement surveillé", [t["libelle"] for t in types])
        c, d, e = st.columns(3)
        seuil_n = c.number_input("Seuil", min_value=1, max_value=500, value=5)
        fenetre_n = d.number_input("Fenêtre (minutes)", min_value=1, max_value=1440, value=10)
        active_n = e.checkbox("Règle active", value=True)
        desc = st.text_input("Description", max_chars=255)
        if st.form_submit_button("Ajouter la règle", type="primary"):
            if not nom.strip():
                st.error("Le nom de la règle est obligatoire.")
            elif ";" in type_evt or "=" in type_evt:
                st.error("Ce type contient un caractère interdit (; ou =) : renommez-le d'abord.")
            else:
                db.ecrire("""INSERT INTO REGLE_DETECTION (nom_regle, description, condition_detection, seuil, active)
                             VALUES (:nom, :desc, :cond, :seuil, :active)""",
                          {"nom": nom.strip(), "desc": desc, "cond": f"type={type_evt};fenetre={int(fenetre_n)}",
                           "seuil": int(seuil_n), "active": int(active_n)})
                ui.flash(f"Règle « {nom.strip()} » ajoutée : elle s'applique aux prochains événements.")
                st.rerun()

    st.subheader("Modifier une règle")
    choix = st.selectbox("Règle", regles, format_func=lambda r: f"{r['id_regle']} - {r['nom_regle']}")
    cond = detection.lire_condition(choix["condition_detection"])
    with st.form("modif_regle"):
        a, b, c = st.columns(3)
        seuil = a.number_input("Seuil", min_value=1, max_value=500, value=int(choix["seuil"]))
        fenetre = b.number_input("Fenêtre (minutes)", min_value=1, max_value=1440, value=int(cond["fenetre"]))
        active = c.checkbox("Règle active", value=bool(choix["active"]))
        if st.form_submit_button("Enregistrer", type="primary"):
            db.ecrire("""UPDATE REGLE_DETECTION SET seuil = :seuil, active = :active,
                         condition_detection = :cond WHERE id_regle = :id""",
                      {"seuil": int(seuil), "active": int(active),
                       "cond": f"type={cond['type']};fenetre={int(fenetre)}", "id": choix["id_regle"]})
            ui.flash(f"Règle « {choix['nom_regle']} » mise à jour : elle s'applique aux prochains événements.")
            st.rerun()


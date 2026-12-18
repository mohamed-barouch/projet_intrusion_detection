"""Graphiques de l'application (Altair, installe avec Streamlit)."""
import altair as alt
import pandas as pd
import streamlit as st

BLEU, ENCRE, GRIS, GRILLE = "#1F6FEB", "#1B2430", "#5B6878", "#E8ECF3"
# memes couleurs que les badges : vert -> orange -> rouge selon la gravite
GRAVITE = {"faible": "#2E7D32", "moyenne": "#D98A00", "elevee": "#E8590C", "critique": "#B71C1C"}
HAUTEUR = 320


def _afficher(graphe, hauteur=HAUTEUR):
    """Meme habillage pour tous les graphiques."""
    graphe = (graphe.properties(height=hauteur, background="#FFFFFF", padding={"left": 16, "right": 8, "top": 8, "bottom": 4})
              .configure_view(strokeWidth=0)
              .configure_axis(labelColor=GRIS, gridColor=GRILLE, domainColor=GRILLE, tickColor=GRILLE,
                              labelFontSize=12, title=None, labelLimit=220))
    st.altair_chart(graphe, theme=None)


def courbe_jours(df):
    """Evolution par jour : aire degradee, ligne et points (info au survol)."""
    degrade = alt.Gradient(gradient="linear", x1=0, x2=0, y1=1, y2=0,
                           stops=[alt.GradientStop(color="#FFFFFF", offset=0),
                                  alt.GradientStop(color="#9CC2FA", offset=1)])
    base = alt.Chart(df).encode(
        x=alt.X("jour:T", axis=alt.Axis(format="%d/%m", grid=False, labelAngle=0, tickCount=7)),
        y=alt.Y("evenements:Q", axis=alt.Axis(tickCount=5)),
        tooltip=[alt.Tooltip("jour:T", title="Jour", format="%d/%m/%Y"),
                 alt.Tooltip("evenements:Q", title="Événements")])
    _afficher(base.mark_area(color=degrade, interpolate="monotone")
              + base.mark_line(color=BLEU, strokeWidth=2, interpolate="monotone")
              + base.mark_circle(color=BLEU, size=64, opacity=1))


def barres(df, categorie, valeur, couleurs=None, ordre=None):
    """Barres horizontales avec la valeur ecrite au bout. `ordre` : sinon tri decroissant."""
    base = alt.Chart(df).encode(
        y=alt.Y(f"{categorie}:N", sort=ordre or "-x", axis=alt.Axis(ticks=False, domain=False, labelPadding=8)),
        x=alt.X(f"{valeur}:Q", axis=None, scale=alt.Scale(domain=[0, float(df[valeur].max()) * 1.12 or 1])),
        tooltip=[alt.Tooltip(f"{categorie}:N", title=categorie.capitalize()),
                 alt.Tooltip(f"{valeur}:Q", title=valeur.capitalize())])
    couleur = (alt.Color(f"{categorie}:N", scale=alt.Scale(domain=list(couleurs), range=list(couleurs.values())),
                         legend=None) if couleurs else alt.value(BLEU))
    _afficher(base.mark_bar(cornerRadiusEnd=4, height=alt.RelativeBandSize(0.65)).encode(color=couleur)
              + base.mark_text(align="left", dx=6, color=ENCRE, fontSize=12).encode(text=f"{valeur}:Q"),
              max(HAUTEUR, 26 * len(df)))


def gravites(df):
    barres(df, "gravite", "evenements", couleurs=GRAVITE, ordre=list(GRAVITE))

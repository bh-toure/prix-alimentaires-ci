"""Tableau de bord : prix alimentaires en Côte d'Ivoire et prévision des 6 mois suivants.

Lancer en local :  streamlit run app.py
"""
import time

import altair as alt
import numpy as np
import pandas as pd
import pydeck as pdk
import streamlit as st

from src.donnees import VERSION, charger, serie_nationale
from src.decor import CSS as CSS_DECOR, fond_anime, illustration_bandeau
from src.prevision import HORIZON, NB_TESTS, backtest, prevision_finale, tester_periode
from src.questions import MOIS_NOMS, Assistant, du, exemples, le

# ------------------------------------------------------------------
# Configuration et style : couleurs de la Côte d'Ivoire, en version douce
# ------------------------------------------------------------------
st.set_page_config(page_title="Prix alimentaires · Côte d'Ivoire", page_icon=":material/grass:", layout="wide")

ORANGE = "#E8873A"
ORANGE_CLAIR = "#F6C9A0"
VERT = "#2E8B57"
VERT_CLAIR = "#A8D5BA"
CREME = "#FBF7F1"
TEXTE = "#24302A"
GRIS = "#6B7570"
DIVERGENT = [VERT, "#CFE7D9", "#F7F5F0", "#F8D9BD", ORANGE]  # vert = moins cher, orange = plus cher
MOIS = ["Janv", "Févr", "Mars", "Avr", "Mai", "Juin", "Juil", "Août", "Sept", "Oct", "Nov", "Déc"]

st.markdown(f"""
<style>
  .block-container {{ padding-top: 2.6rem; padding-bottom: 3rem; max-width: 1350px; }}
  h1, h2, h3, h4 {{ color: {TEXTE}; letter-spacing: -0.3px; }}

  @keyframes apparition {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes glisse {{ from {{ background-position: 0% 50%; }} to {{ background-position: 100% 50%; }} }}

  .drapeau {{ height: 6px; border-radius: 6px; margin-bottom: 1rem;
              background: linear-gradient(90deg, {ORANGE} 0 33.3%, #FFFFFF 33.3% 66.6%, {VERT} 66.6% 100%);
              box-shadow: 0 0 0 1px #ECE6DC inset; }}
  .bandeau {{ background: linear-gradient(115deg, #FFF3E6 0%, {CREME} 45%, #EAF5EE 100%); background-size: 200% 200%;
              animation: glisse 12s ease-in-out infinite alternate, apparition .6s ease-out;
              border: 1px solid #EFE7DB; padding: 1.5rem 2rem; border-radius: 18px; margin-bottom: 1.3rem; }}
  .bandeau .grand-titre {{ margin: 0; font-size: 2rem; font-weight: 700; color: {TEXTE}; letter-spacing: -0.4px; line-height: 1.2; }}
  .bandeau .grand-titre .accent {{ color: {ORANGE}; }}
  .bandeau p {{ color: {GRIS}; margin: .35rem 0 0; font-size: 1.02rem; }}

  .carte {{ background: white; border: 1px solid #ECE8E1; border-radius: 16px; padding: 1rem 1.2rem; height: 100%;
            box-shadow: 0 2px 6px rgba(36,48,42,.05); transition: transform .25s ease, box-shadow .25s ease;
            animation: apparition .6s ease-out both; border-top: 4px solid {VERT_CLAIR}; }}
  .carte:hover {{ transform: translateY(-4px); box-shadow: 0 10px 22px rgba(36,48,42,.10); }}
  .carte.orange {{ border-top-color: {ORANGE_CLAIR}; }}
  .carte .titre {{ color: {GRIS}; font-size: .8rem; text-transform: uppercase; letter-spacing: .6px; }}
  .carte .valeur {{ color: {TEXTE}; font-size: 1.75rem; font-weight: 700; line-height: 1.25; margin-top: .2rem; }}
  .carte .detail {{ font-size: .86rem; color: {GRIS}; margin-top: .15rem; }}
  .hausse {{ color: {ORANGE}; font-weight: 700; }}
  .baisse {{ color: {VERT}; font-weight: 700; }}
  .note {{ color: {GRIS}; font-size: .86rem; }}

  .auteur {{ font-weight: 700; font-size: 1.05rem; color: {TEXTE}; margin: 0; }}
  .auteur-sous {{ color: {GRIS}; font-size: .82rem; margin: 0 0 .6rem; }}

  .stTabs [data-baseweb="tab-list"] {{ gap: .35rem; border-bottom: 1px solid #ECE8E1; }}
  .stTabs [data-baseweb="tab"] {{ padding: .55rem 1rem; border-radius: 10px 10px 0 0; transition: background .2s; }}
  .stTabs [data-baseweb="tab"]:hover {{ background: {CREME}; }}
  .stTabs [aria-selected="true"] {{ color: {ORANGE} !important; }}
  .stTabs [data-baseweb="tab-highlight"] {{ background-color: {ORANGE}; }}
  [data-testid="stVegaLiteChart"], [data-testid="stDeckGlJsonChart"], [data-testid="stDataFrame"] {{ animation: apparition .7s ease-out both; }}
  [data-testid="stMetric"] {{ background: white; border: 1px solid #ECE8E1; border-radius: 14px; padding: .8rem 1rem;
                              border-left: 4px solid {VERT_CLAIR}; }}

  [data-testid="stChatMessage"] {{ border-radius: 16px; padding: .9rem 1.1rem; animation: apparition .5s ease-out both;
                                   border: 1px solid #ECE8E1; background: white; }}
  [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {{ background: {CREME}; border-color: #F1E8DA; }}
  [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {{ border-left: 4px solid {ORANGE_CLAIR}; }}
  [data-testid="stChatInput"] {{ border-radius: 14px; }}
  [data-testid="stChatInput"] > div {{ border-color: {ORANGE_CLAIR} !important; }}
  .encadre {{ background: {CREME}; border-left: 4px solid {ORANGE}; border-radius: 10px; padding: .75rem 1rem;
               color: {TEXTE}; margin: .4rem 0 1rem; animation: apparition .6s ease-out both; }}
  .encadre b {{ color: {TEXTE}; }}
  .en-bref {{ margin-top: 2.2rem; padding: 1rem 1.2rem; border-radius: 12px; background: {CREME};
              border: 1px solid #EFE6D8; color: {TEXTE}; font-size: .93rem; line-height: 1.6; }}
  .en-bref-titre {{ font-size: .78rem; font-weight: 700; letter-spacing: .7px; text-transform: uppercase;
                    color: {VERT}; margin-bottom: .35rem; }}
  /* Deux graphiques empilés : Vega ajoute la largeur de l'axe à celle du conteneur, on la retire ici */
  .st-key-graphique-evolution .vega-embed {{ width: calc(100% - 68px) !important; }}
  .ancien {{ color: {GRIS}; font-size: .8rem; text-transform: uppercase; letter-spacing: .6px; margin: 1.2rem 0 .3rem; }}
</style>
""", unsafe_allow_html=True)
st.markdown("<style>" + CSS_DECOR.format(CREME=CREME) + "</style>", unsafe_allow_html=True)
st.markdown(fond_anime(), unsafe_allow_html=True)


def carte_kpi(titre: str, valeur: str, detail: str = "", accent: str = "") -> str:
    return (f'<div class="carte {accent}"><div class="titre">{titre}</div>'
            f'<div class="valeur">{valeur}</div><div class="detail">{detail}</div></div>')


def explication(texte: str):
    """Petit encadré « En bref » en bas d'un onglet, pour aider à lire la page."""
    st.markdown(f'<div class="en-bref"><div class="en-bref-titre">Comment lire cette page</div>{texte}</div>',
                unsafe_allow_html=True)


def variation_html(v: float) -> str:
    classe = "hausse" if v > 0 else "baisse"
    fleche = "▲" if v > 0 else "▼"
    return f'<span class="{classe}">{fleche} {v:+.1f} %</span>'.replace(".", ",")


def fcfa(v: float) -> str:
    return f"{v:,.0f} F".replace(",", " ")


def theme_graphiques():
    """Style commun à tous les graphiques Altair."""
    return {"config": {
        "font": "Source Sans Pro, sans-serif",
        "view": {"stroke": None},
        "axis": {"labelColor": GRIS, "titleColor": GRIS, "gridColor": "#EFEDE8", "domainColor": "#DDD8CF",
                 "tickColor": "#DDD8CF", "labelFontSize": 11.5, "titleFontSize": 12, "titleFontWeight": "normal"},
        "axisTemporal": {"format": "%Y", "labelOverlap": True},
        "legend": {"labelColor": TEXTE, "titleColor": GRIS, "labelFontSize": 12, "symbolType": "circle"},
        "title": {"color": TEXTE, "fontSize": 14, "anchor": "start", "fontWeight": 600},
        "range": {"category": [VERT, ORANGE, "#5B8DB8", "#B5835A", "#8E6BB0", "#C9A227", "#4BA3A3", "#D1666B"]},
    }}


alt.theme.register("ivoire", enable=True)(theme_graphiques)


def survol_temporel(donnees: pd.DataFrame, x: str, champs_tooltip: list):
    """Ligne verticale qui suit la souris, avec infobulle au point le plus proche."""
    proche = alt.selection_point(nearest=True, on="pointerover", fields=[x], empty=False)
    selecteurs = alt.Chart(donnees).mark_point(opacity=0).encode(x=f"{x}:T", tooltip=champs_tooltip).add_params(proche)
    regle = alt.Chart(donnees).mark_rule(color="#C9C3B8", strokeDash=[3, 3]).encode(
        x=f"{x}:T", opacity=alt.condition(proche, alt.value(1), alt.value(0)), tooltip=champs_tooltip
    ).transform_filter(proche)
    return proche, selecteurs, regle


# ------------------------------------------------------------------
# Données (mises en cache : calculées une seule fois)
# ------------------------------------------------------------------
@st.cache_data(show_spinner="Chargement des données de la Banque mondiale…")
def donnees():
    return charger()


@st.cache_data(show_spinner="Calcul des prévisions (environ 20 secondes au premier chargement)…")
def previsions(serie: pd.DataFrame):
    erreurs = backtest(serie)
    return erreurs, prevision_finale(serie, erreurs)


@st.cache_data(show_spinner="Le modèle s'entraîne sur les données d'avant cette date…")
def test_passe(depart, _erreurs):
    return tester_periode(serie, depart, _erreurs)


@st.cache_resource(show_spinner=False)
def creer_assistant(_prix, _serie, _prev):
    return Assistant(_prix, _serie, _prev)


prix, lieux = donnees()
_m = prix[prix["type_lieu"] == "marché"]
PART_RELEVES = _m.groupby("produit")["prix_observe"].apply(lambda x: x.notna().mean() * 100)
PART_RELEVES_TOTAL = _m["prix_observe"].notna().mean() * 100
serie = serie_nationale(prix)
marches = prix[prix["type_lieu"] == "marché"]
PRODUITS = sorted(prix["produit"].unique())
DERNIERE_DATE = serie.index.max()
ANNEE_MAX = DERNIERE_DATE.year
ANNEE_MIN = serie.index.min().year
DEBUT_PREV = DERNIERE_DATE + pd.DateOffset(months=1)
FIN_PREV = DERNIERE_DATE + pd.DateOffset(months=6)


def mois_annee(d) -> str:
    return f"{MOIS_NOMS[d.month - 1]} {d.year}"


PERIODE_PREV = (f"{MOIS_NOMS[DEBUT_PREV.month - 1]} – {mois_annee(FIN_PREV)}" if DEBUT_PREV.year == FIN_PREV.year
                else f"{mois_annee(DEBUT_PREV)} – {mois_annee(FIN_PREV)}")
VERSION_TXT = VERSION.strftime("%d/%m/%Y")

# ------------------------------------------------------------------
# Barre latérale
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown('<p class="auteur">Baba Hassan Touré</p><p class="auteur-sous">Data &amp; IA · ESATIC</p>'
                '<div class="drapeau"></div>', unsafe_allow_html=True)
    st.markdown("#### :material/grass: Prix alimentaires")
    st.caption(f"Côte d'Ivoire · {ANNEE_MIN} – {ANNEE_MAX}")
    ANGLAIS = {"Riz local": "local rice", "Maïs": "maize", "Igname": "yam", "Manioc": "cassava",
               "Huile de palme": "palm oil", "Arachide": "groundnut", "Poisson appolo": "appolo fish",
               "Viande de bœuf": "beef"}
    produit = st.selectbox("Produit · product", PRODUITS, index=PRODUITS.index("Riz local"),
                           format_func=lambda p: f"{p} · {ANGLAIS.get(p, '')}".rstrip(" ·"))
    unite = prix.loc[prix["produit"] == produit, "unite"].iloc[0]
    periode = st.slider("Période", 2007, ANNEE_MAX, (2015, ANNEE_MAX))
    st.divider()
    st.caption(f"Source : Banque mondiale, *Real Time Food Prices*, version du {VERSION_TXT}. Les prix sont des "
               f"estimations mensuelles, appuyées sur des relevés faits sur les marchés (environ {PART_RELEVES_TOTAL:.0f} % "
               "des mois). Détails dans l'onglet Méthode.")

# ------------------------------------------------------------------
# En-tête et indicateurs
# ------------------------------------------------------------------
st.markdown('<div class="drapeau"></div>', unsafe_allow_html=True)
st.markdown(
    '<div class="bandeau"><div class="bandeau-texte"><div class="grand-titre">Prix alimentaires en '
    '<span class="accent">Côte d\'Ivoire</span></div>'
    "<p>20 ans de prix sur 17 marchés, 8 produits de base, et une prévision pour les 6 prochains mois.</p></div>"
    + illustration_bandeau() + "</div>",
    unsafe_allow_html=True,
)

s = serie[produit]
actuel = s.iloc[-1]
var_12m = (actuel / s.iloc[-13] - 1) * 100
var_2007 = (s.loc[str(ANNEE_MAX)].mean() / s.loc["2007"].mean() - 1) * 100
annee_marche = marches[(marches["produit"] == produit) & (marches["date"].dt.year == ANNEE_MAX)]
par_marche = annee_marche.groupby("marche")["prix_estime"].mean().sort_values()

c1, c2, c3, c4 = st.columns(4)
c1.markdown(carte_kpi(f"Prix national · {DERNIERE_DATE.strftime('%m/%Y')}", fcfa(actuel), f"par {unite} · {produit}"),
            unsafe_allow_html=True)
c2.markdown(carte_kpi("Sur 12 mois", variation_html(var_12m), f"contre {fcfa(s.iloc[-13])} un an plus tôt", "orange"),
            unsafe_allow_html=True)
c3.markdown(carte_kpi("Depuis 2007", variation_html(var_2007), f"moyenne {ANNEE_MAX} vs moyenne 2007"),
            unsafe_allow_html=True)
c4.markdown(carte_kpi(f"Écart entre marchés · {ANNEE_MAX}",
                      f"{(par_marche.iloc[-1] / par_marche.iloc[0] - 1) * 100:.0f} %",
                      f"{par_marche.index[-1]} le plus cher, {par_marche.index[0]} le moins cher", "orange"),
            unsafe_allow_html=True)
st.write("")

onglets = st.tabs([":material/show_chart: Évolution", ":material/forum: Questions", ":material/storefront: Marchés",
                   ":material/map: Carte", ":material/calendar_month: Saisons", ":material/trending_up: Prévision",
                   ":material/bar_chart: Tous les produits", ":material/menu_book: Méthode"])

# ------------------------------------------------------------------
# 1. Évolution : graphique principal + mini-graphique pour sélectionner une période
# ------------------------------------------------------------------
with onglets[0]:
    st.subheader(f"Évolution du prix : {produit}")
    national = s.loc[str(periode[0]):str(periode[1])].reset_index()
    national.columns = ["date", "prix"]
    national["tendance"] = national["prix"].rolling(12, min_periods=1).mean()

    zoom = alt.selection_interval(encodings=["x"])
    bas_y = national["prix"].min() * 0.92
    echelle_y = alt.Scale(zero=False, domainMin=bas_y, clamp=True)
    tooltip = [alt.Tooltip("date:T", title="Mois", format="%m/%Y"),
               alt.Tooltip("prix:Q", title="Prix", format=",.0f"),
               alt.Tooltip("tendance:Q", title="Tendance 12 mois", format=",.0f")]
    proche, selecteurs, regle = survol_temporel(national, "date", tooltip)

    base = alt.Chart(national).encode(x=alt.X("date:T", title=None, scale=alt.Scale(domain=zoom)))
    aire = base.mark_area(clip=True, color=alt.Gradient(gradient="linear", x1=1, x2=1, y1=1, y2=0,
                                             stops=[alt.GradientStop(color="white", offset=0),
                                                    alt.GradientStop(color=VERT_CLAIR, offset=1)]),
                          opacity=.55).encode(y=alt.Y("prix:Q", title=f"FCFA / {unite}", scale=echelle_y), y2=alt.datum(bas_y))
    ligne = base.mark_line(color=VERT, strokeWidth=1.6).encode(y=alt.Y("prix:Q", scale=echelle_y))
    tendance = base.mark_line(color=ORANGE, strokeWidth=3).encode(y=alt.Y("tendance:Q", scale=echelle_y))
    points = base.mark_circle(size=70, color=VERT, stroke="white", strokeWidth=2).encode(
        y=alt.Y("prix:Q", scale=echelle_y), opacity=alt.condition(proche, alt.value(1), alt.value(0)))
    principal = alt.layer(aire, ligne, tendance, selecteurs.encode(x=alt.X("date:T", scale=alt.Scale(domain=zoom))),
                          regle.encode(x=alt.X("date:T", scale=alt.Scale(domain=zoom))), points).properties(height=360, width="container")

    apercu = alt.Chart(national).mark_area(color=VERT_CLAIR, opacity=.8, line={"color": VERT}, clip=True).encode(
        x=alt.X("date:T", title=None), y=alt.Y("prix:Q", title=None, axis=alt.Axis(labels=False, ticks=False, grid=False),
                                               scale=echelle_y), y2=alt.datum(bas_y)
    ).add_params(zoom).properties(height=70, width="container")

    with st.container(key="graphique-evolution"):
        st.altair_chart(alt.vconcat(principal, apercu, spacing=8), width="stretch")
    st.markdown('<p class="note">Vert : prix moyen national chaque mois · Orange : tendance sur 12 mois. '
                "Survolez la courbe pour lire les valeurs, et <b>sélectionnez une période dans la petite bande du bas</b> pour zoomer.</p>",
                unsafe_allow_html=True)

    annuel = s.groupby(s.index.year).mean()
    var_annuelle = (annuel.pct_change() * 100).dropna()
    a, b, c = st.columns(3)
    a.metric("Plus forte hausse annuelle", f"{var_annuelle.max():+.0f} %", f"en {var_annuelle.idxmax()}", delta_color="off")
    b.metric("Plus forte baisse annuelle", f"{var_annuelle.min():+.0f} %", f"en {var_annuelle.idxmin()}", delta_color="off")
    c.metric("Prix le plus haut", fcfa(s.max()), f"en {s.idxmax().strftime('%m/%Y')}", delta_color="off")

with onglets[0]:
    explication(f"Cette page montre comment le prix {du(produit)} a évolué. La <b>courbe verte</b> suit le prix moyen "
               "national de chaque mois ; la <b>courbe orange</b> fait la moyenne des 12 derniers mois pour lisser les "
               "variations et montrer la direction de fond. Ce n'est pas une prévision. Faites glisser une zone sur le petit "
               "graphique du bas pour zoomer sur une période. Les cartes du haut résument le prix actuel et ses variations.")


# ------------------------------------------------------------------
# 2. Questions : on écrit une question en français, l'app calcule la réponse
# ------------------------------------------------------------------
def graphique_reponse(r):
    """Petit graphique qui accompagne une réponse."""
    o = r.options
    if r.graphique == "serie":
        d = r.donnees
        lieux_d = list(dict.fromkeys(d["lieu"]))
        palette = [ORANGE, VERT, "#5B8DB8", "#B07AA1", "#9C755F"]
        if "Moyenne nationale" in lieux_d:   # la moyenne nationale en vert, le marché demandé en orange
            lieux_d = [l for l in lieux_d if l != "Moyenne nationale"] + ["Moyenne nationale"]
            palette = [ORANGE, "#5B8DB8", "#B07AA1", "#9C755F"][:len(lieux_d) - 1] + [VERT]
        titre_y = "Indice (100 = il y a 3 ans)" if o.get("indice") else "FCFA"
        proche, selecteurs, regle = survol_temporel(
            d, "date", [alt.Tooltip("date:T", title="Mois", format="%m/%Y")])
        couleur = alt.Color("lieu:N", title=None, scale=alt.Scale(domain=lieux_d, range=palette[:len(lieux_d)]),
                            legend=alt.Legend(orient="top") if len(lieux_d) > 1 else None)
        lignes = alt.Chart(d).mark_line(strokeWidth=2.6, interpolate="monotone").encode(
            x=alt.X("date:T", title=None), y=alt.Y("prix:Q", title=titre_y, scale=alt.Scale(zero=False)), color=couleur)
        points = alt.Chart(d).mark_circle(size=70, stroke="white", strokeWidth=2).encode(
            x="date:T", y="prix:Q", color=couleur, opacity=alt.condition(proche, alt.value(1), alt.value(0)),
            tooltip=[alt.Tooltip("lieu:N", title="Lieu"), alt.Tooltip("date:T", title="Mois", format="%m/%Y"),
                     alt.Tooltip("prix:Q", title="Valeur", format=",.0f")])
        couches = [lignes, selecteurs, regle, points]
        if o.get("repere") is not None:
            couches.append(alt.Chart(pd.DataFrame({"date": [o["repere"]]})).mark_rule(
                color=ORANGE, strokeWidth=2, opacity=.5).encode(x="date:T"))
        return alt.layer(*couches).properties(height=260)

    if r.graphique == "barres":
        d = r.donnees
        survol = alt.selection_point(fields=["nom"], on="pointerover", empty=False)
        couleur = alt.Color("couleur:N", legend=None,
                            scale=alt.Scale(domain=["plus cher", "moins cher"], range=[ORANGE, VERT]))
        infobulle = [alt.Tooltip("nom:N", title=" "), alt.Tooltip("valeur:Q", title=o["titre"], format=o["format"])]
        if o.get("ordre") == "mois":
            base = alt.Chart(d).encode(x=alt.X("nom:N", sort=list(d["nom"]), title=None, axis=alt.Axis(labelAngle=0)),
                                       y=alt.Y("valeur:Q", title=o["titre"]))
            barres = base.mark_bar(cornerRadius=5)
        else:
            base = alt.Chart(d).encode(y=alt.Y("nom:N", sort="-x", title=None, axis=alt.Axis(labelOverlap=False)),
                                       x=alt.X("valeur:Q", title=o["titre"]))
            barres = base.mark_bar(cornerRadiusEnd=5, height=16)
        barres = barres.encode(color=couleur, opacity=alt.condition(survol, alt.value(1), alt.value(.72)),
                               tooltip=infobulle).add_params(survol)
        hauteur = 260 if o.get("ordre") == "mois" else alt.Step(26)
        return barres.properties(height=hauteur)

    if r.graphique == "prevision":
        histo, pp = r.donnees, o["prev"]
        raccord = pd.DataFrame({"date": [o["fin"]], "prevision": [o["actuel"]], "bas": [o["actuel"]], "haut": [o["actuel"]]})
        pp = pd.concat([raccord, pp[["date", "prevision", "bas", "haut"]]], ignore_index=True)
        zone = alt.Chart(pp).mark_area(color=ORANGE_CLAIR, opacity=.45).encode(x="date:T", y="bas:Q", y2="haut:Q")
        hist = alt.Chart(histo).mark_line(color=VERT, strokeWidth=2.4).encode(
            x=alt.X("date:T", title=None), y=alt.Y("prix:Q", title=f"FCFA / {o['unite']}", scale=alt.Scale(zero=False)),
            tooltip=[alt.Tooltip("date:T", title="Mois", format="%m/%Y"), alt.Tooltip("prix:Q", title="Prix", format=",.0f")])
        futur = alt.Chart(pp).mark_line(color=ORANGE, strokeWidth=3, strokeDash=[6, 3],
                                        point=alt.OverlayMarkDef(color=ORANGE, size=40, filled=True)).encode(
            x="date:T", y="prevision:Q",
            tooltip=[alt.Tooltip("date:T", title="Mois", format="%m/%Y"),
                     alt.Tooltip("prevision:Q", title="Prévision", format=",.0f"),
                     alt.Tooltip("bas:Q", title="Bas", format=",.0f"), alt.Tooltip("haut:Q", title="Haut", format=",.0f")])
        couches = [zone, hist, futur]
        if o.get("repere") is not None:
            cible = pp[pp["date"] == o["repere"]]
            couches.append(alt.Chart(cible).mark_point(shape="circle", size=260, color=ORANGE, strokeWidth=2.5,
                                                       filled=False).encode(x="date:T", y="prevision:Q"))
        return alt.layer(*couches).properties(height=260)
    return None


def ecrire_petit_a_petit(texte: str):
    """Affiche la réponse mot par mot, comme si elle s'écrivait."""
    for mot in texte.split(" "):
        yield mot + " "
        time.sleep(0.012)


def poser(question: str):
    question = question.strip()
    if question:
        st.session_state.echanges.append({"question": question, "reponse": assistant.repondre(question, produit)})
        st.session_state.nouveau = True


def choisir_exemple():
    if st.session_state.exemple:
        poser(st.session_state.exemple)
        st.session_state.exemple = None


with onglets[1]:
    _, prev_q = previsions(serie)
    assistant = creer_assistant(prix, serie, prev_q)
    st.session_state.setdefault("echanges", [])
    st.session_state.setdefault("nouveau", False)

    st.subheader("Posez une question sur les prix")
    st.markdown('<p class="note">Écrivez en français, ou cliquez sur un exemple. Chaque réponse est calculée à partir '
                "des données de la Banque mondiale et du modèle de prévision : aucun chiffre n'est inventé.</p>",
                unsafe_allow_html=True)
    st.pills("Exemples", exemples(DERNIERE_DATE), key="exemple", on_change=choisir_exemple, label_visibility="collapsed")
    saisie = st.chat_input("Par exemple : combien coûte l'igname à Korhogo ?")
    if saisie:
        poser(saisie)

    echanges = st.session_state.echanges
    if not echanges:
        with st.chat_message("assistant", avatar=":material/eco:"):
            st.markdown(assistant.aide().texte)
    for rang, echange in enumerate(reversed(echanges[-6:])):
        if rang == 1:
            st.markdown('<p class="ancien">Questions précédentes</p>', unsafe_allow_html=True)
        with st.chat_message("user", avatar=":material/person:"):
            st.markdown(echange["question"])
        with st.chat_message("assistant", avatar=":material/eco:"):
            r = echange["reponse"]
            if rang == 0 and st.session_state.nouveau:
                st.write_stream(ecrire_petit_a_petit(r.texte))
                st.session_state.nouveau = False
            else:
                st.markdown(r.texte)
            graphe = graphique_reponse(r)
            if graphe is not None:
                st.altair_chart(graphe, width="stretch")
    if echanges and st.button("Effacer la conversation", icon=":material/delete:", type="tertiary"):
        st.session_state.echanges = []
        st.rerun()

with onglets[1]:
    explication("L'assistant repère dans votre question le <b>produit</b>, le <b>marché</b>, l'<b>année</b> ou le "
               "<b>mois</b>, puis calcule la réponse directement sur les données. Ce n'est pas une intelligence artificielle : "
               "si une question n'est pas comprise, reformulez-la plus simplement en nommant un produit. S'il manque un "
               "produit, l'assistant prend celui de la barre latérale.")


# ------------------------------------------------------------------
# 3. Comparer les marchés
# ------------------------------------------------------------------
with onglets[2]:
    st.subheader(f"Comparer les marchés : {produit}")
    liste = sorted(marches["marche"].unique())
    choix = st.multiselect("Marchés à comparer", liste,
                           default=[m for m in ["Adjamé (Abidjan)", "Bouaké", "Korhogo", "Duékoué"] if m in liste])
    montrer_obs = st.toggle("Afficher les relevés réels (points)", value=True)

    sel = marches[(marches["produit"] == produit) & (marches["marche"].isin(choix))
                  & (marches["date"].dt.year.between(*periode))]
    if sel.empty:
        st.info("Choisissez au moins un marché.")
    else:
        survol = alt.selection_point(fields=["marche"], on="pointerover", bind="legend", nearest=True)
        couleur = alt.Color("marche:N", title="Marché")
        lignes = alt.Chart(sel).mark_line(strokeWidth=2.2, interpolate="monotone").encode(
            x=alt.X("date:T", title=None),
            y=alt.Y("prix_estime:Q", title=f"FCFA / {unite}", scale=alt.Scale(zero=False)),
            color=couleur,
            opacity=alt.condition(survol, alt.value(1), alt.value(0.18)),
            strokeWidth=alt.condition(survol, alt.value(3.2), alt.value(1.6)),
            tooltip=[alt.Tooltip("marche:N", title="Marché"), alt.Tooltip("date:T", title="Mois", format="%m/%Y"),
                     alt.Tooltip("prix_estime:Q", title="Prix estimé", format=",.0f")]).add_params(survol)
        graphe = lignes
        if montrer_obs:
            points = alt.Chart(sel.dropna(subset=["prix_observe"])).mark_circle(size=40, stroke="white", strokeWidth=1).encode(
                x="date:T", y="prix_observe:Q", color=couleur,
                opacity=alt.condition(survol, alt.value(.95), alt.value(0.1)),
                tooltip=[alt.Tooltip("marche:N", title="Marché"), alt.Tooltip("date:T", title="Mois", format="%m/%Y"),
                         alt.Tooltip("prix_observe:Q", title="Relevé réel", format=",.0f")])
            graphe = lignes + points
        st.altair_chart(graphe.properties(height=400).interactive(bind_y=False), width="stretch")
        st.markdown('<p class="note">Passez la souris sur une courbe ou cliquez sur la légende pour mettre un marché en avant. '
                    "Molette pour zoomer, glisser pour se déplacer.</p>", unsafe_allow_html=True)

    st.markdown(f"#### Classement des marchés en {periode[1]}")
    classement = (marches[(marches["produit"] == produit) & (marches["date"].dt.year == periode[1])]
                  .groupby("marche")["prix_estime"].mean().reset_index())
    moyenne = classement["prix_estime"].mean()
    classement["ecart"] = (classement["prix_estime"] / moyenne - 1) * 100
    survol_barre = alt.selection_point(fields=["marche"], on="pointerover", empty=False)
    barres = alt.Chart(classement).mark_bar(cornerRadiusEnd=6, height=18).encode(
        x=alt.X("prix_estime:Q", title=f"Prix moyen (FCFA / {unite})"),
        y=alt.Y("marche:N", sort="-x", title=None),
        color=alt.Color("ecart:Q", scale=alt.Scale(domain=[-25, -8, 0, 8, 25], range=DIVERGENT), legend=None),
        stroke=alt.condition(survol_barre, alt.value(TEXTE), alt.value(None)),
        opacity=alt.condition(survol_barre, alt.value(1), alt.value(.85)),
        tooltip=[alt.Tooltip("marche:N", title="Marché"), alt.Tooltip("prix_estime:Q", title="Prix", format=",.0f"),
                 alt.Tooltip("ecart:Q", title="Écart à la moyenne (%)", format="+.1f")]).add_params(survol_barre)
    etiquettes = alt.Chart(classement).mark_text(align="left", dx=6, color=GRIS, fontSize=11).encode(
        x="prix_estime:Q", y=alt.Y("marche:N", sort="-x"), text=alt.Text("ecart:Q", format="+.0f"))
    regle_moy = alt.Chart(pd.DataFrame({"m": [moyenne]})).mark_rule(color=ORANGE, strokeDash=[5, 4], strokeWidth=1.5).encode(x="m:Q")
    st.altair_chart((barres + etiquettes + regle_moy).properties(height=480), width="stretch")
    st.markdown('<p class="note">Chiffres à droite des barres : écart (%) à la moyenne des marchés (ligne orange). '
                "Vert : moins cher · Orange : plus cher.</p>", unsafe_allow_html=True)

    if not sel.empty:
        export = sel[["date", "marche", "produit", "unite", "prix_estime", "prix_observe"]]
        st.download_button("Télécharger ces données (CSV)", icon=":material/download:", data=export.to_csv(index=False).encode("utf-8"),
                           file_name=f"prix_{produit.lower().replace(' ', '_')}.csv", mime="text/csv")


with onglets[2]:
    explication("Cette page compare le prix d'un même produit d'un marché à l'autre. Les <b>courbes</b> sont les prix "
               "mensuels estimés ; les <b>points</b> sont les prix réellement relevés sur place, quand il y en a. Dans les "
               "barres, un écart de +10 % veut dire que le marché est 10 % plus cher que la moyenne des 17 marchés.")


# ------------------------------------------------------------------
# 4. Carte en 3D
# ------------------------------------------------------------------
with onglets[3]:
    annee_carte = st.select_slider("Année", options=list(range(2007, ANNEE_MAX + 1)), value=ANNEE_MAX)
    st.subheader(f"{produit} : où est-ce le plus cher ? ({annee_carte})")
    niveaux = (marches[(marches["produit"] == produit) & (marches["date"].dt.year == annee_carte)]
               .groupby("marche")["prix_estime"].mean().reset_index())
    niveaux["ecart"] = (niveaux["prix_estime"] / niveaux["prix_estime"].mean() - 1) * 100
    geo = niveaux.merge(lieux[["marche", "region", "lat", "lon"]], on="marche")

    def couleur_ecart(e):
        """Vert = moins cher, crème = dans la moyenne, orange = plus cher."""
        t = max(-1.0, min(1.0, e / 20))
        neutre, chaud, froid = (247, 240, 228), (232, 135, 58), (46, 139, 87)
        cible = chaud if t >= 0 else froid
        return [int(n + (c - n) * abs(t)) for n, c in zip(neutre, cible)] + [235]

    geo["couleur"] = geo["ecart"].map(couleur_ecart)
    geo["hauteur"] = geo["prix_estime"] / geo["prix_estime"].max()
    geo["prix_txt"] = geo["prix_estime"].map(fcfa)
    geo["ecart_txt"] = geo["ecart"].map(lambda e: f"{e:+.1f} %".replace(".", ","))

    colonnes = pdk.Layer("ColumnLayer", data=geo, get_position="[lon, lat]", get_elevation="hauteur",
                         elevation_scale=110000, radius=11000, get_fill_color="couleur", pickable=True,
                         auto_highlight=True, highlight_color=[36, 48, 42, 90], extruded=True)
    vue = pdk.ViewState(latitude=7.3, longitude=-5.6, zoom=5.7, pitch=48, bearing=-12)

    carte, tableau_col = st.columns([2.3, 1.7])
    with carte:
        st.pydeck_chart(pdk.Deck(
            layers=[colonnes], initial_view_state=vue, map_style="light",
            tooltip={"html": "<b>{marche}</b><br/>{region}<br/>Prix moyen : {prix_txt}<br/>Écart à la moyenne : {ecart_txt}",
                     "style": {"backgroundColor": "white", "color": TEXTE, "border": "1px solid #ECE8E1",
                               "borderRadius": "10px", "fontSize": "13px"}},
        ), height=560)
        st.markdown('<p class="note">Hauteur des colonnes : prix moyen · Couleur : vert = moins cher, orange = plus cher. '
                    "Survolez une colonne pour voir le marché · Clic droit (ou Ctrl + glisser) pour faire pivoter la carte.</p>", unsafe_allow_html=True)
    with tableau_col:
        tableau = geo.sort_values("ecart", ascending=False)[["marche", "region", "prix_estime", "ecart"]]
        tableau.columns = ["Marché", "Région", "Prix (F)", "Écart (%)"]
        st.dataframe(
            tableau, hide_index=True, height=560,
            column_config={
                "Prix (F)": st.column_config.NumberColumn(format="%.0f"),
                "Écart (%)": st.column_config.ProgressColumn(format="%+.1f %%", min_value=-30, max_value=30),
            })

with onglets[3]:
    explication("Chaque colonne est un marché, placé à son emplacement réel. Plus elle est <b>haute et orange</b>, plus "
               "le produit y est cher en moyenne sur l'année choisie ; plus elle est <b>basse et verte</b>, moins il est "
               "cher. La carte fait ressortir les différences entre régions, par exemple un Ouest souvent plus cher que le Nord.")


# ------------------------------------------------------------------
# 5. Saisons
# ------------------------------------------------------------------
with onglets[4]:
    st.subheader("Les prix suivent-ils des saisons ?")
    st.markdown('<p class="note">Chaque mois est comparé à la moyenne des 12 mois qui l\'entourent : '
                "on retire la tendance de long terme pour ne garder que l'effet qui se répète chaque année "
                f"({ANNEE_MIN} – {ANNEE_MAX}).</p>",
                unsafe_allow_html=True)
    long = serie.reset_index().melt(id_vars="date", var_name="produit", value_name="prix").sort_values(["produit", "date"])
    long["tendance"] = long.groupby("produit")["prix"].transform(lambda x: x.rolling(13, center=True).mean())
    long["ecart"] = (long["prix"] / long["tendance"] - 1) * 100
    long["mois"] = long["date"].dt.month
    profil = long.groupby(["produit", "mois"])["ecart"].mean().reset_index()
    profil["nom_mois"] = profil["mois"].map(lambda m: MOIS[m - 1])

    choisi = profil[profil["produit"] == produit]
    survol_mois = alt.selection_point(fields=["nom_mois"], on="pointerover", empty=False)
    barres = alt.Chart(choisi).mark_bar(cornerRadius=5).encode(
        x=alt.X("nom_mois:N", sort=MOIS, title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("ecart:Q", title="Écart à la tendance (%)"),
        color=alt.condition("datum.ecart > 0", alt.value(ORANGE), alt.value(VERT)),
        opacity=alt.condition(survol_mois, alt.value(1), alt.value(.75)),
        tooltip=[alt.Tooltip("nom_mois:N", title="Mois"), alt.Tooltip("ecart:Q", title="Écart (%)", format="+.1f")]
    ).add_params(survol_mois)
    zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color="#C9C3B8").encode(y="y:Q")
    st.altair_chart((barres + zero).properties(height=300, title=f"{produit} : profil saisonnier moyen"),
                    width="stretch")

    plus_cher = MOIS_NOMS[int(choisi.loc[choisi["ecart"].idxmax(), "mois"]) - 1]
    moins_cher = MOIS_NOMS[int(choisi.loc[choisi["ecart"].idxmin(), "mois"]) - 1]
    amplitude_txt = f"{choisi['ecart'].max() - choisi['ecart'].min():.1f}".replace(".", ",")
    st.markdown(f'<div class="encadre">En moyenne, {le(produit)} est <b>le plus cher en {plus_cher}</b> et '
                f"<b>le moins cher en {moins_cher}</b>, soit un écart de <b>{amplitude_txt} points</b> sur l'année.</div>",
                unsafe_allow_html=True)

    st.markdown("#### Tous les produits")
    survol_case = alt.selection_point(fields=["produit"], on="pointerover", empty=True)
    chaleur = alt.Chart(profil).mark_rect(cornerRadius=4, stroke="white", strokeWidth=2).encode(
        x=alt.X("nom_mois:N", sort=MOIS, title=None, axis=alt.Axis(labelAngle=0, orient="top")),
        y=alt.Y("produit:N", title=None),
        color=alt.Color("ecart:Q", scale=alt.Scale(domain=[-5, -2, 0, 2, 5], range=DIVERGENT), title="Écart (%)"),
        opacity=alt.condition(survol_case, alt.value(1), alt.value(.35)),
        tooltip=[alt.Tooltip("produit:N", title="Produit"), alt.Tooltip("nom_mois:N", title="Mois"),
                 alt.Tooltip("ecart:Q", title="Écart (%)", format="+.1f")]).add_params(survol_case)
    valeurs = alt.Chart(profil).mark_text(fontSize=11).encode(
        x=alt.X("nom_mois:N", sort=MOIS), y="produit:N", text=alt.Text("ecart:Q", format=".1f"),
        color=alt.condition("abs(datum.ecart) > 3", alt.value("white"), alt.value(TEXTE)))
    st.altair_chart((chaleur + valeurs).properties(height=340), width="stretch")
    st.markdown('<p class="note">Survolez une ligne pour la mettre en avant · Orange : plus cher que la tendance · Vert : moins cher.</p>',
                unsafe_allow_html=True)

with onglets[4]:
    explication("Un écart de <b>+5 % en mai</b> veut dire qu'en moyenne, le prix en mai est 5 % au-dessus de sa "
               "tendance de l'année. Ces écarts reviennent d'une année sur l'autre : ils aident à repérer les mois où "
               "acheter est le plus avantageux, souvent juste après les récoltes.")


# ------------------------------------------------------------------
# 6. Prévision
# ------------------------------------------------------------------
with onglets[5]:
    erreurs, prev = previsions(serie)
    st.subheader(f"Prévision {PERIODE_PREV} : {produit}")
    p = prev[prev["produit"] == produit]
    histo = s.loc["2022":].reset_index()
    histo.columns = ["date", "prix"]
    raccord = pd.DataFrame({"date": [DERNIERE_DATE], "prevision": [actuel], "bas": [actuel], "haut": [actuel]})
    pp = pd.concat([raccord, p[["date", "prevision", "bas", "haut"]]], ignore_index=True)

    tout = pd.concat([histo.assign(type="Historique"),
                      pp.rename(columns={"prevision": "prix"})[["date", "prix"]].iloc[1:].assign(type="Prévision")])
    proche, selecteurs, regle = survol_temporel(
        tout, "date", [alt.Tooltip("date:T", title="Mois", format="%m/%Y"), alt.Tooltip("prix:Q", title="Prix", format=",.0f"),
                       alt.Tooltip("type:N", title="Type")])
    zone = alt.Chart(pp).mark_area(color=ORANGE_CLAIR, opacity=.45).encode(x="date:T", y="bas:Q", y2="haut:Q")
    hist = alt.Chart(histo).mark_line(color=VERT, strokeWidth=2.2).encode(
        x=alt.X("date:T", title=None, axis=alt.Axis(format="%m/%Y", tickCount=8)), y=alt.Y("prix:Q", title=f"FCFA / {unite}", scale=alt.Scale(zero=False)))
    futur = alt.Chart(pp).mark_line(color=ORANGE, strokeWidth=3, strokeDash=[6, 3],
                                    point=alt.OverlayMarkDef(color=ORANGE, size=45, filled=True)).encode(x="date:T", y="prevision:Q")
    points = alt.Chart(tout).mark_circle(size=80, stroke="white", strokeWidth=2).encode(
        x="date:T", y="prix:Q", color=alt.Color("type:N", scale=alt.Scale(domain=["Historique", "Prévision"], range=[VERT, ORANGE]),
                                                legend=None),
        opacity=alt.condition(proche, alt.value(1), alt.value(0)))
    aujourd_hui = alt.Chart(pd.DataFrame({"d": [DERNIERE_DATE]})).mark_rule(color="#C9C3B8", strokeDash=[2, 4]).encode(x="d:T")

    g, t = st.columns([2.4, 1])
    g.altair_chart(alt.layer(zone, hist, futur, aujourd_hui, selecteurs, regle, points).properties(height=400),
                   width="stretch")
    with t:
        fin_prev = p["prevision"].iloc[-1]
        st.markdown(carte_kpi(f"Prévision {mois_annee(FIN_PREV)}", fcfa(fin_prev),
                              f"{variation_html((fin_prev / actuel - 1) * 100)} par rapport à {DERNIERE_DATE.strftime('%m/%Y')}",
                              "orange"), unsafe_allow_html=True)
        st.write("")
        tab = p[["date", "prevision", "bas", "haut"]].copy()
        tab["date"] = tab["date"].dt.strftime("%m/%Y")
        tab.columns = ["Mois", "Prévision", "Bas", "Haut"]
        st.dataframe(tab, hide_index=True, column_config={c: st.column_config.NumberColumn(format="%.0f")
                                                          for c in ["Prévision", "Bas", "Haut"]})
    st.markdown('<p class="note">Vert : historique · Orange pointillé : prévision · Zone orange : marge d\'incertitude à 80 %, '
                "calculée à partir des erreurs passées du modèle.</p>", unsafe_allow_html=True)

    st.markdown("#### Quelle confiance accorder à cette prévision ?")
    mape = erreurs.groupby("methode")["erreur"].mean()
    m1, m2, m3 = st.columns(3)
    m1.metric("Erreur moyenne du modèle Ridge", f"{mape['Modèle Ridge']:.1f} %".replace(".", ","))
    m2.metric("Erreur de la méthode naïve", f"{mape['Méthode naïve']:.1f} %".replace(".", ","))
    err_produit = erreurs[(erreurs["methode"] == "Modèle Ridge") & (erreurs["produit"] == produit)]["erreur"].mean()
    m3.metric(f"Erreur sur ce produit (Ridge)", f"{err_produit:.1f} %".replace(".", ","))
    par_h = erreurs.groupby(["methode", "horizon"])["erreur"].mean().reset_index()
    survol_m = alt.selection_point(fields=["methode"], bind="legend", on="pointerover", nearest=True)
    courbe = alt.Chart(par_h).mark_line(point=alt.OverlayMarkDef(size=60, filled=True), strokeWidth=2.8).encode(
        x=alt.X("horizon:O", title="Horizon de prévision (mois)", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("erreur:Q", title="Erreur moyenne (%)"),
        color=alt.Color("methode:N", title=None, scale=alt.Scale(domain=["Modèle Ridge", "Méthode naïve"], range=[ORANGE, VERT_CLAIR])),
        opacity=alt.condition(survol_m, alt.value(1), alt.value(.3)),
        tooltip=[alt.Tooltip("methode:N", title="Méthode"), alt.Tooltip("horizon:O", title="Horizon (mois)"),
                 alt.Tooltip("erreur:Q", title="Erreur (%)", format=".1f")]).add_params(survol_m)
    st.altair_chart(courbe.properties(height=280), width="stretch")
    premiere_origine = DERNIERE_DATE - pd.DateOffset(months=6 + 3 * (NB_TESTS - 1))
    st.markdown(f'<p class="note">Test sur le passé : à {NB_TESTS} dates, tous les 3 mois de '
                f'{mois_annee(premiere_origine)} à {mois_annee(DERNIERE_DATE - pd.DateOffset(months=6))}, le modèle a prévu les 6 mois suivants '
                "sans les connaître, puis on a comparé à la réalité. Il ne peut pas anticiper un choc extérieur (sécheresse, crise…).</p>",
                unsafe_allow_html=True)

    # --- Tester le modèle sur une période passée ---------------------------
    st.markdown("#### Tester le modèle sur une période passée")
    st.markdown('<p class="note">Choisissez un mois : le modèle est entraîné <b>uniquement avec les données d\'avant</b>, '
                "prévoit les 6 mois suivants, puis on compare à ce qui s'est réellement passé.</p>", unsafe_allow_html=True)
    departs = list(serie.loc["2010-01":].index[:-HORIZON])
    depart = st.select_slider("Date du test (le modèle ne connaît rien après ce mois)", options=departs,
                              value=pd.Timestamp("2023-12-01"),
                              format_func=lambda d: f"{MOIS_NOMS[d.month - 1]} {d.year}", key="date_test")
    test_tous = test_passe(depart, erreurs)
    test = test_tous[test_tous["produit"] == produit]
    e_modele, e_naif = test["erreur"].mean(), test["erreur_naif"].mean()
    dans_marge = int(((test["reel"] >= test["bas"]) & (test["reel"] <= test["haut"])).sum())
    periode_txt = f"{MOIS_NOMS[test['date'].iloc[0].month - 1]} – {MOIS_NOMS[test['date'].iloc[-1].month - 1]} {test['date'].iloc[-1].year}"

    k1, k2, k3 = st.columns(3)
    k1.markdown(carte_kpi("Erreur du modèle", f"{e_modele:.1f} %".replace(".", ","), f"en moyenne sur {periode_txt}",
                          "orange"), unsafe_allow_html=True)
    k2.markdown(carte_kpi("Erreur de la méthode naïve", f"{e_naif:.1f} %".replace(".", ","),
                          "« le prix ne bouge pas »", "vert"), unsafe_allow_html=True)
    verdict = "mieux" if e_modele < e_naif else "moins bien"
    k3.markdown(carte_kpi("Dans la marge à 80 %", f"{dans_marge} mois sur {HORIZON}",
                          f"sur cette période, le modèle a fait {verdict} que la méthode naïve", "orange"),
                unsafe_allow_html=True)
    st.write("")

    contexte = s.loc[depart - pd.DateOffset(months=12):depart].rename("prix").reset_index()
    contexte.columns = ["date", "prix"]
    reel_c = pd.concat([contexte, test[["date", "reel"]].rename(columns={"reel": "prix"})], ignore_index=True)
    base_prix = s.loc[depart]
    depart_ligne = pd.DataFrame({"date": [depart], "prevu": [base_prix], "bas": [base_prix], "haut": [base_prix],
                                 "naif": [base_prix]})
    test_c = pd.concat([depart_ligne, test[["date", "prevu", "bas", "haut", "naif"]]], ignore_index=True)
    test_long = pd.concat([reel_c.assign(serie_="Prix constaté"),
                           test_c.rename(columns={"prevu": "prix"})[["date", "prix"]].iloc[1:].assign(serie_="Prévision")])
    proche_t, selecteurs_t, regle_t = survol_temporel(
        test_long, "date", [alt.Tooltip("date:T", title="Mois", format="%m/%Y")])
    couleurs_t = alt.Scale(domain=["Prix constaté", "Prévision", "Méthode naïve"], range=[VERT, ORANGE, "#B9B2A6"])
    zone_t = alt.Chart(test_c).mark_area(color=ORANGE_CLAIR, opacity=.4).encode(x="date:T", y="bas:Q", y2="haut:Q")
    reel_l = alt.Chart(reel_c.assign(serie_="Prix constaté")).mark_line(strokeWidth=2.6, interpolate="monotone").encode(
        x=alt.X("date:T", title=None, axis=alt.Axis(format="%m/%Y", tickCount=6)),
        y=alt.Y("prix:Q", title=f"FCFA / {unite}", scale=alt.Scale(zero=False)),
        color=alt.Color("serie_:N", title=None, scale=couleurs_t, legend=alt.Legend(orient="top")))
    prev_l = alt.Chart(test_c.assign(serie_="Prévision")).mark_line(
        strokeWidth=3, strokeDash=[6, 3], point=alt.OverlayMarkDef(size=45, filled=True)).encode(
        x="date:T", y="prevu:Q", color=alt.Color("serie_:N", scale=couleurs_t))
    naif_l = alt.Chart(test_c.assign(serie_="Méthode naïve")).mark_line(strokeWidth=1.8, strokeDash=[2, 3]).encode(
        x="date:T", y="naif:Q", color=alt.Color("serie_:N", scale=couleurs_t))
    points_t = alt.Chart(test_long).mark_circle(size=80, stroke="white", strokeWidth=2).encode(
        x="date:T", y="prix:Q", color=alt.Color("serie_:N", scale=couleurs_t, legend=None),
        opacity=alt.condition(proche_t, alt.value(1), alt.value(0)),
        tooltip=[alt.Tooltip("serie_:N", title=" "), alt.Tooltip("date:T", title="Mois", format="%m/%Y"),
                 alt.Tooltip("prix:Q", title="Prix", format=",.0f")])
    trait = alt.Chart(pd.DataFrame({"d": [depart], "t": ["Date du test"]}))
    repere_t = trait.mark_rule(color=GRIS, strokeDash=[3, 3]).encode(x="d:T") + trait.mark_text(
        align="left", dx=6, dy=-6, color=GRIS, fontSize=11, y=0).encode(x="d:T", text="t:N")

    gt, tt = st.columns([2.4, 1])
    gt.altair_chart(alt.layer(zone_t, reel_l, naif_l, prev_l, repere_t, selecteurs_t, regle_t, points_t)
                    .properties(height=380), width="stretch")
    with tt:
        tab_t = test[["date", "prevu", "reel", "erreur"]].copy()
        tab_t["ecart"] = (test["prevu"] / test["reel"] - 1) * 100
        tab_t["date"] = tab_t["date"].dt.strftime("%m/%Y")
        tab_t = tab_t[["date", "prevu", "reel", "ecart"]]
        tab_t.columns = ["Mois", "Prévu", "Constaté", "Écart (%)"]
        st.dataframe(tab_t, hide_index=True, width="stretch",
                     column_config={"Prévu": st.column_config.NumberColumn(format="%.0f"),
                                    "Constaté": st.column_config.NumberColumn(format="%.0f"),
                                    "Écart (%)": st.column_config.NumberColumn(format="%+.1f")})
    st.markdown(f'<p class="note">Vert : prix constaté (estimation mensuelle de la Banque mondiale ; pour ce produit, '
                f'{PART_RELEVES[produit]:.0f} % des mois ont un relevé direct sur un marché) · '
                'Orange pointillé : prévision faite à la date du test · '
                "Gris pointillé : méthode naïve · Zone orange : marge à 80 %.</p>", unsafe_allow_html=True)

    with st.expander("Voir le résultat de ce test pour les 8 produits"):
        resume = (test_tous.groupby("produit")[["erreur", "erreur_naif"]].mean()
                  .sort_values("erreur").reset_index())
        resume["gagnant"] = np.where(resume["erreur"] < resume["erreur_naif"], "Modèle", "Méthode naïve")
        resume.columns = ["Produit", "Erreur du modèle (%)", "Erreur méthode naïve (%)", "Le plus précis"]
        st.dataframe(resume, hide_index=True, width="stretch",
                     column_config={c: st.column_config.NumberColumn(format="%.1f")
                                    for c in ["Erreur du modèle (%)", "Erreur méthode naïve (%)"]})

with onglets[5]:
    explication("Le modèle de prévision (une <b>régression Ridge</b>) prévoit les 6 prochains mois à partir de "
               "l'évolution récente du prix, de la saison et de son écart à sa moyenne de l'année. La <b>zone orange</b> "
               "indique où le prix a 80 % de chances de se trouver. Le <b>test sur une période passée</b> permet de vérifier "
               "sa précision vous-même. La méthode naïve (« le prix ne bouge pas ») n'est pas utilisée pour prévoir : c'est "
               "une référence, que le modèle doit battre pour être utile. "
               + (f"Sur {NB_TESTS} périodes testées, il la bat en moyenne." if mape["Modèle Ridge"] < mape["Méthode naïve"]
                  else f"Sur les {NB_TESTS} dernières périodes testées, il ne la bat pas en moyenne : "
                       "les prix ont peu bougé, et « rien ne change » était alors difficile à battre."))


# ------------------------------------------------------------------
# 7. Tous les produits
# ------------------------------------------------------------------
with onglets[6]:
    st.subheader("Quels produits ont le plus augmenté ?")
    annuel = serie.groupby(serie.index.year).mean()
    debut_c = st.select_slider("Comparer à l'année", options=list(range(2007, ANNEE_MAX)), value=2007)
    hausse = ((annuel.loc[ANNEE_MAX] / annuel.loc[debut_c] - 1) * 100).reset_index()
    hausse.columns = ["produit", "hausse"]
    hausse["choisi"] = hausse["produit"] == produit
    survol_p = alt.selection_point(fields=["produit"], on="pointerover", empty=False)
    barres = alt.Chart(hausse).mark_bar(cornerRadiusEnd=6, height=22).encode(
        x=alt.X("hausse:Q", title=f"Hausse du prix moyen, {debut_c} → {ANNEE_MAX} (%)"),
        y=alt.Y("produit:N", sort="-x", title=None),
        color=alt.condition("datum.choisi", alt.value(ORANGE), alt.value(VERT)),
        opacity=alt.condition(survol_p, alt.value(1), alt.value(.8)),
        stroke=alt.condition(survol_p, alt.value(TEXTE), alt.value(None)),
        tooltip=[alt.Tooltip("produit:N", title="Produit"), alt.Tooltip("hausse:Q", title="Hausse (%)", format="+.0f")]
    ).add_params(survol_p)
    texte = alt.Chart(hausse).mark_text(align="left", dx=6, color=TEXTE, fontWeight=600).encode(
        x="hausse:Q", y=alt.Y("produit:N", sort="-x"), text=alt.Text("hausse:Q", format="+.0f"))
    st.altair_chart((barres + texte).properties(height=360), width="stretch")
    st.markdown(f'<p class="note">En orange : le produit choisi dans la barre latérale ({produit}).</p>', unsafe_allow_html=True)

    st.markdown("#### Évolution comparée (indice 100 en début de période)")
    sous = serie.loc[str(periode[0]):str(periode[1])]
    indice = (sous / sous.iloc[:12].mean() * 100).rolling(12, min_periods=1).mean().reset_index()
    indice = indice.melt(id_vars="date", var_name="produit", value_name="indice")
    choix_l = alt.selection_point(fields=["produit"], bind="legend", on="pointerover", nearest=True)
    lignes = alt.Chart(indice).mark_line(strokeWidth=2.4, interpolate="monotone").encode(
        x=alt.X("date:T", title=None), y=alt.Y("indice:Q", title="Indice (moyenne mobile 12 mois)"),
        color=alt.Color("produit:N", title="Produit"),
        opacity=alt.condition(choix_l, alt.value(1), alt.value(0.12)),
        tooltip=[alt.Tooltip("produit:N", title="Produit"), alt.Tooltip("date:T", title="Mois", format="%m/%Y"),
                 alt.Tooltip("indice:Q", title="Indice", format=".0f")]).add_params(choix_l)
    base100 = alt.Chart(pd.DataFrame({"y": [100]})).mark_rule(color="#C9C3B8", strokeDash=[4, 4]).encode(y="y:Q")
    st.altair_chart((lignes + base100).properties(height=400), width="stretch")
    st.markdown('<p class="note">Survolez une courbe (ou la légende) pour isoler un produit.</p>', unsafe_allow_html=True)

with onglets[6]:
    explication("Cette page compare les 8 produits entre eux. Comme leurs prix sont très différents (un kilo de viande "
               "coûte bien plus qu'un kilo de manioc), on les ramène à un <b>indice 100</b> au début de la période : un "
               "indice de 150 veut dire que le prix a augmenté de 50 %.")


# ------------------------------------------------------------------
# 8. Méthode
# ------------------------------------------------------------------
with onglets[7]:
    st.subheader("Données et méthode")
    a, b = st.columns(2)
    with a:
        st.markdown(f"""
**Les données**
- Prix mensuels de **8 produits** sur **17 marchés** ivoiriens, de {mois_annee(serie.index.min())} à {mois_annee(DERNIERE_DATE)}.
- Les relevés réels ne couvrent qu'environ **1 mois sur 5**. La Banque mondiale complète les trous avec un modèle.
- Ces estimations reprennent les relevés réels dans **88 % des cas** et écartent les valeurs aberrantes :
  elles sont utilisées pour toutes les analyses.

**La prévision**
- Modèle **Ridge** (scikit-learn) : il prédit la variation du prix à partir des variations récentes
  (1, 3 et 12 mois) et du mois de l'année, avec un modèle par horizon.
- Évalué par **backtesting** et comparé à une méthode naïve (« le prix ne bouge pas »).
""")
    with b:
        st.markdown(f"""
**Outils**
Python · Pandas · scikit-learn · Altair · pydeck · Streamlit

**Onglet Questions**
La question est analysée avec des règles simples (produit, marché, année, mois, type de question), puis la réponse est calculée avec Pandas. Pas d'IA générative : les chiffres viennent toujours des données.

**Source**
Andrée, B. P. J. (2021). *Monthly food price estimates by product and market* (Version {VERSION:%Y-%m-%d}).
CIV_2021_RTFP_v02_M. Washington, DC : World Bank Microdata Library.
[doi.org/10.48529/2ZH0-JF55](https://doi.org/10.48529/2ZH0-JF55)

*Ce projet n'est ni produit ni approuvé par la Banque mondiale.*
""")
    st.markdown("#### D'où viennent les prix affichés ?")
    st.markdown(
        '<div class="encadre"><b>En une image : la météo.</b> Il n\'y a pas une station météo dans chaque village. '
        "On mesure la température dans quelques stations, puis on en déduit la température partout ailleurs. "
        "Ici, c'est pareil : les <b>relevés réels</b> sont les stations (quelqu'un est allé au marché noter le prix), "
        "et les <b>estimations de la Banque mondiale</b> sont la carte complète, construite à partir de ces relevés.</div>",
        unsafe_allow_html=True)
    st.markdown(
        f"- **Relevés réels :** les prix notés sur place. Ils sont rares : environ **{PART_RELEVES_TOTAL:.0f} % des mois** "
        "(un peu plus d'un mois sur cinq), selon les marchés et les produits.\n"
        "- **Estimations :** pour chaque mois et chaque marché, la Banque mondiale calcule un prix à partir des relevés "
        "disponibles (marchés voisins, autres produits, mois proches). Ce sont elles qu'affichent tous les graphiques, "
        "les prévisions et le « prix constaté » du test sur le passé, car elles ne laissent aucun trou.\n"
        "- **À quoi servent les relevés réels :** ils ancrent les estimations (quand un relevé existe, l'estimation est à "
        "0,5 % près dans **88 % des cas**), ils permettent de vérifier que les estimations sont fiables, et ils font "
        "ressortir les erreurs de saisie, que l'estimation écarte.")
    part = PART_RELEVES.sort_values(ascending=False).reset_index()
    part.columns = ["Produit", "Mois avec un relevé réel (%)"]
    part["Mois estimés (%)"] = 100 - part["Mois avec un relevé réel (%)"]
    st.dataframe(part, hide_index=True, width="stretch",
                 column_config={"Mois avec un relevé réel (%)": st.column_config.ProgressColumn(
                                    format="%.0f %%", min_value=0, max_value=100),
                                "Mois estimés (%)": st.column_config.NumberColumn(format="%.0f %%")})
    st.markdown(f'<p class="note">Part calculée sur les 17 marchés, de {ANNEE_MIN} à {ANNEE_MAX}. Les relevés réels sont visibles en '
                "points dans l'onglet Marchés.</p>", unsafe_allow_html=True)

    st.markdown("#### Aperçu des données nettoyées")
    apercu = prix[prix["type_lieu"] != "zone FAO"][["date", "marche", "produit", "unite", "prix_estime", "prix_observe"]]
    st.dataframe(apercu.sort_values(["date", "marche"], ascending=[False, True]).head(300), hide_index=True, height=320,
                 column_config={"date": st.column_config.DateColumn("Date", format="MM/YYYY"),
                                "marche": "Marché", "produit": "Produit", "unite": "Unité",
                                "prix_estime": st.column_config.NumberColumn("Prix estimé", format="%.0f"),
                                "prix_observe": st.column_config.NumberColumn("Relevé réel (vide = aucun relevé)", format="%.0f")})
    st.download_button("Télécharger toutes les données nettoyées (CSV)", icon=":material/download:", data=apercu.to_csv(index=False).encode("utf-8"),
                       file_name=f"prix_alimentaires_ci_{ANNEE_MIN}_{ANNEE_MAX}.csv", mime="text/csv")

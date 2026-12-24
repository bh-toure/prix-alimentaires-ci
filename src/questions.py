"""Répond à des questions en français sur les prix, à partir des données et des prévisions.

Pas d'intelligence artificielle ici : on repère dans la question le produit, le marché,
l'année, le mois et le type de question (prix, évolution, prévision, saison, classement),
puis on calcule la réponse avec Pandas. Les chiffres viennent donc toujours des données.
"""
import re
import unicodedata
from dataclasses import dataclass, field

import pandas as pd

MOIS_NOMS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
             "septembre", "octobre", "novembre", "décembre"]
MOIS_CLES = {"janvier": 1, "janv": 1, "fevrier": 2, "fevr": 2, "mars": 3, "avril": 4, "avr": 4, "mai": 5,
             "juin": 6, "juillet": 7, "juil": 7, "aout": 8, "septembre": 9, "sept": 9, "octobre": 10,
             "oct": 10, "novembre": 11, "nov": 11, "decembre": 12, "dec": 12}
NOMBRES = {"un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6}

SYNONYMES_PRODUITS = {
    "Riz local": ["riz"],
    "Maïs": ["mais"],
    "Igname": ["igname", "ignames"],
    "Manioc": ["manioc"],
    "Huile de palme": ["huile", "palme"],
    "Arachide": ["arachide", "arachides", "cacahuete", "cacahuetes"],
    "Poisson appolo": ["poisson", "poissons", "appolo"],
    "Viande de bœuf": ["viande", "boeuf"],
}
SYNONYMES_MARCHES = {
    "Abengourou": ["abengourou"], "Adjamé (Abidjan)": ["adjame", "abidjan"], "Bondoukou": ["bondoukou"],
    "Bouaké": ["bouake"], "Bouna": ["bouna"], "Boundiali": ["boundiali"], "Daloa": ["daloa"],
    "Danané": ["danane"], "Duékoué": ["duekoue"], "Ferkessédougou": ["ferkessedougou", "ferke"],
    "Guiglo": ["guiglo"], "Katiola": ["katiola"], "Korhogo": ["korhogo"], "Man": ["man"],
    "Odienné": ["odienne"], "Ouangolodougou": ["ouangolodougou", "ouango"], "Soubré": ["soubre"],
}

def exemples(fin: pd.Timestamp) -> list:
    """Questions d'exemple ; celles sur la prévision visent les mois qui suivent la dernière donnée."""
    futur = fin + pd.DateOffset(months=3)
    return [
        "Combien coûte le riz à Bouaké ?",
        "Quel est le prix du maïs en mars 2025 ?",
        "Où le manioc est-il le moins cher ?",
        "Quel mois acheter l'arachide ?",
        f"Combien coûtera l'igname en {MOIS_NOMS[futur.month - 1]} {futur.year} ?",
        "Comment a évolué la viande de bœuf depuis 2015 ?",
        "Quels produits vont augmenter ?",
        "Quel produit a le plus augmenté depuis 2007 ?",
        "Compare le riz à Korhogo et à Abidjan",
    ]


@dataclass
class Reponse:
    texte: str
    graphique: str | None = None          # "serie", "barres", "prevision" ou None
    donnees: pd.DataFrame | None = None
    options: dict = field(default_factory=dict)


# ------------------------------------------------------------------
# Lecture de la question
# ------------------------------------------------------------------
def normaliser(texte: str) -> str:
    texte = texte.lower().replace("œ", "oe").replace("’", "'")
    texte = "".join(c for c in unicodedata.normalize("NFD", texte) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", texte).strip()


def analyser(question: str, annee_fin: int) -> dict:
    brut = question.lower()
    texte = normaliser(question)
    mots = texte.split()
    ensemble = set(mots)

    produits = [p for p, syn in SYNONYMES_PRODUITS.items() if p != "Maïs" and ensemble & set(syn)]
    # « mais » sans accent est aussi la conjonction : on ne le prend que s'il est seul ou écrit « maïs »
    if "maïs" in brut or ("mais" in ensemble and not produits):
        produits.append("Maïs")
    marches = [m for m, syn in SYNONYMES_MARCHES.items() if ensemble & set(syn)]
    annees = sorted({int(a) for a in re.findall(r"\b(19\d\d|20\d\d)\b", texte)})
    mois = next((MOIS_CLES[m] for m in mots if m in MOIS_CLES), None)

    dans = re.search(r"dans (\d+|un|une|deux|trois|quatre|cinq|six) mois", texte)
    horizon = None
    if dans:
        n = dans.group(1)
        horizon = int(n) if n.isdigit() else NOMBRES[n]
    elif "mois prochain" in texte:
        horizon = 1

    def a(*cles):
        return any(re.search(rf"\b{c}", texte) for c in cles)

    return {
        "texte": texte, "produits": produits, "marches": marches, "annees": annees, "mois": mois,
        "horizon": horizon,
        "aide": a("aide", "que peux", "quoi demander", "quelles questions", "exemple"),
        "pourquoi": a("pourquoi"),
        "saison": a("quel mois", "quels mois", "quand", "moment", "saison", "periode de l annee"),
        "ou": a("ou ", "quel marche", "quels marches", "quelle ville", "quelles villes", "region", "classement des marches")
              or texte.startswith("ou") or texte.endswith(" ou"),
        "cher": a("cher", "abordable", "bon marche"),
        "moins": a("moins cher", "moins chere", "abordable", "bon marche"),
        "quel_produit": a("quel produit", "quels produits", "quelle denree", "lequel", "lesquels", "produits"),
        "prevision": a("prevision", "prevoi", "prevu", "coutera", "couteront", "va couter", "vont couter", "futur",
                       "avenir", "prochain", "va augmenter", "vont augmenter", "va baisser", "vont baisser",
                       "va monter", "vont monter", "sera", "seront", "va t", "vont ils", "vont elles", "augmentera",
                       "baissera", "montera", "diminuera", "annee prochaine") or horizon is not None
                      or any(an > annee_fin for an in annees),
        "evolution": a("augment", "hausse", "baiss", "evolu", "variation", "change", "depuis", "entre", "monte",
                       "progress", "diminu", "flamb"),
        "comparer": a("compar", "difference", "versus", "vs"),
        "prix": a("prix", "combien", "cout", "vaut", "vend", "tarif", "achete"),
    }


# ------------------------------------------------------------------
# Mise en forme
# ------------------------------------------------------------------
def fcfa(v: float) -> str:
    return f"{v:,.0f} F".replace(",", " ")


def pct(v: float) -> str:
    return f"{v:+.1f} %".replace(".", ",")


def le(produit: str) -> str:
    """« le riz local », « l'igname », « la viande de bœuf »… pour des phrases naturelles."""
    articles = {"Riz local": "le riz local", "Maïs": "le maïs", "Igname": "l'igname", "Manioc": "le manioc",
                "Huile de palme": "l'huile de palme", "Arachide": "l'arachide",
                "Poisson appolo": "le poisson appolo", "Viande de bœuf": "la viande de bœuf"}
    return articles.get(produit, produit.lower())


def du(produit: str) -> str:
    article = le(produit)
    if article.startswith("le "):
        return "du " + article[3:]
    return "de " + article


def a_lieu(marche: str | None) -> str:
    return f"à {marche}" if marche else "en moyenne nationale"


def par_unite(unite: str) -> str:
    return "le litre" if unite == "l" else "le kilo"


# ------------------------------------------------------------------
# Le moteur de réponses
# ------------------------------------------------------------------
class Assistant:
    def __init__(self, prix: pd.DataFrame, serie: pd.DataFrame, prev: pd.DataFrame | None):
        self.marches = prix[prix["type_lieu"] == "marché"]
        self.serie = serie
        self.prev = prev
        self.unites = prix.groupby("produit")["unite"].first().to_dict()
        self.fin = serie.index.max()
        self.annee_max = self.fin.year
        # Profil saisonnier : écart de chaque mois à la moyenne mobile centrée sur 13 mois
        tendance = serie.rolling(13, center=True).mean()
        ecart = (serie / tendance - 1) * 100
        self.saisons = ecart.groupby(ecart.index.month).mean()

    # --- point d'entrée ---------------------------------------------------
    def repondre(self, question: str, produit_defaut: str) -> Reponse:
        q = analyser(question, self.annee_max)
        if not q["texte"]:
            return self.aide()
        if q["aide"] and not q["produits"]:
            return self.aide()

        produit_donne = bool(q["produits"])
        produits = q["produits"] or [produit_defaut]
        p = produits[0]
        rappel = "" if produit_donne else f"*(Je prends le produit choisi dans la barre latérale : {p.lower()}.)*\n\n"

        if q["pourquoi"]:
            return self.pourquoi(p, q, rappel)

        futur = q["prevision"]
        if futur and q["quel_produit"] and not produit_donne:
            return self.classement_previsions()
        if q["quel_produit"] and not produit_donne and (q["evolution"] or q["cher"]):
            return self.classement_produits(q["annees"])
        if q["saison"] and not futur and not q["annees"]:
            return self._avec(rappel, self.saison(p))
        if q["ou"] and (q["cher"] or q["prix"]) and not futur:
            return self._avec(rappel, self.classement_marches(p, q))
        if futur:
            return self._avec(rappel, self.prevision(p, q))
        if len(q["marches"]) >= 2:
            return self._avec(rappel, self.comparer_marches(p, q))
        if len(produits) >= 2:
            return self.comparer_produits(produits, q)
        if q["evolution"]:
            return self._avec(rappel, self.evolution(p, q))
        if q["prix"] or produit_donne or q["marches"] or q["annees"]:
            return self._avec(rappel, self.prix(p, q))
        return self.incompris()

    @staticmethod
    def _avec(rappel: str, r: Reponse) -> Reponse:
        r.texte = rappel + r.texte
        return r

    # --- outils ------------------------------------------------------------
    def _serie(self, produit: str, marche: str | None) -> pd.Series:
        if marche is None:
            return self.serie[produit]
        m = self.marches[(self.marches["produit"] == produit) & (self.marches["marche"] == marche)]
        return m.set_index("date")["prix_estime"].sort_index()

    def _note_releves(self, p: str, marche: str) -> str:
        """Prévient quand aucun prix n'a été réellement relevé sur ce marché depuis un an."""
        recents = self.marches[(self.marches["produit"] == p) & (self.marches["marche"] == marche)
                               & (self.marches["date"] > self.fin - pd.DateOffset(years=1))]
        if recents["prix_observe"].notna().any():
            return ""
        return (f"\n\n:orange[**À noter :**] *aucun relevé réel {du(p)} à {marche} depuis un an : ce chiffre est une estimation "
                f"de la Banque mondiale, à prendre avec prudence.*")

    def _hors_periode(self, annee: int) -> Reponse | None:
        if annee < 2007:
            return Reponse("Les données commencent en **janvier 2007** : je n'ai pas de prix avant.")
        return None

    def _courbes(self, produit: str, marche: str | None, debut, fin) -> pd.DataFrame:
        lignes = [self.serie[produit].loc[debut:fin].rename("prix").reset_index().assign(lieu="Moyenne nationale")]
        if marche:
            lignes.append(self._serie(produit, marche).loc[debut:fin].rename("prix").reset_index().assign(lieu=marche))
        return pd.concat(lignes, ignore_index=True)

    # --- types de réponses --------------------------------------------------
    def prix(self, p: str, q: dict) -> Reponse:
        marche = q["marches"][0] if q["marches"] else None
        s = self._serie(p, marche)
        unite = par_unite(self.unites[p])
        annee = q["annees"][-1] if q["annees"] else None
        if annee and (r := self._hors_periode(annee)):
            return r

        if annee is None:   # prix le plus récent
            actuel, avant = s.iloc[-1], s.loc[self.fin - pd.DateOffset(years=1)]
            texte = (f"En **{MOIS_NOMS[self.fin.month - 1]} {self.fin.year}**, {le(p)} coûte environ "
                     f"**{fcfa(actuel)}** {unite} {a_lieu(marche)}, soit {pct((actuel / avant - 1) * 100)} sur un an.")
            if marche:
                nat = self.serie[p].iloc[-1]
                ecart = (actuel / nat - 1) * 100
                sens = "plus cher" if ecart > 0 else "moins cher"
                texte += f"\n\nC'est {abs(ecart):.0f} % {sens} que la moyenne nationale ({fcfa(nat)})."
                texte += self._note_releves(p, marche)
            debut = self.fin - pd.DateOffset(years=3)
            return Reponse(texte, "serie", self._courbes(p, marche, debut, self.fin))

        if q["mois"]:   # un mois précis
            date = pd.Timestamp(annee, q["mois"], 1)
            if date not in s.index:
                return Reponse(f"Je n'ai pas de prix {du(p)} pour {MOIS_NOMS[q['mois'] - 1]} {annee}.")
            texte = (f"En **{MOIS_NOMS[q['mois'] - 1]} {annee}**, {le(p)} coûtait environ **{fcfa(s.loc[date])}** "
                     f"{unite} {a_lieu(marche)}.")
            if marche:
                ligne = self.marches[(self.marches["produit"] == p) & (self.marches["marche"] == marche)
                                     & (self.marches["date"] == date)]
                if not ligne.empty and pd.notna(ligne["prix_observe"].iloc[0]):
                    texte += f" Un relevé réel a été fait ce mois-là : **{fcfa(ligne['prix_observe'].iloc[0])}**."
            return Reponse(texte, "serie", self._courbes(p, marche, f"{annee}-01", f"{annee}-12"),
                           {"repere": date})

        an = s.loc[str(annee)]   # une année entière
        texte = (f"En **{annee}**, {le(p)} coûtait en moyenne **{fcfa(an.mean())}** {unite} {a_lieu(marche)}. "
                 f"Le prix est allé de {fcfa(an.min())} ({MOIS_NOMS[an.idxmin().month - 1]}) "
                 f"à {fcfa(an.max())} ({MOIS_NOMS[an.idxmax().month - 1]}).")
        return Reponse(texte, "serie", self._courbes(p, marche, f"{annee}-01", f"{annee}-12"))

    def evolution(self, p: str, q: dict) -> Reponse:
        marche = q["marches"][0] if q["marches"] else None
        s = self._serie(p, marche)
        annees = q["annees"] or [2007]
        debut, fin = (annees[0], annees[-1]) if len(annees) >= 2 else (annees[0], self.annee_max)
        if debut == fin:
            debut = 2007
        if (r := self._hors_periode(debut)):
            return r
        fin = min(fin, self.annee_max)
        m1, m2 = s.loc[str(debut)].mean(), s.loc[str(fin)].mean()
        variation = (m2 / m1 - 1) * 100
        periode = s.loc[str(debut):str(fin)]
        verbe = "augmenté" if variation > 0 else "baissé"
        texte = (f"Entre **{debut}** et **{fin}**, {le(p)} a {verbe} de **{pct(variation)}** {a_lieu(marche)} : "
                 f"de {fcfa(m1)} à {fcfa(m2)} en moyenne sur l'année.\n\n"
                 f"Le prix le plus haut de la période : **{fcfa(periode.max())}** en "
                 f"{MOIS_NOMS[periode.idxmax().month - 1]} {periode.idxmax().year}.")
        return Reponse(texte, "serie", self._courbes(p, marche, str(debut), str(fin)))

    def classement_marches(self, p: str, q: dict) -> Reponse:
        annee = min(q["annees"][-1], self.annee_max) if q["annees"] else self.annee_max
        if (r := self._hors_periode(annee)):
            return r
        moy = (self.marches[(self.marches["produit"] == p) & (self.marches["date"].dt.year == annee)]
               .groupby("marche")["prix_estime"].mean().sort_values())
        bas, haut = moy.index[:3], moy.index[::-1][:3]
        liste = lambda idx: ", ".join(f"{m} ({fcfa(moy[m])})" for m in idx)
        phrase_bas = f":green[**Les moins chers**] : {liste(bas)}"
        phrase_haut = f":orange[**Les plus chers**] : {liste(haut)}"
        lignes = [phrase_bas, phrase_haut] if q["moins"] else [phrase_haut, phrase_bas]
        texte = (f"En **{annee}**, pour {le(p)} :\n\n" + "\n\n".join(lignes) +
                 f"\n\nÉcart entre le plus cher et le moins cher : **{(moy.iloc[-1] / moy.iloc[0] - 1) * 100:.0f} %**.")
        d = moy.rename("valeur").reset_index().rename(columns={"marche": "nom"})
        d["couleur"] = (d["valeur"] > moy.mean()).map({True: "plus cher", False: "moins cher"})
        return Reponse(texte, "barres", d, {"titre": f"FCFA / {self.unites[p]}", "format": ",.0f"})

    def saison(self, p: str) -> Reponse:
        prof = self.saisons[p]
        bas, haut = int(prof.idxmin()), int(prof.idxmax())
        amplitude = prof.max() - prof.min()
        texte = (f"En moyenne, {le(p)} est **le moins cher en {MOIS_NOMS[bas - 1]}** ({pct(prof[bas])}) "
                 f"et **le plus cher en {MOIS_NOMS[haut - 1]}** ({pct(prof[haut])}), par rapport à sa tendance.")
        if amplitude < 3:
            texte += f"\n\nL'effet des saisons reste faible pour ce produit (écart de {amplitude:.1f} points sur l'année)."
        else:
            texte += (f"\n\n:green[**Conseil :**] acheter en {MOIS_NOMS[bas - 1]} plutôt qu'en {MOIS_NOMS[haut - 1]} fait économiser "
                      f"environ **{amplitude:.0f} %** en moyenne.")
        courts = ["Janv", "Févr", "Mars", "Avr", "Mai", "Juin", "Juil", "Août", "Sept", "Oct", "Nov", "Déc"]
        d = pd.DataFrame({"nom": courts, "valeur": prof.values})
        d["couleur"] = (d["valeur"] > 0).map({True: "plus cher", False: "moins cher"})
        return Reponse(texte, "barres", d, {"titre": "Écart à la tendance (%)", "format": "+.1f", "ordre": "mois"})

    def prevision(self, p: str, q: dict) -> Reponse:
        if self.prev is None:
            return Reponse("Les prévisions sont en cours de calcul, réessayez dans quelques secondes.")
        pp = self.prev[self.prev["produit"] == p].reset_index(drop=True)
        derniere = pp["date"].max()
        unite = par_unite(self.unites[p])
        actuel = self.serie[p].iloc[-1]
        cible = None
        if q["horizon"]:
            if q["horizon"] > len(pp):
                return self._trop_loin(p, pp)
            cible = pp.iloc[q["horizon"] - 1]
        elif q["mois"]:
            annee = q["annees"][-1] if q["annees"] else derniere.year
            date = pd.Timestamp(annee, q["mois"], 1)
            if date > derniere:
                return self._trop_loin(p, pp)
            if date <= self.fin:   # date passée : on donne le prix connu
                return self.prix(p, {**q, "annees": [annee]})
            cible = pp[pp["date"] == date].iloc[0]
        elif q["annees"] and q["annees"][-1] > derniere.year:
            return self._trop_loin(p, pp)

        marche = q["marches"][0] if q["marches"] else None
        note_marche = (f"\n\n*La prévision est faite sur le prix moyen national, pas marché par marché "
                       f"(il y aurait trop peu de relevés à {marche}).*") if marche else ""
        if cible is not None:
            d = cible["date"]
            texte = (f"Pour **{MOIS_NOMS[d.month - 1]} {d.year}**, le modèle prévoit {le(p)} à environ "
                     f"**{fcfa(cible['prevision'])}** {unite} ({pct((cible['prevision'] / actuel - 1) * 100)} "
                     f"par rapport à {MOIS_NOMS[self.fin.month - 1]} {self.fin.year}).\n\n"
                     f"Marge d'incertitude à 80 % : entre {fcfa(cible['bas'])} et {fcfa(cible['haut'])}.")
            repere = d
        else:
            juin = pp.iloc[-1]
            variation = (juin["prevision"] / actuel - 1) * 100
            tendance = "une hausse" if variation > 1 else "une baisse" if variation < -1 else "une stabilité"
            texte = (f"Le modèle prévoit **{tendance}** {du(p)} sur les 6 prochains mois : "
                     f"de {fcfa(actuel)} en {MOIS_NOMS[self.fin.month - 1]} {self.fin.year} à environ "
                     f"**{fcfa(juin['prevision'])}** en {MOIS_NOMS[juin['date'].month - 1]} {juin['date'].year} "
                     f"({pct(variation)}).\n\nMarge d'incertitude à 80 % pour ce dernier mois : "
                     f"{fcfa(juin['bas'])} – {fcfa(juin['haut'])}.")
            repere = None
        texte += note_marche
        texte += "\n\n*Une prévision reste une estimation : elle ne peut pas anticiper un choc (sécheresse, crise…).*"
        histo = self.serie[p].loc[self.fin - pd.DateOffset(years=2):].rename("prix").reset_index()
        return Reponse(texte, "prevision", histo, {"prev": pp, "actuel": actuel, "fin": self.fin, "repere": repere,
                                                   "unite": self.unites[p]})

    def _trop_loin(self, p: str, pp: pd.DataFrame) -> Reponse:
        juin = pp.iloc[-1]
        return Reponse(f"Le modèle ne prévoit que **6 mois à l'avance**, jusqu'en "
                       f"{MOIS_NOMS[juin['date'].month - 1]} {juin['date'].year}. Au-delà, l'erreur devient trop grande "
                       f"pour être utile.\n\nPour ce dernier mois, il prévoit {le(p)} à environ "
                       f"**{fcfa(juin['prevision'])}**.")

    def classement_previsions(self) -> Reponse:
        if self.prev is None:
            return Reponse("Les prévisions sont en cours de calcul, réessayez dans quelques secondes.")
        juin = self.prev[self.prev["date"] == self.prev["date"].max()].set_index("produit")["prevision"]
        variation = ((juin / self.serie.iloc[-1]) - 1).mul(100).sort_values(ascending=False)
        d_fin = self.prev["date"].max()
        hausse = [f"{p} ({pct(v)})" for p, v in variation.items() if v > 1]
        baisse = [f"{p} ({pct(v)})" for p, v in variation.items() if v < -1]
        texte = f"D'ici **{MOIS_NOMS[d_fin.month - 1]} {d_fin.year}**, par rapport à {MOIS_NOMS[self.fin.month - 1]} {self.fin.year} :\n\n"
        texte += f":orange[**En hausse**] : {', '.join(hausse) if hausse else 'aucun'}\n\n"
        texte += f":green[**En baisse**] : {', '.join(baisse) if baisse else 'aucun'}"
        d = variation.rename("valeur").reset_index().rename(columns={"produit": "nom"})
        d["couleur"] = (d["valeur"] > 0).map({True: "plus cher", False: "moins cher"})
        return Reponse(texte, "barres", d, {"titre": "Variation prévue (%)", "format": "+.1f"})

    def classement_produits(self, annees: list) -> Reponse:
        debut = annees[0] if annees else 2007
        fin = min(annees[-1], self.annee_max) if len(annees) >= 2 else self.annee_max
        if (r := self._hors_periode(debut)):
            return r
        variation = (self.serie.loc[str(fin)].mean() / self.serie.loc[str(debut)].mean() - 1).mul(100)
        variation = variation.sort_values(ascending=False)
        texte = (f"Entre **{debut}** et **{fin}**, c'est **{le(variation.index[0])}** qui a le plus augmenté "
                 f"({pct(variation.iloc[0])}), et **{le(variation.index[-1])}** le moins ({pct(variation.iloc[-1])}).")
        d = variation.rename("valeur").reset_index().rename(columns={"produit": "nom"})
        d["couleur"] = "plus cher"
        return Reponse(texte, "barres", d, {"titre": f"Hausse {debut} → {fin} (%)", "format": "+.0f"})

    def comparer_marches(self, p: str, q: dict) -> Reponse:
        annee = min(q["annees"][-1], self.annee_max) if q["annees"] else None
        valeurs = {}
        for m in q["marches"]:
            s = self._serie(p, m)
            valeurs[m] = s.loc[str(annee)].mean() if annee else s.iloc[-1]
        quand = f"en moyenne en {annee}" if annee else f"en {MOIS_NOMS[self.fin.month - 1]} {self.fin.year}"
        tri = sorted(valeurs.items(), key=lambda kv: kv[1])
        texte = f"Prix {du(p)} {quand} :\n\n" + "\n".join(f"- **{m}** : {fcfa(v)}" for m, v in tri)
        texte += (f"\n\n{tri[-1][0]} est **{(tri[-1][1] / tri[0][1] - 1) * 100:.0f} % plus cher** "
                  f"que {tri[0][0]}.")
        debut = f"{annee}-01" if annee else self.fin - pd.DateOffset(years=3)
        fin = f"{annee}-12" if annee else self.fin
        courbes = pd.concat([self._serie(p, m).loc[debut:fin].rename("prix").reset_index().assign(lieu=m)
                             for m in q["marches"]], ignore_index=True)
        return Reponse(texte, "serie", courbes)

    def comparer_produits(self, produits: list, q: dict) -> Reponse:
        marche = q["marches"][0] if q["marches"] else None
        lignes = []
        for p in produits:
            s = self._serie(p, marche)
            v12 = (s.iloc[-1] / s.loc[self.fin - pd.DateOffset(years=1)] - 1) * 100
            lignes.append(f"- **{p}** : {fcfa(s.iloc[-1])} {par_unite(self.unites[p])} ({pct(v12)} sur un an)")
        texte = (f"En {MOIS_NOMS[self.fin.month - 1]} {self.fin.year}, {a_lieu(marche)} :\n\n" + "\n".join(lignes))
        base = self.fin - pd.DateOffset(years=3)
        courbes = []
        for p in produits:
            s = self._serie(p, marche).loc[base:]
            courbes.append((s / s.iloc[0] * 100).rename("prix").reset_index().assign(lieu=p))
        return Reponse(texte + "\n\n*Graphique : indice 100 il y a 3 ans, pour comparer des produits de prix différents.*",
                       "serie", pd.concat(courbes, ignore_index=True), {"indice": True})

    def pourquoi(self, p: str, q: dict, rappel: str) -> Reponse:
        r = self.evolution(p, q)
        r.texte = (rappel + "Les données montrent **comment** les prix évoluent, mais pas **pourquoi** : "
                   "elles ne contiennent ni la météo, ni le prix du carburant, ni les importations. "
                   "Voici ce que l'on peut mesurer :\n\n" + r.texte)
        return r

    def aide(self) -> Reponse:
        return Reponse("Je réponds aux questions sur le **prix**, l'**évolution**, les **marchés**, les **saisons** "
                       "et la **prévision** des 8 produits. Quelques exemples :\n\n" +
                       "\n".join(f"- *{e}*" for e in exemples(self.fin)))

    def incompris(self) -> Reponse:
        return Reponse("Je n'ai pas bien compris la question. Essayez de nommer un **produit** (riz, maïs, igname, "
                       "manioc, huile de palme, arachide, poisson, viande de bœuf), et si besoin un **marché** ou une "
                       "**année**. Par exemple :\n\n" + "\n".join(f"- *{e}*" for e in exemples(self.fin)[:4]))

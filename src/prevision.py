"""Prévision des prix avec un modèle Ridge (même méthode que le notebook 03)."""
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge

HORIZON = 6
NB_TESTS = 19   # nombre de dates de test, tous les 3 mois, en remontant depuis la dernière possible


def _variables(log_prix: pd.DataFrame, t: int, h: int) -> np.ndarray:
    produits = list(log_prix.columns)
    mois_cible = (log_prix.index[t] + pd.DateOffset(months=h)).month
    lignes = []
    for produit in produits:
        s = log_prix[produit].values
        ligne = [
            s[t] - s[t - 1],
            s[t] - s[t - 3],
            s[t] - s[t - 12],
            s[t] - s[t - 12:t + 1].mean(),
            np.sin(2 * np.pi * mois_cible / 12),
            np.cos(2 * np.pi * mois_cible / 12),
        ]
        ligne += [1.0 if p == produit else 0.0 for p in produits]
        lignes.append(ligne)
    return np.array(lignes)


def _jeu(log_prix: pd.DataFrame, t_fin: int, h: int):
    X, y = [], []
    for t in range(13, t_fin - h + 1):
        X.append(_variables(log_prix, t, h))
        y.append(log_prix.iloc[t + h].values - log_prix.iloc[t].values)
    return np.vstack(X), np.concatenate(y)


def prevoir(serie: pd.DataFrame, t: int) -> np.ndarray:
    """Prévision Ridge des HORIZON mois qui suivent le mois t (lignes = horizons, colonnes = produits)."""
    log_prix = np.log(serie)
    resultat = []
    for h in range(1, HORIZON + 1):
        X, y = _jeu(log_prix, t, h)
        modele = Ridge(alpha=3.0).fit(X, y)
        resultat.append(serie.iloc[t].values * np.exp(modele.predict(_variables(log_prix, t, h))))
    return np.array(resultat)


def backtest(serie: pd.DataFrame) -> pd.DataFrame:
    """Erreurs (%) du modèle Ridge et de la méthode naïve à NB_TESTS dates passées, tous les 3 mois."""
    lignes = []
    derniere_origine = serie.index[-1 - HORIZON]          # il faut 6 mois connus après chaque date de test
    for date in pd.date_range(end=derniere_origine, periods=NB_TESTS, freq="3MS"):
        t = serie.index.get_loc(date)
        reel = serie.iloc[t + 1:t + 1 + HORIZON].values
        methodes = {
            "Modèle Ridge": prevoir(serie, t),
            "Méthode naïve": np.repeat(serie.iloc[t].values[None, :], HORIZON, axis=0),
        }
        for nom, prevu in methodes.items():
            ecart = np.abs(prevu - reel) / reel * 100
            for h in range(HORIZON):
                for j, produit in enumerate(serie.columns):
                    lignes.append({"methode": nom, "horizon": h + 1, "produit": produit,
                                   "erreur": ecart[h, j]})
    return pd.DataFrame(lignes)


def prevision_finale(serie: pd.DataFrame, erreurs: pd.DataFrame) -> pd.DataFrame:
    """Prévision des 6 mois après la dernière date, avec une marge d'incertitude à 80 %."""
    t = len(serie) - 1
    dates = pd.date_range(serie.index[-1] + pd.DateOffset(months=1), periods=HORIZON, freq="MS")
    prevu = pd.DataFrame(prevoir(serie, t), index=dates, columns=serie.columns)
    marge = (erreurs[erreurs["methode"] == "Modèle Ridge"]
             .groupby(["produit", "horizon"])["erreur"].quantile(0.8)
             .unstack(0).cummax())
    lignes = []
    for produit in serie.columns:
        for h, date in enumerate(dates):
            p = prevu.loc[date, produit]
            m = marge.loc[h + 1, produit] / 100
            lignes.append({"date": date, "produit": produit, "prevision": p,
                           "bas": p * (1 - m), "haut": p * (1 + m)})
    return pd.DataFrame(lignes)


def marges(erreurs: pd.DataFrame) -> pd.DataFrame:
    """Marge d'incertitude à 80 % (en %) par horizon (lignes) et par produit (colonnes)."""
    return (erreurs[erreurs["methode"] == "Modèle Ridge"]
            .groupby(["produit", "horizon"])["erreur"].quantile(0.8)
            .unstack(0).cummax())


def tester_periode(serie: pd.DataFrame, depart: pd.Timestamp, erreurs: pd.DataFrame) -> pd.DataFrame:
    """Se replace au mois `depart`, prévoit les 6 mois suivants sans les connaître, puis compare à la réalité."""
    t = serie.index.get_loc(depart)
    prevu = prevoir(serie, t)
    reel = serie.iloc[t + 1:t + 1 + HORIZON]
    marge = marges(erreurs)
    lignes = []
    for j, produit in enumerate(serie.columns):
        dernier = serie.iloc[t, j]
        for h, date in enumerate(reel.index):
            p, r, m = prevu[h, j], reel.iloc[h, j], marge.loc[h + 1, produit] / 100
            lignes.append({"date": date, "produit": produit, "horizon": h + 1, "prevu": p, "reel": r,
                           "naif": dernier, "bas": p * (1 - m), "haut": p * (1 + m),
                           "erreur": abs(p - r) / r * 100, "erreur_naif": abs(dernier - r) / r * 100})
    return pd.DataFrame(lignes)

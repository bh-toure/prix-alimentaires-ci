"""Chargement et nettoyage des données (même logique que le notebook 01)."""
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
FICHIER_PRIX = RACINE / "data" / "raw" / "CIV_RTFP_mkt_2007_2026-12-14.zip"
FICHIER_PRODUITS = RACINE / "data" / "raw" / "CIV_RTP_ticker_info_mkt_2007_2026-12-14.zip"

PRODUITS = {
    "rice": "Riz local",
    "maize": "Maïs",
    "yam": "Igname",
    "cassava": "Manioc",
    "oil": "Huile de palme",
    "peanut": "Arachide",
    "fish_appolo": "Poisson appolo",
    "meat_beef": "Viande de bœuf",
}

AGREGATS = {"Market Average"}
ZONES_FAO = {"Abidjan (FAO location)", "Centre", "Est", "Lagunes", "Sud-Ouest"}

# Noms des marchés avec leurs accents, pour l'affichage
NOMS = {
    "Adjame": "Adjamé (Abidjan)", "Bouake": "Bouaké", "Danane": "Danané", "Duekoue": "Duékoué",
    "Ferkessedougou": "Ferkessédougou", "Odienne": "Odienné", "Soubre": "Soubré",
    "Market Average": "Moyenne nationale",
}
REGIONS = {
    "Vallee Du Bandama": "Vallée du Bandama", "Comoe": "Comoé", "Denguele": "Denguélé",
    "Sassandra-Marahoue": "Sassandra-Marahoué",
}


def type_de_lieu(nom: str) -> str:
    if nom in AGREGATS:
        return "moyenne nationale"
    if nom in ZONES_FAO:
        return "zone FAO"
    return "marché"


def charger() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Renvoie (prix au format long, informations sur les marchés)."""
    brut = pd.read_csv(FICHIER_PRIX)
    infos = pd.read_csv(FICHIER_PRODUITS)
    unites = dict(zip(infos["ticker"], infos["units"].str.upper()))

    morceaux = []
    for code, nom in PRODUITS.items():
        morceaux.append(pd.DataFrame({
            "date": pd.to_datetime(brut["price_date"]),
            "code_marche": brut["mkt_name"],
            "produit": nom,
            "unite": unites[code].lower(),
            "prix_observe": brut[code],
            "prix_estime": brut[f"c_{code}"],
            "prix_bas": brut[f"l_{code}"],
            "prix_haut": brut[f"h_{code}"],
            "confiance": brut[f"trust_{code}"],
        }))
    prix = pd.concat(morceaux, ignore_index=True)
    prix["type_lieu"] = prix["code_marche"].map(type_de_lieu)
    prix["marche"] = prix["code_marche"].map(lambda m: NOMS.get(m, m))

    lieux = (brut[["mkt_name", "adm1_name", "lat", "lon"]]
             .drop_duplicates("mkt_name")
             .rename(columns={"mkt_name": "code_marche", "adm1_name": "region"}))
    lieux["marche"] = lieux["code_marche"].map(lambda m: NOMS.get(m, m))
    lieux["region"] = lieux["region"].map(lambda r: REGIONS.get(r, r))
    lieux["type_lieu"] = lieux["code_marche"].map(type_de_lieu)
    return prix, lieux


def serie_nationale(prix: pd.DataFrame) -> pd.DataFrame:
    """Prix moyen national estimé : une ligne par mois, une colonne par produit."""
    return (prix[prix["type_lieu"] == "moyenne nationale"]
            .pivot(index="date", columns="produit", values="prix_estime")
            .sort_index())

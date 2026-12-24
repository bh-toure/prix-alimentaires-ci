# Prix alimentaires en Côte d'Ivoire : analyse et prévision

Analyse de **20 ans de prix alimentaires** (2007 – 2026) sur **17 marchés ivoiriens**, et prévision des prix des **6 prochains mois** (janvier – juin 2027) avec scikit-learn.

**Démo en ligne :** [prix-alimentaires-ci.streamlit.app](https://prix-alimentaires-ci.streamlit.app)

**Outils :** Python · Pandas · Matplotlib · Seaborn · scikit-learn · Jupyter · Streamlit · Altair · pydeck

![Hausse des prix depuis 2007](docs/figures/hausse_prix.png)

## Résultats clés

- **Les tubercules ont presque triplé depuis 2007** : igname +198 %, manioc +194 %. La hausse s'est accélérée depuis 2019 (manioc +77 %, riz local et viande de bœuf +35 %).
- **L'ouest est le plus cher, le nord le moins cher.** En 2026, Duékoué est 21 % au-dessus de la moyenne des marchés, Guiglo et Soubré 17 %. Les marchés du nord (Ouangolodougou, Odienné, Ferkessédougou) sont environ 10 % en dessous.
- **Certains produits ont une saison marquée.** Le maïs et l'arachide sont plus chers d'avril à juillet et moins chers de novembre à janvier.
- **Le modèle de prévision retenu (Ridge) se trompe en moyenne de 7,4 %**, contre 7,9 % pour une méthode naïve : environ 4 % d'erreur à 1 mois, 10 % à 6 mois.

| Niveau des prix par marché (2026) | Effet saisonnier moyen |
|---|---|
| ![Carte des marchés](docs/figures/carte_marches.png) | ![Saisonnalité](docs/figures/saisonnalite.png) |

## Démarche

Le projet est découpé en trois notebooks, à lire dans l'ordre :

| Notebook | Contenu |
|---|---|
| [01 – Exploration et nettoyage](notebooks/01_exploration_nettoyage.ipynb) | Lecture des données brutes, distinction entre prix observés et prix estimés, contrôles de qualité, passage au format « long » |
| [02 – Analyse et visualisation](notebooks/02_analyse_visualisation.ipynb) | Fiabilité des estimations, hausses par produit, comparaison des marchés, saisonnalité |
| [03 – Prévision](notebooks/03_prevision.ipynb) | Comparaison de 4 méthodes par backtesting, prévision janvier – juin 2027 avec marge d'incertitude |

### Points de méthode

- **Prix observés ou estimés.** Les relevés réels ne couvrent qu'environ 1 mois sur 5 (21 %). La Banque mondiale complète les trous avec un modèle. J'ai vérifié que ces estimations reprennent les relevés dans 88 % des cas et écartent les valeurs aberrantes, avant de les utiliser.
- **Saisonnalité.** Chaque mois est comparé à la moyenne des 12 mois qui l'entourent, ce qui retire la tendance de long terme.
- **Évaluation honnête des modèles.** Chaque méthode est testée à 19 dates passées : elle prévoit les 6 mois suivants sans les connaître, puis on compare à la réalité (*backtesting*).

## Prévision

![Comparaison des modèles](docs/figures/comparaison_modeles.png)

| Méthode | Erreur moyenne (MAPE) |
|---|---|
| **Ridge** (scikit-learn) | **7,4 %** |
| Saisonnière | 7,5 % |
| Naïve (dernier prix connu) | 7,9 % |
| Gradient Boosting (scikit-learn) | 7,9 % |

Le modèle Ridge prédit la variation du prix à partir des variations récentes (1, 3 et 12 mois) et du mois de l'année, avec un modèle par horizon. Il apporte surtout un gain sur les produits saisonniers ou instables (maïs, arachide, igname). Pour les produits stables, la méthode naïve reste aussi bonne.

![Prévision 2027](docs/figures/prevision_2027.png)

**Limites :** les prévisions portent sur des prix en partie estimés, et le modèle ne connaît que l'historique des prix. Il ne peut pas anticiper un choc extérieur (sécheresse, crise, prix du carburant…).

## Tableau de bord interactif

Une application Streamlit permet d'explorer les données : évolution des prix, comparaison des marchés, carte en 3D, saisons et prévision 2027, pour chacun des 8 produits.

Un onglet **Questions** répond aux questions écrites en français (« Combien coûte le riz à Bouaké ? », « Où le manioc est-il le moins cher ? », « Combien coûtera l'igname en mars 2027 ? »). La question est analysée par des règles simples (produit, marché, année, mois, type de question), puis la réponse est calculée avec Pandas : les chiffres viennent toujours des données, rien n'est inventé.

![Tableau de bord](docs/figures/tableau_de_bord.png)

Version en ligne : [prix-alimentaires-ci.streamlit.app](https://prix-alimentaires-ci.streamlit.app). Pour la lancer en local :

```bash
streamlit run app.py
```

## Lancer le projet

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (sous macOS / Linux : source .venv/bin/activate)
pip install -r requirements.txt
```

Ouvrir ensuite les notebooks dans l'ordre (01, 02, 03) avec Jupyter ou VS Code. Le notebook 01 crée les fichiers de `data/processed/` utilisés par les suivants.

```
app.py             tableau de bord Streamlit
src/               code partagé : chargement des données, modèle de prévision, réponses aux questions
data/raw/          données brutes de la Banque mondiale (ZIP)
data/processed/    données nettoyées et prévisions (créées par les notebooks)
notebooks/         les trois notebooks du projet
docs/figures/      graphiques utilisés dans ce README
```

## Mettre à jour les données

La Banque mondiale publie régulièrement une nouvelle version des données. Pour mettre le tableau de bord à jour :

1. Télécharger les deux fichiers ZIP de la nouvelle version (prix par marché et informations produits) depuis la [World Bank Microdata Library](https://doi.org/10.48529/2ZH0-JF55).
2. Les déposer dans `data/raw/`, à côté des anciens.
3. Relancer l'application (ou faire `git push` pour la version en ligne).

L'application prend automatiquement la version la plus récente, réentraîne le modèle et prévoit les 6 mois qui suivent la dernière donnée disponible. Les titres, les dates et le test sur le passé s'adaptent tout seuls.

## Source des données

Andrée, B. P. J. (2021). *Monthly food price estimates by product and market* (Version 2026-12-14). CIV_2021_RTFP_v02_M. Washington, DC : World Bank Microdata Library. [https://doi.org/10.48529/2ZH0-JF55](https://doi.org/10.48529/2ZH0-JF55)

Données publiées en accès libre par la Banque mondiale. Ce projet n'est ni produit ni approuvé par la Banque mondiale.

## Auteur

**Baba Hassan Touré**, étudiant en Master Big Data & IA à l'ESATIC
[github.com/bh-toure](https://github.com/bh-toure)

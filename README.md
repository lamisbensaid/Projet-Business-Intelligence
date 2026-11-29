# Analyse des réadmissions hospitalières (patients diabétiques) : solution Business Intelligence

Projet du cours **Langages de programmation évolués – BI** (ISGB, année universitaire 2026–2027)
Enseignante : Sirine BERRBIBE

**Équipe :** [Nom 1], [Nom 2], [Nom 3], [Nom 4]

---

## 1. Contexte et problématique

Une réadmission à l'hôpital dans les 30 jours suivant la sortie est un indicateur de qualité des soins et un coût important pour les établissements. Les patients diabétiques sont particulièrement concernés.

**Problématique :** comment concevoir une solution BI qui permette d'identifier les profils de patients les plus exposés à une réadmission à moins de 30 jours, afin d'aider à la décision ?

**Objectifs :**
- construire un pipeline de données complet (source → entrepôt → tableau de bord) ;
- modéliser un entrepôt de données en schéma en étoile ;
- fournir un tableau de bord interactif avec des KPI de réadmission.

## 2. Étude de l'existant

**Source de données :** *Diabetes 130-US hospitals for years 1999–2008* (UCI Machine Learning Repository)
Lien : https://archive.ics.uci.edu/dataset/296/diabetes-130-us-hospitals-for-years-1999-2008

- Environ 100 000 hospitalisations dans 130 hôpitaux américains (1999–2008).
- Chaque ligne correspond à une hospitalisation : informations sur le patient, l'admission, le séjour, les diagnostics, les analyses, les traitements et la variable `readmitted` (`<30`, `>30`, `NO`).

**Problèmes de qualité identifiés :**
- valeurs manquantes codées par `?` (poids très largement manquant, ainsi que le payeur et la spécialité médicale) ;
- un même patient peut apparaître dans plusieurs hospitalisations ;
- certains types de sortie (décès, hospice) ne peuvent pas donner lieu à une réadmission ;
- aucune date réelle dans le jeu de données : pas de dimension temps classique ;
- codes numériques (type d'admission, type de sortie) à décoder avec `IDS_mapping.csv`.

### Analyse exploratoire et qualité des données

Une analyse exploratoire (EDA) a été réalisée avec Python, Pandas, NumPy, Matplotlib et Seaborn dans un environnement Jupyter Notebook.

#### Résultats de l'analyse

| Indicateur | Résultat |
|---|---:|
| Nombre d'hospitalisations | 101 766 |
| Nombre de patients distincts | 71 518 |
| Nombre de variables | 50 |
| Doublons de lignes | 0 |
| Hospitalisations éligibles | 99 343 |
| Réadmissions précoces éligibles | 11 314 |
| Taux de réadmission précoce | 11,39 % |
| Durée moyenne de séjour | 4,40 jours |

#### Qualité des données

L'analyse a identifié plusieurs variables présentant des valeurs manquantes, notamment :

- `weight` : 96,86 %.
- `medical_specialty` : 49,08 %.
- `payer_code` : 39,56 %.
- `race` : 2,23 %.

Ces résultats permettent de justifier les recommandations de nettoyage et de transformation des données.

#### Définition des KPI

- Taux de réadmission précoce : nombre de réadmissions à moins de 30 jours parmi les hospitalisations éligibles, divisé par le nombre d'hospitalisations éligibles, multiplié par 100.
- Durée moyenne de séjour : somme des durées de séjour divisée par le nombre d'hospitalisations.
- Nombre d'hospitalisations : nombre de lignes de la table de faits.

Les KPI ont été calculés avec Python à partir des données transformées par dbt. Ils serviront de référence pour la validation du tableau de bord Power BI.

#### Livrables

- [Notebook d'analyse exploratoire](notebooks/analyse_exploratoire.ipynb)
- [Rapport d'étude de l'existant](docs/Etude_existant.docx)
- [Résultats des KPI](docs/validation_kpi.csv)
- [Visualisations statistiques](docs/visualisations/)


## 3. Architecture technique

![Schéma d'architecture](docs/architecture.png)

```
CSV (UCI) → Python → DuckDB [ raw → cleaned → business ready ] → Power BI
                                    ↑
                          dbt (transformations + tests)
```

Approche **ELT** : les données brutes sont d'abord chargées, puis transformées dans l'entrepôt.

| Couche | Contenu | Outil |
|---|---|---|
| `raw` | données brutes, copiées telles quelles | Python + DuckDB |
| `cleaned` | données nettoyées et typées (`stg_encounters`) | dbt |
| `business ready` | schéma en étoile (faits + dimensions) | dbt |
| Restitution | tableau de bord | Power BI |

## 4. Technologies utilisées

| Besoin | Technologie |
|---|---|
| Chargement des données | Python |
| Entrepôt de données | DuckDB |
| Transformations SQL et tests | dbt |
| Visualisation | Power BI Desktop |
| Schémas | draw.io |
| Versionnement et documentation | Git / GitHub, VS Code |

**Perspectives (non implémentées) :** Apache Airflow pour l'orchestration, dlt pour l'ingestion.

## 5. Modélisation dimensionnelle

![Schéma en étoile](docs/schema_etoile.png)

**Grain de la table de faits :** une ligne = une hospitalisation.

**Table de faits `fact_hospitalisation` :**
- mesures : durée de séjour, nombre d'analyses, de procédures, de médicaments, de diagnostics, visites antérieures (ambulatoires, urgences, hospitalisations), `readmis_30j` (0/1), `eligible_readmission` ;
- clés vers les dimensions.

**Dimensions :**

| Dimension | Contenu |
|---|---|
| `dim_patient_profile` | race, sexe, tranche d'âge |
| `dim_admission_type` | type d'admission |
| `dim_discharge` | type de sortie |
| `dim_diagnosis` | groupe de diagnostic (ICD-9 regroupé) |
| `dim_specialty` | spécialité médicale |
| `dim_treatment` | metformine, insuline, changement de traitement, traitement antidiabétique |
| `dim_lab` | résultat HbA1c, glucose sérique |

## 6. Structure du dépôt

```
projet-readmissions/
├── README.md
├── load_raw.py               # chargement des données brutes
├── export_for_powerbi.py     # export des tables pour Power BI
├── pipeline.py               # version tout-en-Python (plan B)
├── data/                     # diabetic_data.csv, IDS_mapping.csv
├── dbt_readmissions/         # projet dbt (staging, marts, tests)
├── dashboard/                # fichier .pbix, captures, export CSV
└── docs/                     # schémas, étude de l'existant
```

## 7. Installation et exécution

**Prérequis :** Python 3, VS Code, Power BI Desktop (Windows).

```bash
# 1. Installer les dépendances
pip install duckdb dbt-duckdb

# 2. Placer diabetic_data.csv dans le dossier data/

# 3. Charger les données brutes
python load_raw.py

# 4. Transformer et tester avec dbt
cd dbt_readmissions
dbt run
dbt test
cd ..

# 5. Exporter les tables pour Power BI
python export_for_powerbi.py
```

Ouvrir ensuite le fichier `.pbix` dans `dashboard/` (ou importer les CSV de `dashboard/export/`).

## 8. Qualité des données et tests

Tests dbt (`dbt test`) : unicité et absence de valeur nulle sur `encounter_id`, valeurs acceptées pour `readmis_30j` (0 ou 1), intégrité référentielle entre la table de faits et chaque dimension.

## 9. Tableau de bord et KPI

| KPI | Définition |
|---|---|
| Taux de réadmission < 30 jours | hospitalisations réadmises à moins de 30 jours / hospitalisations éligibles |
| Durée moyenne de séjour | moyenne de `time_in_hospital` |
| Nombre d'hospitalisations | comptage des hospitalisations |

**Analyses :** taux de réadmission par tranche d'âge, par groupe de diagnostic, par spécialité ; filtres par sexe et tranche d'âge.

![Dashboard](dashboard/capture_dashboard.png)

**Principaux constats :** [À compléter avec les résultats observés]

## 10. Répartition du travail

| Membre | Mission |
|---|---|
| [Nom 1] | Étude de l'existant, qualité des données, définition et vérification des KPI |
| [Nom 2] | Modélisation dimensionnelle, schémas, slides |
| [Nom 3] | Pipeline (Python, DuckDB, dbt), tests, dépôt GitHub |
| [Nom 4] | Tableau de bord Power BI |

## 11. Limites et perspectives

- Pas de dimension temps (le jeu de données ne contient pas de dates).
- Données américaines de 1999 à 2008 : à interpréter avec prudence.
- Perspectives : orchestration avec Apache Airflow, ingestion avec dlt, déploiement dans un entrepôt cloud (BigQuery, Snowflake), modèle prédictif du risque de réadmission.

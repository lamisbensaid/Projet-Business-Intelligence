# Analyse décisionnelle des réadmissions hospitalières des patients diabétiques

Projet de Business Intelligence — Langages de programmation évolués – BI  
Institut Supérieur de Gestion de Bizerte (ISGB)  
Année universitaire 2026–2027  
Enseignante : Sirine BERRBIBE  
Équipe : Emna Turki, Sara Bejaoui, Lamis Ben Said et Houwayda Bejaoui

## 1. Contexte et problématique

Les réadmissions hospitalières précoces constituent un enjeu pour la qualité de la prise en charge et la gestion des ressources hospitalières.

Ce projet propose une solution décisionnelle permettant d'analyser les réadmissions des patients diabétiques selon leurs caractéristiques démographiques et cliniques.

**Problématique :** Comment exploiter les données hospitalières pour identifier les profils associés à un taux élevé de réadmission à moins de 30 jours et faciliter la prise de décision ?

Le projet couvre la préparation des données, la construction d'un entrepôt dimensionnel, la validation des indicateurs et leur restitution dans des tableaux de bord interactifs.

## 2. Étude de l'existant et analyse exploratoire

### 2.1. Source des données

Le jeu de données utilisé est [Diabetes 130-US Hospitals for Years 1999–2008](https://archive.ics.uci.edu/dataset/296/diabetes-130-us-hospitals-for-years-1999-2008), disponible sur UCI Machine Learning Repository.

| Caractéristique | Valeur |
|---|---:|
| Nombre d'hospitalisations | 101 766 |
| Nombre de patients distincts | 71 518 |
| Nombre de variables | 50 |
| Nombre d'hôpitaux | 130 |
| Période | 1999–2008 |

Une ligne représente une hospitalisation. Un même patient peut apparaître plusieurs fois.

Les données proviennent de deux fichiers :

- `diabetic_data.csv` : informations démographiques, administratives et cliniques.
- `IDS_mapping.csv` : correspondance des codes d'admission, de sortie et de provenance.

### 2.2. Analyse exploratoire

L'analyse exploratoire a été réalisée dans Jupyter Notebook avec Python, Pandas, NumPy, Matplotlib et Seaborn.

Elle porte sur :

- La compréhension de la structure des données.
- L'identification des valeurs manquantes.
- La distribution des réadmissions.
- L'analyse selon les groupes d'âge.
- L'analyse de la durée d'hospitalisation.
- La définition et la validation des KPI.

### 2.3. Qualité des données

| Variable | Valeurs manquantes |
|---|---:|
| weight | 96,86 % |
| medical_specialty | 49,08 % |
| payer_code | 39,56 % |
| race | 2,23 % |

Les valeurs représentées par le symbole `?` sont considérées comme manquantes.

Les variables `weight` et `payer_code` ne sont pas retenues dans le modèle décisionnel. Les valeurs manquantes de la race et de la spécialité médicale sont regroupées sous la modalité `Inconnu` dans la couche de transformation.

### 2.4. Distribution des réadmissions

| Statut | Hospitalisations | Pourcentage |
|---|---:|---:|
| Aucune réadmission enregistrée | 54 864 | 53,91 % |
| Réadmission après 30 jours | 35 545 | 34,93 % |
| Réadmission à moins de 30 jours | 11 357 | 11,16 % |
| Total | 101 766 | 100 % |

![Distribution des réadmissions](docs/visualisations/readmissions.png)

Les analyses par âge effectuées sur les données brutes utilisent le taux brut, avant application des critères d'éligibilité.

### 2.5. Livrables de l'analyse exploratoire

- [Notebook Python](notebooks/analyse_exploratoire.ipynb)
- [Étude de l'existant](docs/Etude_existant.docx)
- [Validation des KPI](docs/validation_kpi.csv)
- [Visualisations statistiques](docs/visualisations/)

## 3. Architecture de la solution

![Architecture ELT](architecture.png)

La solution repose sur une architecture ELT (Extract, Load, Transform).

Contrairement à une approche ETL classique, les données brutes sont chargées dans l'entrepôt avant leur transformation.

### Les différentes couches

| Couche | Description |
|---|---|
| RAW | Chargement des données brutes dans DuckDB |
| CLEANED | Nettoyage, typage et transformation avec dbt |
| BUSINESS READY | Construction de la table de faits et des dimensions |
| Export | Exportation des tables décisionnelles au format CSV |
| Restitution | Visualisation avec Power BI et Streamlit |

Le flux de traitement est organisé comme suit :

```text
Dataset UCI
    |
    v
Python - Extraction et chargement
    |
    v
DuckDB - Data Warehouse
    |
    v
dbt - Nettoyage et transformations SQL
    |
    v
Modèle dimensionnel en étoile
    |
    v
Exportation CSV
    |
    +-------------------+
    |                   |
    v                   v
Power BI            Streamlit
```

Le projet dbt comporte neuf modèles : une vue de staging et huit tables décisionnelles.

## 4. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Chargement, analyse et exportation des données |
| Pandas | Manipulation et analyse des données |
| NumPy | Calculs numériques |
| Matplotlib | Visualisations statistiques |
| Seaborn | Analyse graphique |
| Jupyter Notebook | Analyse exploratoire |
| DuckDB | Entrepôt de données analytique local |
| dbt | Transformation SQL, modélisation et tests |
| SQL | Nettoyage, transformation et construction des tables |
| Power BI | Tableau de bord décisionnel |
| DAX | Calcul des mesures et des KPI |
| Streamlit | Application web interactive complémentaire |
| Plotly | Graphiques interactifs |
| Git et GitHub | Gestion des versions et collaboration |

## 5. Modélisation dimensionnelle

![Schéma en étoile](schema_etoile.png)

Les données nettoyées sont organisées selon un schéma en étoile composé d'une table de faits centrale et de sept dimensions.

Cette organisation facilite les agrégations, les analyses multidimensionnelles et le filtrage des indicateurs.

### 5.1. Table de faits

La table `fact_hospitalisation` contient 101 766 lignes et 20 colonnes.

Le grain de la table correspond à une hospitalisation.

**Clé primaire logique :**

- `encounter_id`

**Clés étrangères :**

- `patient_profile_key`
- `admission_type_id`
- `discharge_disposition_id`
- `diag_group`
- `medical_specialty`
- `treatment_key`
- `lab_key`

**Mesures :**

- Durée d'hospitalisation.
- Nombre d'analyses biologiques.
- Nombre de procédures.
- Nombre de médicaments.
- Nombre de consultations ambulatoires.
- Nombre de passages aux urgences.
- Nombre d'hospitalisations antérieures.
- Nombre de diagnostics.

**Indicateurs :**

- `readmis_30j` : indicateur binaire de réadmission précoce.
- `eligible_readmission` : indicateur d'éligibilité à la réadmission.

Les champs `patient_nbr` et `admission_source_id` sont également conservés dans la table de faits.

### 5.2. Tables de dimensions

| Dimension | Clé | Description | Lignes |
|---|---|---|---:|
| dim_patient_profile | patient_profile_key | Race, sexe et groupe d'âge | 119 |
| dim_admission_type | admission_type_id | Type d'admission | 8 |
| dim_discharge | discharge_disposition_id | Type de sortie | 26 |
| dim_diagnosis | diag_group | Groupe de diagnostic CIM-9 | 10 |
| dim_specialty | medical_specialty | Spécialité médicale | 73 |
| dim_treatment | treatment_key | Traitements et médicaments | 20 |
| dim_lab | lab_key | Résultats biologiques | 16 |

Chaque dimension est reliée à la table de faits par une relation de type 1 vers N.

Les clés `patient_profile_key`, `treatment_key` et `lab_key` sont des clés de substitution générées par hachage MD5 des attributs correspondants.

## 6. Structure du dépôt

```text
Projet-Business-Intelligence/
|
|-- README.md
|-- README_section5.md
|-- architecture.png
|-- schema_etoile.png
|-- Dashboard_Readmissions_Diabete.pbix
|-- load_raw.py
|-- export_for_powerbi.py
|
|-- data/
|   |-- IDS_mapping.csv
|
|-- dbt_readmissions/
|   |-- dbt_project.yml
|   |-- profiles.yml
|   |-- models/
|       |-- staging/
|       |   |-- sources.yml
|       |   |-- stg_encounters.sql
|       |-- marts/
|           |-- fact_hospitalisation.sql
|           |-- dim_patient_profile.sql
|           |-- dim_admission_type.sql
|           |-- dim_discharge.sql
|           |-- dim_diagnosis.sql
|           |-- dim_specialty.sql
|           |-- dim_treatment.sql
|           |-- dim_lab.sql
|           |-- schema.yml
|
|-- notebooks/
|   |-- analyse_exploratoire.ipynb
|
|-- dashboard/
|   |-- export/
|       |-- fact_hospitalisation.csv
|       |-- dim_patient_profile.csv
|       |-- dim_admission_type.csv
|       |-- dim_discharge.csv
|       |-- dim_diagnosis.csv
|       |-- dim_specialty.csv
|       |-- dim_treatment.csv
|       |-- dim_lab.csv
|
|-- dashboard_streamlit/
|   |-- app.py
|   |-- data_utils.py
|   |-- requirements.txt
|   |-- README.md
|
|-- docs/
    |-- Etude_existant.docx
    |-- validation_kpi.csv
    |-- visualisations/
    |-- captures_streamlit/
```

Les fichiers `data/diabetic_data.csv` et `warehouse.duckdb` sont exclus du versionnement par `.gitignore`.

Le premier correspond à la source UCI et le second est généré par le pipeline.

## 7. Pipeline ELT

### 7.1. Extraction et chargement

Le script `load_raw.py` assure le chargement du fichier CSV dans DuckDB.

Les données sont stockées dans la table `raw_diabetic_data` sans transformation métier initiale.

### 7.2. Transformation

Le modèle `stg_encounters.sql` assure :

- Le traitement des valeurs manquantes.
- La conversion des types de données.
- Le regroupement des diagnostics médicaux.
- La construction des clés de substitution.
- La création des indicateurs de réadmission.
- La préparation des données pour le modèle dimensionnel.

L'indicateur `readmis_30j` vaut 1 lorsque la variable `readmitted` est égale à `<30`, et 0 dans les autres cas.

L'indicateur `eligible_readmission` vaut 0 pour les codes de sortie 11, 13, 14, 19, 20 et 21, correspondant aux décès et aux sorties vers des structures de soins palliatifs, et 1 dans les autres cas.

### 7.3. Construction des Data Marts

Les modèles SQL du dossier `models/marts/` construisent la table de faits et les sept dimensions nécessaires à l'analyse décisionnelle.

Les données sont ainsi organisées sous une forme adaptée aux agrégations et aux analyses multidimensionnelles.

### 7.4. Contrôle de qualité

Les tests dbt sont définis dans le fichier `schema.yml`.

La version corrigée prévoit dix tests :

- Unicité de `encounter_id`.
- Absence de valeur nulle pour `encounter_id`.
- Validation des valeurs autorisées pour `readmis_30j`.
- Sept tests d'intégrité référentielle entre les faits et les dimensions.

Les contrôles réalisés sur les huit fichiers CSV exportés confirment :

- L'absence de doublons dans les identifiants d'hospitalisation.
- L'absence de valeurs manquantes dans la table de faits exportée.
- L'unicité des clés des dimensions.
- L'absence de clés étrangères sans correspondance.

Ces contrôles sur les CSV sont distincts de l'exécution des tests dbt.

### 7.5. Exportation

Le script `export_for_powerbi.py` exporte les huit tables décisionnelles au format CSV dans le dossier `dashboard/export/`.

Ces fichiers constituent la source commune des deux solutions de visualisation : Power BI et Streamlit.

## 8. Indicateurs clés de performance

Les indicateurs sont calculés à partir de la table de faits exportée.

| Indicateur | Résultat |
|---|---:|
| Nombre total d'hospitalisations | 101 766 |
| Nombre de patients distincts | 71 518 |
| Hospitalisations éligibles | 99 343 |
| Réadmissions précoces éligibles | 11 314 |
| Taux de réadmission précoce | 11,39 % |
| Durée moyenne d'hospitalisation | 4,40 jours |

### Calcul du taux de réadmission

```text
Taux de réadmission précoce =
(Nombre de réadmissions précoces éligibles /
 Nombre total d'hospitalisations éligibles) × 100
```

Le taux brut de réadmission est de 11,16 %, tandis que le taux calculé sur les hospitalisations éligibles est de 11,39 %.

Cette différence s'explique par l'exclusion des hospitalisations non éligibles à une réadmission.

## 9. Tableau de bord Power BI

Le tableau de bord Power BI constitue la solution principale de restitution décisionnelle du projet.

Les huit tables CSV sont importées dans Power BI Desktop et organisées selon le modèle en étoile.

### 9.1. Indicateurs

Trois indicateurs principaux sont présentés :

- Nombre total d'hospitalisations.
- Taux de réadmission précoce.
- Durée moyenne d'hospitalisation.

### 9.2. Visualisations

Le tableau de bord permet d'analyser le taux de réadmission selon :

- Le groupe d'âge.
- Le groupe de diagnostic.
- La spécialité médicale.

### 9.3. Interactivité

Deux segments de filtrage permettent d'explorer les résultats :

- Sexe.
- Groupe d'âge.

Les indicateurs et les graphiques évoluent selon les sélections effectuées.

Le fichier Power BI est disponible dans le dépôt :

[Dashboard_Readmissions_Diabete.pbix](Dashboard_Readmissions_Diabete.pbix)

Les résultats de référence ont été calculés en Python à partir des CSV exportés. La concordance des valeurs affichées par les mesures DAX reste à confirmer dans Power BI Desktop.

## 10. Bonus : Application web Streamlit

Une application web interactive a été développée avec Streamlit afin de compléter la restitution proposée par Power BI.

Cette application exploite directement les mêmes tables décisionnelles exportées par le pipeline ELT.

![Dashboard Streamlit](docs/captures_streamlit/dashboard_principal.webp)

### 10.1. Fonctionnalités

- Affichage dynamique des KPI.
- Filtrage par sexe et groupe d'âge.
- Filtrage par diagnostic.
- Filtrage par type d'admission.
- Filtrage selon le traitement par insuline.
- Visualisations interactives avec Plotly.
- Analyse du parcours de soins.
- Comparaison des indicateurs globaux et filtrés.
- Exportation des résultats agrégés au format CSV.

### 10.2. Organisation du code

| Fichier | Rôle |
|---|---|
| app.py | Interface utilisateur et visualisations |
| data_utils.py | Chargement des données, jointures, filtres et calcul des KPI |
| requirements.txt | Dépendances Python |
| README.md | Documentation de l'application |

### 10.3. Validation des indicateurs

![Validation des KPI](docs/captures_streamlit/validation_kpi.webp)

L'application a été exécutée localement. Les résultats obtenus sans filtre correspondent aux indicateurs calculés lors de l'analyse exploratoire.

### 10.4. Exemple de filtrage

![Filtrage par sexe](docs/captures_streamlit/filtre_sexe.webp)

Le filtre `Female` permet d'obtenir les résultats suivants :

| Indicateur | Global | Female |
|---|---:|---:|
| Hospitalisations | 101 766 | 54 708 |
| Taux de réadmission | 11,39 % | 11,46 % |
| Durée moyenne | 4,40 jours | 4,48 jours |
| Patients distincts | 71 518 | 38 026 |

Ce test confirme le fonctionnement dynamique des indicateurs selon le filtre sélectionné.

## 11. Installation et exécution

### 11.1. Prérequis

- Python 3
- DuckDB
- dbt-duckdb
- Jupyter Notebook
- Power BI Desktop
- Streamlit

### 11.2. Installation des dépendances

Depuis la racine du projet :

```bash
python -m pip install duckdb dbt-duckdb pandas numpy matplotlib seaborn jupyter
```

### 11.3. Exécution du pipeline

Télécharger le fichier `diabetic_data.csv` depuis UCI Machine Learning Repository et le placer dans le dossier `data/`.

Exécuter les commandes suivantes :

```bash
python load_raw.py

cd dbt_readmissions

dbt run --profiles-dir .

dbt test --profiles-dir .

cd ..

python export_for_powerbi.py
```

Le fichier `profiles.yml` configure la connexion à l'entrepôt DuckDB `../warehouse.duckdb`.

Les huit tables sont exportées dans `dashboard/export/`.

### 11.4. Exécution du notebook

```bash
jupyter notebook notebooks/analyse_exploratoire.ipynb
```

### 11.5. Exécution de Power BI

Ouvrir le fichier :

```text
Dashboard_Readmissions_Diabete.pbix
```

Pour actualiser les données sur un autre ordinateur, adapter les chemins des sources CSV dans Power Query au dossier local `dashboard/export/`.

### 11.6. Exécution de Streamlit

Installer les dépendances :

```bash
python -m pip install -r dashboard_streamlit/requirements.txt
```

Lancer l'application :

```bash
python -m streamlit run dashboard_streamlit/app.py
```

L'application est accessible localement à l'adresse :

http://localhost:8501

## 12. Répartition des tâches

| Membre | Contribution |
|---|---|
| Emna Turki | Étude de l'existant, analyse exploratoire Python, qualité des données, validation des KPI et développement du bonus Streamlit |
| Sara | Architecture de la solution, modélisation dimensionnelle et documentation des schémas |
| Lamis | Pipeline ELT, chargement DuckDB, transformations SQL, modèles dbt, tests et exportation CSV |
| Houwayda | Tableau de bord Power BI, mesures DAX, visualisations et filtres interactifs |

## 13. Limites et perspectives

Le jeu de données utilisé couvre la période 1999–2008 et ne contient pas de dates individuelles permettant une analyse temporelle classique.

La présence de valeurs manquantes et les différences entre les profils hospitaliers limitent la généralisation des résultats.

Les analyses réalisées sont descriptives et ne permettent pas d'établir des relations de causalité.

Les perspectives d'évolution comprennent :

- L'automatisation de l'orchestration du pipeline.
- L'intégration de nouvelles sources de données.
- Le déploiement dans un entrepôt de données cloud.
- L'étude de modèles prédictifs de réadmission.
- Le déploiement en ligne de l'application Streamlit.

Ces perspectives ne sont pas implémentées dans la version actuelle.

## 14. Conclusion

Ce projet met en œuvre une chaîne complète de Business Intelligence, depuis l'analyse des données brutes jusqu'à leur restitution dans des tableaux de bord interactifs.

L'association de Python, DuckDB et dbt permet de structurer et de transformer les données hospitalières en un modèle décisionnel exploitable.

Power BI et Streamlit offrent deux solutions complémentaires de visualisation et d'exploration des indicateurs.

Le projet illustre ainsi l'apport de la Business Intelligence dans l'analyse des réadmissions hospitalières et l'aide à la décision.

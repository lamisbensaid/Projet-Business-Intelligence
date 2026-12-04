# Analyse décisionnelle des réadmissions hospitalières des patients diabétiques

**Institut Supérieur de Gestion de Bizerte (ISGB)**  
Module : Langages de programmation évolués – BI  
Année universitaire : 2026–2027  
Enseignante : Sirine BERRBIBE  
Équipe :  Lamis Ben Said, Sara Bejaoui, Houwayda Bejaoui et Emna Turki

## 1. Contexte et objectifs

Les réadmissions hospitalières précoces constituent un enjeu pour la qualité de la prise en charge et la gestion des ressources hospitalières. Ce projet consiste à concevoir une solution de Business Intelligence permettant d'analyser les réadmissions des patients diabétiques à partir de données démographiques, cliniques et administratives.

**Problématique :** comment exploiter les données hospitalières pour identifier les profils associés à un taux élevé de réadmission à moins de 30 jours et faciliter la prise de décision ?

La solution couvre l'analyse exploratoire, l'intégration des données dans un entrepôt analytique, la modélisation dimensionnelle, le calcul des indicateurs et leur restitution à travers Power BI et Streamlit.

## 2. Source des données et étude de l'existant

Le projet exploite le jeu de données [Diabetes 130-US Hospitals for Years 1999–2008](https://archive.ics.uci.edu/dataset/296/diabetes-130-us-hospitals-for-years-1999-2008), issu de l'UCI Machine Learning Repository.

| Caractéristique | Valeur |
|---|---:|
| Hospitalisations | 101 766 |
| Patients distincts | 71 518 |
| Variables du fichier principal | 50 |
| Établissements hospitaliers | 130 |
| Période couverte | 1999–2008 |

Chaque ligne représente une hospitalisation. Un même patient peut être associé à plusieurs séjours.

Deux fichiers constituent la source de données :

- `diabetic_data.csv` : caractéristiques des patients, diagnostics, traitements et informations relatives aux hospitalisations ;
- `IDS_mapping.csv` : référentiel de correspondance des codes d'admission, de sortie et de provenance.

### 2.1. Analyse exploratoire

L'analyse exploratoire est réalisée avec Python dans Jupyter Notebook. Elle porte sur la structure du jeu de données, les valeurs manquantes, la distribution des réadmissions, les groupes d'âge, la durée de séjour et le calcul des indicateurs de référence.

| Variable | Part des valeurs manquantes |
|---|---:|
| `weight` | 96,86 % |
| `medical_specialty` | 49,08 % |
| `payer_code` | 39,56 % |
| `race` | 2,23 % |

Les valeurs représentées par `?` sont considérées comme manquantes. Les variables `weight` et `payer_code` ne sont pas retenues dans le modèle décisionnel. Les valeurs manquantes de `race` et `medical_specialty` sont regroupées sous la modalité `Inconnu` lors de la transformation.

### 2.2. Distribution des réadmissions dans les données brutes

| Statut | Hospitalisations | Part |
|---|---:|---:|
| Aucune réadmission enregistrée (`NO`) | 54 864 | 53,91 % |
| Réadmission après 30 jours (`>30`) | 35 545 | 34,93 % |
| Réadmission à moins de 30 jours (`<30`) | 11 357 | 11,16 % |
| **Total** | **101 766** | **100 %** |

![Distribution des réadmissions](./docs/visualisations/readmissions.png)

Les analyses exploratoires par âge utilisent le taux brut. Les tableaux de bord utilisent un taux tenant compte des critères d'éligibilité définis dans le pipeline.

**Documents associés :** [étude de l'existant](docs/Etude_existant.docx), [notebook d'analyse](notebooks/analyse_exploratoire.ipynb), [validation des KPI](docs/validation_kpi.csv) et [visualisations statistiques](docs/visualisations/).

## 3. Architecture de la solution BI

![Architecture de la solution ELT](./architecture.png)

Le schéma d'architecture présente la chaîne de traitement initiale jusqu'à Power BI. Streamlit exploite les mêmes exports décisionnels.

La solution repose sur une architecture **ELT (Extract, Load, Transform)** : les données brutes sont chargées dans DuckDB avant d'être transformées par dbt. Les tables décisionnelles sont ensuite exportées au format CSV pour alimenter les deux interfaces de restitution.

```mermaid
flowchart LR
    A[CSV UCI] --> B[Python : chargement]
    B --> C[DuckDB : RAW]
    C --> D[dbt : CLEANED]
    D --> E[dbt : BUSINESS READY]
    E --> F[Export CSV]
    F --> G[Power BI]
    F --> H[Streamlit]
```

| Couche | Fonction |
|---|---|
| RAW | Conservation des données brutes dans DuckDB |
| CLEANED | Nettoyage, typage et enrichissement des données |
| BUSINESS READY | Construction des faits et des dimensions |
| Restitution | Exploitation des tables décisionnelles dans Power BI et Streamlit |

### Technologies utilisées

| Technologie | Rôle dans la solution |
|---|---|
| Python, Pandas et NumPy | Chargement, analyse et calcul des indicateurs |
| Jupyter Notebook, Matplotlib et Seaborn | Analyse exploratoire et visualisations statistiques |
| DuckDB | Entrepôt de données analytique local |
| dbt et SQL | Transformation, modélisation et tests de qualité |
| Power BI et DAX | Tableau de bord et mesures décisionnelles |
| Streamlit et Plotly | Application web et graphiques interactifs |
| Git et GitHub | Versionnement et collaboration |

## 4. Pipeline ELT

### 4.1. Extraction et chargement

Le script [`load_raw.py`](load_raw.py) charge le fichier `data/diabetic_data.csv` dans la table `raw_diabetic_data` de l'entrepôt DuckDB (`warehouse.duckdb`). Les données sont initialement importées sous forme textuelle, sans transformation métier.

### 4.2. Transformation des données

Le modèle [`stg_encounters.sql`](dbt_readmissions/models/staging/stg_encounters.sql) constitue la couche de staging. Il assure le typage des données, le traitement des valeurs manquantes, le regroupement des diagnostics CIM-9, la création des clés de substitution et la définition des indicateurs binaires :

- `readmis_30j` : vaut 1 lorsque `readmitted` est égal à `<30`, et 0 dans les autres cas ;
- `eligible_readmission` : vaut 0 pour les codes de sortie 11, 13, 14, 19, 20 et 21 (décès ou hospice), et 1 dans les autres cas.

Les transformations sont exécutées dans DuckDB à l'aide de dbt. Le projet comporte neuf modèles : une vue de staging et huit tables décisionnelles.

### 4.3. Contrôle de qualité et exportation

Le fichier [`schema.yml`](dbt_readmissions/models/marts/schema.yml) définit les tests dbt portant sur l'unicité et la non-nullité de l'identifiant d'hospitalisation, les valeurs autorisées de l'indicateur de réadmission et l'intégrité référentielle des relations déclarées.

Les contrôles sur les huit CSV exportés portent sur les doublons, les valeurs manquantes et la correspondance des clés entre les faits et les dimensions. La validation du modèle à partir des CSV et l'exécution des tests dbt constituent deux contrôles distincts.

Le script [`export_for_powerbi.py`](export_for_powerbi.py) exporte les huit tables dans [`dashboard/export/`](dashboard/export/). Ces tables constituent la source commune de Power BI et de Streamlit.

## 5. Modélisation dimensionnelle

![Schéma en étoile des hospitalisations](./schema_etoile.png)

Le modèle dimensionnel adopte un schéma en étoile composé d'une table de faits centrale et de sept dimensions. Le grain retenu est une hospitalisation, identifiée par `encounter_id`.

### 5.1. Table de faits

La table `fact_hospitalisation` contient 101 766 lignes et 20 colonnes.

| Type | Attributs |
|---|---|
| Clé primaire logique | `encounter_id` |
| Clés étrangères | `patient_profile_key`, `admission_type_id`, `discharge_disposition_id`, `diag_group`, `medical_specialty`, `treatment_key`, `lab_key` |
| Mesures | `time_in_hospital`, `num_lab_procedures`, `num_procedures`, `num_medications`, `number_outpatient`, `number_emergency`, `number_inpatient`, `number_diagnoses` |
| Indicateurs binaires | `readmis_30j`, `eligible_readmission` |
| Autres identifiants | `patient_nbr`, `admission_source_id` |

### 5.2. Dimensions

| Dimension | Clé | Attributs descriptifs | Lignes |
|---|---|---|---:|
| `dim_patient_profile` | `patient_profile_key` | Race, sexe, groupe d'âge | 119 |
| `dim_admission_type` | `admission_type_id` | Type d'admission | 8 |
| `dim_discharge` | `discharge_disposition_id` | Groupe de sortie | 26 |
| `dim_diagnosis` | `diag_group` | Groupe de diagnostic CIM-9 | 10 |
| `dim_specialty` | `medical_specialty` | Spécialité médicale | 73 |
| `dim_treatment` | `treatment_key` | Metformine, insuline, changement de traitement et médicament antidiabétique | 20 |
| `dim_lab` | `lab_key` | Résultats HbA1c et glycémie | 16 |

Chaque dimension est associée à la table de faits par une relation de cardinalité 1:N. Les clés `patient_profile_key`, `treatment_key` et `lab_key` sont générées par hachage MD5 des attributs correspondants.

## 6. Indicateurs clés de performance

Les résultats de référence sont calculés à partir de la table de faits exportée.

| Indicateur | Résultat |
|---|---:|
| Nombre total d'hospitalisations | 101 766 |
| Nombre de patients distincts | 71 518 |
| Hospitalisations éligibles | 99 343 |
| Réadmissions précoces éligibles | 11 314 |
| **Taux de réadmission précoce** | **11,39 %** |
| Durée moyenne d'hospitalisation | 4,40 jours |

Le taux de réadmission précoce est calculé selon la formule suivante :

```text
Taux de réadmission (%) =
    (réadmissions précoces éligibles / hospitalisations éligibles) × 100
```

Le taux brut (11,16 %) est calculé sur toutes les hospitalisations. Le taux décisionnel (11,39 %) exclut les sorties non éligibles du numérateur et du dénominateur. Le nombre total d'hospitalisations et la durée moyenne de séjour restent calculés sur l'ensemble du périmètre sélectionné.

## 7. Restitution décisionnelle

Power BI et Streamlit constituent deux interfaces complémentaires reposant sur les mêmes tables décisionnelles. Les définitions des indicateurs de référence sont présentées à la section 6.

### 7.1. Tableau de bord Power BI

Le tableau de bord Power BI s'appuie sur le modèle en étoile et des mesures DAX. Il présente trois indicateurs principaux (nombre d'hospitalisations, taux de réadmission précoce et durée moyenne de séjour), ainsi que des graphiques d'analyse par groupe d'âge, groupe de diagnostic et spécialité médicale. Les segments par sexe et groupe d'âge permettent de filtrer les résultats.

![Dashboard Power BI](docs/powerbi_dashboard.png)

**Fichier :** [Dashboard_Readmissions_Diabete.pbix](Dashboard_Readmissions_Diabete.pbix).

### 7.2. Application web décisionnelle avec Streamlit

L'application Streamlit permet d'explorer les hospitalisations et les profils associés à la réadmission précoce. Elle utilise Pandas pour le traitement des tables exportées et Plotly pour les visualisations interactives.

![Interface de l'application Streamlit](./docs/dashboard_principal.webp)

Les fonctionnalités comprennent le filtrage par sexe, âge, diagnostic, type d'admission et traitement par insuline, l'analyse du parcours de soins, la comparaison des indicateurs globaux et filtrés et l'exportation des résultats agrégés au format CSV.

| Fichier | Fonction |
|---|---|
| [`app.py`](dashboard_streamlit/app.py) | Interface, filtres et visualisations |
| [`data_utils.py`](dashboard_streamlit/data_utils.py) | Chargement, jointures et calcul des indicateurs |
| [`requirements.txt`](dashboard_streamlit/requirements.txt) | Dépendances de l'application |

### 7.3. Validation des indicateurs et interactivité

L'exécution locale de Streamlit a permis de retrouver les indicateurs de référence calculés lors de l'analyse exploratoire. La sélection de la modalité `Female` illustre le recalcul dynamique des mesures.

| Indicateur | Périmètre global | Sexe féminin |
|---|---:|---:|
| Hospitalisations | 101 766 | 54 708 |
| Taux de réadmission précoce | 11,39 % | 11,46 % |
| Durée moyenne de séjour | 4,40 jours | 4,48 jours |
| Patients distincts | 71 518 | 38 026 |

![Validation des KPI](./docs/validation_kpi.webp)

![Exemple de filtrage par sexe](./docs/filtre_sexe.webp)

## 8. Organisation du dépôt

```text
Projet-Business-Intelligence/
├── README.md
├── .gitignore
├── architecture.png
├── schema_etoile.png
├── Dashboard_Readmissions_Diabete.pbix
├── load_raw.py
├── export_for_powerbi.py
├── data/
│   └── IDS_mapping.csv
├── notebooks/
│   └── analyse_exploratoire.ipynb
├── dbt_readmissions/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   └── models/
│       ├── staging/
│       │   ├── sources.yml
│       │   └── stg_encounters.sql
│       └── marts/
│           ├── fact_hospitalisation.sql
│           ├── dim_*.sql
│           └── schema.yml
├── dashboard/
│   └── export/              # Une table de faits et sept dimensions CSV
├── dashboard_streamlit/
│   ├── app.py
│   ├── data_utils.py
│   ├── requirements.txt
│   └── README.md
└── docs/
    ├── Etude_existant.docx
    ├── validation_kpi.csv
    ├── visualisations/
    ├── dashboard_principal.webp
    ├── validation_kpi.webp
    └── filtre_sexe.webp
```

Le fichier source `data/diabetic_data.csv` et l'entrepôt généré `warehouse.duckdb` sont exclus du versionnement par `.gitignore`.

## 9. Installation et exécution

### 9.1. Installation des dépendances

Prérequis : Python 3 et Power BI Desktop pour la restitution Power BI. Les commandes suivantes sont exécutées depuis la racine du dépôt :

```bash
python -m pip install duckdb dbt-duckdb pandas numpy matplotlib seaborn jupyter
python -m pip install -r dashboard_streamlit/requirements.txt
```

### 9.2. Exécution du pipeline complet

Le fichier `diabetic_data.csv`, disponible sur [UCI](https://archive.ics.uci.edu/dataset/296/diabetes-130-us-hospitals-for-years-1999-2008), doit être placé dans le dossier `data/`.

```bash
python load_raw.py
cd dbt_readmissions
dbt run --profiles-dir .
dbt test --profiles-dir .
cd ..
python export_for_powerbi.py
```

Le fichier `profiles.yml` configure la connexion à `../warehouse.duckdb`. Les tables générées sont exportées dans `dashboard/export/`.

### 9.3. Analyse exploratoire

```bash
python -m jupyter notebook notebooks/analyse_exploratoire.ipynb
```

### 9.4. Tableau de bord Power BI

Ouvrir `Dashboard_Readmissions_Diabete.pbix` avec Power BI Desktop. Lors d'une actualisation sur un autre ordinateur, les chemins des sources CSV dans Power Query doivent correspondre au dossier local `dashboard/export/`.

### 9.5. Application Streamlit

Les CSV décisionnels présents dans le dépôt permettent d'exécuter l'application sans relancer le pipeline.

```bash
python -m streamlit run dashboard_streamlit/app.py
```

Adresse locale : [http://localhost:8501](http://localhost:8501).

## 10. Répartition des contributions

| Membre | Contribution |
|---|---|
| Emna Turki | Étude de l'existant, analyse exploratoire, qualité des données, validation des KPI et application web Streamlit |
| Sara Bejaoui | Architecture de la solution et modélisation dimensionnelle |
| Lamis Ben Said | Pipeline ELT, entrepôt DuckDB, modèles dbt, tests et exportation CSV |
| Houwayda Bejaoui | Tableau de bord Power BI, mesures DAX, graphiques et filtres interactifs |

## 11. Limites et perspectives

Le jeu de données couvre une période historique (1999–2008) et ne contient pas de dates individuelles permettant une analyse temporelle classique. Les valeurs manquantes et les différences entre les profils hospitaliers limitent la généralisation des résultats. L'analyse reste descriptive : les associations observées ne permettent pas d'établir des relations de causalité.

Les perspectives d'évolution portent sur l'automatisation de l'orchestration, l'intégration de nouvelles sources, le déploiement dans un entrepôt cloud et l'étude de modèles prédictifs de réadmission.

## 12. Conclusion

La solution structure les données hospitalières dans un entrepôt dimensionnel à l'aide de Python, DuckDB et dbt. Power BI et Streamlit permettent d'explorer les indicateurs et les profils de réadmission à partir d'une source commune. Le projet illustre l'application d'une démarche décisionnelle complète à l'analyse des hospitalisations de patients diabétiques.

## 5. Modélisation dimensionnelle

![Schéma en étoile](docs/schema_etoile.png)

**Principe :** les données nettoyées (`stg_encounters`) sont organisées en **schéma en étoile** : une table de faits au centre, entourée de 7 dimensions. Ce modèle facilite les agrégations et les filtres dans Power BI.

**Grain de la table de faits :** une ligne = une hospitalisation (`encounter_id`, 101 766 lignes). Un même patient (`patient_nbr`) peut apparaître dans plusieurs hospitalisations.

**Table de faits `fact_hospitalisation` :**
- clé primaire : `encounter_id` (unique, non nulle) ;
- clés étrangères : `patient_profile_key`, `admission_type_id`, `discharge_disposition_id`, `diag_group`, `medical_specialty`, `treatment_key`, `lab_key` ;
- mesures : `time_in_hospital`, `num_lab_procedures`, `num_procedures`, `num_medications`, `number_outpatient`, `number_emergency`, `number_inpatient`, `number_diagnoses` ;
- indicateurs : `readmis_30j` (0/1) et `eligible_readmission` (0/1, les décès et hospices ne peuvent pas être réadmis) ;
- `patient_nbr` et `admission_source_id` sont conservés dans la table de faits, sans dimension associée.

**Dimensions :**

| Dimension | Clé | Attributs | Lignes |
|---|---|---|---|
| `dim_patient_profile` | `patient_profile_key` (hash) | race, gender, age_group | 119 |
| `dim_admission_type` | `admission_type_id` | admission_type | 8 |
| `dim_discharge` | `discharge_disposition_id` | discharge_group (décès/hospice ou autre) | 26 |
| `dim_diagnosis` | `diag_group` | groupe de diagnostic (CIM-9 regroupé) | 10 |
| `dim_specialty` | `medical_specialty` | spécialité médicale | 73 |
| `dim_treatment` | `treatment_key` (hash) | metformin, insulin, med_change, diabetes_med | 20 |
| `dim_lab` | `lab_key` (hash) | a1c_result, max_glu_serum | 16 |

Chaque dimension est reliée à la table de faits par une relation 1 vers N, vérifiée par un test dbt `relationships`. Les clés `patient_profile_key`, `treatment_key` et `lab_key` sont des clés de substitution calculées par hachage (`md5`) des attributs de la dimension.

-- TABLE DE FAITS : 1 ligne = 1 hospitalisation
select
    encounter_id,
    patient_nbr,
    patient_profile_key,
    admission_type_id,
    discharge_disposition_id,
    admission_source_id,
    diag_group,
    medical_specialty,
    treatment_key,
    lab_key,
    time_in_hospital,
    num_lab_procedures,
    num_procedures,
    num_medications,
    number_outpatient,
    number_emergency,
    number_inpatient,
    number_diagnoses,
    readmis_30j,
    eligible_readmission
from {{ ref('stg_encounters') }}

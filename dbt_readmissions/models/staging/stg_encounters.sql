-- COUCHE "CLEANED" : nettoyage, types, groupes de diagnostics, cible 0/1
with base as (
    select
        cast(encounter_id as bigint)                         as encounter_id,
        cast(patient_nbr as bigint)                          as patient_nbr,
        coalesce(nullif(race, '?'), 'Inconnu')               as race,
        gender,
        age                                                  as age_group,
        cast(admission_type_id as int)                       as admission_type_id,
        cast(discharge_disposition_id as int)                as discharge_disposition_id,
        cast(admission_source_id as int)                     as admission_source_id,
        cast(time_in_hospital as int)                        as time_in_hospital,
        coalesce(nullif(medical_specialty, '?'), 'Inconnu')  as medical_specialty,
        cast(num_lab_procedures as int)                      as num_lab_procedures,
        cast(num_procedures as int)                          as num_procedures,
        cast(num_medications as int)                         as num_medications,
        cast(number_outpatient as int)                       as number_outpatient,
        cast(number_emergency as int)                        as number_emergency,
        cast(number_inpatient as int)                        as number_inpatient,
        cast(number_diagnoses as int)                        as number_diagnoses,
        diag_1,
        try_cast(diag_1 as double)                           as diag_num,
        coalesce(nullif(max_glu_serum, '?'), 'Non mesure')   as max_glu_serum,
        coalesce(nullif(A1Cresult, '?'), 'Non mesure')       as a1c_result,
        metformin,
        insulin,
        "change"                                             as med_change,
        diabetesMed                                          as diabetes_med,
        readmitted
    from {{ source('raw', 'raw_diabetic_data') }}
),

enriched as (
    select
        * exclude (diag_num),
        case
            when diag_1 is null or diag_1 = '?'                       then 'Inconnu'
            when diag_1 like 'V%' or diag_1 like 'E%'                 then 'Autre'
            when diag_num >= 250 and diag_num < 251                   then 'Diabete'
            when (diag_num between 390 and 459) or diag_num = 785     then 'Circulatoire'
            when (diag_num between 460 and 519) or diag_num = 786     then 'Respiratoire'
            when (diag_num between 520 and 579) or diag_num = 787     then 'Digestif'
            when diag_num between 800 and 999                         then 'Blessures'
            when diag_num between 710 and 739                         then 'Musculo-squelettique'
            when (diag_num between 580 and 629) or diag_num = 788     then 'Genito-urinaire'
            when diag_num between 140 and 239                         then 'Tumeurs'
            else 'Autre'
        end as diag_group,
        case when readmitted = '<30' then 1 else 0 end as readmis_30j,
        -- deces / hospice : ces patients ne peuvent pas etre readmis
        case when discharge_disposition_id in (11, 13, 14, 19, 20, 21)
             then 0 else 1 end as eligible_readmission
    from base
)

select
    *,
    md5(concat_ws('|', race, gender, age_group))                 as patient_profile_key,
    md5(concat_ws('|', metformin, insulin, med_change, diabetes_med)) as treatment_key,
    md5(concat_ws('|', a1c_result, max_glu_serum))               as lab_key
from enriched

select distinct medical_specialty from {{ ref('stg_encounters') }}

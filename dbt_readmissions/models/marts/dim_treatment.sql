select distinct treatment_key, metformin, insulin, med_change, diabetes_med
from {{ ref('stg_encounters') }}

select distinct patient_profile_key, race, gender, age_group
from {{ ref('stg_encounters') }}

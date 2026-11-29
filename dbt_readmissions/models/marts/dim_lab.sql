select distinct lab_key, a1c_result, max_glu_serum
from {{ ref('stg_encounters') }}

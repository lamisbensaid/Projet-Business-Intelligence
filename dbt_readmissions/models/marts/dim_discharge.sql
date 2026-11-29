select distinct
    discharge_disposition_id,
    case when discharge_disposition_id in (11, 13, 14, 19, 20, 21)
         then 'Deces / hospice' else 'Autre sortie' end as discharge_group
from {{ ref('stg_encounters') }}

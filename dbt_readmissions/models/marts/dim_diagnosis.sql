select distinct diag_group from {{ ref('stg_encounters') }}

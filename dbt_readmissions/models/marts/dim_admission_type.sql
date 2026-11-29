select * from (values
    (1, 'Urgence'), (2, 'Urgent'), (3, 'Programmee'), (4, 'Nouveau-ne'),
    (5, 'Non disponible'), (6, 'Non disponible'), (7, 'Centre de traumatologie'),
    (8, 'Non mappe')
) as t(admission_type_id, admission_type)

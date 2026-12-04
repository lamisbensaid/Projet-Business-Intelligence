# Dashboard Streamlit — bonus

Application web complémentaire au tableau de bord Power BI. Elle exploite les tables décisionnelles exportées par le pipeline DuckDB/dbt dans `dashboard/export/`, sans modifier les données ni le pipeline.

## Exécution

Depuis la racine du dépôt :

```bash
python -m pip install -r dashboard_streamlit/requirements.txt
python -m streamlit run dashboard_streamlit/app.py
```

Les CSV déjà présents dans `dashboard/export/` permettent d'exécuter l'application sans reconstruire l'entrepôt. Si les données sont actualisées, relancer l'application pour recharger les exports.

## Fonctionnalités

- KPI dynamiques : hospitalisations, taux de réadmission précoce parmi les hospitalisations éligibles, séjour moyen, patients distincts.
- Filtres par sexe, âge, diagnostic, type d'admission et insuline.
- Analyse par âge, diagnostic, spécialité, hospitalisations antérieures et traitement.
- Distribution des durées de séjour, comparaison des KPI filtrés au périmètre global et téléchargement d'un CSV agrégé par âge.
- Seuil d'effectif éligible pour les graphiques de taux.

## Organisation

- `app.py` : interface Streamlit et graphiques Plotly.
- `data_utils.py` : chargement, jointures, filtres et calculs.
- `requirements.txt` : dépendances Python.

Le taux est calculé comme le nombre de réadmissions à moins de 30 jours parmi les hospitalisations éligibles, divisé par le nombre total d'hospitalisations éligibles. Les autres KPI portent sur toutes les hospitalisations du périmètre sélectionné. Les résultats sont descriptifs.

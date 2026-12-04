"""Lecture des marts dbt et calcul des KPI du projet."""
from pathlib import Path
import pandas as pd

EXPORT_DIR = Path(__file__).resolve().parents[1] / "dashboard" / "export"


def load_data(export_dir=EXPORT_DIR):
    export_dir = Path(export_dir)
    # keep_default_na=False conserve les modalités textuelles telles que None.
    fact = pd.read_csv(export_dir / "fact_hospitalisation.csv", keep_default_na=False)
    if not fact["encounter_id"].is_unique:
        raise ValueError("Identifiants d'hospitalisation dupliqués.")
    for key, table in [
        ("patient_profile_key", "dim_patient_profile"),
        ("admission_type_id", "dim_admission_type"),
        ("treatment_key", "dim_treatment"),
        ("lab_key", "dim_lab"),
    ]:
        dim = pd.read_csv(export_dir / f"{table}.csv", keep_default_na=False)
        fact = fact.merge(dim, on=key, how="left", validate="many_to_one", indicator=True)
        if not fact["_merge"].eq("both").all():
            raise ValueError(f"Clé sans correspondance dans {table}.")
        fact = fact.drop(columns="_merge")
    if not fact["readmis_30j"].isin([0, 1]).all() or not fact["eligible_readmission"].isin([0, 1]).all():
        raise ValueError("Indicateur binaire invalide.")
    fact["sejours_anterieurs"] = pd.cut(fact["number_inpatient"], [-1, 0, 1, 2, float("inf")], labels=["0", "1", "2", "3 et plus"])
    return fact


def filter_data(data, filters):
    result = data
    for column, selected in filters.items():
        if selected:
            result = result[result[column].isin(selected)]
    return result


def kpis(data):
    eligible = data[data["eligible_readmission"].eq(1)]
    count = int(eligible["readmis_30j"].sum())
    return {
        "hospitalisations": len(data),
        "patients": data["patient_nbr"].nunique(),
        "eligibles": len(eligible),
        "readmissions": count,
        "taux": 100 * count / len(eligible) if len(eligible) else None,
        "duree": float(data["time_in_hospital"].mean()) if len(data) else None,
    }


def rates_by(data, column):
    eligible = data[data["eligible_readmission"].eq(1)]
    grouped = eligible.groupby(column, observed=True)["readmis_30j"].agg(eligibles="size", readmissions="sum").reset_index()
    grouped["taux"] = 100 * grouped["readmissions"] / grouped["eligibles"]
    return grouped

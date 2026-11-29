"""
ETAPE 3 - Exporter les tables du schema en etoile (creees par dbt) en CSV pour Power BI.
Lancer depuis le dossier projet-readmissions :  python export_for_powerbi.py
"""
import os
import duckdb

OUT = "dashboard/export"
os.makedirs(OUT, exist_ok=True)
con = duckdb.connect("warehouse.duckdb", read_only=True)

tables = ["fact_hospitalisation", "dim_patient_profile", "dim_admission_type",
          "dim_discharge", "dim_diagnosis", "dim_specialty",
          "dim_treatment", "dim_lab"]
for t in tables:
    con.execute(f"COPY {t} TO '{OUT}/{t}.csv' (HEADER, DELIMITER ',')")
    print(f"exporte : {OUT}/{t}.csv")
con.close()

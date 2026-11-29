"""
ETAPE 1 - Extract + Load (la partie "EL" du ELT)
Charge le CSV tel quel dans DuckDB (couche raw). Aucune transformation ici :
les transformations seront faites par dbt (etape 2).

Lancer depuis le dossier projet-readmissions :  python load_raw.py
"""
import duckdb

CSV = "data/diabetic_data.csv"
DB = "warehouse.duckdb"

con = duckdb.connect(DB)
con.execute(f"""
    CREATE OR REPLACE TABLE raw_diabetic_data AS
    SELECT * FROM read_csv_auto('{CSV}', header=true, all_varchar=true)
""")
n = con.execute("SELECT COUNT(*) FROM raw_diabetic_data").fetchone()[0]
print(f"OK - {n} lignes chargees dans raw_diabetic_data")
con.close()

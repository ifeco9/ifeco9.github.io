"""Load Synthea CSV export into SQLite using sql/01_schema.sql.
Usage: python load_to_sqlite.py <synthea_csv_dir> <out_db>"""
import sqlite3, sys, pathlib
import pandas as pd

src, out = pathlib.Path(sys.argv[1]), sys.argv[2]
root = pathlib.Path(__file__).resolve().parents[1]
con = sqlite3.connect(out)
con.executescript((root / "sql" / "01_schema.sql").read_text())

cols = {
    "patients": {"Id": "id", "BIRTHDATE": "birthdate", "DEATHDATE": "deathdate", "MARITAL": "marital",
                 "RACE": "race", "ETHNICITY": "ethnicity", "GENDER": "gender", "COUNTY": "county",
                 "HEALTHCARE_EXPENSES": "healthcare_expenses", "HEALTHCARE_COVERAGE": "healthcare_coverage",
                 "INCOME": "income"},
    "payers": {"Id": "id", "NAME": "name", "OWNERSHIP": "ownership"},
    "organizations": {"Id": "id", "NAME": "name", "CITY": "city"},
    "encounters": {"Id": "id", "START": "start_ts", "STOP": "stop_ts", "PATIENT": "patient",
                   "ORGANIZATION": "organization", "PAYER": "payer", "ENCOUNTERCLASS": "encounterclass",
                   "CODE": "code", "DESCRIPTION": "description", "BASE_ENCOUNTER_COST": "base_encounter_cost",
                   "TOTAL_CLAIM_COST": "total_claim_cost", "PAYER_COVERAGE": "payer_coverage",
                   "REASONCODE": "reasoncode", "REASONDESCRIPTION": "reasondescription"},
    "medications": {"START": "start_ts", "STOP": "stop_ts", "PATIENT": "patient", "PAYER": "payer",
                    "ENCOUNTER": "encounter", "CODE": "code", "DESCRIPTION": "description",
                    "BASE_COST": "base_cost", "PAYER_COVERAGE": "payer_coverage", "DISPENSES": "dispenses",
                    "TOTALCOST": "totalcost", "REASONCODE": "reasoncode", "REASONDESCRIPTION": "reasondescription"},
    "conditions": {"START": "start_date", "STOP": "stop_date", "PATIENT": "patient", "ENCOUNTER": "encounter",
                   "CODE": "code", "DESCRIPTION": "description"},
    "procedures": {"START": "start_ts", "STOP": "stop_ts", "PATIENT": "patient", "ENCOUNTER": "encounter",
                   "CODE": "code", "DESCRIPTION": "description", "BASE_COST": "base_cost",
                   "REASONCODE": "reasoncode", "REASONDESCRIPTION": "reasondescription"},
}
for table, mapping in cols.items():
    df = pd.read_csv(src / f"{table}.csv", usecols=list(mapping), dtype=str)
    df = df.rename(columns=mapping)[list(mapping.values())]
    df.to_sql(table, con, if_exists="append", index=False)
    print(f"{table:14s} {len(df):>8,d} rows")
con.commit(); con.close()

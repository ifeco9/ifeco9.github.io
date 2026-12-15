"""Run every '-- name:' query in the SQL files, print results and save each to results/<name>.csv.
Usage: python run_queries.py <db_path>"""
import sqlite3, sys, re, pathlib
import pandas as pd
pd.set_option("display.width", 200); pd.set_option("display.max_colwidth", 70)
root = pathlib.Path(__file__).resolve().parents[1]
con = sqlite3.connect(sys.argv[1])
for f in ["02_data_quality.sql", "03_analysis.sql"]:
    text = (root / "sql" / f).read_text()
    for stmt in [s.strip() for s in text.split(";") if s.strip()]:
        m = re.search(r"-- name: (\w+)", stmt)
        body = "\n".join(l for l in stmt.splitlines() if not l.strip().startswith("--")).strip()
        if not body:
            continue
        if m:
            df = pd.read_sql(body, con)
            df.to_csv(root / "results" / f"{m.group(1)}.csv", index=False)
            print(f"\n## {m.group(1)}\n{df.to_string(index=False)}")
        else:
            con.execute(body)
con.commit()

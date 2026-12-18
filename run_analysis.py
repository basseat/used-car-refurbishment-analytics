import duckdb
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

con = duckdb.connect()
for t in ["centres", "cars", "stage_events"]:
    con.execute(f"CREATE VIEW {t} AS SELECT * FROM read_csv_auto('{ROOT / 'data' / (t + '.csv')}')")

for f in sorted((ROOT / "sql").glob("*.sql")):
    df = con.execute(f.read_text()).df()
    df.to_csv(OUT / f"{f.stem}.csv", index=False)
    print(f"\n== {f.stem} ==\n{df.to_string(index=False)}")

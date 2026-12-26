
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]

db_path = ROOT / "data" / "processed" / "zippto.duckdb"
sql_path = ROOT / "sql" / "01_data_exploration.sql"

con = duckdb.connect(str(db_path), read_only=True)

query = sql_path.read_text(encoding="utf-8")
result = con.execute(query).df()

print("\n========== ZIPPTO DATA EXPLORATION ==========\n")
print(result.to_string(index=False))

con.close()

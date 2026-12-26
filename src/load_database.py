
from pathlib import Path
import duckdb

# Project directories
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

PROCESSED.mkdir(exist_ok=True)

# Create database
DB_PATH = PROCESSED / "zippto.duckdb"
con = duckdb.connect(str(DB_PATH))

print("=" * 50)
print("ZIPPTO NIGHT OWL - DATABASE BUILDER")
print("=" * 50)

# CSV datasets
datasets = {
    "clean_orders": PROCESSED / "cleaned_delivered_orders.csv",
    "clean_refunds": PROCESSED / "cleaned_refunds.csv",
    "raw_orders": RAW / "orders.csv",
    "stores": RAW / "stores.csv",
    "customers": RAW / "customers.csv",
    "riders": RAW / "riders.csv",
    "experiment_assignment": RAW / "experiment_assignment.csv",
    "cost_rider_by_hour": RAW / "cost_rider_by_hour.csv"
}

# Load CSV files into DuckDB tables
for table_name, file_path in datasets.items():

    if not file_path.exists():
        raise FileNotFoundError(file_path)

    con.execute(
        f"""
        CREATE OR REPLACE TABLE {table_name} AS
        SELECT * FROM read_csv_auto(?, header=true)
        """,
        [str(file_path)]
    )

    count = con.execute(
        f"SELECT COUNT(*) FROM {table_name}"
    ).fetchone()[0]

    print(f"{table_name}: {count:,} rows loaded")

# Load cost configuration
cost_file = RAW / "cost_sheet.json"

con.execute(
    """
    CREATE OR REPLACE TABLE cost_sheet AS
    SELECT * FROM read_json_auto(?)
    """,
    [str(cost_file)]
)

print("\nDatabase created successfully!")
print("Location:", DB_PATH)

con.close()

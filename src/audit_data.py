
from pathlib import Path
import pandas as pd
import json

# Project paths
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
REPORTS = ROOT / "reports"

REPORTS.mkdir(exist_ok=True)

print("=" * 50)
print("       ZIPPT0 NIGHT OWL - DATA AUDIT")
print("=" * 50)

# Audit all CSV files
audit_results = []

for file in RAW.glob("*.csv"):

    df = pd.read_csv(file)

    print(f"\nDataset: {file.name}")
    print("-" * 40)

    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Missing values:", df.isnull().sum().sum())
    print("Exact duplicate rows:", df.duplicated().sum())

    audit_results.append({
        "file": file.name,
        "rows": len(df),
        "columns": len(df.columns),
        "missing_values": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum())
    })

# Save audit report
report = pd.DataFrame(audit_results)

report.to_csv(
    REPORTS / "data_audit_report.csv",
    index=False
)

print("\n" + "=" * 50)
print("AUDIT COMPLETED SUCCESSFULLY")
print("Report saved in reports folder.")
print("=" * 50)


from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
REPORTS = ROOT / "reports"

orders = pd.read_csv(RAW / "orders.csv")

# Find all rows with repeated order IDs
duplicate_rows = orders[
    orders.duplicated("order_id", keep=False)
].copy()

# Identify columns with conflicting values per order ID
records = []

for order_id, group in duplicate_rows.groupby("order_id"):
    differences = []

    for column in orders.columns:
        if column == "order_id":
            continue

        if group[column].nunique(dropna=False) > 1:
            differences.append(column)

    records.append({
        "order_id": order_id,
        "row_count": len(group),
        "conflicting_columns": ", ".join(differences),
        "has_conflict": len(differences) > 0
    })

summary = pd.DataFrame(records)

# Save detailed investigation
duplicate_rows.to_csv(
    REPORTS / "repeated_order_rows.csv",
    index=False
)

summary.to_csv(
    REPORTS / "duplicate_order_summary.csv",
    index=False
)

print("========== DUPLICATE INVESTIGATION ==========")
print("Repeated order IDs:", len(summary))
print("Repeated rows:", len(duplicate_rows))

print("\nConflict analysis:")
print(summary["has_conflict"].value_counts())

print("\nConflicting columns:")
print(
    summary.loc[
        summary["has_conflict"],
        "conflicting_columns"
    ].value_counts().head(20)
)

print("\nInvestigation reports saved!")
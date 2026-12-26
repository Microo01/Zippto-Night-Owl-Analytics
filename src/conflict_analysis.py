
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
REPORTS = ROOT / "reports"

orders = pd.read_csv(RAW / "orders.csv")

# Find order IDs with conflicting records
duplicate_rows = orders[
    orders.duplicated("order_id", keep=False)
].copy()

conflict_ids = []

for order_id, group in duplicate_rows.groupby("order_id"):
    if any(
        group[col].nunique(dropna=False) > 1
        for col in orders.columns
        if col != "order_id"
    ):
        conflict_ids.append(order_id)

# Select first 10 conflicting order IDs
sample_ids = conflict_ids[:10]

sample = orders[
    orders["order_id"].isin(sample_ids)
].sort_values("order_id")

# Save full comparison
sample.to_csv(
    REPORTS / "conflict_sample.csv",
    index=False
)

print("========== CONFLICT SAMPLE ==========")
print("Sample order IDs:", len(sample_ids))
print("Rows inspected:", len(sample))

for order_id, group in sample.groupby("order_id"):
    print("\nORDER ID:", order_id)
    print(group.to_string(index=False))

print("\nSaved: reports/conflict_sample.csv")

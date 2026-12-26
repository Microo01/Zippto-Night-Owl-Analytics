
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
REPORTS = ROOT / "reports"

orders = pd.read_csv(RAW / "orders.csv")

print("\n========== COLUMN ANALYSIS ==========")

# Missing values by column
missing = pd.DataFrame({
    "column": orders.columns,
    "missing_count": orders.isnull().sum().values,
    "missing_percentage": (
        orders.isnull().mean().values * 100
    ).round(2)
})

print("\nMISSING VALUES:")
print(missing.to_string(index=False))

# Duplicate investigation
print("\n========== DUPLICATE ANALYSIS ==========")

print("Total rows:", len(orders))

print(
    "Exact duplicate rows:",
    orders.duplicated().sum()
)

print(
    "Repeated order IDs:",
    orders["order_id"].duplicated().sum()
)

print(
    "Unique repeated order IDs:",
    orders.loc[
        orders["order_id"].duplicated(keep=False),
        "order_id"
    ].nunique()
)

# Status analysis
print("\n========== ORDER STATUS ==========")
print(orders["status"].value_counts(dropna=False))

# City analysis
print("\n========== CITY ANALYSIS ==========")
print(orders["city"].value_counts(dropna=False))

# Save reports
missing.to_csv(
    REPORTS / "missing_values_analysis.csv",
    index=False
)

print("\nDeep audit completed!")
print("Reports saved successfully.")


from pathlib import Path
import pandas as pd
import json

# ==========================================
# 1. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parents[1]

RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

PROCESSED.mkdir(exist_ok=True)
REPORTS.mkdir(exist_ok=True)

# ==========================================
# 2. LOAD DATA
# ==========================================

orders = pd.read_csv(RAW / "orders.csv")
stores = pd.read_csv(RAW / "stores.csv")

raw_count = len(orders)

print("\nZIP P T O NIGHT OWL")
print("Starting data cleaning...")
print("Raw rows:", raw_count)

# ==========================================
# 3. INITIAL AUDIT
# ==========================================

duplicate_count = int(
    orders.duplicated(subset=["order_id"]).sum()
)

exact_duplicates = int(orders.duplicated().sum())

utc_count = int(
    orders["created_at"].astype(str).str.endswith("Z").sum()
)

# ==========================================
# 4. DEDUPLICATION
# ==========================================

orders = orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
).copy()

print("Duplicate order rows removed:", duplicate_count)

# ==========================================
# 5. TIMESTAMP STANDARDIZATION
# ==========================================

def convert_to_ist(value):

    timestamp = pd.Timestamp(str(value))

    if timestamp.tzinfo is None:
        return timestamp.tz_localize("Asia/Kolkata")

    return timestamp.tz_convert("Asia/Kolkata")


orders["created_at_ist"] = (
    orders["created_at"].map(convert_to_ist)
)

orders["local_datetime"] = (
    orders["created_at_ist"].map(
        lambda x: x.tz_localize(None)
    )
)

orders["order_date"] = (
    orders["local_datetime"].dt.strftime("%Y-%m-%d")
)

orders["order_hour"] = (
    orders["local_datetime"].dt.hour
)

# ==========================================
# 6. CITY STANDARDIZATION
# ==========================================

store_city = stores.set_index(
    "store_id"
)["city"].to_dict()

orders["city"] = orders["store_id"].map(store_city)

if orders["city"].isna().any():
    raise ValueError("Some store IDs have no matching city!")

# ==========================================
# 7. SEPARATE DELIVERED AND REFUNDS
# ==========================================

delivered = orders[
    (orders["status"] == "DELIVERED")
    & (~orders["is_test"])
].copy()

refunds = orders[
    (orders["status"] == "REFUNDED")
    & (~orders["is_test"])
].copy()

refunds["parent_order_id"] = (
    refunds["order_id"].str.replace(
        r"-R$", "", regex=True
    )
)

refund_summary = refunds.groupby(
    "parent_order_id"
).agg(
    refund_gmv=("gmv", "sum"),
    refund_rows=("order_id", "nunique")
)

delivered = delivered.merge(
    refund_summary,
    how="left",
    left_on="order_id",
    right_index=True
)

delivered["refund_gmv"] = (
    delivered["refund_gmv"].fillna(0)
)

delivered["refund_rows"] = (
    delivered["refund_rows"].fillna(0).astype(int)
)

unmatched = ~refunds["parent_order_id"].isin(
    delivered["order_id"]
)

if unmatched.any():
    raise ValueError(
        f"{unmatched.sum()} refunds could not be matched!"
    )

# ==========================================
# 8. BUSINESS CLASSIFICATION
# ==========================================

delivered["is_night"] = (
    delivered["order_hour"].between(0, 3)
)

delivered["on_time"] = (
    delivered["delivered_minutes"]
    <= delivered["promised_minutes"]
)

delivered["net_gmv"] = (
    delivered["gmv"] + delivered["refund_gmv"]
)

# ==========================================
# 9. SAVE CLEAN DATA
# ==========================================

delivered["created_at_ist"] = (
    delivered["created_at_ist"].map(
        lambda x: x.isoformat()
    )
)

delivered["local_datetime"] = (
    delivered["local_datetime"].map(
        lambda x: x.strftime("%Y-%m-%d %H:%M:%S")
    )
)

delivered.to_csv(
    PROCESSED / "cleaned_delivered_orders.csv",
    index=False
)

refunds.to_csv(
    PROCESSED / "cleaned_refunds.csv",
    index=False
)

# ==========================================
# 10. CLEANING AUDIT
# ==========================================

audit = {
    "raw_rows": raw_count,
    "duplicate_order_rows_removed": duplicate_count,
    "exact_duplicate_rows": exact_duplicates,
    "utc_timestamp_rows": utc_count,
    "unique_orders_after_deduplication": len(orders),
    "eligible_delivered_orders": len(delivered),
    "refund_rows": len(refunds),
    "unmatched_refunds": int(unmatched.sum()),
    "unique_cities": sorted(
        delivered["city"].dropna().unique().tolist()
    )
}

with open(
    REPORTS / "cleaning_audit.json",
    "w"
) as file:
    json.dump(audit, file, indent=4)

print("\n========== CLEANING COMPLETED ==========")
print(json.dumps(audit, indent=4))
print("\nCleaned files saved successfully!")

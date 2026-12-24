from pathlib import Path
import pandas as pd
import numpy as np

# Project paths
ROOT = Path(__file__).resolve().parents[1]

CLEANED_DATA = ROOT / "data" / "cleaned"
RAW_DATA = ROOT / "data" / "raw"
DASHBOARD_DATA = ROOT / "data" / "dashboard"

DASHBOARD_DATA.mkdir(parents=True, exist_ok=True)

# Load validated datasets
orders = pd.read_csv(
    CLEANED_DATA / "orders_unit_economics.csv"
)

experiments = pd.read_csv(
    RAW_DATA / "experiment_assignment.csv"
)

# Validate source data
assert len(orders) == 173726
assert orders["order_id"].is_unique
assert experiments["customer_id"].is_unique

# Restore timestamps
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

orders["order_date"] = (
    orders["created_at_ist"]
    .dt.normalize()
    .dt.tz_localize(None)
)

orders["order_hour"] = (
    orders["created_at_ist"].dt.hour
)

orders["hour_band"] = np.where(
    orders["order_hour"] < 4,
    "Night",
    "Day"
)

# Calculate project week number
PROJECT_START = pd.Timestamp("2026-08-03")

orders["week"] = (
    (orders["order_date"] - PROJECT_START)
    .dt.days // 7 + 1
)

# On-time delivery indicator
orders["on_time"] = (
    orders["delivered_minutes"]
    <= orders["promised_minutes"]
)

# Attach experiment assignments
orders = orders.drop(
    columns=["experiment_group"],
    errors="ignore"
)

orders = orders.merge(
    experiments[
        ["customer_id", "experiment_group"]
    ],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

assert orders["experiment_group"].notna().all()

# Retain dashboard-specific columns
dashboard_columns = [
    "customer_id",
    "store_id",
    "city",
    "order_date",
    "order_hour",
    "hour_band",
    "week",
    "experiment_group",
    "gmv",
    "net_gmv",
    "refund_amount",
    "discount",
    "delivery_fee",
    "net_revenue",
    "rider_cost_per_order",
    "packaging_cost",
    "night_store_cost",
    "total_operating_cost",
    "contribution_margin",
    "on_time"
]

dashboard_orders = orders[
    dashboard_columns
].copy()

# Replace original customer identifiers
# with dashboard-specific integer keys
dashboard_orders["customer_id"] = (
    pd.factorize(
        dashboard_orders["customer_id"]
    )[0]
)

# Optimize categorical columns
for column in [
    "city",
    "store_id",
    "hour_band",
    "experiment_group"
]:
    dashboard_orders[column] = (
        dashboard_orders[column]
        .astype("category")
    )

# Reconcile against previous milestones
assert len(dashboard_orders) == 173726

assert (
    dashboard_orders["hour_band"]
    .eq("Night").sum() == 29343
)

assert np.isclose(
    dashboard_orders["contribution_margin"].sum(),
    13398800.33,
    atol=0.01,
    rtol=0
)

assert np.isclose(
    dashboard_orders["night_store_cost"].sum(),
    2060800,
    atol=0.01,
    rtol=0
)

# Export optimized dataset
output_path = (
    DASHBOARD_DATA / "dashboard_orders.parquet"
)

dashboard_orders.to_parquet(
    output_path,
    index=False,
    compression="snappy"
)

# Validation output
print("=" * 50)
print("NIGHT OWL DASHBOARD DATA PIPELINE")
print("=" * 50)

print("Total orders:", len(dashboard_orders))
print("Cities:", dashboard_orders["city"].nunique())
print("Weeks:", sorted(dashboard_orders["week"].unique()))
print("Customers:", dashboard_orders["customer_id"].nunique())

print("\nOrders by hour band:")
print(dashboard_orders["hour_band"].value_counts())

print("\nOrders by experiment group:")
print(
    dashboard_orders["experiment_group"]
    .value_counts()
)

print("\nContribution margin:")
print(
    dashboard_orders.groupby(
        "hour_band",
        observed=True
    )["contribution_margin"].sum()
)

print(
    "\nFile size:",
    round(output_path.stat().st_size / 1024**2, 2),
    "MB"
)

print("\nAll dashboard validation checks passed.")
print("Dashboard dataset exported successfully.")
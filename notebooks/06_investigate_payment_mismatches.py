import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "raw"

orders = pd.read_csv(DATA_DIR / "olist_orders_dataset.csv")
items = pd.read_csv(DATA_DIR / "olist_order_items_dataset.csv")
payments = pd.read_csv(DATA_DIR / "olist_order_payments_dataset.csv")

# Calculate order item and freight totals
item_totals = items.groupby("order_id").agg(
    item_total=("price", "sum"),
    freight_total=("freight_value", "sum"),
    item_count=("order_item_id", "count")
)

# Calculate total payment per order
payment_totals = payments.groupby("order_id").agg(
    payment_total=("payment_value", "sum"),
    payment_records=("payment_sequential", "count"),
    payment_methods=("payment_type", "nunique")
)

# Combine data
comparison = item_totals.join(payment_totals, how="inner")
comparison = comparison.join(
    orders.set_index("order_id")[["order_status"]],
    how="left"
)

comparison["expected_total"] = (
    comparison["item_total"] + comparison["freight_total"]
)

comparison["difference"] = (
    comparison["payment_total"] - comparison["expected_total"]
)

mismatches = comparison[
    comparison["difference"].abs() > 0.01
].copy()

print("\n========== MISMATCH SUMMARY ==========")
print("Total mismatched orders:", len(mismatches))

print("\nMismatch direction:")
print(
    pd.Series({
        "Payment higher": (mismatches["difference"] > 0.01).sum(),
        "Payment lower": (mismatches["difference"] < -0.01).sum()
    })
)

print("\nMismatch by order status:")
print(mismatches["order_status"].value_counts(dropna=False))

print("\nMismatch by number of payment records:")
print(mismatches["payment_records"].value_counts().sort_index())

print("\nMismatch by number of payment methods:")
print(mismatches["payment_methods"].value_counts().sort_index())

print("\nAverage absolute difference:",
      mismatches["difference"].abs().mean())

print("\nMedian absolute difference:",
      mismatches["difference"].abs().median())

print("\n========== LARGEST MISMATCHES ==========")
print(
    mismatches.sort_values(
        "difference",
        key=lambda x: x.abs(),
        ascending=False
    ).head(15).to_string()
)

print("\n========== PAYMENT METHODS IN MISMATCHED ORDERS ==========")
mismatch_ids = mismatches.index

mismatch_payments = payments[
    payments["order_id"].isin(mismatch_ids)
]

print(mismatch_payments["payment_type"].value_counts())

print("\nInvestigation complete.")
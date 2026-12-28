import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "raw"

orders = pd.read_csv(DATA_DIR / "olist_orders_dataset.csv")
items = pd.read_csv(DATA_DIR / "olist_order_items_dataset.csv")
payments = pd.read_csv(DATA_DIR / "olist_order_payments_dataset.csv")

item_totals = items.groupby("order_id").agg(
    item_total=("price", "sum"),
    freight_total=("freight_value", "sum"),
    item_count=("order_item_id", "count")
)

payment_totals = payments.groupby("order_id").agg(
    payment_total=("payment_value", "sum")
)

comparison = item_totals.join(payment_totals)
comparison = comparison.join(
    orders.set_index("order_id")[["order_status"]]
)

comparison["expected_total"] = (
    comparison["item_total"] + comparison["freight_total"]
)

comparison["difference"] = (
    comparison["payment_total"] - comparison["expected_total"]
)

comparison["absolute_difference"] = comparison["difference"].abs()

mismatches = comparison[
    comparison["absolute_difference"] > 0.01
].copy()

# Difference by order value range
mismatches["order_value_range"] = pd.cut(
    mismatches["expected_total"],
    bins=[0, 50, 100, 250, 500, 1000, float("inf")],
    labels=["0-50", "50-100", "100-250", "250-500", "500-1000", "1000+"]
)

print("\n========== MISMATCH BY ORDER VALUE ==========")
print(
    mismatches.groupby(
        "order_value_range", observed=False
    ).agg(
        orders=("difference", "count"),
        average_difference=("difference", "mean"),
        average_absolute_difference=("absolute_difference", "mean")
    )
)

print("\n========== MISMATCH BY ITEM COUNT ==========")
print(
    mismatches.groupby("item_count").agg(
        orders=("difference", "count"),
        average_absolute_difference=("absolute_difference", "mean")
    ).sort_values("orders", ascending=False).head(15)
)

print("\n========== PAYMENT VS ITEM PRICE ==========")
print(
    mismatches[[
        "item_total",
        "freight_total",
        "payment_total",
        "difference"
    ]].describe()
)

print("\n========== NEGATIVE DIFFERENCES ==========")
print(
    mismatches[mismatches["difference"] < 0]
    .sort_values("difference")
    .head(10).to_string()
)

print("\n========== DIFFERENCE THRESHOLD ANALYSIS ==========")

thresholds = [0.01, 0.05, 0.10, 0.50, 1.00, 5.00, 10.00]

for threshold in thresholds:
    count = (mismatches["absolute_difference"] > threshold).sum()

    print(
        f"Differences greater than {threshold:.2f}: "
        f"{count} orders"
    )

print("\n========== NEAR-ZERO DIFFERENCES ==========")

print(
    mismatches[
        mismatches["absolute_difference"] <= 0.05
    ].sort_values("absolute_difference").head(20).to_string()
)

print("\n========== MATERIAL DIFFERENCES ==========")

material = mismatches[
    mismatches["absolute_difference"] > 1.00
]

print("Orders with differences above 1.00:", len(material))
print("Average absolute difference:", material["absolute_difference"].mean())
print("Maximum absolute difference:", material["absolute_difference"].max())

print("\nAnalysis complete.")
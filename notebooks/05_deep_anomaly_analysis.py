import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "raw"

reviews = pd.read_csv(DATA_DIR / "olist_order_reviews_dataset.csv")
payments = pd.read_csv(DATA_DIR / "olist_order_payments_dataset.csv")
orders = pd.read_csv(DATA_DIR / "olist_orders_dataset.csv")
items = pd.read_csv(DATA_DIR / "olist_order_items_dataset.csv")

# 1. Are duplicate review IDs identical except for order_id?
print("\n========== REVIEW ID ANALYSIS ==========")

duplicate_reviews = reviews[
    reviews.duplicated("review_id", keep=False)
]

review_variations = duplicate_reviews.groupby("review_id").agg(
    order_count=("order_id", "nunique"),
    score_count=("review_score", "nunique"),
    message_count=("review_comment_message", "nunique"),
    creation_date_count=("review_creation_date", "nunique"),
    answer_date_count=("review_answer_timestamp", "nunique")
)

print("Duplicate review IDs:", len(review_variations))
print("\nVariation counts:")
print(review_variations.nunique())

print("\nReview IDs linked to multiple orders:")
print(review_variations["order_count"].value_counts())

print("\nReview IDs with different scores:")
print((review_variations["score_count"] > 1).sum())

print("\nReview IDs with different messages:")
print((review_variations["message_count"] > 1).sum())

# 2. Examine zero-value payment orders
print("\n========== ZERO PAYMENT ORDER DETAILS ==========")

zero_payments = payments[payments["payment_value"] == 0]

for order_id in zero_payments["order_id"].unique():
    print(f"\nOrder: {order_id}")

    print("\nAll payment records:")
    print(payments[payments["order_id"] == order_id].to_string(index=False))

    print("\nOrder item totals:")
    order_items = items[items["order_id"] == order_id]
    print(order_items[["price", "freight_value"]].to_string(index=False))
    print("Item price total:", order_items["price"].sum())
    print("Freight total:", order_items["freight_value"].sum())

    print("Total recorded payment:",
          payments.loc[payments["order_id"] == order_id, "payment_value"].sum())

# 3. Check payment totals against item totals
print("\n========== PAYMENT VS ORDER ITEM TOTALS ==========")

item_totals = items.groupby("order_id").agg(
    item_total=("price", "sum"),
    freight_total=("freight_value", "sum")
)

payment_totals = payments.groupby("order_id").agg(
    payment_total=("payment_value", "sum")
)

comparison = item_totals.join(payment_totals, how="inner")
comparison["expected_total"] = (
    comparison["item_total"] + comparison["freight_total"]
)
comparison["difference"] = (
    comparison["payment_total"] - comparison["expected_total"]
)

print("Orders compared:", len(comparison))
print("Orders with payment/item difference:",
      (comparison["difference"].abs() > 0.01).sum())

print("\nLargest absolute differences:")
print(
    comparison.assign(
        absolute_difference=comparison["difference"].abs()
    ).sort_values(
        "absolute_difference", ascending=False
    ).head(10).to_string()
)

print("\nAnalysis complete.")

import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "raw"

# Load datasets
orders = pd.read_csv(DATA_DIR / "olist_orders_dataset.csv")
geolocation = pd.read_csv(DATA_DIR / "olist_geolocation_dataset.csv")
products = pd.read_csv(DATA_DIR / "olist_products_dataset.csv")
reviews = pd.read_csv(DATA_DIR / "olist_order_reviews_dataset.csv")

# 1. Investigate missing order timestamps
print("\n--- ORDER STATUS ANALYSIS ---")

print(orders["order_status"].value_counts())

timestamp_columns = [
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date"
]

status_analysis = orders.groupby("order_status").agg(
    total_orders=("order_id", "count"),
    missing_approval=("order_approved_at", lambda x: x.isna().sum()),
    missing_carrier_date=(
        "order_delivered_carrier_date",
        lambda x: x.isna().sum()
    ),
    missing_customer_delivery=(
        "order_delivered_customer_date",
        lambda x: x.isna().sum()
    )
)

print("\nMissing timestamps by order status:")
print(status_analysis)

# 2. Investigate geolocation duplicates
print("\n--- GEOLOCATION ANALYSIS ---")

print("Total records:", len(geolocation))
print("Exact duplicate rows:", geolocation.duplicated().sum())

print(
    "Repeated ZIP code records:",
    geolocation.duplicated(
        subset=["geolocation_zip_code_prefix"]
    ).sum()
)

print(
    "Unique ZIP codes:",
    geolocation["geolocation_zip_code_prefix"].nunique()
)

# 3. Investigate missing product information
print("\n--- PRODUCT ANALYSIS ---")

print("Total products:", len(products))
print(
    "Missing product categories:",
    products["product_category_name"].isna().sum()
)

print("\nTop 10 product categories:")
print(
    products["product_category_name"]
    .value_counts()
    .head(10)
)

# 4. Investigate review scores
print("\n--- REVIEW ANALYSIS ---")

print("Review score distribution:")
print(reviews["review_score"].value_counts().sort_index())

print("\nAverage review score:", reviews["review_score"].mean())

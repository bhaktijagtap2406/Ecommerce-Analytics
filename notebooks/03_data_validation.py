
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "raw"

def load_csv(filename):
    return pd.read_csv(DATA_DIR / filename, low_memory=False)


# Load datasets
customers = load_csv("olist_customers_dataset.csv")
orders = load_csv("olist_orders_dataset.csv")
items = load_csv("olist_order_items_dataset.csv")
payments = load_csv("olist_order_payments_dataset.csv")
reviews = load_csv("olist_order_reviews_dataset.csv")
products = load_csv("olist_products_dataset.csv")
sellers = load_csv("olist_sellers_dataset.csv")


print("\n========== PRIMARY KEY VALIDATION ==========")

checks = {
    "Customer ID": customers["customer_id"],
    "Order ID": orders["order_id"],
    "Product ID": products["product_id"],
    "Seller ID": sellers["seller_id"],
    "Review ID": reviews["review_id"]
}

for name, column in checks.items():
    print(f"{name}:")
    print("  Unique:", column.nunique())
    print("  Duplicates:", column.duplicated().sum())


print("\n========== ORDER ITEM VALIDATION ==========")

print(
    "Duplicate order-item combinations:",
    items.duplicated(
        subset=["order_id", "order_item_id"]
    ).sum()
)

print("Negative product prices:", (items["price"] < 0).sum())
print("Zero product prices:", (items["price"] == 0).sum())
print("Negative freight values:", (items["freight_value"] < 0).sum())


print("\n========== PAYMENT VALIDATION ==========")

print("Negative payments:", (payments["payment_value"] < 0).sum())
print("Zero payments:", (payments["payment_value"] == 0).sum())

print("\nPayment types:")
print(payments["payment_type"].value_counts())


print("\n========== REVIEW VALIDATION ==========")

print("Invalid review scores:")
print(
    reviews[
        ~reviews["review_score"].between(1, 5)
    ]["review_score"].value_counts()
)

print("Minimum score:", reviews["review_score"].min())
print("Maximum score:", reviews["review_score"].max())


print("\n========== FOREIGN KEY VALIDATION ==========")

print(
    "Orders without matching customers:",
    (~orders["customer_id"].isin(customers["customer_id"])).sum()
)

print(
    "Order items without matching orders:",
    (~items["order_id"].isin(orders["order_id"])).sum()
)

print(
    "Order items without matching products:",
    (~items["product_id"].isin(products["product_id"])).sum()
)

print(
    "Order items without matching sellers:",
    (~items["seller_id"].isin(sellers["seller_id"])).sum()
)

print(
    "Payments without matching orders:",
    (~payments["order_id"].isin(orders["order_id"])).sum()
)

print(
    "Reviews without matching orders:",
    (~reviews["order_id"].isin(orders["order_id"])).sum()
)


print("\n========== DATE VALIDATION ==========")

orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"],
    errors="coerce"
)

orders["order_delivered_customer_date"] = pd.to_datetime(
    orders["order_delivered_customer_date"],
    errors="coerce"
)

invalid_delivery_dates = orders[
    orders["order_delivered_customer_date"].notna()
    & (
        orders["order_delivered_customer_date"]
        < orders["order_purchase_timestamp"]
    )
]

print("Invalid purchase timestamps:",
      orders["order_purchase_timestamp"].isna().sum())

print("Delivery before purchase:", len(invalid_delivery_dates))


print("\n========== VALIDATION COMPLETE ==========")

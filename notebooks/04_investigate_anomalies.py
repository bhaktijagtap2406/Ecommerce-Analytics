
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "raw"

reviews = pd.read_csv(
    DATA_DIR / "olist_order_reviews_dataset.csv"
)

payments = pd.read_csv(
    DATA_DIR / "olist_order_payments_dataset.csv"
)

# 1. Investigate duplicate review IDs
print("\n========== DUPLICATE REVIEW IDS ==========")

duplicate_reviews = reviews[
    reviews.duplicated(subset=["review_id"], keep=False)
].sort_values("review_id")

print("Total rows involved:", len(duplicate_reviews))
print("Unique duplicate review IDs:",
      duplicate_reviews["review_id"].nunique())

print("\nSample duplicate review records:")
print(duplicate_reviews.head(20).to_string(index=False))

print("\nExact duplicate review rows:",
      reviews.duplicated().sum())

# 2. Investigate zero-value payments
print("\n========== ZERO-VALUE PAYMENTS ==========")

zero_payments = payments[payments["payment_value"] == 0]

print("Total zero-value payments:", len(zero_payments))
print(zero_payments.to_string(index=False))

print("\nZero payments by payment type:")
print(zero_payments["payment_type"].value_counts())

# 3. Investigate undefined payment types
print("\n========== UNDEFINED PAYMENT TYPES ==========")

undefined_payments = payments[
    payments["payment_type"] == "not_defined"
]

print(undefined_payments.to_string(index=False))

# 4. Check whether payment records belong to different orders
print("\n========== PAYMENT ORDER ANALYSIS ==========")

print(
    "Unique orders with zero-value payments:",
    zero_payments["order_id"].nunique()
)

print(
    "Unique orders with undefined payment types:",
    undefined_payments["order_id"].nunique()
)

print("\nInvestigation complete.")

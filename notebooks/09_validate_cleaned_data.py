import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

expected_rows = {
    "customers": 99441,
    "geolocation": 738332,
    "orders": 99441,
    "order_items": 112650,
    "order_payments": 103886,
    "order_reviews": 99224,
    "products": 32951,
    "sellers": 3095,
    "product_category_name_translation": 71
}

print("\n========== PROCESSED DATA VALIDATION ==========")

all_passed = True

for name, expected in expected_rows.items():
    file_path = PROCESSED_DIR / f"{name}.csv"

    if not file_path.exists():
        print(f"FAIL: {name}.csv is missing")
        all_passed = False
        continue

    df = pd.read_csv(file_path, low_memory=False)

    passed = len(df) == expected

    print(
        f"{'PASS' if passed else 'FAIL'}: "
        f"{name}: {len(df)} rows "
        f"(expected {expected})"
    )

    if not passed:
        all_passed = False

# Check exact duplicate geolocation rows
geo = pd.read_csv(
    PROCESSED_DIR / "geolocation.csv",
    low_memory=False
)

geo_duplicates = geo.duplicated().sum()

print(f"\nRemaining exact geolocation duplicates: {geo_duplicates}")

if geo_duplicates != 0:
    all_passed = False

# Check date columns can be parsed
date_checks = {
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ],
    "order_reviews": [
        "review_creation_date",
        "review_answer_timestamp"
    ],
    "order_items": ["shipping_limit_date"]
}

print("\n========== DATE VALIDATION ==========")

for dataset, columns in date_checks.items():
    df = pd.read_csv(
        PROCESSED_DIR / f"{dataset}.csv",
        low_memory=False
    )

    for column in columns:
        parsed = pd.to_datetime(df[column], errors="coerce")
        invalid = df[column].notna() & parsed.isna()

        print(f"{dataset}.{column}: {invalid.sum()} invalid dates")

        if invalid.sum() > 0:
            all_passed = False

print("\n========== FINAL RESULT ==========")
print("ALL CHECKS PASSED" if all_passed else "SOME CHECKS FAILED")

import pandas as pd
from pathlib import Path
import json

PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load all datasets
datasets = {}

for file in RAW_DIR.glob("*.csv"):
    name = file.stem.replace("olist_", "").replace("_dataset", "")
    datasets[name] = pd.read_csv(file, low_memory=False)

# Convert date columns
date_columns = {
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
    "order_items": [
        "shipping_limit_date"
    ]
}

for dataset, columns in date_columns.items():
    for column in columns:
        datasets[dataset][column] = pd.to_datetime(
            datasets[dataset][column],
            errors="coerce"
        )

# Remove exact duplicate geolocation records
geo_before = len(datasets["geolocation"])

datasets["geolocation"] = (
    datasets["geolocation"].drop_duplicates().copy()
)

geo_removed = geo_before - len(datasets["geolocation"])

# Keep missing product attributes.
# Do not invent product descriptions or dimensions.

# Preserve review IDs and all review-order associations.
# Preserve zero-value and undefined payment records.

# Save processed datasets
quality_report = {}

for name, df in datasets.items():

    output_path = PROCESSED_DIR / f"{name}.csv"

    df.to_csv(output_path, index=False)

    quality_report[name] = {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "missing_values": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum())
    }

# Record cleaning actions
quality_report["cleaning_actions"] = {
    "geolocation_exact_duplicates_removed": int(geo_removed),
    "review_records_deleted": 0,
    "payment_records_deleted": 0,
    "raw_data_modified": False
}

report_path = PROCESSED_DIR / "data_quality_report.json"

with open(report_path, "w", encoding="utf-8") as file:
    json.dump(quality_report, file, indent=4)

print("\n========== CLEANING SUMMARY ==========")

for name, details in quality_report.items():
    if name != "cleaning_actions":
        print(f"\n{name}")
        print(details)

print("\nCleaning actions:")
print(quality_report["cleaning_actions"])

print("\nProcessed datasets saved to:", PROCESSED_DIR)

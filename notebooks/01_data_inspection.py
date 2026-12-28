
import pandas as pd
from pathlib import Path

# Project directory
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "raw"

csv_files = list(DATA_DIR.glob("*.csv"))

print("Total CSV files:", len(csv_files))

for file in csv_files:
    print("\n" + "=" * 60)
    print("FILE:", file.name)

    df = pd.read_csv(file, low_memory=False)

    print("Rows and columns:", df.shape)
    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:", df.duplicated().sum())

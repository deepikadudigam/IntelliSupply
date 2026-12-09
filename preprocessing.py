import pandas as pd
from pathlib import Path


# =========================================================
# IntelliSupply - Data Preprocessing Pipeline
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_PATH = BASE_DIR / "data" / "DataCoSupplyChainDataset.csv"
OUTPUT_PATH = BASE_DIR / "data" / "processed_supply_chain.csv"


print("=" * 60)
print("IntelliSupply Data Preprocessing")
print("=" * 60)


# =========================================================
# 1. LOAD DATA
# =========================================================

print("\n[1/7] Loading dataset...")

df = pd.read_csv(
    INPUT_PATH,
    encoding="latin1"
)

print(f"Loaded {len(df):,} records.")
print(f"Original columns: {len(df.columns)}")


# =========================================================
# 2. REMOVE COMPLETELY EMPTY / UNNECESSARY COLUMNS
# =========================================================

print("\n[2/7] Removing unusable columns...")

# Product Description contains no values.
# Order Zipcode is missing for the vast majority of records.

columns_to_drop = [
    "Product Description",
    "Order Zipcode"
]

df = df.drop(
    columns=columns_to_drop,
    errors="ignore"
)

print("Removed:")
for column in columns_to_drop:
    print(f"  - {column}")


# =========================================================
# 3. REMOVE PERSONAL / SENSITIVE CUSTOMER INFORMATION
# =========================================================

print("\n[3/7] Removing personal customer information...")

personal_columns = [
    "Customer Email",
    "Customer Password",
    "Customer Fname",
    "Customer Lname",
    "Customer Street",
    "Customer Zipcode"
]

df = df.drop(
    columns=personal_columns,
    errors="ignore"
)

print("Removed personal fields.")


# =========================================================
# 4. DATE PROCESSING
# =========================================================

print("\n[4/7] Processing dates...")

order_date = "order date (DateOrders)"
shipping_date = "shipping date (DateOrders)"

df[order_date] = pd.to_datetime(
    df[order_date],
    errors="coerce"
)

df[shipping_date] = pd.to_datetime(
    df[shipping_date],
    errors="coerce"
)


# Create useful time features.

df["Order Year"] = df[order_date].dt.year
df["Order Month"] = df[order_date].dt.month
df["Order Day"] = df[order_date].dt.day
df["Order DayOfWeek"] = df[order_date].dt.dayofweek


# =========================================================
# 5. CREATE SUPPLY CHAIN FEATURES
# =========================================================

print("\n[5/7] Creating supply-chain features...")


# Difference between actual and scheduled shipping time.

df["Shipping Delay"] = (
    df["Days for shipping (real)"]
    - df["Days for shipment (scheduled)"]
)


# Whether the shipment was actually late.

df["Is Late"] = (
    df["Shipping Delay"] > 0
).astype(int)


# Discount amount as a percentage of product price.

df["Effective Discount"] = (
    df["Order Item Discount"]
    / df["Order Item Product Price"].replace(0, pd.NA)
)

df["Effective Discount"] = (
    df["Effective Discount"]
    .fillna(0)
)


# Revenue after discount.

df["Net Sales"] = (
    df["Sales"]
    - df["Order Item Discount"]
)


# =========================================================
# 6. CLEAN REMAINING MISSING VALUES
# =========================================================

print("\n[6/7] Handling remaining missing values...")


# Numeric columns

numeric_columns = df.select_dtypes(
    include=["number"]
).columns

for column in numeric_columns:

    if df[column].isna().any():

        df[column] = df[column].fillna(
            df[column].median()
        )


# Text columns

text_columns = df.select_dtypes(
    include=["object"]
).columns

for column in text_columns:

    if df[column].isna().any():

        df[column] = df[column].fillna(
            "Unknown"
        )


# =========================================================
# 7. SAVE PROCESSED DATA
# =========================================================

print("\n[7/7] Saving processed dataset...")

df.to_csv(
    OUTPUT_PATH,
    index=False
)


# =========================================================
# FINAL SUMMARY
# =========================================================

print("\n" + "=" * 60)
print("PREPROCESSING COMPLETE")
print("=" * 60)

print(f"Rows:    {len(df):,}")
print(f"Columns: {len(df.columns)}")

print("\nProcessed dataset saved to:")

print(OUTPUT_PATH)

print("\nRemaining missing values:")

missing = df.isnull().sum()

missing = missing[
    missing > 0
]

if len(missing) == 0:

    print("None — dataset is completely clean.")

else:

    print(missing)


print("\nNew features created:")

new_features = [
    "Order Year",
    "Order Month",
    "Order Day",
    "Order DayOfWeek",
    "Shipping Delay",
    "Is Late",
    "Effective Discount",
    "Net Sales"
]

for feature in new_features:
    print(f"  ✓ {feature}")

# Save processed dataset
OUTPUT_PATH = Path("data/processed_supply_chain.csv")
df.to_csv(OUTPUT_PATH, index=False)

print(f"\nProcessed dataset saved to: {OUTPUT_PATH}")
print("Ready for exploratory analysis and ML.")
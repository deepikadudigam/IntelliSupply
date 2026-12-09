import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt


# =========================================================
# IntelliSupply - Exploratory Data Analysis
# =========================================================

print("=" * 60)
print("IntelliSupply Exploratory Data Analysis")
print("=" * 60)


# ---------------------------------------------------------
# 1. LOAD PROCESSED DATASET
# ---------------------------------------------------------

DATA_PATH = Path("data/processed_supply_chain.csv")
OUTPUT_DIR = Path("eda_outputs")

OUTPUT_DIR.mkdir(exist_ok=True)

print("\n[1/8] Loading processed dataset...")

df = pd.read_csv(
    DATA_PATH,
    encoding="latin1"
)

print(f"Loaded {len(df):,} records.")
print(f"Total columns: {len(df.columns)}")


# ---------------------------------------------------------
# 2. BASIC DATA OVERVIEW
# ---------------------------------------------------------

print("\n[2/8] Dataset overview")

print("\nDataset shape:")
print(df.shape)

print("\nData types:")
print(df.dtypes.value_counts())

print("\nNumerical columns:")
print(df.select_dtypes(include="number").columns.tolist())

print("\nCategorical columns:")
print(df.select_dtypes(include="object").columns.tolist())


# ---------------------------------------------------------
# 3. SALES ANALYSIS
# ---------------------------------------------------------

print("\n[3/8] Sales analysis")

total_sales = df["Sales"].sum()
average_sales = df["Sales"].mean()
median_sales = df["Sales"].median()

print(f"\nTotal Sales: ₹{total_sales:,.2f}")
print(f"Average Sales: ₹{average_sales:,.2f}")
print(f"Median Sales: ₹{median_sales:,.2f}")

# Sales by market
sales_by_market = (
    df.groupby("Market")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

print("\nSales by Market:")
print(sales_by_market)

sales_by_market.to_csv(
    OUTPUT_DIR / "sales_by_market.csv"
)


# ---------------------------------------------------------
# 4. CATEGORY ANALYSIS
# ---------------------------------------------------------

print("\n[4/8] Product category analysis")

category_sales = (
    df.groupby("Category Name")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

print("\nTop 10 categories by sales:")
print(category_sales.head(10))

category_sales.to_csv(
    OUTPUT_DIR / "category_sales.csv"
)


# ---------------------------------------------------------
# 5. DELIVERY RISK ANALYSIS
# ---------------------------------------------------------

print("\n[5/8] Delivery risk analysis")

late_orders = df["Is Late"].sum()
total_orders = len(df)

late_percentage = (
    late_orders / total_orders
) * 100

average_shipping_delay = df["Shipping Delay"].mean()

print(f"\nLate records: {late_orders:,}")
print(f"Total records: {total_orders:,}")
print(f"Late percentage: {late_percentage:.2f}%")
print(
    f"Average shipping delay: "
    f"{average_shipping_delay:.2f} days"
)

delivery_status = (
    df["Delivery Status"]
    .value_counts()
)

print("\nDelivery status:")
print(delivery_status)

delivery_status.to_csv(
    OUTPUT_DIR / "delivery_status.csv"
)


# ---------------------------------------------------------
# 6. SHIPPING ANALYSIS
# ---------------------------------------------------------

print("\n[6/8] Shipping analysis")

shipping_mode = (
    df.groupby("Shipping Mode")
    .agg(
        Orders=("Order Id", "count"),
        Average_Delay=("Shipping Delay", "mean"),
        Late_Rate=("Is Late", "mean")
    )
    .sort_values("Orders", ascending=False)
)

shipping_mode["Late_Rate"] = (
    shipping_mode["Late_Rate"] * 100
)

print("\nShipping mode performance:")
print(shipping_mode)

shipping_mode.to_csv(
    OUTPUT_DIR / "shipping_mode_analysis.csv"
)


# ---------------------------------------------------------
# 7. TIME / DEMAND ANALYSIS
# ---------------------------------------------------------

print("\n[7/8] Time-based demand analysis")

monthly_sales = (
    df.groupby(
        ["Order Year", "Order Month"]
    )["Sales"]
    .sum()
    .reset_index()
)

monthly_sales["Period"] = (
    monthly_sales["Order Year"].astype(str)
    + "-"
    + monthly_sales["Order Month"].astype(str).str.zfill(2)
)

print("\nMonthly sales:")
print(monthly_sales.head(20))

monthly_sales.to_csv(
    OUTPUT_DIR / "monthly_sales.csv",
    index=False
)


# ---------------------------------------------------------
# 8. TOP PRODUCTS
# ---------------------------------------------------------

print("\n[8/8] Product performance analysis")

top_products = (
    df.groupby("Product Name")
    .agg(
        Sales=("Sales", "sum"),
        Quantity=("Order Item Quantity", "sum"),
        Orders=("Order Id", "count"),
        Profit=("Order Profit Per Order", "sum")
    )
    .sort_values("Sales", ascending=False)
)

print("\nTop 10 products by sales:")
print(top_products.head(10))

top_products.head(50).to_csv(
    OUTPUT_DIR / "top_products.csv"
)


# =========================================================
# CHARTS
# =========================================================

print("\nCreating charts...")


# ---------------------------------------------------------
# Chart 1 - Sales by Market
# ---------------------------------------------------------

plt.figure(figsize=(10, 6))

sales_by_market.plot(
    kind="bar"
)

plt.title("Sales by Market")
plt.xlabel("Market")
plt.ylabel("Sales")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "sales_by_market.png",
    dpi=150
)

plt.close()


# ---------------------------------------------------------
# Chart 2 - Top 10 Categories
# ---------------------------------------------------------

plt.figure(figsize=(10, 6))

category_sales.head(10).sort_values().plot(
    kind="barh"
)

plt.title("Top 10 Product Categories by Sales")
plt.xlabel("Sales")
plt.ylabel("Category")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "top_categories.png",
    dpi=150
)

plt.close()


# ---------------------------------------------------------
# Chart 3 - Delivery Status
# ---------------------------------------------------------

plt.figure(figsize=(8, 6))

delivery_status.plot(
    kind="bar"
)

plt.title("Delivery Status Distribution")
plt.xlabel("Delivery Status")
plt.ylabel("Number of Records")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "delivery_status.png",
    dpi=150
)

plt.close()


# ---------------------------------------------------------
# Chart 4 - Monthly Sales
# ---------------------------------------------------------

plt.figure(figsize=(12, 6))

plt.plot(
    monthly_sales["Period"],
    monthly_sales["Sales"]
)

plt.title("Monthly Sales Trend")
plt.xlabel("Period")
plt.ylabel("Sales")

plt.xticks(
    rotation=45,
    ha="right"
)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "monthly_sales.png",
    dpi=150
)

plt.close()


# ---------------------------------------------------------
# Chart 5 - Shipping Mode Orders
# ---------------------------------------------------------

plt.figure(figsize=(9, 6))

shipping_mode["Orders"].plot(
    kind="bar"
)

plt.title("Orders by Shipping Mode")
plt.xlabel("Shipping Mode")
plt.ylabel("Orders")

plt.xticks(rotation=30)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "shipping_modes.png",
    dpi=150
)

plt.close()


# =========================================================
# FINAL SUMMARY
# =========================================================

print("\n" + "=" * 60)
print("EDA COMPLETE")
print("=" * 60)

print(f"\nTotal records analyzed: {len(df):,}")
print(f"Total sales: ₹{total_sales:,.2f}")
print(f"Late delivery rate: {late_percentage:.2f}%")
print(
    f"Average shipping delay: "
    f"{average_shipping_delay:.2f} days"
)

print("\nOutput files saved to:")
print(OUTPUT_DIR.resolve())

print("\nGenerated files:")

for file in sorted(OUTPUT_DIR.iterdir()):
    print(f"  ✓ {file.name}")

print("\nReady for machine learning.")
import pandas as pd
import joblib
from pathlib import Path


# ---------------------------------------------------------
# IntelliSupply Dashboard Utilities
# ---------------------------------------------------------

DATA_PATH = Path("data/processed_supply_chain.csv")
MODEL_PATH = Path("models/delivery_risk_model.pkl")


# EXACT FEATURES USED BY THE TRAINED MODEL
FEATURES = [
    "Days for shipping (real)",
    "Days for shipment (scheduled)",
    "Benefit per order",
    "Sales per customer",
    "Category Name",
    "Customer Segment",
    "Department Name",
    "Market",
    "Order Region",
    "Order Country",
    "Order Item Discount Rate",
    "Order Item Product Price",
    "Order Item Profit Ratio",
    "Order Item Quantity",
    "Sales",
    "Order Item Total",
    "Product Name",
    "Product Price",
    "Shipping Mode",
    "Order Year",
    "Order Month",
    "Order DayOfWeek"
]


def load_processed_data():
    """Load the cleaned supply-chain dataset."""

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Processed dataset not found: {DATA_PATH}"
        )

    return pd.read_csv(
        DATA_PATH,
        encoding="latin1"
    )


def load_delivery_model():
    """Load the trained delivery-risk model."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Delivery risk model not found: {MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


def get_delivery_risk_predictions(df):
    """
    Generate delivery-risk predictions.

    Uses the exact same 22 features
    used during model training.
    """

    model = load_delivery_model()

    # Make sure every required feature exists
    missing_features = [
        column
        for column in FEATURES
        if column not in df.columns
    ]

    if missing_features:
        raise ValueError(
            f"Missing required features: {missing_features}"
        )

    # Select features in EXACT training order
    X = df[FEATURES].copy()

    # Generate predictions
    predictions = model.predict(X)

    result = df.copy()

    result["Predicted_Delivery_Risk"] = predictions

    result["Delivery_Risk_Label"] = (
        result["Predicted_Delivery_Risk"]
        .map({
            0: "Low Risk",
            1: "High Risk"
        })
    )

    return result


def get_delivery_risk_summary(df):
    """Return delivery-risk summary statistics."""

    total_records = len(df)

    high_risk = int(
        (df["Predicted_Delivery_Risk"] == 1).sum()
    )

    low_risk = int(
        (df["Predicted_Delivery_Risk"] == 0).sum()
    )

    high_risk_percentage = (
        high_risk / total_records * 100
        if total_records > 0
        else 0
    )

    low_risk_percentage = (
        low_risk / total_records * 100
        if total_records > 0
        else 0
    )

    return {
        "total_records": total_records,
        "high_risk": high_risk,
        "low_risk": low_risk,
        "high_risk_percentage": high_risk_percentage,
        "low_risk_percentage": low_risk_percentage
    }


def get_sales_summary(df):
    """Return basic sales KPIs."""

    total_sales = df["Sales"].sum()

    average_sales = df["Sales"].mean()

    median_sales = df["Sales"].median()

    return {
        "total_sales": total_sales,
        "average_sales": average_sales,
        "median_sales": median_sales
    }


def get_late_delivery_summary(df):
    """Return actual delivery performance statistics."""

    total_records = len(df)

    late_records = int(
        df["Is Late"].sum()
    )

    late_percentage = (
        late_records / total_records * 100
        if total_records > 0
        else 0
    )

    average_shipping_delay = (
        df["Shipping Delay"].mean()
    )

    return {
        "late_records": late_records,
        "total_records": total_records,
        "late_percentage": late_percentage,
        "average_shipping_delay": average_shipping_delay
    }


# ---------------------------------------------------------
# TEST DASHBOARD UTILITIES
# ---------------------------------------------------------

if __name__ == "__main__":

    print("=" * 60)
    print("IntelliSupply Dashboard Utilities")
    print("=" * 60)

    # Load data
    print("\nLoading processed dataset...")

    data = load_processed_data()

    print(
        f"Loaded {len(data):,} records."
    )

    # Load model
    print("\nLoading delivery risk model...")

    model = load_delivery_model()

    print(
        "Delivery risk model loaded successfully."
    )

    # Generate predictions
    print(
        "\nGenerating delivery-risk predictions..."
    )

    predicted_data = (
        get_delivery_risk_predictions(data)
    )

    print(
        "Predictions generated successfully."
    )

    # Risk summary
    risk_summary = (
        get_delivery_risk_summary(
            predicted_data
        )
    )

    print("\nDelivery Risk Summary")
    print("-" * 40)

    print(
        f"Total records: "
        f"{risk_summary['total_records']:,}"
    )

    print(
        f"High risk: "
        f"{risk_summary['high_risk']:,}"
    )

    print(
        f"Low risk: "
        f"{risk_summary['low_risk']:,}"
    )

    print(
        f"High-risk percentage: "
        f"{risk_summary['high_risk_percentage']:.2f}%"
    )

    print(
        f"Low-risk percentage: "
        f"{risk_summary['low_risk_percentage']:.2f}%"
    )

    # Sales summary
    sales_summary = (
        get_sales_summary(data)
    )

    print("\nSales Summary")
    print("-" * 40)

    print(
        f"Total sales: "
        f"₹{sales_summary['total_sales']:,.2f}"
    )

    print(
        f"Average sales: "
        f"₹{sales_summary['average_sales']:,.2f}"
    )

    print(
        f"Median sales: "
        f"₹{sales_summary['median_sales']:,.2f}"
    )

    # Actual delivery summary
    delivery_summary = (
        get_late_delivery_summary(data)
    )

    print("\nActual Delivery Performance")
    print("-" * 40)

    print(
        f"Late records: "
        f"{delivery_summary['late_records']:,}"
    )

    print(
        f"Late percentage: "
        f"{delivery_summary['late_percentage']:.2f}%"
    )

    print(
        f"Average shipping delay: "
        f"{delivery_summary['average_shipping_delay']:.2f} days"
    )

    print("\n" + "=" * 60)
    print("DASHBOARD UTILITIES READY")
    print("=" * 60)
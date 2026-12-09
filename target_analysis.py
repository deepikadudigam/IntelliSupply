import pandas as pd

DATA_PATH = "data/processed_supply_chain.csv"

df = pd.read_csv(DATA_PATH)


# 1. Target Distribution
print("\n========== TARGET DISTRIBUTION ==========")

print(
    df["Late_delivery_risk"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)


# 2. Late Risk by Shipping Mode
print("\n========== LATE RISK BY SHIPPING MODE ==========")

shipping_analysis = df.groupby("Shipping Mode").agg(
    Total_Records=("Late_delivery_risk", "count"),
    Late_Risk_Percentage=("Late_delivery_risk", "mean")
)

shipping_analysis["Late_Risk_Percentage"] *= 100

print(shipping_analysis.round(2))


# 3. Late Risk by Scheduled Shipping Days
print("\n========== LATE RISK BY SCHEDULED SHIPPING DAYS ==========")

scheduled_analysis = df.groupby(
    "Days for shipment (scheduled)"
).agg(
    Total_Records=("Late_delivery_risk", "count"),
    Late_Risk_Percentage=("Late_delivery_risk", "mean")
)

scheduled_analysis["Late_Risk_Percentage"] *= 100

print(scheduled_analysis.round(2))


# 4. Target vs Actual Late Delivery
print("\n========== TARGET VS ACTUAL LATE DELIVERY ==========")

if "Is Late" in df.columns:

    comparison = pd.DataFrame({
        "Late_delivery_risk": pd.to_numeric(
            df["Late_delivery_risk"], errors="coerce"
        ),
        "Is Late": pd.to_numeric(
            df["Is Late"], errors="coerce"
        )
    })

    comparison = comparison.dropna()

    print("\nCorrelation:")
    print(comparison.corr().round(3))

    print("\nTarget and actual late delivery percentages:")

    print(comparison.mean().mul(100).round(2))


    # 5. Target Label Agreement
    agreement = (
        comparison["Late_delivery_risk"]
        == comparison["Is Late"]
    ).mean() * 100

    print("\n========== TARGET LABEL AGREEMENT ==========")

    print("Matching records:", round(agreement, 2), "%")

    print("\nConfusion Table:")

    print(
        pd.crosstab(
            comparison["Late_delivery_risk"],
            comparison["Is Late"],
            rownames=["Risk Label"],
            colnames=["Actual Late"]
        )
    )

else:
    print("'Is Late' column not found.")


print("\n========== ANALYSIS COMPLETED ==========")
print("\n========== SHIPPING MODE vs SCHEDULED SHIPPING DAYS ==========")

cross_table = pd.crosstab(
    df["Shipping Mode"],
    df["Days for shipment (scheduled)"]
)

print("\nCross-tabulation:")
print(cross_table)

print("\nUnique scheduled days for each shipping mode:")
print(df.groupby("Shipping Mode")["Days for shipment (scheduled)"].nunique())

print("\nUnique shipping modes for each scheduled day:")
print(df.groupby("Days for shipment (scheduled)")["Shipping Mode"].nunique())

print("\n========== VERIFICATION ==========")

if (
    df.groupby("Shipping Mode")["Days for shipment (scheduled)"].nunique().max() == 1
    and
    df.groupby("Days for shipment (scheduled)")["Shipping Mode"].nunique().max() == 1
):
    print("Each shipping mode corresponds to exactly one scheduled shipping duration.")
else:
    print("There are multiple relationships between shipping modes and scheduled durations.")
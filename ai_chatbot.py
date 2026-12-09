import pandas as pd


# =========================================================
# INTELLISUPPLY AI ANALYST
# =========================================================

def answer_question(question, df, prediction_df=None):

    question = question.lower().strip()

    # -----------------------------------------------------
    # ABOUT INTELLISUPPLY
    # -----------------------------------------------------

    about_words = [
        "what is intellisupply",
        "what is intelli supply",
        "tell me about intellisupply",
        "about intellisupply",
        "what does intellisupply do",
        "explain intellisupply",
        "project about",
    ]

    if any(word in question for word in about_words):

        return (
            "IntelliSupply is an AI-powered supply-chain intelligence "
            "and decision-support platform. It combines data analytics, "
            "delivery-risk prediction, demand forecasting and operational "
            "insights through an interactive dashboard. The platform helps "
            "analyze historical supply-chain data and identify important "
            "business and delivery patterns."
        )

    # -----------------------------------------------------
    # HELP
    # -----------------------------------------------------

    if (
        "what can you do" in question
        or "what can i ask" in question
        or "help me" in question
        or question in ["help", "options"]
    ):

        return (
            "You can ask me about:\n\n"
            "• Sales and revenue\n"
            "• Delivery risk\n"
            "• High-risk orders\n"
            "• Products and demand\n"
            "• Markets\n"
            "• Shipping modes\n"
            "• Inventory patterns\n"
            "• Demand forecasting\n"
            "• Business performance\n"
            "• IntelliSupply project information"
        )

    # -----------------------------------------------------
    # TOTAL SALES / REVENUE
    # -----------------------------------------------------

    sales_words = [
        "total sales",
        "overall sales",
        "sales amount",
        "total revenue",
        "overall revenue",
        "how much revenue",
        "how much sales",
        "revenue generated",
        "sales generated",
        "revenue earned",
        "money made",
        "money generated",
        "how much money did we make",
        "overall earnings",
        "total earnings",
        "how much did we make",
        "how much did we earn",
        "what did we make",
        "what did we earn",
        "sales performance",
    ]

    if any(word in question for word in sales_words):

        total_sales = df["Sales"].sum()
        average_sales = df["Sales"].mean()
        total_orders = df["Order Id"].nunique()

        return (
            "📊 Sales Insight\n\n"
            f"• Total recorded sales: ₹{total_sales:,.2f}\n"
            f"• Average transaction value: ₹{average_sales:,.2f}\n"
            f"• Unique orders: {total_orders:,}\n\n"
            "This provides a high-level view of the overall "
            "commercial performance captured in the dataset."
        )

    # -----------------------------------------------------
    # AVERAGE SALES
    # -----------------------------------------------------

    if (
        "average sales" in question
        or "average revenue" in question
        or "average transaction" in question
        or "average order value" in question
    ):

        average_sales = df["Sales"].mean()

        return (
            f"The average recorded sales value per transaction "
            f"is ₹{average_sales:,.2f}."
        )

    # -----------------------------------------------------
    # LATE DELIVERY
    # -----------------------------------------------------

    late_words = [
        "late delivery",
        "late deliveries",
        "late rate",
        "delivery delay",
        "delivery delays",
        "how many deliveries are late",
        "how many orders are late",
        "what percentage of orders are late",
        "what percent of orders are late",
        "percentage of late orders",
        "rate of late orders",
        "how often are orders late",
        "how often do deliveries get delayed",
    ]

    if any(word in question for word in late_words):

        late_rate = df["Is Late"].mean() * 100
        late_orders = int(df["Is Late"].sum())

        return (
            f"The historical late-delivery rate is "
            f"{late_rate:.2f}%, representing approximately "
            f"{late_orders:,} late records."
        )

    # -----------------------------------------------------
    # PRODUCTS COUNT
    # -----------------------------------------------------

    if (
        "how many products" in question
        or "number of products" in question
        or "unique products" in question
        or "product count" in question
    ):

        products = df["Product Name"].nunique()

        return (
            f"IntelliSupply currently contains "
            f"{products:,} unique products."
        )

    # -----------------------------------------------------
    # ORDER COUNT
    # -----------------------------------------------------

    if (
        "how many orders" in question
        or "number of orders" in question
        or "total orders" in question
        or "unique orders" in question
    ):

        orders = df["Order Id"].nunique()

        return (
            f"The dataset contains {orders:,} unique orders."
        )

    # -----------------------------------------------------
    # HIGHEST SALES MARKET
    # -----------------------------------------------------

    market_words = [
        "highest sales market",
        "top market",
        "best market",
        "highest performing market",
        "market with highest sales",
        "which market performs best",
        "best performing market",
        "top performing market",
        "which market is best",
        "which market leads",
        "leading market",
        "strongest market",
    ]

    if any(word in question for word in market_words):

        market_sales = (
            df.groupby("Market")["Sales"]
            .sum()
            .sort_values(ascending=False)
        )

        market = market_sales.index[0]
        sales = market_sales.iloc[0]

        return (
            f"{market} has the highest recorded sales, "
            f"with approximately ₹{sales:,.2f}."
        )

    # -----------------------------------------------------
    # MARKET SUMMARY
    # -----------------------------------------------------

    if (
        "market performance" in question
        or "sales by market" in question
        or "markets" in question
        or "market summary" in question
    ):

        market_sales = (
            df.groupby("Market")["Sales"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
        )

        result = "Top markets by recorded sales:\n\n"

        for i, (market, sales) in enumerate(
            market_sales.items(), 1
        ):
            result += (
                f"{i}. {market} — "
                f"₹{sales:,.2f}\n"
            )

        return result

    # -----------------------------------------------------
    # SHIPPING MODE RISK
    # -----------------------------------------------------

    shipping_words = [
        "shipping mode risk",
        "shipping mode",
        "highest shipping risk",
        "highest risk shipping",
        "risky shipping mode",
    ]

    if any(word in question for word in shipping_words):

        shipping_risk = (
            df.groupby("Shipping Mode")["Is Late"]
            .mean()
            .sort_values(ascending=False)
        )

        mode = shipping_risk.index[0]
        rate = shipping_risk.iloc[0] * 100

        return (
            f"{mode} has the highest historical "
            f"late-delivery rate at {rate:.2f}%."
        )

    # -----------------------------------------------------
    # HIGH-RISK AI PREDICTIONS
    # -----------------------------------------------------

    high_risk_words = [
        "high risk",
        "high-risk",
        "predicted risk",
        "ai risk",
        "delivery risk",
        "risk prediction",
    ]

    if any(word in question for word in high_risk_words):

        if (
            prediction_df is not None
            and "Predicted_Delivery_Risk" in prediction_df.columns
        ):

            high_risk = int(
                (
                    prediction_df["Predicted_Delivery_Risk"] == 1
                ).sum()
            )

            total_records = len(prediction_df)

            risk_percentage = (
                high_risk / total_records * 100
                if total_records > 0
                else 0
            )

            return (
                f"The AI delivery-risk model identifies "
                f"{high_risk:,} records as high risk, "
                f"which is approximately "
                f"{risk_percentage:.2f}% of the dataset."
            )

        return (
            "The delivery-risk prediction data is "
            "currently unavailable."
        )

    # -----------------------------------------------------
    # TOP PRODUCTS
    # -----------------------------------------------------

    product_words = [
        "top products",
        "best selling products",
        "highest selling products",
        "top selling products",
        "best products",
        "top demand products",
        "best performing products",
        "best selling items",
        "top selling items",
        "most popular products",
        "which products sell the most",
        "which products perform best",
    ]

    if any(word in question for word in product_words):

        top_products = (
            df.groupby("Product Name")["Sales"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
        )

        result = "Top 5 products by recorded sales:\n\n"

        for i, (product, sales) in enumerate(
            top_products.items(), 1
        ):

            result += (
                f"{i}. {product} — "
                f"₹{sales:,.2f}\n"
            )

        return result

    # -----------------------------------------------------
    # INVENTORY / QUANTITY
    # -----------------------------------------------------

    if (
        "inventory" in question
        or "units sold" in question
        or "total units" in question
        or "quantity" in question
    ):

        if "Order Item Quantity" in df.columns:

            total_units = pd.to_numeric(
                df["Order Item Quantity"],
                errors="coerce"
            ).sum()

            return (
                f"The dataset contains approximately "
                f"{total_units:,.0f} recorded units."
            )

    # -----------------------------------------------------
    # DEMAND FORECAST
    # -----------------------------------------------------

    if (
        "demand forecast" in question
        or "forecast demand" in question
        or "future demand" in question
        or "next 30 days" in question
    ):

        return (
            "IntelliSupply generates a 30-day demand forecast "
            "using historical daily sales, lag features and "
            "rolling demand patterns through a Random Forest "
            "regression model. Open the Demand Forecast module "
            "to view the detailed forecast values."
        )

    # -----------------------------------------------------
    # AI MODEL
    # -----------------------------------------------------

    if (
        "which model" in question
        or "what model" in question
        or "machine learning model" in question
        or "ml model" in question
        or "model used" in question
    ):

        return (
            "IntelliSupply uses a Random Forest model for "
            "delivery-risk prediction. A Random Forest "
            "regression model is also used for the current "
            "30-day demand forecasting module."
        )

    # -----------------------------------------------------
    # BUSINESS PERFORMANCE INSIGHT
    # -----------------------------------------------------

    if (
        "business summary" in question
        or "overall performance" in question
        or "business performance" in question
        or "supply chain summary" in question
        or "overall summary" in question
        or "give me a summary" in question
        or "how is the business performing" in question
        or "how is our business performing" in question
        or "how are we performing" in question
        or "overall business" in question
    ):

        total_sales = df["Sales"].sum()
        average_sales = df["Sales"].mean()
        late_rate = df["Is Late"].mean() * 100
        late_orders = int(df["Is Late"].sum())
        products = df["Product Name"].nunique()
        orders = df["Order Id"].nunique()

        if "Order Item Quantity" in df.columns:
            total_units = pd.to_numeric(
                df["Order Item Quantity"],
                errors="coerce"
            ).sum()
        else:
            total_units = 0

        return (
            "📈 Business Performance Insight\n\n"
            f"💰 Total recorded sales: "
            f"₹{total_sales:,.2f}\n"
            f"📊 Average transaction value: "
            f"₹{average_sales:,.2f}\n"
            f"📦 Unique products: "
            f"{products:,}\n"
            f"🧾 Unique orders: "
            f"{orders:,}\n"
            f"🚚 Late-delivery rate: "
            f"{late_rate:.2f}%\n"
            f"⚠️ Late records: "
            f"{late_orders:,}\n"
            f"📦 Recorded units: "
            f"{total_units:,.0f}\n\n"
            "💡 Overall Insight:\n"
            "The dataset shows strong commercial activity "
            "across a large product and order base. However, "
            "the historical late-delivery rate indicates that "
            "delivery performance is an important operational "
            "area to monitor.\n\n"
            "You can explore the Delivery Risk, Demand Forecast "
            "and Business Analytics modules for deeper insights."
        )

    # -----------------------------------------------------
    # DEFAULT RESPONSE
    # -----------------------------------------------------

    return (
        "I can analyze IntelliSupply data related to "
        "sales, revenue, delivery risk, products, markets, "
        "shipping modes, inventory, demand forecasting and "
        "business performance.\n\n"
        "Try asking something like:\n"
        "• What are the total sales?\n"
        "• Which market has the highest sales?\n"
        "• What is the late delivery rate?\n"
        "• Which shipping mode has the highest risk?\n"
        "• What are the top products?\n"
        "• Give me a business summary."
    )
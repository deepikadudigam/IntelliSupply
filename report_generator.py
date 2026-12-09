from io import BytesIO
from datetime import datetime
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)


def generate_supply_chain_report(
    total_sales,
    product_count,
    total_records,
    late_percentage,
    predicted_high_risk,
    average_delay,
    df,
):
    """
    Generate a downloadable IntelliSupply PDF report.
    """

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=26,
        leading=32,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#1e3a8a"),
        spaceAfter=12,
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=13,
        leading=18,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#475569"),
        spaceAfter=20,
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=17,
        leading=22,
        textColor=colors.HexColor("#1e3a8a"),
        spaceBefore=12,
        spaceAfter=10,
    )

    body_style = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#334155"),
        spaceAfter=8,
    )

    story = []

    # =====================================================
    # COVER PAGE
    # =====================================================

    story.append(Spacer(1, 35 * mm))

    story.append(
        Paragraph(
            "📦 IntelliSupply",
            title_style,
        )
    )

    story.append(
        Paragraph(
            "AI-Powered Supply Chain Intelligence<br/>"
            "& Delivery Risk Prediction",
            subtitle_style,
        )
    )

    story.append(Spacer(1, 15 * mm))

    story.append(
        Paragraph(
            "SUPPLY CHAIN INTELLIGENCE REPORT",
            ParagraphStyle(
                "CoverLabel",
                parent=styles["Heading3"],
                alignment=TA_CENTER,
                fontSize=12,
                textColor=colors.HexColor("#2563eb"),
                spaceAfter=15,
            ),
        )
    )

    story.append(
        Paragraph(
            f"Generated on {datetime.now().strftime('%d %B %Y, %H:%M')}",
            subtitle_style,
        )
    )

    story.append(Spacer(1, 60 * mm))

    story.append(
        Paragraph(
            "Intelligent analytics • Predictive insights • Decision support",
            subtitle_style,
        )
    )

    story.append(PageBreak())

    # =====================================================
    # EXECUTIVE SUMMARY
    # =====================================================

    story.append(
        Paragraph(
            "1. Executive Summary",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            "IntelliSupply provides an integrated analytical view of "
            "supply-chain performance, demand patterns and delivery risk. "
            "This report summarizes the key metrics and analytical outputs "
            "generated from the processed supply-chain dataset.",
            body_style,
        )
    )

    summary_data = [
        ["Metric", "Value"],
        ["Total Sales", f"₹{total_sales:,.2f}"],
        ["Records Analyzed", f"{total_records:,}"],
        ["Products", f"{product_count:,}"],
        ["Historical Late Delivery Rate", f"{late_percentage:.2f}%"],
        ["AI-Predicted High-Risk Rate", f"{predicted_high_risk:.2f}%"],
        ["Average Shipping Delay", f"{average_delay:.2f} days"],
    ]

    summary_table = Table(
        summary_data,
        colWidths=[95 * mm, 65 * mm],
    )

    summary_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#1e3a8a"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "FONTNAME",
                    (0, 1),
                    (0, -1),
                    "Helvetica-Bold",
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#cbd5e1"),
                ),
                (
                    "BACKGROUND",
                    (0, 1),
                    (-1, -1),
                    colors.HexColor("#f8fafc"),
                ),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#f8fafc"),
                    ],
                ),
                (
                    "PADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
            ]
        )
    )

    story.append(summary_table)

    story.append(PageBreak())

    # =====================================================
    # DATA OVERVIEW
    # =====================================================

    story.append(
        Paragraph(
            "2. Data Overview",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            "The report is generated from the processed IntelliSupply "
            "supply-chain dataset. Data preprocessing and feature "
            "engineering were performed before analytical and predictive "
            "processing.",
            body_style,
        )
    )

    data_overview = [
        ["Data Attribute", "Value"],
        ["Records", f"{len(df):,}"],
        ["Columns", f"{len(df.columns):,}"],
        ["Unique Products", f"{df['Product Name'].nunique():,}"]
        if "Product Name" in df.columns
        else ["Unique Products", "N/A"],
        ["Missing Values", f"{int(df.isna().sum().sum()):,}"],
    ]

    data_table = Table(
        data_overview,
        colWidths=[95 * mm, 65 * mm],
    )

    data_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#2563eb"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#cbd5e1"),
                ),
                (
                    "PADDING",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
            ]
        )
    )

    story.append(data_table)

    story.append(Spacer(1, 12))

    story.append(
        Paragraph(
            "The processed dataset contains the analytical fields used "
            "for business analysis, demand intelligence and delivery-risk "
            "prediction.",
            body_style,
        )
    )
    # =====================================================
    # BUSINESS PERFORMANCE
    # =====================================================

    story.append(PageBreak())

    story.append(
        Paragraph(
            "3. Business Performance",
            heading_style,
        )
    )

    story.append(
    Paragraph(
        """
        This section summarizes sales performance across markets,
        product categories and individual products to provide
        a business-level view of supply-chain activity.
        """,
        body_style,
    )
)
        

    # -----------------------------------------------------
    # MARKET PERFORMANCE
    # -----------------------------------------------------

    if "Market" in df.columns:

        market_analysis = (
            df.groupby("Market")
            .agg(
                Sales=("Sales", "sum"),
                Orders=("Order Id", "count"),
                Quantity=("Order Item Quantity", "sum"),
            )
            .sort_values("Sales", ascending=False)
        )

        story.append(
            Paragraph(
                "Market Performance",
                ParagraphStyle(
                    "SubHeading",
                    parent=heading_style,
                    fontSize=13,
                    textColor=colors.HexColor("#2563eb"),
                ),
            )
        )

        market_data = [
            ["Market", "Sales", "Orders", "Quantity"]
        ]

        for market, row in market_analysis.iterrows():
            market_data.append(
                [
                    str(market),
                    f"₹{row['Sales']:,.0f}",
                    f"{int(row['Orders']):,}",
                    f"{int(row['Quantity']):,}",
                ]
            )

        market_table = Table(
            market_data,
            colWidths=[45 * mm, 45 * mm, 35 * mm, 35 * mm],
        )

        market_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#2563eb"),
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        colors.white,
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, 0),
                        "Helvetica-Bold",
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.HexColor("#cbd5e1"),
                    ),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [
                            colors.white,
                            colors.HexColor("#f8fafc"),
                        ],
                    ),
                    (
                        "PADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                ]
            )
        )

        story.append(market_table)
        story.append(Spacer(1, 12))

    # -----------------------------------------------------
    # TOP CATEGORIES
    # -----------------------------------------------------

    if "Category Name" in df.columns:

        category_analysis = (
            df.groupby("Category Name")["Sales"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

        story.append(
            Paragraph(
                "Top 10 Sales Categories",
                ParagraphStyle(
                    "SubHeading2",
                    parent=heading_style,
                    fontSize=13,
                    textColor=colors.HexColor("#2563eb"),
                ),
            )
        )

        category_data = [
            ["Rank", "Category", "Sales"]
        ]

        for rank, (category, sales) in enumerate(
            category_analysis.items(),
            start=1,
        ):
            category_data.append(
                [
                    str(rank),
                    str(category),
                    f"₹{sales:,.0f}",
                ]
            )

        category_table = Table(
            category_data,
            colWidths=[20 * mm, 90 * mm, 50 * mm],
        )

        category_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#1e3a8a"),
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        colors.white,
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, 0),
                        "Helvetica-Bold",
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.HexColor("#cbd5e1"),
                    ),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [
                            colors.white,
                            colors.HexColor("#f8fafc"),
                        ],
                    ),
                    (
                        "PADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                ]
            )
        )

        story.append(category_table)

    # -----------------------------------------------------
    # TOP PRODUCTS
    # -----------------------------------------------------

    if "Product Name" in df.columns:

        product_analysis = (
            df.groupby("Product Name")["Sales"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

        story.append(Spacer(1, 15))

        story.append(
            Paragraph(
                "Top 10 Products by Sales",
                ParagraphStyle(
                    "SubHeading3",
                    parent=heading_style,
                    fontSize=13,
                    textColor=colors.HexColor("#2563eb"),
                ),
            )
        )

        product_data = [
            ["Rank", "Product", "Sales"]
        ]

        for rank, (product, sales) in enumerate(
            product_analysis.items(),
            start=1,
        ):
            product_data.append(
                [
                    str(rank),
                    str(product)[:55],
                    f"₹{sales:,.0f}",
                ]
            )

        product_table = Table(
            product_data,
            colWidths=[20 * mm, 90 * mm, 50 * mm],
        )

        product_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#2563eb"),
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        colors.white,
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, 0),
                        "Helvetica-Bold",
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.HexColor("#cbd5e1"),
                    ),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [
                            colors.white,
                            colors.HexColor("#f8fafc"),
                        ],
                    ),
                    (
                        "PADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                ]
            )
        )

        story.append(product_table)
    # =====================================================
    # DEMAND INTELLIGENCE
    # =====================================================

    story.append(PageBreak())

    story.append(
        Paragraph(
            "4. Demand Intelligence",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            """
            Demand intelligence combines historical sales patterns
            with a 30-day machine-learning forecast to provide
            visibility into expected future demand.
            """,
            body_style,
        )
    )

    # -----------------------------------------------------
    # PREPARE DAILY DEMAND
    # -----------------------------------------------------

    if "order date (DateOrders)" in df.columns and "Sales" in df.columns:

        demand_df = df.copy()

        demand_df["order date (DateOrders)"] = pd.to_datetime(
            demand_df["order date (DateOrders)"],
            errors="coerce",
        )

        demand_df["Sales"] = pd.to_numeric(
            demand_df["Sales"],
            errors="coerce",
        )

        demand_df = demand_df.dropna(
            subset=["order date (DateOrders)", "Sales"]
        )

        daily_sales = (
            demand_df
            .groupby(
                demand_df["order date (DateOrders)"].dt.floor("D")
            )["Sales"]
            .sum()
            .sort_index()
        )

        # Fill missing dates
        full_dates = pd.date_range(
            start=daily_sales.index.min(),
            end=daily_sales.index.max(),
            freq="D",
        )

        daily_sales = daily_sales.reindex(
            full_dates,
            fill_value=0,
        )

        daily_sales.index.name = "Date"

        # -------------------------------------------------
        # CREATE FORECAST FEATURES
        # -------------------------------------------------

        model_df = pd.DataFrame({
            "Sales": daily_sales
        })

        model_df["DayOfWeek"] = model_df.index.dayofweek
        model_df["DayOfMonth"] = model_df.index.day
        model_df["Month"] = model_df.index.month
        model_df["Year"] = model_df.index.year

        model_df["Lag_1"] = model_df["Sales"].shift(1)
        model_df["Lag_7"] = model_df["Sales"].shift(7)
        model_df["Lag_14"] = model_df["Sales"].shift(14)
        model_df["Lag_30"] = model_df["Sales"].shift(30)

        model_df["Rolling_7"] = (
            model_df["Sales"]
            .shift(1)
            .rolling(7)
            .mean()
        )

        model_df["Rolling_30"] = (
            model_df["Sales"]
            .shift(1)
            .rolling(30)
            .mean()
        )

        model_df = model_df.dropna()

        feature_columns = [
            "DayOfWeek",
            "DayOfMonth",
            "Month",
            "Year",
            "Lag_1",
            "Lag_7",
            "Lag_14",
            "Lag_30",
            "Rolling_7",
            "Rolling_30",
        ]

        X = model_df[feature_columns]
        y = model_df["Sales"]

        # -------------------------------------------------
        # TRAIN FORECAST MODEL
        # -------------------------------------------------

        forecast_model = RandomForestRegressor(
            n_estimators=200,
            random_state=42,
            n_jobs=-1,
            max_depth=12,
        )

        forecast_model.fit(X, y)

        # -------------------------------------------------
        # GENERATE NEXT 30 DAYS
        # -------------------------------------------------

        forecast_days = 30

        history = daily_sales.copy()

        future_dates = pd.date_range(
            start=history.index.max() + pd.Timedelta(days=1),
            periods=forecast_days,
            freq="D",
        )

        predictions = []

        for future_date in future_dates:

            lag_1 = history.iloc[-1]
            lag_7 = history.iloc[-7]
            lag_14 = history.iloc[-14]
            lag_30 = history.iloc[-30]

            rolling_7 = history.iloc[-7:].mean()
            rolling_30 = history.iloc[-30:].mean()

            future_features = pd.DataFrame(
                [{
                    "DayOfWeek": future_date.dayofweek,
                    "DayOfMonth": future_date.day,
                    "Month": future_date.month,
                    "Year": future_date.year,
                    "Lag_1": lag_1,
                    "Lag_7": lag_7,
                    "Lag_14": lag_14,
                    "Lag_30": lag_30,
                    "Rolling_7": rolling_7,
                    "Rolling_30": rolling_30,
                }]
            )

            prediction = forecast_model.predict(
                future_features
            )[0]

            prediction = max(0, prediction)

            predictions.append(prediction)

            history.loc[future_date] = prediction

        forecast_df = pd.DataFrame({
            "Date": future_dates,
            "Forecasted Demand": predictions,
        })

        # -------------------------------------------------
        # FORECAST SUMMARY
        # -------------------------------------------------

        avg_forecast = forecast_df[
            "Forecasted Demand"
        ].mean()

        peak_forecast = forecast_df[
            "Forecasted Demand"
        ].max()

        total_forecast = forecast_df[
            "Forecasted Demand"
        ].sum()

        story.append(
            Paragraph(
                "30-Day Forecast Summary",
                ParagraphStyle(
                    "DemandSubHeading",
                    parent=heading_style,
                    fontSize=13,
                    textColor=colors.HexColor("#2563eb"),
                ),
            )
        )

        forecast_summary_data = [
            ["Forecast Metric", "Value"],
            [
                "Forecast Horizon",
                "30 Days",
            ],
            [
                "Average Daily Forecast",
                f"₹{avg_forecast:,.0f}",
            ],
            [
                "Peak Daily Forecast",
                f"₹{peak_forecast:,.0f}",
            ],
            [
                "Total Forecasted Demand",
                f"₹{total_forecast:,.0f}",
            ],
        ]

        forecast_summary_table = Table(
            forecast_summary_data,
            colWidths=[95 * mm, 65 * mm],
        )

        forecast_summary_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#2563eb"),
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        colors.white,
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, 0),
                        "Helvetica-Bold",
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.HexColor("#cbd5e1"),
                    ),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [
                            colors.white,
                            colors.HexColor("#f8fafc"),
                        ],
                    ),
                    (
                        "PADDING",
                        (0, 0),
                        (-1, -1),
                        7,
                    ),
                ]
            )
        )

        story.append(forecast_summary_table)

        story.append(Spacer(1, 15))

        # -------------------------------------------------
        # NEXT 30 DAYS TABLE
        # -------------------------------------------------

        story.append(
            Paragraph(
                "Next 30 Days Demand Forecast",
                ParagraphStyle(
                    "ForecastTableHeading",
                    parent=heading_style,
                    fontSize=13,
                    textColor=colors.HexColor("#2563eb"),
                ),
            )
        )

        forecast_table_data = [
            ["Date", "Forecasted Demand"]
        ]

        for _, row in forecast_df.iterrows():

            forecast_table_data.append(
                [
                    row["Date"].strftime("%Y-%m-%d"),
                    f"₹{row['Forecasted Demand']:,.0f}",
                ]
            )

        forecast_table = Table(
            forecast_table_data,
            colWidths=[70 * mm, 90 * mm],
            repeatRows=1,
        )

        forecast_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#1e3a8a"),
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        colors.white,
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, 0),
                        "Helvetica-Bold",
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.HexColor("#cbd5e1"),
                    ),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [
                            colors.white,
                            colors.HexColor("#f8fafc"),
                        ],
                    ),
                    (
                        "PADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                ]
            )
        )

        story.append(forecast_table)

        story.append(Spacer(1, 12))

        story.append(
            Paragraph(
                """
                <b>Forecasting note:</b> The demand forecast is a
                baseline machine-learning forecast generated from
                historical daily sales, temporal features, lag values
                and rolling demand patterns. Further time-based
                validation is recommended before production deployment.
                """,
                body_style,
            )
        )
    # =====================================================
    # INVENTORY INTELLIGENCE
    # =====================================================
    print(">>> INVENTORY INTELLIGENCE SECTION REACHED <<<")

    story.append(PageBreak())

    story.append(
        Paragraph(
            "5. Inventory Intelligence",
            heading_style,
        )
    )

    story.append(
        Paragraph(
            """
            Inventory intelligence summarizes product demand and
            quantity patterns to support inventory monitoring and
            prioritization of high-demand products.
            """,
            body_style,
        )
    )

    # -----------------------------------------------------
    # INVENTORY SUMMARY
    # -----------------------------------------------------

    total_quantity = 0

    if "Order Item Quantity" in df.columns:
        total_quantity = pd.to_numeric(
            df["Order Item Quantity"],
            errors="coerce",
        ).sum()

    inventory_summary = [
        ["Inventory Metric", "Value"],
        [
            "Total Units / Quantity",
            f"{int(total_quantity):,}",
        ],
        [
            "Unique Products",
            f"{df['Product Name'].nunique():,}"
            if "Product Name" in df.columns
            else "N/A",
        ],
        [
            "Records Analyzed",
            f"{len(df):,}",
        ],
    ]

    inventory_summary_table = Table(
        inventory_summary,
        colWidths=[95 * mm, 65 * mm],
    )

    inventory_summary_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#2563eb"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#cbd5e1"),
                ),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#f8fafc"),
                    ],
                ),
                (
                    "PADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
            ]
        )
    )

    story.append(inventory_summary_table)

    story.append(Spacer(1, 15))

    # -----------------------------------------------------
    # TOP DEMAND PRODUCTS
    # -----------------------------------------------------

    if (
        "Product Name" in df.columns
        and "Order Item Quantity" in df.columns
    ):

        product_demand = (
            df.groupby("Product Name")["Order Item Quantity"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

        story.append(
            Paragraph(
                "Top 10 Products by Demand Quantity",
                ParagraphStyle(
                    "InventorySubHeading",
                    parent=heading_style,
                    fontSize=13,
                    textColor=colors.HexColor("#2563eb"),
                ),
            )
        )

        demand_table_data = [
            ["Rank", "Product", "Quantity"]
        ]

        for rank, (product, quantity) in enumerate(
            product_demand.items(),
            start=1,
        ):
            demand_table_data.append(
                [
                    str(rank),
                    str(product)[:55],
                    f"{int(quantity):,}",
                ]
            )

        demand_table = Table(
            demand_table_data,
            colWidths=[20 * mm, 100 * mm, 40 * mm],
        )

        demand_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#1e3a8a"),
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        colors.white,
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, 0),
                        "Helvetica-Bold",
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.HexColor("#cbd5e1"),
                    ),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [
                            colors.white,
                            colors.HexColor("#f8fafc"),
                        ],
                    ),
                    (
                        "PADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                ]
            )
        )

        story.append(demand_table)

        story.append(Spacer(1, 15))

        # -------------------------------------------------
        # DEMAND CONCENTRATION
        # -------------------------------------------------

        total_product_quantity = pd.to_numeric(
            df["Order Item Quantity"],
            errors="coerce"
        ).sum()

        top_10_quantity = pd.to_numeric(
            product_demand,
            errors="coerce"
        ).sum()

        concentration = (
            (top_10_quantity / total_product_quantity) * 100
            if total_product_quantity > 0
            else 0
        )

        story.append(
            Paragraph(
                "Demand Concentration",
                ParagraphStyle(
                    "ConcentrationHeading",
                    parent=heading_style,
                    fontSize=13,
                    textColor=colors.HexColor("#2563eb"),
                ),
            )
        )

        story.append(
            Paragraph(
                f"""
                The top 10 products account for approximately
                <b>{concentration:.2f}%</b> of the quantity represented
                in the product-level demand analysis. This indicates
                the extent to which demand is concentrated among the
                highest-volume products.
                """,
                body_style,
            )
        )

    # -----------------------------------------------------
    # INVENTORY MANAGEMENT NOTE
    # -----------------------------------------------------

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            """
            <b>Management consideration:</b> High-demand products can
            be prioritized for closer inventory monitoring, replenishment
            planning and demand-risk assessment. These observations are
            analytical indicators and should be considered alongside
            actual inventory availability and operational constraints.
            """,
            body_style,
        )
    )
    # =====================================================
    # BUILD PDF
    # =====================================================

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()
if __name__ == "__main__":
    print("IntelliSupply report generator loaded successfully.")
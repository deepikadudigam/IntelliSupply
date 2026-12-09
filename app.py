import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import textwrap
from sklearn.ensemble import RandomForestRegressor
import plotly.express as px
import plotly.graph_objects as go

from dashboard_utils import (
    load_processed_data,
    get_delivery_risk_predictions,
    get_delivery_risk_summary,
    get_sales_summary,
    get_late_delivery_summary,
)
from report_generator import generate_supply_chain_report
from ai_chatbot import answer_question

# =========================================================
# IntelliSupply - Supply Chain Intelligence Platform
# =========================================================

st.set_page_config(
    page_title="IntelliSupply",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# HTML rendering helper
# =========================================================

_original_st_markdown = st.markdown


def fixed_markdown(body, *args, **kwargs):
    if isinstance(body, str):
        body = textwrap.dedent(body)

        if "<div" in body or "<style" in body:
            return st.html(body)

    return _original_st_markdown(body, *args, **kwargs)


st.markdown = fixed_markdown

# =========================================================
# DATA + MODEL
# =========================================================

DATA_PATH = Path("data/processed_supply_chain.csv")


@st.cache_data
def load_data():
    return load_processed_data()


@st.cache_data
def generate_predictions(data):
    return get_delivery_risk_predictions(data)


try:
    df = load_data()
    DATA_LOADED = True
except Exception as e:
    df = pd.DataFrame()
    DATA_LOADED = False
    DATA_ERROR = str(e)


# Generate delivery-risk predictions only when data is available.
if DATA_LOADED:
    try:
        prediction_df = generate_predictions(df)
        MODEL_LOADED = True
    except Exception as e:
        prediction_df = df.copy()
        MODEL_LOADED = False
        MODEL_ERROR = str(e)
else:
    prediction_df = pd.DataFrame()
    MODEL_LOADED = False


# =========================================================
# KPI CALCULATIONS
# =========================================================

if DATA_LOADED:

    sales_summary = get_sales_summary(df)

    delivery_summary = get_late_delivery_summary(df)

    total_sales = sales_summary["total_sales"]
    average_sales = sales_summary["average_sales"]

    late_percentage = delivery_summary["late_percentage"]
    average_delay = delivery_summary["average_shipping_delay"]

    if "Product Name" in df.columns:
        product_count = df["Product Name"].nunique()
    else:
        product_count = 0

    if MODEL_LOADED:
        risk_summary = get_delivery_risk_summary(
            prediction_df
        )

        predicted_high_risk = risk_summary[
            "high_risk_percentage"
        ]

    else:
        predicted_high_risk = 0

else:

    total_sales = 0
    average_sales = 0
    late_percentage = 0
    average_delay = 0
    product_count = 0
    predicted_high_risk = 0


# =========================================================
# FORMATTING FUNCTIONS
# =========================================================

def money_format(value):
    try:
        return f"₹{value:,.0f}"
    except Exception:
        return "₹—"


def number_format(value):
    try:
        return f"{int(value):,}"
    except Exception:
        return "—"


def percentage_format(value):
    try:
        return f"{value:.1f}%"
    except Exception:
        return "—"


# =========================================================
# PROFESSIONAL PLOTLY CHART THEME
# =========================================================

def style_chart(
    fig,
    height=420,
    hovermode="closest",
    show_legend=True,
):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="#0b1120",
        plot_bgcolor="#111827",
        font=dict(
            family="Arial, sans-serif",
            size=12,
            color="#e5e7eb",
        ),
        title_font=dict(
            size=18,
            color="#f9fafb",
        ),
        hoverlabel=dict(
            bgcolor="#172033",
            bordercolor="#38bdf8",
            font=dict(
                color="#f9fafb",
                size=12,
            ),
        ),
        margin=dict(
            l=25,
            r=25,
            t=55,
            b=35,
        ),
        hovermode=hovermode,
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0)",
            font=dict(
                color="#cbd5e1",
                size=11,
            ),
        ),
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor="#334155",
        tickfont=dict(
            color="#cbd5e1",
            size=11,
        ),
        title_font=dict(
            color="#cbd5e1",
            size=12,
        ),
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(148,163,184,0.15)",
        zeroline=False,
        linecolor="#334155",
        tickfont=dict(
            color="#cbd5e1",
            size=11,
        ),
        title_font=dict(
            color="#cbd5e1",
            size=12,
        ),
    )

    return fig


# =========================================================
# CUSTOM UI
# =========================================================

st.markdown(
    """
<style>

.stApp {
    background-color: #0b1120;
    color: #e5e7eb;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #263244;
}

section[data-testid="stSidebar"] * {
    color: #e5e7eb;
}

/* MAIN TITLES */

.main-title {
    font-size: 38px;
    font-weight: 700;
    letter-spacing: -1px;
    margin-bottom: 4px;
}

.subtitle {
    color: #9ca3af;
    font-size: 16px;
    margin-bottom: 30px;
}

/* KPI CARDS */

.metric-card {
    background: linear-gradient(
        145deg,
        #111827,
        #172033
    );

    border: 1px solid #263244;
    border-radius: 16px;

    padding: 22px;

    min-height: 135px;

    box-shadow:
        0 8px 24px rgba(0,0,0,0.18);
}

.metric-label {
    color: #9ca3af;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.4px;
    margin-bottom: 10px;
}

.metric-value {
    font-size: 28px;
    font-weight: 700;
    color: #f9fafb;
}

.metric-change {
    font-size: 13px;
    margin-top: 8px;
    color: #94a3b8;
}

/* ===== PREMIUM KPI CARD UPGRADE ===== */

.metric-card {
    position: relative;
    overflow: hidden;
    transition: transform 0.25s ease,
                box-shadow 0.25s ease,
                border-color 0.25s ease;
}

.metric-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 3px;
    background: linear-gradient(
        90deg,
        #38bdf8,
        #2dd4bf,
        #818cf8
    );
}

.metric-card:hover {
    transform: translateY(-4px);
    border-color: #38bdf8;
    box-shadow: 0 14px 32px rgba(56, 189, 248, 0.12);
}

.metric-label {
    letter-spacing: 1.1px;
    font-weight: 700;
    text-transform: uppercase;
}

.metric-value {
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -0.6px;
    margin-top: 12px;
}

.metric-change {
    line-height: 1.6;
    opacity: 0.9;
}

/* ===== END KPI CARD UPGRADE ===== */

/* SECTION CARDS */

.section-card {
    background-color: #111827;

    border: 1px solid #263244;
    border-radius: 16px;

    padding: 24px;
    margin-top: 20px;

    box-shadow:
        0 6px 20px rgba(0,0,0,0.12);
}

.section-title {
    font-size: 19px;
    font-weight: 600;
    margin-bottom: 5px;
}

.section-description {
    color: #9ca3af;
    font-size: 13px;
    margin-bottom: 15px;
}

/* INSIGHTS */

.insight {
    background-color: #172033;

    border-left: 4px solid #60a5fa;

    border-radius: 10px;

    padding: 15px;
    margin-top: 10px;
}

.insight-title {
    font-weight: 600;
    margin-bottom: 4px;
}

.insight-text {
    color: #9ca3af;
    font-size: 13px;
    line-height: 1.6;
}

/* STATUS */

.status-good {
    color: #4ade80;
}

.status-warning {
    color: #facc15;
}

.status-danger {
    color: #f87171;
}

/* BADGE */

.model-badge {
    display: inline-block;
    padding: 5px 10px;
    border-radius: 20px;
    background: #172033;
    border: 1px solid #263244;
    color: #93c5fd;
    font-size: 12px;
    margin-bottom: 10px;
}

/* ===== INTELLISUPPLY UI/UX ENHANCEMENTS ===== */

/* Smooth transitions */
.stApp,
.stButton button,
.section-card,
.model-badge {
    transition: all 0.25s ease-in-out;
}

/* Premium dashboard headings */
h1, h2, h3 {
    letter-spacing: -0.4px;
}

/* Refined section cards */
.section-card {
    border: 1px solid #2b3a52;
    border-radius: 18px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.16);
}

.section-card:hover {
    border-color: #38bdf8;
    box-shadow: 0 12px 30px rgba(56, 189, 248, 0.09);
    transform: translateY(-2px);
}

/* Modern buttons */
.stButton button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 42px;
}

.stButton button:hover {
    border-color: #38bdf8;
    transform: translateY(-1px);
}

/* Refined sidebar navigation */
section[data-testid="stSidebar"] {
    border-right: 1px solid #2b3a52;
}

section[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 7px;
}

/* Cleaner data tables */
.stDataFrame {
    border: 1px solid #2b3a52;
    border-radius: 12px;
    overflow: hidden;
}

/* Consistent rounded charts */
div[data-testid="stPlotlyChart"] {
    border: 1px solid #263449;
    border-radius: 14px;
    padding: 8px;
    background: #111827;
}

/* Better mobile responsiveness */
@media (max-width: 768px) {
    .section-card {
        padding: 16px;
        margin-top: 12px;
    }

    h1 {
        font-size: 28px;
    }
}

/* ===== END UI/UX ENHANCEMENTS ===== */

</style>
""",
    unsafe_allow_html=True,
)

# =========================================================
# LANDING PAGE
# =========================================================

if "show_dashboard" not in st.session_state:
    st.session_state.show_dashboard = False

    if not st.session_state.show_dashboard:

        st.markdown(
            """
            <div style="
                text-align:center;
                padding:80px 20px 30px 20px;
            ">

                <div style="
                    font-size:70px;
                    margin-bottom:15px;
                ">
                    📦
                </div>

                <div style="
                    font-size:52px;
                    font-weight:800;
                    letter-spacing:-1.5px;
                    color:#f9fafb;
                ">
                    IntelliSupply
                </div>

                <div style="
                    font-size:21px;
                    color:#93c5fd;
                    margin-top:12px;
                    font-weight:500;
                ">
                    AI-Powered Supply Chain Intelligence
                    <br>
                    & Delivery Risk Prediction
                </div>

                <div style="
                    max-width:700px;
                    margin:25px auto;
                    color:#9ca3af;
                    font-size:16px;
                    line-height:1.7;
                ">
                    Transform complex supply-chain data into meaningful
                    insights, predictive intelligence and data-driven
                    decision support.
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(
                """
                <div class="section-card" style="text-align:center; min-height:180px;">
                    <div style="font-size:35px;">📊</div>
                    <div class="section-title">Business Intelligence</div>
                    <div class="section-description">
                        Analyze sales, markets, products and operational
                        performance through interactive analytics.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col2:
            st.markdown(
                """
                <div class="section-card" style="text-align:center; min-height:180px;">
                    <div style="font-size:35px;">🤖</div>
                    <div class="section-title">AI Risk Prediction</div>
                    <div class="section-description">
                        Identify elevated delivery-risk patterns using
                        machine-learning powered predictions.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col3:
            st.markdown(
                """
                <div class="section-card" style="text-align:center; min-height:180px;">
                    <div style="font-size:35px;">📈</div>
                    <div class="section-title">Demand Intelligence</div>
                    <div class="section-description">
                        Understand historical demand and generate
                        future demand forecasts.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            """
            <div style="
                display:flex;
                justify-content:center;
                flex-wrap:wrap;
                gap:35px;
                padding:18px;
                margin:25px 0 10px 0;
                background:rgba(30, 41, 59, 0.35);
                border:1px solid rgba(148,163,184,0.15);
                border-radius:12px;
                text-align:center;
            ">
                <div>
                    <div style="font-size:19px;font-weight:700;color:#60a5fa;">AI / ML</div>
                    <div style="font-size:12px;color:#9ca3af;">Predictive Intelligence</div>
                </div>
                <div>
                    <div style="font-size:19px;font-weight:700;color:#34d399;">Real-Time</div>
                    <div style="font-size:12px;color:#9ca3af;">Interactive Analytics</div>
                </div>
                <div>
                    <div style="font-size:19px;font-weight:700;color:#fbbf24;">360°</div>
                    <div style="font-size:12px;color:#9ca3af;">Supply Chain Insights</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<br>", unsafe_allow_html=True)

        col_button1, col_button2, col_button3 = st.columns([1, 1.2, 1])

        with col_button2:
            if st.button(
                "🚀  Explore IntelliSupply",
                use_container_width=True,
                type="primary",
            ):
                st.session_state.show_dashboard = True
                st.rerun()

        st.markdown(
            """
            <div style="
                text-align:center;
                margin-top:55px;
                color:#6b7280;
                font-size:13px;
            ">
                Intelligent analytics • Predictive insights • Decision support
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.stop()


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown(
        """
        <div style="
            font-size:28px;
            font-weight:700;
            margin-bottom:5px;
        ">
            📦 IntelliSupply
        </div>

        <div style="
            color:#9ca3af;
            font-size:13px;
            margin-bottom:30px;
        ">
            Supply Chain Intelligence
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Navigation")

    page = st.radio(
        "Navigation",
        [
            "🏠 Overview",
            "📈 Demand Forecast",
            "📦 Inventory Intelligence",
            "🏭 Supplier Risk",
            "🚚 Delivery Risk",
            "📊 Business Analytics",
            "💬 AI Analyst",
        ],
    )

    st.markdown("---")

    if DATA_LOADED:

        st.markdown(
            """
            <div style="
                color:#4ade80;
                font-size:12px;
            ">
                ● Processed dataset connected
            </div>
            """,
            unsafe_allow_html=True,
        )

    else:

        st.markdown(
            """
            <div style="
                color:#f87171;
                font-size:12px;
            ">
                ● Dataset not found
            </div>
            """,
            unsafe_allow_html=True,
        )

    if MODEL_LOADED:

        st.markdown(
            """
            <div style="
                color:#60a5fa;
                font-size:12px;
                margin-top:8px;
            ">
                ● Delivery AI model connected
            </div>
            """,
            unsafe_allow_html=True,
        )

    else:

        st.markdown(
            """
            <div style="
                color:#facc15;
                font-size:12px;
                margin-top:8px;
            ">
                ● Delivery AI model unavailable
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div style="
            color:#6b7280;
            font-size:12px;
            margin-top:14px;
        ">
            IntelliSupply v0.2<br>
            AI-Powered Decision Support
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# OVERVIEW
# =========================================================

if page == "🏠 Overview":

    st.markdown(
        """
        <div class="main-title">
            Good afternoon 👋
        </div>

        <div class="subtitle">
            Your supply chain intelligence command center.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not DATA_LOADED:

        st.error(
            f"Unable to load the processed dataset: "
            f"{DATA_ERROR}"
        )

        st.stop()

    # -----------------------------------------------------
    # KPI ROW
    # -----------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.markdown(
            f"""
            <div class="metric-card">

                <div class="metric-label">
                    TOTAL SALES
                </div>

                <div class="metric-value">
                    {money_format(total_sales)}
                </div>

                <div class="metric-change">
                    180,519 supply-chain records
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:

        st.markdown(
            f"""
            <div class="metric-card">

                <div class="metric-label">
                    PRODUCTS
                </div>

                <div class="metric-value">
                    {number_format(product_count)}
                </div>

                <div class="metric-change">
                    Unique products identified
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:

        risk_class = (
            "status-danger"
            if predicted_high_risk >= 50
            else "status-warning"
            if predicted_high_risk >= 25
            else "status-good"
        )

        st.markdown(
            f"""
            <div class="metric-card">

                <div class="metric-label">
                    AI DELIVERY RISK
                </div>

                <div class="metric-value {risk_class}">
                    {percentage_format(predicted_high_risk)}
                </div>

                <div class="metric-change">
                    ML-predicted high-risk records
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

    with col4:

        delivery_class = (
            "status-danger"
            if late_percentage >= 50
            else "status-warning"
            if late_percentage >= 25
            else "status-good"
        )

        st.markdown(
            f"""
            <div class="metric-card">

                <div class="metric-label">
                    ACTUAL LATE RATE
                </div>

                <div class="metric-value {delivery_class}">
                    {percentage_format(late_percentage)}
                </div>

                <div class="metric-change">
                    Historical delivery performance
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

    # -----------------------------------------------------
    # EXECUTIVE SUMMARY
    # -----------------------------------------------------

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class="section-card">

            <div style="
                font-size:21px;
                font-weight:700;
                color:#f9fafb;
                margin-bottom:8px;
            ">
                📌 Executive Summary
            </div>

            <div style="
                color:#9ca3af;
                font-size:14px;
                line-height:1.8;
            ">
                Welcome to your IntelliSupply command center.
                Monitor overall sales performance, product activity
                and delivery risk through AI-powered analytics.
                Use the dashboard modules to explore demand patterns,
                inventory intelligence, supplier performance and
                delivery predictions.
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------
    # EXECUTIVE SNAPSHOT
    # -----------------------------------------------------

    st.markdown(
        """
        <div class="section-card">

            <div class="section-title">
                ⚡ Executive Supply Chain Snapshot
            </div>

            <div class="section-description">
                A real-time analytical view of the current
                supply-chain dataset and predictive intelligence.
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------
    # EXECUTIVE ANALYTICAL HIGHLIGHTS
    # -----------------------------------------------------

    snapshot1, snapshot2, snapshot3 = st.columns(3)

    with snapshot1:
        st.markdown(
            f"""
            <div class="section-card" style="min-height:155px;">
                <div style="font-size:25px;">💰</div>
                <div class="section-title">Sales Overview</div>
                <div style="font-size:23px;font-weight:800;color:#60a5fa;margin:10px 0;">
                    {money_format(total_sales)}
                </div>
                <div class="section-description">
                    Total recorded sales across the dataset.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with snapshot2:
        st.markdown(
            f"""
            <div class="section-card" style="min-height:155px;">
                <div style="font-size:25px;">🚚</div>
                <div class="section-title">Delivery Performance</div>
                <div style="font-size:23px;font-weight:800;color:#facc15;margin:10px 0;">
                    {percentage_format(late_percentage)}
                </div>
                <div class="section-description">
                    Historical late-delivery rate.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with snapshot3:
        st.markdown(
            f"""
            <div class="section-card" style="min-height:155px;">
                <div style="font-size:25px;">🤖</div>
                <div class="section-title">AI Risk Intelligence</div>
                <div style="font-size:23px;font-weight:800;color:#f87171;margin:10px 0;">
                    {percentage_format(predicted_high_risk)}
                </div>
                <div class="section-description">
                    ML-predicted high-risk records.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # -----------------------------------------------------
    # EXECUTIVE BUSINESS INSIGHT
    # -----------------------------------------------------

    st.markdown(
        f"""
        <div class="section-card">
            <div class="section-title">
                🧠 Executive Business Insight
            </div>
            <div class="section-description">
                The dataset records total sales of
                <strong>{money_format(total_sales)}</strong>,
                with an average transaction value of
                <strong>{money_format(average_sales)}</strong>.
                The historical late-delivery rate is
                <strong>{percentage_format(late_percentage)}</strong>,
                with an average shipping delay of
                <strong>{average_delay:.2f} days</strong>.
                These indicators help management identify
                opportunities to improve delivery efficiency
                and overall supply-chain performance.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------
    # INTELLIGENCE REPORT
    # -----------------------------------------------------

    st.markdown(
        """
        <div class="section-card">
            <div class="section-title">
                📄 Supply Chain Intelligence Report
            </div>

            <div class="section-description">
                Generate a management-ready PDF report containing
                key supply-chain metrics, business insights and
                delivery-risk intelligence.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button(
        "📄 Generate & Download Intelligence Report",
        use_container_width=True,
        type="primary",
    ):
        with st.spinner("Generating IntelliSupply report..."):

            report_data = generate_supply_chain_report(
                total_sales=total_sales,
                product_count=product_count,
                total_records=len(df),
                late_percentage=late_percentage,
                predicted_high_risk=predicted_high_risk,
                average_delay=average_delay,
                df=df,
            )

        st.download_button(
            label="⬇️ Download IntelliSupply Report",
            data=report_data,
            file_name="IntelliSupply_Supply_Chain_Report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    # -----------------------------------------------------
    # OPERATIONAL PERFORMANCE & PREDICTIVE INTELLIGENCE
    # -----------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            f"""
            <div class="section-card" style="min-height:300px;">

                <div class="section-title">
                    📦 Operational Performance
                </div>

                <div class="insight">
                    <div class="insight-title">💰 Sales Performance</div>
                    <div class="insight-text">
                        Total Sales: <strong>{money_format(total_sales)}</strong><br>
                        Average Transaction: <strong>{money_format(average_sales)}</strong>
                    </div>
                </div>

                <div class="insight">
                    <div class="insight-title">🚚 Delivery Performance</div>
                    <div class="insight-text">
                        Late Delivery Rate: <strong>{percentage_format(late_percentage)}</strong><br>
                        Average Shipping Delay: <strong>{average_delay:.2f} days</strong>
                    </div>
                </div>

                <div class="insight">
                    <div class="insight-title">📊 Business Observation</div>
                    <div class="insight-text">
                        Monitor delivery delays alongside sales
                        performance to identify opportunities
                        for operational improvement.
                    </div>
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:

        model_message = (
            f"<strong>{percentage_format(predicted_high_risk)}</strong> "
            f"of records are identified as high risk by the AI model."
            if MODEL_LOADED
            else "The delivery-risk model is currently unavailable."
        )

        st.markdown(
            f"""
            <div class="section-card" style="min-height:300px;">

                <div class="section-title">
                    🤖 Predictive Intelligence
                </div>

                <div class="model-badge">
                    Random Forest Delivery Risk Model
                </div>

                <div class="insight">
                    <div class="insight-title">🎯 AI Risk Prediction</div>
                    <div class="insight-text">
                        {model_message}
                    </div>
                </div>

                <div class="insight">
                    <div class="insight-title">🧠 Decision Support</div>
                    <div class="insight-text">
                        Identify high-risk delivery patterns
                        and use predictive insights to support
                        better operational planning.
                    </div>
                </div>

                <div class="insight">
                    <div class="insight-title">📈 Predictive Analytics</div>
                    <div class="insight-text">
                        Explore the Delivery Risk module for
                        detailed risk distributions and
                        shipping-mode analysis.
                    </div>
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


# =========================================================
# DEMAND FORECAST
# =========================================================

elif page == "📈 Demand Forecast":

    st.markdown(
        """
        <div class="main-title">
            Demand Intelligence
        </div>

        <div class="subtitle">
            Analyze historical demand patterns and forecast
            future demand using machine learning.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not DATA_LOADED:
        st.error("Processed dataset could not be loaded.")
        st.stop()

    # =====================================================
    # PREPARE DAILY DEMAND DATA
    # =====================================================

    demand_df = df.copy()

    demand_df["order date (DateOrders)"] = pd.to_datetime(
        demand_df["order date (DateOrders)"],
        errors="coerce"
    )

    demand_df["Sales"] = pd.to_numeric(
        demand_df["Sales"],
        errors="coerce"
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

    full_dates = pd.date_range(
        start=daily_sales.index.min(),
        end=daily_sales.index.max(),
        freq="D"
    )

    daily_sales = (
        daily_sales
        .reindex(full_dates, fill_value=0)
    )

    daily_sales.index.name = "Date"

    # =====================================================
    # CREATE TIME-SERIES FEATURES
    # =====================================================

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

    # =====================================================
    # TRAIN FORECASTING MODEL
    # =====================================================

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
        "Rolling_30"
    ]

    X = model_df[feature_columns]
    y = model_df["Sales"]

    with st.spinner("Training demand forecasting model..."):

        forecast_model = RandomForestRegressor(
            n_estimators=200,
            random_state=42,
            n_jobs=-1,
            max_depth=12
        )

        forecast_model.fit(X, y)

    # =====================================================
    # GENERATE NEXT 30 DAYS
    # =====================================================

    forecast_days = 30

    history = daily_sales.copy()

    future_dates = pd.date_range(
        start=history.index.max() + pd.Timedelta(days=1),
        periods=forecast_days,
        freq="D"
    )

    predictions = []

    for future_date in future_dates:

        lag_1 = history.iloc[-1]
        lag_7 = history.iloc[-7]
        lag_14 = history.iloc[-14]
        lag_30 = history.iloc[-30]

        rolling_7 = history.iloc[-7:].mean()
        rolling_30 = history.iloc[-30:].mean()

        future_features = pd.DataFrame([{
            "DayOfWeek": future_date.dayofweek,
            "DayOfMonth": future_date.day,
            "Month": future_date.month,
            "Year": future_date.year,
            "Lag_1": lag_1,
            "Lag_7": lag_7,
            "Lag_14": lag_14,
            "Lag_30": lag_30,
            "Rolling_7": rolling_7,
            "Rolling_30": rolling_30
        }])

        prediction = forecast_model.predict(
            future_features
        )[0]

        prediction = max(0, prediction)

        predictions.append(prediction)

        history.loc[future_date] = prediction

    forecast_df = pd.DataFrame({
        "Date": future_dates,
        "Forecasted Demand": predictions
    })

    forecast_df = forecast_df.set_index("Date")

    # =====================================================
    # FORECAST SUMMARY
    # =====================================================

    st.markdown(
        """
        <div class="section-card">
            <div class="section-title">
                🤖 AI Demand Forecast
            </div>
            <div class="section-description">
                Random Forest regression using historical demand,
                lag features and rolling demand patterns.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    forecast_total = forecast_df["Forecasted Demand"].sum()
    forecast_average = forecast_df["Forecasted Demand"].mean()
    forecast_peak = forecast_df["Forecasted Demand"].max()
    peak_date = forecast_df["Forecasted Demand"].idxmax().strftime("%d %b %Y")

    st.markdown(
        f"""
        <div class="section-card">
            <div class="section-title">
                🔍 Forecast Executive Insight
            </div>

            <div class="section-description">
                AI-generated demand outlook for the next 30 days.
            </div>

            <div class="insight">
                <div class="insight-title">📈 Expected Demand</div>
                <div class="insight-text">
                    The model forecasts a total sales value of
                    <strong>{money_format(forecast_total)}</strong>
                    over the next 30 days, with an average daily
                    forecast of <strong>{money_format(forecast_average)}</strong>.
                </div>
            </div>

            <div class="insight">
                <div class="insight-title">🔥 Peak Forecast Day</div>
                <div class="insight-text">
                    The highest predicted daily sales value is
                    <strong>{money_format(forecast_peak)}</strong>,
                    expected on <strong>{peak_date}</strong>.
                </div>
            </div>

            <div class="insight">
                <div class="insight-title">🧠 Business Recommendation</div>
                <div class="insight-text">
                    Use the forecast to plan inventory availability,
                    resource allocation and operational preparedness
                    for upcoming demand.
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    metric1, metric2, metric3 = st.columns(3)

    with metric1:
        st.metric(
            "Forecast Horizon",
            "30 Days"
        )

    with metric2:
        st.metric(
            "Average Daily Forecast",
            money_format(
                forecast_df["Forecasted Demand"].mean()
            )
        )

    with metric3:
        st.metric(
            "Peak Daily Forecast",
            money_format(
                forecast_df["Forecasted Demand"].max()
            )
        )

    # =====================================================
    # HISTORICAL + FORECAST CHART
    # =====================================================

    st.markdown(
        """
        <div class="section-card">
            <div class="section-title">
                📈 Historical vs Forecasted Demand
            </div>
            <div class="section-description">
                Compare historical sales patterns with
                AI-predicted demand for the next 30 days.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    historical_plot = daily_sales.tail(90)

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=historical_plot.index,
            y=historical_plot.values,
            mode="lines",
            name="Historical Demand",
            line=dict(
                width=3,
                color="#38bdf8",
            ),
            hovertemplate=(
                "<b>Historical Demand</b><br>"
                "Date: %{x|%d %b %Y}<br>"
                "Sales: ₹%{y:,.2f}"
                "<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=forecast_df.index,
            y=forecast_df["Forecasted Demand"],
            mode="lines",
            name="AI Forecast",
            line=dict(
                width=3,
                dash="dash",
                color="#34d399",
            ),
            hovertemplate=(
                "<b>AI Forecast</b><br>"
                "Date: %{x|%d %b %Y}<br>"
                "Forecast: ₹%{y:,.2f}"
                "<extra></extra>"
            ),
        )
    )

    fig.add_vline(
        x=future_dates[0],
        line_dash="dot",
        line_color="#64748b",
        line_width=1.5,
        annotation_text="Forecast Starts",
        annotation_position="top",
        annotation_font_color="#94a3b8",
    )

    fig.update_layout(
        title="Historical Demand vs 30-Day AI Forecast",
        xaxis_title="Date",
        yaxis_title="Sales Value",
    )

    fig = style_chart(
        fig,
        height=450,
        hovermode="x unified",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    # =====================================================
    # FORECAST TABLE
    # =====================================================

    st.markdown(
        """
        <div class="section-card">
            <div class="section-title">
                🔮 Next 30 Days Demand Forecast
            </div>
            <div class="section-description">
                Daily AI-generated sales predictions with
                demand-level classification.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    display_forecast = forecast_df.reset_index()

    display_forecast["Date"] = (
        display_forecast["Date"].dt.strftime("%Y-%m-%d")
    )

    display_forecast["Forecasted Demand"] = (
        display_forecast["Forecasted Demand"].round(2)
    )

    average_demand = forecast_df["Forecasted Demand"].mean()

    display_forecast["Demand Status"] = np.where(
        display_forecast["Forecasted Demand"] > average_demand * 1.15,
        "High Demand",
        np.where(
            display_forecast["Forecasted Demand"] < average_demand * 0.85,
            "Low Demand",
            "Normal Demand",
        ),
    )

    st.dataframe(
        display_forecast,
        use_container_width=True,
        hide_index=True,
    )

    csv_data = display_forecast.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Forecast Report (CSV)",
        data=csv_data,
        file_name="IntelliSupply_Demand_Forecast.csv",
        mime="text/csv",
        use_container_width=True,
    )

    # =====================================================
    # EXISTING DEMAND ANALYSIS
    # =====================================================

    col1, col2 = st.columns(2)

    with col1:

        if "Category Name" in df.columns:

            category_sales = (
                df.groupby("Category Name")["Sales"]
                .sum()
                .sort_values(ascending=False)
                .head(10)
            )

            category_percentage = (
                category_sales / df["Sales"].sum() * 100
            )

            category_analysis = pd.DataFrame({
                "Category": category_sales.index,
                "Sales": category_sales.values,
                "Sales Contribution (%)": category_percentage.values.round(2)
            })

            st.subheader("📊 Top Demand Categories")

            fig = px.bar(
                category_analysis,
                x="Category",
                y="Sales",
                hover_data=["Sales Contribution (%)"],
                title="Top 10 Categories by Sales",
                color_discrete_sequence=["#38bdf8"],
            )

            fig.update_traces(
                marker_line_color="#7dd3fc",
                marker_line_width=0.7,
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Sales: ₹%{y:,.2f}<br>"
                    "Sales Contribution: %{customdata[0]:.2f}%"
                    "<extra></extra>"
                ),
            )

            fig.update_layout(
                xaxis_title="Product Category",
                yaxis_title="Total Sales",
            )

            fig = style_chart(
                fig,
                height=420,
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

            st.dataframe(
                category_analysis,
                use_container_width=True,
                hide_index=True,
            )

    with col2:

        if "Market" in df.columns:

            market_sales = (
                df.groupby("Market")["Sales"]
                .sum()
                .sort_values(ascending=False)
            )

            st.subheader("Sales by Market")

            market_chart_data = (
                market_sales
                .rename_axis("Market")
                .reset_index(name="Sales")
            )

            fig = px.bar(
                market_chart_data,
                x="Market",
                y="Sales",
                color_discrete_sequence=["#34d399"],
                title="Sales Performance Across Markets",
            )

            fig.update_traces(
                marker_line_color="#6ee7b7",
                marker_line_width=0.7,
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Total Sales: ₹%{y:,.2f}"
                    "<extra></extra>"
                ),
            )

            fig.update_layout(
                xaxis_title="Market",
                yaxis_title="Total Sales",
            )

            fig = style_chart(
                fig,
                height=420,
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

    st.success(
        "✅ Demand forecast generated successfully. "
        "The model uses historical sales patterns to estimate "
        "demand for the next 30 days."
    )


# =========================================================
# INVENTORY INTELLIGENCE
# =========================================================

elif page == "📦 Inventory Intelligence":

    st.markdown(
        """
        <div class="main-title">
            Inventory Intelligence
        </div>

        <div class="subtitle">
            Identify high-demand products and inventory pressure
            using historical order behaviour.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not DATA_LOADED:
        st.error("Processed dataset could not be loaded.")
        st.stop()

    product_analysis = (
        df.groupby("Product Name")
        .agg(
            Quantity=("Order Item Quantity", "sum"),
            Sales=("Sales", "sum"),
            Orders=("Order Id", "count"),
            Profit=("Order Profit Per Order", "sum"),
        )
        .sort_values("Quantity", ascending=False)
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Unique Products",
            number_format(
                df["Product Name"].nunique()
            ),
        )

    with col2:
        st.metric(
            "Total Units",
            number_format(
                df["Order Item Quantity"].sum()
            ),
        )

    with col3:
        st.metric(
            "Average Order Quantity",
            f"{df['Order Item Quantity'].mean():.2f}",
        )

    st.subheader("🔥 Highest-Demand Products")

    st.dataframe(
        product_analysis.head(15),
        use_container_width=True,
    )

    st.subheader("Demand Concentration")

    inventory_chart_data = (
        product_analysis["Quantity"]
        .head(10)
        .rename_axis("Product Name")
        .reset_index(name="Quantity")
    )

    fig = px.bar(
        inventory_chart_data,
        x="Quantity",
        y="Product Name",
        orientation="h",
        title="Top 10 Products by Demand",
        color_discrete_sequence=["#818cf8"],
    )

    fig.update_traces(
        marker_line_color="#a5b4fc",
        marker_line_width=0.7,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Units Ordered: %{x:,.0f}"
            "<extra></extra>"
        ),
    )

    fig.update_layout(
        xaxis_title="Total Units Ordered",
        yaxis_title="Product",
    )

    fig.update_yaxes(
        autorange="reversed",
    )

    fig = style_chart(
        fig,
        height=460,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    st.info(
        "📌 Inventory optimization can use this demand profile "
        "to identify fast-moving products, safety-stock requirements "
        "and potential stockout pressure."
    )


# =========================================================
# SUPPLIER RISK
# =========================================================

elif page == "🏭 Supplier Risk":

    st.markdown(
        """
        <div class="main-title">
            Supplier & Operational Risk
        </div>

        <div class="subtitle">
            Identify operational patterns associated with delivery
            performance across markets, regions and shipping modes.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not DATA_LOADED:
        st.error("Processed dataset could not be loaded.")
        st.stop()

    # Shipping mode risk

    shipping_analysis = (
        df.groupby("Shipping Mode")
        .agg(
            Orders=("Order Id", "count"),
            Average_Delay=("Shipping Delay", "mean"),
            Late_Rate=("Is Late", "mean"),
        )
        .sort_values(
            "Late_Rate",
            ascending=False,
        )
    )

    shipping_analysis["Late_Rate"] *= 100

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Operational Risk by Shipping Mode")

        st.dataframe(
            shipping_analysis,
            use_container_width=True,
        )

    with col2:

        st.subheader("Late Rate")

        shipping_chart_data = (
            shipping_analysis
            .reset_index()
        )

        fig = px.bar(
            shipping_chart_data,
            x="Shipping Mode",
            y="Late_Rate",
            title="Late Delivery Rate by Shipping Mode",
            color_discrete_sequence=["#f59e0b"],
        )

        fig.update_traces(
            marker_line_color="#fcd34d",
            marker_line_width=0.7,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Late Delivery Rate: %{y:.2f}%"
                "<extra></extra>"
            ),
        )

        fig.update_layout(
            xaxis_title="Shipping Mode",
            yaxis_title="Late Delivery Rate (%)",
        )

        fig = style_chart(
            fig,
            height=420,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # Region risk

    if "Order Region" in df.columns:

        region_risk = (
            df.groupby("Order Region")["Is Late"]
            .mean()
            .mul(100)
            .sort_values(ascending=False)
        )

        st.subheader("Regional Delivery Risk")

        region_chart_data = (
            region_risk
            .rename_axis("Order Region")
            .reset_index(name="Late Rate")
        )

        fig = px.bar(
            region_chart_data,
            x="Late Rate",
            y="Order Region",
            orientation="h",
            title="Delivery Risk Across Regions",
            color_discrete_sequence=["#fb7185"],
        )

        fig.update_traces(
            marker_line_color="#fda4af",
            marker_line_width=0.7,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Late Delivery Rate: %{x:.2f}%"
                "<extra></extra>"
            ),
        )

        fig.update_layout(
            xaxis_title="Late Delivery Rate (%)",
            yaxis_title="Order Region",
        )

        fig.update_yaxes(
            autorange="reversed",
        )

        fig = style_chart(
            fig,
            height=520,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    st.info(
        "📌 Supplier-specific risk scoring requires supplier-level "
        "identifiers. The current DataCo dataset does not contain a "
        "dedicated supplier identifier, so this module uses "
        "operational risk proxies rather than inventing supplier data."
    )


# =========================================================
# DELIVERY RISK
# =========================================================

elif page == "🚚 Delivery Risk":

    st.markdown(
        """
        <div class="main-title">
            Delivery Risk Intelligence
        </div>

        <div class="subtitle">
            Machine-learning powered identification of orders
            with elevated delivery risk.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not DATA_LOADED:
        st.error("Processed dataset could not be loaded.")
        st.stop()

    if not MODEL_LOADED:

        st.error(
            f"Delivery-risk model could not be loaded: "
            f"{MODEL_ERROR}"
        )

        st.stop()

    risk_summary = get_delivery_risk_summary(
        prediction_df
    )

    # KPI ROW

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Total Records",
            number_format(
                risk_summary["total_records"]
            ),
        )

    with col2:

        st.metric(
            "AI High Risk",
            number_format(
                risk_summary["high_risk"]
            ),
        )

    with col3:

        st.metric(
            "AI High-Risk %",
            percentage_format(
                risk_summary["high_risk_percentage"]
            ),
        )

    with col4:

        st.metric(
            "Actual Late %",
            percentage_format(
                late_percentage
            ),
        )

    # MODEL STATUS

    st.markdown(
        """
        <div class="section-card">

            <div class="section-title">
                🤖 Delivery Risk Model
            </div>

            <div class="section-description">
                Random Forest classification model trained on
                historical supply-chain data.
            </div>

            <div class="model-badge">
                Model Active
            </div>

            <div class="insight">

                <div class="insight-title">
                    Prediction Coverage
                </div>

                <div class="insight-text">
                    The model generated delivery-risk predictions
                    across the complete processed dataset.
                </div>

            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )

    # RISK DISTRIBUTION

    st.subheader("AI Risk Distribution")

    risk_distribution = pd.Series(
        {
            "High Risk": risk_summary["high_risk"],
            "Low Risk": risk_summary["low_risk"],
        }
    )

    risk_chart_data = (
        risk_distribution
        .rename_axis("Risk Level")
        .reset_index(name="Orders")
    )

    fig = px.bar(
        risk_chart_data,
        x="Risk Level",
        y="Orders",
        color="Risk Level",
        color_discrete_map={
            "High Risk": "#f87171",
            "Low Risk": "#34d399",
        },
        title="Distribution of AI-Predicted Delivery Risk",
    )

    fig.update_traces(
        marker_line_width=0.7,
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Number of Orders: %{y:,.0f}"
            "<extra></extra>"
        ),
    )

    fig.update_layout(
        xaxis_title="Predicted Risk Category",
        yaxis_title="Number of Orders",
    )

    fig = style_chart(
        fig,
        height=420,
        show_legend=False,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    # SHIPPING MODE ANALYSIS

    if "Shipping Mode" in prediction_df.columns:

        st.subheader(
            "Risk by Shipping Mode"
        )

        mode_risk = (
            prediction_df
            .groupby("Shipping Mode")
            ["Predicted_Delivery_Risk"]
            .mean()
            .mul(100)
            .sort_values(
                ascending=False
            )
        )

        mode_risk_chart_data = (
            mode_risk
            .rename_axis("Shipping Mode")
            .reset_index(name="Risk Percentage")
        )

        fig = px.bar(
            mode_risk_chart_data,
            x="Shipping Mode",
            y="Risk Percentage",
            title="Predicted Delivery Risk by Shipping Mode",
            color_discrete_sequence=["#a78bfa"],
        )

        fig.update_traces(
            marker_line_color="#c4b5fd",
            marker_line_width=0.7,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Predicted Risk: %{y:.2f}%"
                "<extra></extra>"
            ),
        )

        fig.update_layout(
            xaxis_title="Shipping Mode",
            yaxis_title="Predicted Risk (%)",
        )

        fig = style_chart(
            fig,
            height=420,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # HIGH RISK SAMPLE

    st.subheader(
        "High-Risk Order Sample"
    )

    high_risk_orders = prediction_df[
        prediction_df[
            "Predicted_Delivery_Risk"
        ] == 1
    ]

    display_columns = [
        column
        for column in [
            "Order Id",
            "Product Name",
            "Market",
            "Order Region",
            "Shipping Mode",
            "Sales",
            "Order Item Quantity",
            "Delivery_Risk_Label",
        ]
        if column in high_risk_orders.columns
    ]

    st.dataframe(
        high_risk_orders[
            display_columns
        ].head(50),
        use_container_width=True,
    )


# =========================================================
# BUSINESS ANALYTICS
# =========================================================

elif page == "📊 Business Analytics":

    st.markdown(
        """
        <div class="main-title">
            Business Analytics
        </div>

        <div class="subtitle">
            Executive-level visibility into sales, products,
            markets and operational performance.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not DATA_LOADED:
        st.error("Processed dataset could not be loaded.")
        st.stop()

    # KPI ROW

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Sales",
            money_format(total_sales),
        )

    with col2:
        st.metric(
            "Products",
            number_format(product_count),
        )

    with col3:
        st.metric(
            "Late Delivery",
            percentage_format(late_percentage),
        )

    with col4:
        st.metric(
            "Avg Delay",
            f"{average_delay:.2f} days",
        )

    # MARKET ANALYSIS

    if "Market" in df.columns:

        st.subheader(
            "Market Performance"
        )

        market_analysis = (
            df.groupby("Market")
            .agg(
                Sales=("Sales", "sum"),
                Orders=("Order Id", "count"),
                Quantity=("Order Item Quantity", "sum"),
            )
            .sort_values(
                "Sales",
                ascending=False,
            )
        )

        st.dataframe(
            market_analysis,
            use_container_width=True,
        )

        market_chart_data = (
            market_analysis
            .reset_index()
        )

        fig = px.bar(
            market_chart_data,
            x="Market",
            y="Sales",
            hover_data=["Orders", "Quantity"],
            title="Market Sales Performance",
            color_discrete_sequence=["#38bdf8"],
        )

        fig.update_traces(
            marker_line_color="#7dd3fc",
            marker_line_width=0.7,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Sales: ₹%{y:,.2f}<br>"
                "Orders: %{customdata[0]:,.0f}<br>"
                "Quantity: %{customdata[1]:,.0f}"
                "<extra></extra>"
            ),
        )

        fig.update_layout(
            xaxis_title="Market",
            yaxis_title="Total Sales",
        )

        fig = style_chart(
            fig,
            height=430,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # CATEGORY ANALYSIS

    if "Category Name" in df.columns:

        st.subheader(
            "Category Performance"
        )

        category_analysis = (
            df.groupby("Category Name")
            .agg(
                Sales=("Sales", "sum"),
                Quantity=("Order Item Quantity", "sum"),
                Profit=("Order Profit Per Order", "sum"),
            )
            .sort_values(
                "Sales",
                ascending=False,
            )
        )

        st.dataframe(
            category_analysis.head(20),
            use_container_width=True,
        )

    # DATA HEALTH

    st.subheader(
        "Data Health"
    )

    health_col1, health_col2, health_col3 = st.columns(3)

    with health_col1:
        st.metric(
            "Records",
            number_format(len(df)),
        )

    with health_col2:
        st.metric(
            "Columns",
            number_format(len(df.columns)),
        )

    with health_col3:
        st.metric(
            "Missing Values",
            number_format(
                int(df.isna().sum().sum())
            ),
        )


# =========================================================
# AI ANALYST
# =========================================================

elif page == "💬 AI Analyst":

    st.markdown(
        """
        <div class="main-title">
            AI Supply Chain Analyst 🤖
        </div>

        <div class="subtitle">
            Ask questions about your supply-chain data and get
            instant analytical insights.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-card">
            <div class="section-title">
                💬 Ask IntelliSupply
            </div>

            <div class="section-description">
                Ask about sales, delivery risk, products, markets,
                shipping modes and supply-chain performance.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "chat_question" not in st.session_state:
        st.session_state.chat_question = ""

    if "chat_auto_submit" not in st.session_state:
        st.session_state.chat_auto_submit = False

    question = st.text_input(
        "Ask your question",
        value=st.session_state.chat_question,
        placeholder="Example: What is the total sales?",
        key="chat_input"
    )

    st.markdown(
        """
        <div class="section-card">
            <div class="section-title">
                💡 Suggested Questions
            </div>

            <div class="section-description">
                Try one of these questions to explore IntelliSupply.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    suggestion_col1, suggestion_col2 = st.columns(2)

    with suggestion_col1:

        if st.button(
            "💰 What are our total sales?",
            use_container_width=True
        ):
            st.session_state.chat_question = "What are our total sales?"
            st.session_state.chat_auto_submit = True
            st.rerun()

        if st.button(
            "🚚 What is the delivery risk?",
            use_container_width=True
        ):
            st.session_state.chat_question = "What is the delivery risk?"
            st.session_state.chat_auto_submit = True
            st.rerun()

        if st.button(
            "🌍 Which market has the highest sales?",
            use_container_width=True
        ):
            st.session_state.chat_question = "Which market has the highest sales?"
            st.session_state.chat_auto_submit = True
            st.rerun()

    with suggestion_col2:

        if st.button(
            "📦 What are the top products?",
            use_container_width=True
        ):
            st.session_state.chat_question = "What are the top products?"
            st.session_state.chat_auto_submit = True
            st.rerun()

        if st.button(
            "📈 What does the demand forecast show?",
            use_container_width=True
        ):
            st.session_state.chat_question = "What does the demand forecast show?"
            st.session_state.chat_auto_submit = True
            st.rerun()

        if st.button(
            "📊 Give me a business summary.",
            use_container_width=True
        ):
            st.session_state.chat_question = "Give me a business summary."
            st.session_state.chat_auto_submit = True
            st.rerun()

    def show_ai_answer(user_question):
        with st.spinner("Analyzing supply-chain data..."):
            answer = answer_question(
                user_question,
                df,
                prediction_df
            )

        st.markdown(
            f"""
            <div class="insight">
                <div class="insight-title">
                    🤖 IntelliSupply Analyst
                </div>

                <div class="insight-text">
                    {answer}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Automatically answer when a suggested question is clicked.
    if st.session_state.chat_auto_submit and question.strip():
        st.session_state.chat_auto_submit = False
        show_ai_answer(question)

    # Manual question submission.
    if st.button("🔍 Ask IntelliSupply", type="primary"):

        if question.strip():
            st.session_state.chat_question = question
            show_ai_answer(question)

        else:
            st.warning("Please enter a question first.")


# =========================================================
# FOOTER
# =========================================================

st.markdown(
    """
    <div style="
        text-align:center;
        color:#6b7280;
        font-size:12px;
        margin-top:40px;
        padding:20px;
    ">
        IntelliSupply • AI-Powered Supply Chain Decision Support
    </div>
    """,
    unsafe_allow_html=True,
)
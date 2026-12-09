# IntelliSupply
### AI-Powered Supply Chain Intelligence and Delivery Risk Prediction

IntelliSupply is an intelligent supply chain analytics platform designed to transform historical supply chain data into meaningful business insights. It combines data analytics, machine learning, demand forecasting, inventory intelligence, and delivery risk prediction through an interactive dashboard.

The platform helps users understand supply chain performance, identify potential delivery risks, analyze inventory patterns, and support data-driven operational decisions.

---

## Project Overview

Supply chain operations involve multiple interconnected activities, including demand planning, inventory management, supplier performance, and product delivery.

IntelliSupply addresses these challenges by providing an integrated analytics dashboard that analyzes historical supply chain data and presents actionable insights through interactive visualizations and predictive models.

## Key Features

The platform consists of seven major modules:

1. **Overview** – Provides a consolidated view of important supply chain performance indicators.
2. **Demand Forecast** – Analyzes historical demand patterns and generates a 30-day demand forecast.
3. **Inventory Intelligence** – Uses ABC analysis to categorize products based on their contribution to overall value.
4. **Supplier Risk** – Examines supplier-related and operational risk patterns.
5. **Delivery Risk** – Predicts potential delivery risks using a machine learning classification model.
6. **Business Analytics** – Presents business performance insights through interactive charts and visualizations.
7. **AI Analyst** – Provides an AI-assisted interface for exploring supply chain insights.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Dashboard Framework | Streamlit |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Data Visualization | Plotly |
| Frontend Styling | HTML, CSS |
| Development Environment | Visual Studio Code |

## Dataset

**Dataset:** DataCo SMART SUPPLY CHAIN for Big Data Analysis.

The project uses historical supply chain data containing approximately 180,519 records and 53 attributes.

The dataset is used for data preprocessing, exploratory data analysis, demand forecasting, inventory analysis, and delivery risk prediction.

Note: The dashboard analyzes historical dataset information; it is not connected to live enterprise or carrier systems.

## Machine Learning

The Delivery Risk module uses a Random Forest classification model to identify potential delivery risks.

### Reported Model Performance

| Metric | Result |
|---|---:|
| Accuracy | 81.40% |
| Precision | 84.50% |
| Recall | 81.10% |
| F1-Score | 82.77% |
| ROC-AUC | 0.8460 |

The model was evaluated using an 80:20 stratified train-test split, with 36,104 records in the test set.

## Inventory Intelligence

The project applies ABC analysis to classify inventory items into three categories:

- **Category A:** High-value products.
- **Category B:** Medium-value products.
- **Category C:** Low-value products.

This helps prioritize inventory monitoring and management.

## Project Structure

```text
IntelliSupply/
│
├── data/
│   ├── DataCoSupplyChainDataset.csv
│   ├── DescriptionDataCoSupplyChain.csv
│   └── processed_supply_chain.csv
│
├── eda_outputs/
│   ├── category_sales.csv
│   ├── delivery_status.csv
│   ├── monthly_sales.csv
│   ├── sales_by_market.csv
│   └── visualization files
│
├── models/
│   └── delivery_risk_model.pkl
│
├── app.py
├── ai_chatbot.py
├── dashboard_utils.py
├── eda.py
├── ml_models.py
├── preprocessing.py
├── report_generator.py
├── target_analysis.py
├── .gitignore
└── README.md
```

## Installation and Execution

### 1. Clone the repository

```bash
git clone https://github.com/deepikadudigam/IntelliSupply.git
```

### 2. Navigate to the project directory

```bash
cd IntelliSupply
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

The application will open in your default browser.

## Project Outcomes

- Developed an interactive supply chain analytics dashboard.
- Analyzed historical supply chain data to identify operational patterns.
- Implemented demand forecasting and ABC-based inventory analysis.
- Developed a machine learning model for delivery risk prediction.
- Presented business and operational insights through interactive visualizations.

## Project Team

**IntelliSupply – Academic Project**

- Settipalli Sai Charan
- D. Deepika Anjani Venkata Lakshmi
- U. Nikitha Sai

## Future Scope

- Integration with live supply chain data sources.
- Advanced forecasting techniques.
- Enhanced supplier risk assessment.
- Real-time monitoring and automated alerts.
- Improved AI-assisted business decision support.

---

**IntelliSupply – Turning Supply Chain Data into Business Intelligence.**
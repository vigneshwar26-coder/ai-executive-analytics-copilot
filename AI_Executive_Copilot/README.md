# 📊 AI-Powered Executive Analytics Copilot
### ABC Retail Pvt Ltd | Built for BloomfieldX

> An end-to-end AI-driven decision support system for business leaders.  
> Turns raw retail data into real-time KPIs, forecasts, and natural-language answers.

---

## 🏗️ Architecture

```
ERP / CRM / SAP / Excel / Oracle
          │
          ▼
   Python ETL Pipeline   ← etl/extract.py → transform.py → load.py
          │
          ▼
   SQLite Data Warehouse  ← database/warehouse.db  (Star Schema)
          │
          ▼
   ML Models              ← ml/forecast.py (Prophet + XGBoost)
                          ← ml/churn.py    (RandomForest + RFM + IsolationForest)
          │
          ▼
   AI Chatbot             ← ai/chatbot.py  (rule-based + OpenAI GPT)
          │
          ▼
   Streamlit Copilot      ← app/streamlit_app.py
          │
          ▼
   CEO / CFO / Sales Head
```

---

## 📁 Folder Structure

```
AI_Executive_Copilot/
│
├── data/
│     generate_data.py    ← Generates 50,000 rows of realistic Indian retail data
│     sales.csv
│     customers.csv
│     products.csv
│     stores.csv
│     inventory.csv
│
├── etl/
│     extract.py          ← Reads CSV files (simulates ERP/CRM/SAP)
│     transform.py        ← Cleans, enriches, builds Star Schema tables
│     load.py             ← Writes to SQLite data warehouse
│     run_pipeline.py     ← One-click ETL runner
│
├── database/
│     warehouse.db        ← SQLite data warehouse (auto-created by ETL)
│
├── ml/
│     forecast.py         ← Prophet daily forecast + XGBoost monthly
│     churn.py            ← RFM segmentation + churn prediction + anomaly detection
│
├── ai/
│     chatbot.py          ← NL→SQL→DataFrame→Chart+Insight engine
│
├── app/
│     streamlit_app.py    ← Full 7-page executive dashboard
│
├── reports/              ← Auto-generated reports go here
│
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone & install
```bash
git clone https://github.com/your-username/AI_Executive_Copilot.git
cd AI_Executive_Copilot
pip install -r requirements.txt
```

### 2. Generate data
```bash
python data/generate_data.py
```

### 3. Run ETL pipeline
```bash
python etl/run_pipeline.py
```

### 4. Launch the app
```bash
streamlit run app/streamlit_app.py
```

Open `http://localhost:8501` in your browser.

---

## 🤖 OpenAI Integration (Optional)

For GPT-powered SQL generation, set your API key:
```bash
export OPENAI_API_KEY=sk-...
```

Without a key, the rule-based NL→SQL engine handles 15+ common query types automatically.

---

## 📊 Data Warehouse – Star Schema

```
           DimDate
              │
DimCustomer ─ FactSales ─ DimProduct
              │
          DimStore
```

| Table | Rows | Description |
|-------|------|-------------|
| fact_sales | 50,000 | All transactions 2022-2024 |
| fact_inventory | 50,000 | Product-store stock levels |
| dim_customer | 2,000 | Customer master |
| dim_product | 500 | Product catalog |
| dim_store | 100 | 100 stores across India |
| dim_date | 1,096 | Date dimension |

---

## 🧠 ML Models

| Model | Algorithm | Output |
|-------|-----------|--------|
| Sales Forecast (Daily) | Prophet | Next 90–180 days |
| Sales Forecast (Monthly) | XGBoost | Next 3 months by category |
| Customer Segmentation | RFM Scoring | Champions/Loyal/At-Risk/Lost |
| Churn Prediction | RandomForest | Churn probability per customer |
| Anomaly Detection | IsolationForest | Unusual sales days |

---

## 📱 App Pages

1. **Executive Dashboard** – KPIs, revenue/profit trends, regional breakdown
2. **Sales Analytics** – Treemap, sunburst, discount analysis
3. **Customer Insights** – Top customers, RFM scatter, at-risk alerts
4. **Inventory Monitor** – Stock alerts, reorder recommendations
5. **Forecasting** – Prophet daily + XGBoost monthly + anomaly detection
6. **AI Chat Assistant** – Ask questions in plain English
7. **Reports** – Download Excel reports by year/region

---

## 💡 Sample AI Chat Questions

- "Show top 10 customers"
- "Monthly revenue trend"
- "Revenue by region"
- "Low stock items"
- "Profit margin by category"
- "KPI summary"
- "Sales in 2023"
- "At risk customers"
- "Discount impact on sales"

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11 |
| Database | SQLite (swap → PostgreSQL for prod) |
| ETL | Pandas + SQLAlchemy |
| ML | Scikit-learn, XGBoost, Prophet |
| AI/LLM | OpenAI GPT-3.5 + Rule Engine |
| Dashboard | Streamlit + Plotly |
| Reports | openpyxl (Excel) |
| Version Control | Git + GitHub |

---

## ✅ Deliverables Checklist (BloomfieldX)

- [x] GitHub Repository with clean structure
- [x] Architecture diagram (in README)
- [x] ETL Pipeline (Extract → Transform → Load)
- [x] Star Schema Data Warehouse
- [x] SQL Analytics queries
- [x] ML Models (Forecast + Churn + Anomaly)
- [x] AI NL→SQL Chatbot
- [x] Executive Streamlit Dashboard (7 pages)
- [x] Automated Excel Reports with download
- [x] Full documentation

---

## 👤 About This Project

This project simulates a real consulting engagement for **ABC Retail Pvt Ltd** (100 stores, ₹500Cr ARR).  
It demonstrates end-to-end capabilities in:
- **Data Engineering** (ETL, Star Schema, SQL)
- **Business Intelligence** (KPIs, dashboards, drill-down)
- **Predictive Analytics** (forecasting, churn, anomaly)
- **AI/LLM Integration** (natural language to SQL)
- **Executive Reporting** (automated, downloadable)

---

*Built with ❤️ for BloomfieldX consulting demo*

# 🛒 E-commerce Sales Dashboard

A premium, interactive sales analytics dashboard built with **Streamlit** and **Plotly**, powered by the [UCI Online Retail Dataset](https://archive.ics.uci.edu/ml/datasets/online+retail).

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.18+-3F4F75?logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📊 Dashboard Features

| Feature | Description |
|---------|-------------|
| **KPI Cards** | Total Revenue, Total Orders, Average Order Value (AOV), Unique Customers |
| **Monthly Revenue Trend** | Spline area chart showing revenue over time |
| **Top 10 Products** | Horizontal bar chart of best-selling products by quantity |
| **Orders by Hour** | Bar chart revealing peak purchasing hours |
| **Revenue by Country** | Top 10 countries by revenue |
| **Order Value Distribution** | Histogram of order values (capped at 99th percentile) |
| **Date Range Slicer** | Filter data by custom date range |
| **Country Filter** | Multi-select dropdown to focus on specific markets |
| **Data Preview** | Expandable raw data table |

---

## 🏗️ Project Architecture

```
ecommerce-sales-dashboard/
├── app.py                          # Streamlit dashboard (main entry)
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── .streamlit/
│   └── config.toml                 # Dark theme & server config
│
├── scripts/
│   └── clean_data.py               # Data cleaning pipeline
│
├── data/
│   ├── raw/                        # Place raw dataset here
│   │   ├── Online Retail.xlsx      # (UCI .xlsx format)
│   │   └── data.csv                # (or CSV alternative)
│   │
│   └── processed/
│       └── online_retail_cleaned.csv  # Cleaned output
│
└── assets/                         # Static assets (optional)
```

### Data Flow

```
┌──────────────────┐      ┌──────────────────┐      ┌──────────────────┐
│   Raw Dataset    │ ──►  │  clean_data.py   │ ──►  │  Cleaned CSV     │
│  (.xlsx / .csv)  │      │  (Pandas ETL)    │      │  (42K+ rows)     │
└──────────────────┘      └──────────────────┘      └────────┬─────────┘
                                                             │
                                                             ▼
                                                   ┌──────────────────┐
                                                   │   Streamlit App  │
                                                   │  (app.py)        │
                                                   │  ┌────────────┐  │
                                                   │  │ KPI Cards  │  │
                                                   │  │ Plotly     │  │
                                                   │  │ Charts     │  │
                                                   │  │ Slicers    │  │
                                                   │  └────────────┘  │
                                                   └──────────────────┘
```

---

## 🚀 Quick Start

### 1. Clone & Enter the Project

```bash
cd ecommerce-sales-dashboard
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Add the Dataset

Download the [UCI Online Retail Dataset](https://archive.ics.uci.edu/ml/datasets/online+retail) and place it in `data/raw/`:

```
data/raw/Online Retail.xlsx
```

> **Note:** If no dataset is found, the cleaning script will generate realistic synthetic data for demonstration purposes.

### 4. Run the Data Cleaning Pipeline

```bash
python scripts/clean_data.py
```

**Output:**
```
[INFO] Raw rows: 541,909
[INFO] Removed 9,288 cancellation rows
[INFO] Removed 1,336 non-positive quantity rows
[INFO] Removed 40 invalid UnitPrice rows
[INFO] Filled 135,080 missing CustomerIDs with -1
[INFO] Cleaned rows: 531,245  (removed 10,664 total)
[SUCCESS] Saved cleaned data to data/processed/online_retail_cleaned.csv
```

### 5. Launch the Dashboard

```bash
python -m streamlit run app.py
```

Open your browser to **http://localhost:8501**

---

## 🔧 Data Cleaning Steps

The `scripts/clean_data.py` pipeline performs the following transformations:

| Step | Operation | Rationale |
|------|-----------|-----------|
| 1 | Remove cancellations (`InvoiceNo` starting with `C`) | Exclude returned/voided transactions |
| 2 | Filter `Quantity <= 0` | Remove invalid quantities |
| 3 | Filter `UnitPrice <= 0` | Remove free items and data entry errors |
| 4 | Fill missing `CustomerID` with `-1` | Preserve rows while flagging unknowns |
| 5 | Parse `InvoiceDate` | Ensure consistent datetime format |
| 6 | Compute `TotalAmount = Quantity × UnitPrice` | Key metric for revenue analysis |

---

## 💡 Key Insights from the Dataset

Based on the UCI Online Retail Dataset (Dec 2010 – Dec 2011):

1. **🇬🇧 UK Dominance**: The United Kingdom accounts for ~82% of all revenue, with Germany and France as distant second and third markets.

2. **⏰ Peak Hours**: Orders concentrate between **10 AM – 3 PM**, suggesting a B2B customer base placing orders during business hours.

3. **📈 Seasonal Growth**: Revenue shows a strong upward trend from September through November, driven by holiday season purchasing.

4. **🏆 Product Mix**: Decorative home items (candle holders, lanterns, bunting) dominate the top sellers — indicating a gift-oriented customer base.

5. **💰 Order Values**: The median order value is relatively modest (£200–£400), but long-tail high-value orders significantly boost total revenue.

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| **Python 3.10+** | Core runtime |
| **Pandas** | Data cleaning & transformation |
| **Streamlit** | Dashboard framework |
| **Plotly** | Interactive chart rendering |
| **openpyxl** | Excel file reading |

---

## 📄 License

This project is for educational and demonstration purposes. The UCI Online Retail Dataset is provided by Dr. Daqing Chen, Director of the STML Group, London South Bank University.

**Citation:** Chen, D., Sain, S.L., & Guo, K. (2012). *Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining*. Journal of Database Marketing & Customer Strategy Management, 19(3), 197-208.

# 🚚 Logistic KPI Dashboard

An interactive two-page operations dashboard built with Python and Streamlit to monitor delivery and pickup performance across multiple agent areas in Indonesia.

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://logisticcompany-fqdtbz2cfk94bu23qw2xkd.streamlit.app/)

---

## 📌 Overview

This dashboard was built to provide operations teams with a centralized view of key logistics metrics. It covers two core operational areas — **last-mile delivery performance** and **package pickup performance** — with interactive filters for area, outlet, and date range.

The data covers **March 2026** and spans **50+ agent areas** across Indonesia.

---

## 📄 Pages

### 📦 Page 1 — Delivery Performance
Monitors the end-to-end delivery (TTD) process from dispatch to recipient signature.

**KPI Scorecards**
- Delivery Ontime Rate — with automatic period-over-period comparison
- Total Late Deliveries — with delta vs previous period

**Charts (2×2 grid)**
- Top 10 outlets with the highest late delivery count (horizontal bar)
- Ontime delivery rate trend by agent area over time (line chart)
- Top 5 problem package categories by frequency (treemap)
- HUB clearance delay vs shipment volume per sorting center (bubble scatter)

---

### 🛵 Page 2 — Pickup Performance
Monitors the pickup process from order creation to successful collection.

**KPI Scorecards**
- Total orders requiring pickup
- Total ontime pickups
- Attempt pickup rate
- Ontime pickup rate

**Charts (2×2 grid)**
- Ontime pickup rate trend by agent area over time (line chart)
- Total incoming orders by area (bar chart)
- Top 10 outlets with highest ontime pickup count (horizontal bar)
- Failed pickup reason breakdown (pie chart)

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| Python | Core language |
| Streamlit | Dashboard framework |
| Plotly | Interactive charts |
| Pandas | Data manipulation |
| SQLAlchemy | Database connection |
| SQLite | Raw data storage (local) |
| Git & GitHub | Version control |
| Streamlit Cloud | Deployment |

---

## 📁 Project Structure

```
📁 Logistic_Company/
├── Main Dashboard/
│   ├── Main_Dashboard.py        ← Landing page
│   ├── summary_edited.csv       ← Aggregated delivery data
│   ├── keseluruhan.csv          ← Aggregated pickup data
│   ├── problem_summary.csv      ← Pre-aggregated problem package data
│   ├── hub_summary.csv          ← Pre-aggregated HUB delay data
│   └── pages/
│       ├── Delivery.py          ← Delivery dashboard page
│       └── Pickup.py            ← Pickup dashboard page
└── requirements.txt
```

---

## ⚙️ Data Architecture

The raw data (~5GB SQLite database) was pre-aggregated into lightweight CSV files for deployment:

- `summary_edited.csv` — daily aggregated delivery metrics per outlet
- `keseluruhan.csv` — daily aggregated pickup metrics per outlet
- `problem_summary.csv` — problem package counts by type and area
- `hub_summary.csv` — average departure delays per sorting center

This approach keeps the deployed app fast and avoids large file size limitations on cloud platforms.

---

## 🚀 Run Locally

**1. Clone the repository**
```bash
git clone https://github.com/IphenTephen/Logistic_Company.git
cd Logistic_Company
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Run the app**
```bash
streamlit run "Main Dashboard/Main_Dashboard.py"
```

---

## 📦 Requirements

```
streamlit
pandas
plotly
sqlalchemy
streamlit-extras
openpyxl
```

---

## ✨ Features

- **Period-over-period KPI comparison** — automatically compares current date range against the equivalent previous period
- **Dynamic sidebar filters** — filter by agent area, outlet, and date range across all charts simultaneously
- **Responsive 2×2 chart grid** — clean layout optimized for wide screen monitoring
- **Pre-aggregated data pipeline** — raw 5GB database pre-processed into lightweight CSVs for fast load times
- **Two-page navigation** — separate pages for delivery and pickup with consistent filter behavior

---

## 👤 Author

**Christopher Stephen**
- GitHub: [@IphenTephen](https://github.com/IphenTephen)
- LinkedIn: [christopher-stephen](https://www.linkedin.com/in/christopher-stephen-786652108/)

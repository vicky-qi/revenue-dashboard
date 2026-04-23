# Logistics & Product Pro

A dynamic e-commerce analytics dashboard built with Streamlit and Plotly. Upload any CSV dataset and instantly generate an interactive analytics view — no code required.

## Live Demo

[**Open Dashboard →**](https://vicky-qi-revenue-dashboard.streamlit.app)

## Features

- **Upload any CSV** — works with any e-commerce dataset; columns are auto-detected
- **Row count on upload** — each file card shows filename + row count immediately after upload
- **4 KPI cards** — Late Deliveries, Total Purchases, Total Customers, Total Revenue
- **Trend Analysis** — line chart switchable between Revenue, Purchases, or Late Deliveries; toggle Weekly / Monthly
- **Top Product Categories** — horizontal bar chart of the 10 most-ordered categories
- **Customer Ordering Heatmap** — 24-hour × 7-day grid showing when customers place orders
- **Smart column detection** — automatically finds date, revenue, order ID, city, and category columns
- **Demo mode** — loads bundled sample data if no files are uploaded

## Screenshot

| Upload page | Dashboard |
|---|---|
| Connect your datasets with 3 upload cards | KPIs, trend chart, category bar, heatmap |

## Getting Started

### Run locally

```bash
git clone https://github.com/vicky-qi/revenue-dashboard.git
cd revenue-dashboard
pip install -r requirements.txt
streamlit run dashboard.py
```

Then open http://localhost:8501 in your browser.

### Deploy to Streamlit Cloud (free)

1. Fork this repo
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub
3. Click **New app** → select your fork → set main file to `dashboard.py`
4. Click **Deploy**

## File Structure

```
revenue-dashboard/
├── dashboard.py          # Main Streamlit app
├── requirements.txt      # Python dependencies
├── Copy of orders_rev_df.csv      # Sample: orders
├── Copy of df_OrderItems.csv      # Sample: order items
├── Copy of df_Products.csv        # Sample: products
├── Copy of df_Customers.csv       # Sample: customers
└── Copy of df_Payments.csv        # Sample: payments
```

## CSV Format

The dashboard auto-detects columns, but works best when your files include:

| File | Key columns |
|---|---|
| **Orders** | `order_id`, `customer_id`, `order_purchase_timestamp`, `order_status` |
| **Order Items** | `order_id`, `product_id`, `price` |
| **Products** | `product_id`, `product_category_name` |
| **Customers** *(optional)* | `customer_id`, `customer_city` |
| **Payments** *(optional)* | `order_id`, `payment_value` |

## Tech Stack

- [Streamlit](https://streamlit.io) — web app framework
- [Plotly](https://plotly.com/python/) — interactive charts
- [Pandas](https://pandas.pydata.org) — data processing

## Built for

COMM 413 Industry Seminar · Week 3 · VP of Revenue analytics dashboard project

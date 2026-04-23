import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

st.set_page_config(page_title="Revenue Dashboard", layout="wide", page_icon="📊")

DATA_DIR = os.path.dirname(__file__)

@st.cache_data
def load_data():
    orders = pd.read_csv(os.path.join(DATA_DIR, "Copy of orders_rev_df.csv"), parse_dates=["order_purchase_timestamp"])
    customers = pd.read_csv(os.path.join(DATA_DIR, "Copy of df_Customers.csv"))
    payments = pd.read_csv(os.path.join(DATA_DIR, "Copy of df_Payments.csv"))
    order_items = pd.read_csv(os.path.join(DATA_DIR, "Copy of df_OrderItems.csv"))
    products = pd.read_csv(os.path.join(DATA_DIR, "Copy of df_Products.csv"))

    # Aggregate payments per order (some orders have multiple payment rows)
    payment_totals = payments.groupby("order_id")["payment_value"].sum().reset_index()

    # Master join
    df = (
        orders
        .merge(customers, on="customer_id", how="left")
        .merge(payment_totals, on="order_id", how="left")
    )
    df["month"] = df["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp()
    df["is_sao_paulo"] = df["customer_city"].str.lower().str.strip() == "sao paulo"

    return df, order_items, products

df, order_items, products = load_data()

# ── Sidebar filters ──────────────────────────────────────────────────────────
st.sidebar.title("Filters")

min_date, max_date = df["month"].min(), df["month"].max()
date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

statuses = ["All"] + sorted(df["order_status"].dropna().unique().tolist())
selected_status = st.sidebar.selectbox("Order status", statuses)

# Apply filters
mask = (df["month"] >= pd.Timestamp(date_range[0])) & (df["month"] <= pd.Timestamp(date_range[1]))
if selected_status != "All":
    mask &= df["order_status"] == selected_status
filtered = df[mask]

# ── Header ───────────────────────────────────────────────────────────────────
st.title("📊 Revenue Executive Dashboard")
st.caption("High-level overview for the VP of Revenue · data updated from CSV files")

# ── KPI cards ────────────────────────────────────────────────────────────────
total_revenue = filtered["payment_value"].sum()
total_orders = filtered["order_id"].nunique()
sp_pct_overall = filtered["is_sao_paulo"].mean() * 100
avg_order_value = total_revenue / total_orders if total_orders else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("💰 Total Revenue", f"R$ {total_revenue:,.0f}")
k2.metric("📦 Total Orders", f"{total_orders:,}")
k3.metric("🏙️ Sao Paulo Customers", f"{sp_pct_overall:.1f}%")
k4.metric("🧾 Avg Order Value", f"R$ {avg_order_value:,.2f}")

st.divider()

# ── Row 1: Sales by month & Order volume by month ────────────────────────────
monthly_sales = (
    filtered.groupby("month")["payment_value"].sum().reset_index()
    .rename(columns={"payment_value": "Revenue (R$)"})
)
monthly_orders = (
    filtered.groupby("month")["order_id"].nunique().reset_index()
    .rename(columns={"order_id": "Order Count"})
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Sales Revenue by Month")
    fig_sales = px.line(
        monthly_sales, x="month", y="Revenue (R$)",
        markers=True, color_discrete_sequence=["#2563EB"],
    )
    fig_sales.update_layout(xaxis_title="Month", yaxis_title="Revenue (R$)", hovermode="x unified")
    st.plotly_chart(fig_sales, use_container_width=True)

with col2:
    st.subheader("Order Volume by Month")
    fig_orders = px.bar(
        monthly_orders, x="month", y="Order Count",
        color_discrete_sequence=["#7C3AED"],
    )
    fig_orders.update_layout(xaxis_title="Month", yaxis_title="Orders", hovermode="x unified")
    st.plotly_chart(fig_orders, use_container_width=True)

# ── Row 2: Top 10 products & Sao Paulo % by month ───────────────────────────
# Filter order_items to only orders in the filtered date range
valid_order_ids = filtered["order_id"].unique()
filtered_items = order_items[order_items["order_id"].isin(valid_order_ids)]

top10 = (
    filtered_items.merge(products[["product_id", "product_category_name"]], on="product_id", how="left")
    .groupby("product_category_name")["order_id"].count()
    .reset_index()
    .rename(columns={"order_id": "Units Sold", "product_category_name": "Product Category"})
    .sort_values("Units Sold", ascending=False)
    .head(10)
)

sp_monthly = (
    filtered.groupby("month")
    .agg(total=("order_id", "count"), sp=("is_sao_paulo", "sum"))
    .reset_index()
)
sp_monthly["SP %"] = sp_monthly["sp"] / sp_monthly["total"] * 100

col3, col4 = st.columns(2)

with col3:
    st.subheader("Top 10 Most-Ordered Products")
    fig_top10 = px.bar(
        top10.sort_values("Units Sold"), x="Units Sold", y="Product Category",
        orientation="h", color="Product Category",
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig_top10.update_layout(yaxis_title="Product Category Name", showlegend=False)
    st.plotly_chart(fig_top10, use_container_width=True)

with col4:
    st.subheader("% of Customers from Sao Paulo by Month")
    fig_sp = px.area(
        sp_monthly, x="month", y="SP %",
        color_discrete_sequence=["#059669"],
    )
    fig_sp.update_layout(xaxis_title="Month", yaxis_title="Sao Paulo %", hovermode="x unified")
    fig_sp.update_yaxes(ticksuffix="%")
    st.plotly_chart(fig_sp, use_container_width=True)

# ── Row 3: Bonus — Revenue by product category & payment type breakdown ──────
st.divider()
st.subheader("Additional Insights")

col5, col6 = st.columns(2)

with col5:
    cat_revenue = (
        filtered_items.merge(products[["product_id", "product_category_name"]], on="product_id", how="left")
        .groupby("product_category_name")["price"].sum()
        .reset_index()
        .rename(columns={"price": "Revenue (R$)", "product_category_name": "Category"})
        .sort_values("Revenue (R$)", ascending=False)
        .head(10)
    )
    fig_cat = px.pie(
        cat_revenue, names="Category", values="Revenue (R$)",
        title="Revenue Share by Product Category (Top 10)",
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig_cat.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig_cat, use_container_width=True)

with col6:
    payment_type = (
        df[df["order_id"].isin(valid_order_ids)]
        .merge(
            pd.read_csv(os.path.join(DATA_DIR, "Copy of df_Payments.csv"))[["order_id","payment_type"]].drop_duplicates("order_id"),
            on="order_id", how="left"
        )
        .groupby("payment_type")["order_id"].count()
        .reset_index()
        .rename(columns={"order_id": "Orders", "payment_type": "Payment Type"})
    )
    fig_pay = px.bar(
        payment_type.sort_values("Orders", ascending=True),
        x="Orders", y="Payment Type", orientation="h",
        title="Orders by Payment Type",
        color_discrete_sequence=["#F59E0B"],
    )
    st.plotly_chart(fig_pay, use_container_width=True)

st.caption("Built with Streamlit & Plotly · CSV data source")

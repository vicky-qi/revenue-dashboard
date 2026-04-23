import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(page_title="E-Commerce Analytics", layout="wide", page_icon="🛒")

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    body, .stApp { background-color: #f8f9fb; }
    .block-container { padding: 2rem 3rem; }
    h1 { font-size: 1.8rem; font-weight: 700; color: #1a1a2e; }
    h2, h3 { color: #1a1a2e; font-weight: 600; }
    .kpi-card {
        background: white;
        border-radius: 12px;
        padding: 1.4rem 1.6rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
        text-align: center;
    }
    .kpi-label { font-size: 0.78rem; color: #888; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.3rem; }
    .kpi-value { font-size: 2rem; font-weight: 700; color: #1a1a2e; }
    .kpi-sub   { font-size: 0.78rem; color: #aaa; margin-top: 0.2rem; }
    .section-card {
        background: white;
        border-radius: 12px;
        padding: 1.4rem 1.6rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
        margin-bottom: 1.2rem;
    }
    .stSelectbox label, .stRadio label { font-size: 0.82rem; color: #555; }
    div[data-testid="stMetric"] { display: none; }
</style>
""", unsafe_allow_html=True)

DATA_DIR = os.path.dirname(__file__)

@st.cache_data
def load_data():
    orders   = pd.read_csv(os.path.join(DATA_DIR, "Copy of orders_rev_df.csv"),
                           parse_dates=["order_purchase_timestamp"])
    customers  = pd.read_csv(os.path.join(DATA_DIR, "Copy of df_Customers.csv"))
    payments   = pd.read_csv(os.path.join(DATA_DIR, "Copy of df_Payments.csv"))
    order_items= pd.read_csv(os.path.join(DATA_DIR, "Copy of df_OrderItems.csv"))
    products   = pd.read_csv(os.path.join(DATA_DIR, "Copy of df_Products.csv"))

    payment_totals = payments.groupby("order_id")["payment_value"].sum().reset_index()

    df = (
        orders
        .merge(customers,      on="customer_id", how="left")
        .merge(payment_totals, on="order_id",    how="left")
    )
    df["month"]       = df["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp()
    df["week"]        = df["order_purchase_timestamp"].dt.to_period("W").dt.to_timestamp()
    df["hour"]        = df["order_purchase_timestamp"].dt.hour
    df["day_of_week"] = df["order_purchase_timestamp"].dt.day_name()
    df["is_sao_paulo"]= df["customer_city"].str.lower().str.strip() == "sao paulo"
    df["is_late"]     = pd.to_datetime(df["order_delivered_timestamp"], errors="coerce") > \
                        pd.to_datetime(df["order_estimated_delivery_date"], errors="coerce")

    return df, order_items, products

df, order_items, products = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Controls")
    granularity = st.radio("Time granularity", ["Monthly", "Weekly"], horizontal=True)
    min_d, max_d = df["month"].min(), df["month"].max()
    date_range = st.date_input("Date range", value=(min_d, max_d), min_value=min_d, max_value=max_d)
    statuses = ["All"] + sorted(df["order_status"].dropna().unique().tolist())
    status_sel = st.selectbox("Order status", statuses)
    if st.button("🔄 Reset All"):
        st.rerun()

# Apply filters
mask = (df["month"] >= pd.Timestamp(date_range[0])) & (df["month"] <= pd.Timestamp(date_range[1]))
if status_sel != "All":
    mask &= df["order_status"] == status_sel
filtered = df[mask]
valid_ids = filtered["order_id"].unique()
filtered_items = order_items[order_items["order_id"].isin(valid_ids)]

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# 🛒 E-Commerce Analytics Dashboard")
st.markdown("<p style='color:#888;margin-top:-0.8rem;'>Revenue overview · updated from CSV data</p>", unsafe_allow_html=True)
st.markdown("---")

# ── KPI Cards ─────────────────────────────────────────────────────────────────
total_rev    = filtered["payment_value"].sum()
total_orders = filtered["order_id"].nunique()
total_cust   = filtered["customer_id"].nunique()
late_pct     = filtered["is_late"].mean() * 100 if len(filtered) else 0
sp_pct       = filtered["is_sao_paulo"].mean() * 100 if len(filtered) else 0
avg_order    = total_rev / total_orders if total_orders else 0

k1, k2, k3, k4, k5 = st.columns(5)
cards = [
    (k1, "Total Revenue",    f"R$ {total_rev:,.0f}",  "all time"),
    (k2, "Total Orders",     f"{total_orders:,}",      "unique orders"),
    (k3, "Total Customers",  f"{total_cust:,}",        "unique buyers"),
    (k4, "Sao Paulo %",      f"{sp_pct:.1f}%",         "of customers"),
    (k5, "Late Deliveries",  f"{late_pct:.1f}%",       "of orders"),
]
for col, label, val, sub in cards:
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{val}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Trend Analysis ────────────────────────────────────────────────────────────
time_col = "month" if granularity == "Monthly" else "week"
label    = "Month" if granularity == "Monthly" else "Week"

monthly_rev = filtered.groupby(time_col)["payment_value"].sum().reset_index().rename(
    columns={time_col: label, "payment_value": "Revenue (R$)"})
monthly_ord = filtered.groupby(time_col)["order_id"].nunique().reset_index().rename(
    columns={time_col: label, "order_id": "Order Count"})
trend = monthly_rev.merge(monthly_ord, on=label)

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown("### 📈 Trend Analysis")
metric_sel = st.selectbox("Metric", ["Revenue (R$)", "Order Count"], label_visibility="collapsed")

fig_trend = px.line(
    trend, x=label, y=metric_sel, markers=True,
    color_discrete_sequence=["#4361ee"],
    template="plotly_white",
)
fig_trend.update_traces(line_width=2.5, marker_size=6)
fig_trend.update_layout(
    hovermode="x unified", margin=dict(l=0, r=0, t=10, b=0),
    xaxis_title=label, yaxis_title=metric_sel,
    plot_bgcolor="white", paper_bgcolor="white",
)
st.plotly_chart(fig_trend, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# ── Row 2: Top Categories & Sao Paulo % ──────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown("### 🏆 Top Product Categories")
    top_cats = (
        filtered_items
        .merge(products[["product_id", "product_category_name"]], on="product_id", how="left")
        .groupby("product_category_name")["order_id"].count()
        .reset_index()
        .rename(columns={"order_id": "Units Sold", "product_category_name": "Category"})
        .sort_values("Units Sold", ascending=True)
        .tail(10)
    )
    fig_cat = px.bar(
        top_cats, x="Units Sold", y="Category", orientation="h",
        color="Units Sold", color_continuous_scale="Blues",
        template="plotly_white",
    )
    fig_cat.update_layout(
        coloraxis_showscale=False, margin=dict(l=0, r=0, t=10, b=0),
        plot_bgcolor="white", paper_bgcolor="white",
        yaxis_title="Product Category Name",
    )
    st.plotly_chart(fig_cat, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col_b:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown("### 🏙️ % Customers from Sao Paulo by Month")
    sp_monthly = (
        filtered.groupby("month")
        .agg(total=("order_id","count"), sp=("is_sao_paulo","sum"))
        .reset_index()
    )
    sp_monthly["SP %"] = sp_monthly["sp"] / sp_monthly["total"] * 100
    fig_sp = px.area(
        sp_monthly, x="month", y="SP %",
        color_discrete_sequence=["#06d6a0"],
        template="plotly_white",
    )
    fig_sp.update_layout(
        hovermode="x unified", margin=dict(l=0, r=0, t=10, b=0),
        xaxis_title="Month", yaxis_title="Sao Paulo %",
        plot_bgcolor="white", paper_bgcolor="white",
    )
    fig_sp.update_yaxes(ticksuffix="%")
    st.plotly_chart(fig_sp, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Customer Ordering Heatmap ─────────────────────────────────────────────────
st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown("### 🗓️ Customer Ordering Heatmap  ·  Hour of Day × Day of Week")

day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
heatmap_data = (
    filtered.groupby(["day_of_week", "hour"])["order_id"].count()
    .reset_index()
    .rename(columns={"order_id": "Orders"})
)
heatmap_pivot = (
    heatmap_data.pivot(index="day_of_week", columns="hour", values="Orders")
    .reindex(day_order)
    .fillna(0)
)

fig_heat = go.Figure(go.Heatmap(
    z=heatmap_pivot.values,
    x=[f"{h:02d}:00" for h in heatmap_pivot.columns],
    y=heatmap_pivot.index.tolist(),
    colorscale="Blues",
    hoverongaps=False,
    hovertemplate="Day: %{y}<br>Hour: %{x}<br>Orders: %{z}<extra></extra>",
))
fig_heat.update_layout(
    template="plotly_white",
    xaxis_title="Hour of Day",
    yaxis_title="",
    margin=dict(l=0, r=0, t=10, b=0),
    plot_bgcolor="white", paper_bgcolor="white",
    height=300,
)
st.plotly_chart(fig_heat, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<p style='text-align:center;color:#ccc;font-size:0.75rem;'>Built with Streamlit & Plotly</p>", unsafe_allow_html=True)

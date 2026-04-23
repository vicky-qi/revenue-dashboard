import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(page_title="E-Commerce Analytics", layout="wide", page_icon="🛒")

st.markdown("""
<style>
    body, .stApp { background-color: #f8f9fb; }
    .block-container { padding: 2rem 3rem; }
    h1 { font-size: 1.8rem; font-weight: 700; color: #1a1a2e; }
    .kpi-card {
        background: white; border-radius: 12px; padding: 1.4rem 1.6rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08); text-align: center;
    }
    .kpi-label { font-size: 0.78rem; color: #888; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.3rem; }
    .kpi-value { font-size: 2rem; font-weight: 700; color: #1a1a2e; }
    .kpi-sub   { font-size: 0.78rem; color: #aaa; margin-top: 0.2rem; }
    .section-card {
        background: white; border-radius: 12px; padding: 1.4rem 1.6rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08); margin-bottom: 1.2rem;
    }
    .upload-box {
        background: white; border-radius: 12px; padding: 2rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08); margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────────────────────
def detect_col(cols, keywords, exclude=None, numeric_only=False, df_ref=None):
    """Return first column whose name contains any keyword (case-insensitive)."""
    for kw in keywords:
        for c in cols:
            if exclude and any(ex in c.lower() for ex in exclude):
                continue
            if kw in c.lower():
                if numeric_only and df_ref is not None:
                    if not pd.api.types.is_numeric_dtype(pd.to_numeric(df_ref[c], errors="coerce")):
                        continue
                return c
    return None

def safe_numeric_sum(series):
    return pd.to_numeric(series, errors="coerce").sum()

def col_picker(label, cols, detected, key, allow_none=False):
    options = (["— none —"] + list(cols)) if allow_none else list(cols)
    default = options.index(detected) if detected in options else 0
    return st.selectbox(label, options, index=default, key=key)

PLOT_COLORS = ["#4361ee", "#06d6a0", "#f72585", "#fb8500", "#8338ec"]

# ── Upload Section ────────────────────────────────────────────────────────────
st.markdown("# 🛒 E-Commerce Analytics Dashboard")
st.markdown("<p style='color:#888;margin-top:-0.8rem;margin-bottom:1rem;'>Upload your CSV files to generate the analytics dashboard.</p>", unsafe_allow_html=True)

DATA_DIR = os.path.dirname(__file__)
DEFAULT_FILES = {
    "orders":      "Copy of orders_rev_df.csv",
    "order_items": "Copy of df_OrderItems.csv",
    "products":    "Copy of df_Products.csv",
    "customers":   "Copy of df_Customers.csv",
    "payments":    "Copy of df_Payments.csv",
}

use_defaults = all(os.path.exists(os.path.join(DATA_DIR, f)) for f in DEFAULT_FILES.values())

with st.expander("📂 Upload Data Files", expanded=True):
    st.markdown("Upload one or more CSV files. The dashboard auto-detects columns and adapts to your data.")
    col_u1, col_u2, col_u3 = st.columns(3)
    with col_u1:
        f_main   = st.file_uploader("Main / Orders CSV",    type="csv", key="main")
        f_items  = st.file_uploader("Order Items CSV (optional)", type="csv", key="items")
    with col_u2:
        f_prods  = st.file_uploader("Products CSV (optional)",    type="csv", key="prods")
        f_cust   = st.file_uploader("Customers CSV (optional)",   type="csv", key="cust")
    with col_u3:
        f_pay    = st.file_uploader("Payments CSV (optional)",    type="csv", key="pay")
        if use_defaults:
            st.info("💡 No upload? Default demo data will be used.", icon="ℹ️")

    generate = st.button("🚀 Generate Analytics Dashboard", type="primary", use_container_width=True)

if not generate and "dashboard_ready" not in st.session_state:
    st.stop()

st.session_state["dashboard_ready"] = True

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def read_csv(file_or_path, **kw):
    if hasattr(file_or_path, "read"):
        file_or_path.seek(0)
    return pd.read_csv(file_or_path, **kw)

def load_file(uploaded, default_name):
    if uploaded:
        return read_csv(uploaded)
    path = os.path.join(DATA_DIR, default_name)
    if os.path.exists(path):
        return read_csv(path)
    return None

df_main  = load_file(f_main,  DEFAULT_FILES["orders"])
df_items = load_file(f_items, DEFAULT_FILES["order_items"])
df_prods = load_file(f_prods, DEFAULT_FILES["products"])
df_cust  = load_file(f_cust,  DEFAULT_FILES["customers"])
df_pay   = load_file(f_pay,   DEFAULT_FILES["payments"])

if df_main is None:
    st.error("Please upload at least a main / orders CSV file.")
    st.stop()

all_cols = list(df_main.columns)

# ── Column Mapping ─────────────────────────────────────────────────────────────
with st.expander("🗂️ Column Mapping  ·  auto-detected — adjust if needed", expanded=False):
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        date_col  = col_picker("Date / Timestamp column", all_cols,
                               detect_col(all_cols, ["timestamp","date","time","created","purchase"]), "date_col")
        order_col = col_picker("Order ID column", all_cols,
                               detect_col(all_cols, ["order_id","order","id"]), "order_col")
    with m2:
        rev_col   = col_picker("Revenue / Amount column", all_cols,
                               detect_col(all_cols, ["value","payment","revenue","price","amount","total"],
                                          numeric_only=True, df_ref=df_main), "rev_col")
        cust_col  = col_picker("Customer ID column", all_cols,
                               detect_col(all_cols, ["customer_id","customer","user_id","user"]), "cust_col", allow_none=True)
    with m3:
        city_col  = col_picker("City column", all_cols,
                               detect_col(all_cols, ["city","location","region"]), "city_col", allow_none=True)
        status_col= col_picker("Status column", all_cols,
                               detect_col(all_cols, ["status"]), "status_col", allow_none=True)
    with m4:
        # For items/products: category col
        item_cols = list(df_items.columns) if df_items is not None else []
        prod_cols = list(df_prods.columns) if df_prods is not None else []
        cat_source = col_picker(
            "Category column (items or products table)",
            item_cols + prod_cols + all_cols,
            detect_col(item_cols + prod_cols + all_cols, ["category","product_category","type"]),
            "cat_col", allow_none=True
        )
        city_filter = st.text_input("City to highlight", value="sao paulo")

# ── Merge supplementary tables ─────────────────────────────────────────────────
df = df_main.copy()

# Payments: aggregate by order if a separate payments file exists
if df_pay is not None and order_col in df.columns:
    pay_order = detect_col(list(df_pay.columns), ["order_id","order"])
    pay_val   = detect_col(list(df_pay.columns), ["value","payment","amount","price","total"])
    if pay_order and pay_val:
        pay_agg = df_pay.groupby(pay_order)[pay_val].sum().reset_index()
        pay_agg.columns = [order_col, "_payment_value"]
        df = df.merge(pay_agg, on=order_col, how="left")
        # Use _payment_value if rev_col is missing or has no convertible numeric data
        if (rev_col not in df.columns or
                pd.to_numeric(df[rev_col], errors="coerce").notna().sum() == 0):
            rev_col = "_payment_value"

# Customers: merge city if separate customers file
if df_cust is not None and cust_col and cust_col != "— none —":
    cust_id_col = detect_col(list(df_cust.columns), ["customer_id","customer","user_id"])
    if cust_id_col and city_col and city_col != "— none —":
        cust_city_col = detect_col(list(df_cust.columns), ["city","location"])
        if cust_city_col:
            df = df.merge(df_cust[[cust_id_col, cust_city_col]].rename(
                columns={cust_id_col: cust_col, cust_city_col: "_city"}), on=cust_col, how="left")
            city_col = "_city"

# Category: build from items + products if available
cat_col_resolved = None
if df_items is not None:
    item_order = detect_col(list(df_items.columns), ["order_id","order"])
    item_prod  = detect_col(list(df_items.columns), ["product_id","product"])
    if item_order and order_col in df.columns:
        items_merged = df_items.copy()
        if df_prods is not None and item_prod:
            prod_id  = detect_col(list(df_prods.columns), ["product_id","product"])
            cat_in_prods = detect_col(list(df_prods.columns), ["category","type"])
            if prod_id and cat_in_prods:
                items_merged = items_merged.merge(df_prods[[prod_id, cat_in_prods]], on=item_prod, how="left")
                cat_col_resolved = cat_in_prods
        elif cat_source and cat_source != "— none —" and cat_source in df_items.columns:
            cat_col_resolved = cat_source
        df_items_clean = items_merged.copy()

# Resolve category from main table if not from items
if cat_col_resolved is None and cat_source and cat_source != "— none —" and cat_source in df.columns:
    cat_col_resolved = cat_source

# ── Parse date ─────────────────────────────────────────────────────────────────
if date_col in df.columns:
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df["_month"]       = df[date_col].dt.to_period("M").dt.to_timestamp()
    df["_week"]        = df[date_col].dt.to_period("W").dt.to_timestamp()
    df["_hour"]        = df[date_col].dt.hour
    df["_day_of_week"] = df[date_col].dt.day_name()
    has_date = True
else:
    has_date = False

if city_col and city_col != "— none —" and city_col in df.columns:
    df["_is_highlight_city"] = df[city_col].str.lower().str.strip() == city_filter.lower().strip()

# ── Sidebar filters ────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Controls")
    granularity = st.radio("Time granularity", ["Monthly", "Weekly"], horizontal=True)
    date_range = None
    if has_date:
        valid_months = df["_month"].dropna()
        if len(valid_months) == 0:
            has_date = False
        else:
            min_d = valid_months.min().date()
            max_d = valid_months.max().date()
            picked = st.date_input("Date range", value=(min_d, max_d), min_value=min_d, max_value=max_d)
            # date_input returns a tuple only when both ends are selected
            date_range = picked if isinstance(picked, (list, tuple)) and len(picked) == 2 else (min_d, max_d)
    if status_col and status_col != "— none —" and status_col in df.columns:
        statuses = ["All"] + sorted(df[status_col].dropna().unique().tolist())
        status_sel = st.selectbox("Status filter", statuses)
    else:
        status_sel = "All"
    if st.button("🔄 Reset All"):
        for key in ["dashboard_ready"]:
            st.session_state.pop(key, None)
        st.rerun()

# Apply date & status filters
filtered = df.copy()
if has_date and date_range is not None:
    filtered = filtered[
        (filtered["_month"] >= pd.Timestamp(date_range[0])) &
        (filtered["_month"] <= pd.Timestamp(date_range[1]))
    ]
if status_sel != "All" and status_col in df.columns:
    filtered = filtered[filtered[status_col] == status_sel]

time_col  = "_month" if granularity == "Monthly" else "_week"
time_label = "Month"  if granularity == "Monthly" else "Week"

# ── KPI Cards ──────────────────────────────────────────────────────────────────
st.markdown("---")
total_rev    = safe_numeric_sum(filtered[rev_col]) if rev_col in filtered.columns else 0
total_orders = filtered[order_col].nunique()       if order_col in filtered.columns else len(filtered)
total_cust   = filtered[cust_col].nunique()        if cust_col and cust_col != "— none —" and cust_col in filtered.columns else "—"
city_pct     = filtered["_is_highlight_city"].mean()*100 if "_is_highlight_city" in filtered.columns else None
avg_order    = total_rev / total_orders            if total_orders else 0

kpi_cols = st.columns(5)
kpis = [
    ("Total Revenue",   f"R$ {float(total_rev):,.0f}", "all time"),
    ("Total Orders",    f"{total_orders:,}",     "unique orders"),
    ("Total Customers", f"{total_cust:,}" if isinstance(total_cust, int) else str(total_cust), "unique buyers"),
    (f"{city_filter.title()} %", f"{city_pct:.1f}%" if city_pct is not None else "—", "of customers"),
    ("Avg Order Value", f"R$ {avg_order:,.2f}",  "per order"),
]
for col, (lbl, val, sub) in zip(kpi_cols, kpis):
    with col:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-label">{lbl}</div>
            <div class="kpi-value">{val}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Trend Analysis ─────────────────────────────────────────────────────────────
if has_date and rev_col in filtered.columns:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown("### 📈 Trend Analysis")
    metric_opt = st.selectbox("Metric", ["Revenue", "Order Count"], label_visibility="collapsed")

    if metric_opt == "Revenue":
        trend = filtered.groupby(time_col).apply(
            lambda g: pd.to_numeric(g[rev_col], errors="coerce").sum()
        ).reset_index()
        trend.columns = [time_label, "Value"]
    else:
        trend = filtered.groupby(time_col)[order_col].nunique().reset_index()
        trend.columns = [time_label, "Value"]

    fig_trend = px.line(trend, x=time_label, y="Value", markers=True,
                        color_discrete_sequence=[PLOT_COLORS[0]], template="plotly_white")
    fig_trend.update_traces(line_width=2.5, marker_size=6)
    fig_trend.update_layout(hovermode="x unified", margin=dict(l=0,r=0,t=10,b=0),
                            plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig_trend, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Top Categories & City % ────────────────────────────────────────────────────
ca, cb = st.columns(2)

with ca:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown("### 🏆 Top Product Categories")

    if cat_col_resolved and df_items is not None and item_order in df_items_clean.columns:
        valid_ids = filtered[order_col].unique()
        fi = df_items_clean[df_items_clean[item_order].isin(valid_ids)]
        top_cats = (fi.groupby(cat_col_resolved)[item_order].count()
                    .reset_index()
                    .rename(columns={item_order: "Units Sold", cat_col_resolved: "Category"})
                    .sort_values("Units Sold", ascending=True).tail(10))
    elif cat_col_resolved and cat_col_resolved in filtered.columns:
        top_cats = (filtered.groupby(cat_col_resolved)[order_col].count()
                    .reset_index()
                    .rename(columns={order_col: "Units Sold", cat_col_resolved: "Category"})
                    .sort_values("Units Sold", ascending=True).tail(10))
    else:
        top_cats = None

    if top_cats is not None and len(top_cats):
        fig_cat = px.bar(top_cats, x="Units Sold", y="Category", orientation="h",
                         color="Units Sold", color_continuous_scale="Blues", template="plotly_white")
        fig_cat.update_layout(coloraxis_showscale=False, margin=dict(l=0,r=0,t=10,b=0),
                              plot_bgcolor="white", paper_bgcolor="white",
                              yaxis_title="Product Category Name")
        st.plotly_chart(fig_cat, use_container_width=True)
    else:
        st.info("No category data found. Upload a Products or Items CSV with a category column.")
    st.markdown('</div>', unsafe_allow_html=True)

with cb:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown(f"### 🏙️ % Customers from {city_filter.title()} by Month")

    if "_is_highlight_city" in filtered.columns and has_date:
        sp_monthly = (filtered.groupby("_month")
                      .agg(total=(order_col,"count"), sp=("_is_highlight_city","sum"))
                      .reset_index())
        sp_monthly["City %"] = sp_monthly["sp"] / sp_monthly["total"] * 100
        fig_sp = px.area(sp_monthly, x="_month", y="City %",
                         color_discrete_sequence=[PLOT_COLORS[1]], template="plotly_white")
        fig_sp.update_layout(hovermode="x unified", margin=dict(l=0,r=0,t=10,b=0),
                             xaxis_title="Month", yaxis_title="City %",
                             plot_bgcolor="white", paper_bgcolor="white")
        fig_sp.update_yaxes(ticksuffix="%")
        st.plotly_chart(fig_sp, use_container_width=True)
    else:
        st.info("No city column detected. Set a City column in Column Mapping above.")
    st.markdown('</div>', unsafe_allow_html=True)

# ── Customer Ordering Heatmap ──────────────────────────────────────────────────
if has_date and "_hour" in filtered.columns and "_day_of_week" in filtered.columns:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown("### 🗓️ Customer Ordering Heatmap  ·  Hour of Day × Day of Week")
    day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    hmap = (filtered.groupby(["_day_of_week","_hour"])[order_col].count()
            .reset_index().rename(columns={order_col:"Orders"}))
    pivot = (hmap.pivot(index="_day_of_week", columns="_hour", values="Orders")
             .reindex([d for d in day_order if d in hmap["_day_of_week"].values])
             .fillna(0))
    fig_heat = go.Figure(go.Heatmap(
        z=pivot.values,
        x=[f"{h:02d}:00" for h in pivot.columns],
        y=pivot.index.tolist(),
        colorscale="Blues", hoverongaps=False,
        hovertemplate="Day: %{y}<br>Hour: %{x}<br>Orders: %{z}<extra></extra>",
    ))
    fig_heat.update_layout(template="plotly_white", xaxis_title="Hour of Day",
                           margin=dict(l=0,r=0,t=10,b=0),
                           plot_bgcolor="white", paper_bgcolor="white", height=300)
    st.plotly_chart(fig_heat, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Sales by Month table (optional) ───────────────────────────────────────────
if has_date and rev_col in filtered.columns:
    with st.expander("📋 View raw monthly summary table"):
        summary = (filtered.groupby("_month")
                   .agg(**{"Orders": (order_col,"nunique"), "Revenue (R$)": (rev_col,"sum")})
                   .reset_index().rename(columns={"_month":"Month"}))
        summary["Month"] = summary["Month"].dt.strftime("%b %Y")
        st.dataframe(summary, use_container_width=True)

st.markdown("<p style='text-align:center;color:#ccc;font-size:0.75rem;margin-top:2rem;'>Built with Streamlit & Plotly · Upload any CSV to get started</p>", unsafe_allow_html=True)

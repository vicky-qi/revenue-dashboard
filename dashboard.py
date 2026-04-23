import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(page_title="Logistics & Product Pro", layout="wide", page_icon="📊")

# ── Global CSS — matches reference exactly ────────────────────────────────────
st.markdown("""
<style>
/* Base */
[data-testid="stAppViewContainer"] { background: #f8fafc; }
[data-testid="stHeader"] { display: none; }
footer { display: none; }
.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── Sticky top header ── */
.top-header {
    position: sticky; top: 0; z-index: 100;
    background: white; border-bottom: 1px solid #e2e8f0;
    padding: .9rem 1.5rem;
    display: flex; align-items: center; justify-content: space-between;
}
.top-header .brand { display: flex; align-items: center; gap: .7rem; }
.top-header .logo {
    background: #4f46e5; border-radius: 8px; padding: 7px;
    display: flex; align-items: center; justify-content: center;
}
.top-header h1 { font-size: 1.1rem; font-weight: 800; color: #1e293b; margin: 0; }
.status-pill {
    font-size: .65rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: .08em; padding: .3rem .8rem; border-radius: 999px;
    background: #f1f5f9; color: #64748b;
    display: flex; align-items: center; gap: .4rem;
}
.pulse-dot {
    width: 8px; height: 8px; border-radius: 50%; background: #ef4444;
    animation: pulse 1.5s infinite;
}
.pulse-dot.green { background: #22c55e; animation: none; }
@keyframes pulse { 0%,100%{opacity:1;transform:scale(1)} 50%{opacity:.5;transform:scale(1.2)} }

/* ── Upload page ── */
.upload-wrap { max-width: 860px; margin: 2.5rem auto; padding: 0 1.5rem; }
.upload-title { text-align:center; margin-bottom: 2rem; }
.upload-title h2 { font-size: 1.9rem; font-weight: 900; color: #1e293b; margin:0; }
.upload-title p  { color: #94a3b8; font-size: .88rem; margin-top: .4rem; }
.upload-cards { display: grid; grid-template-columns: repeat(3,1fr); gap: 1.2rem; }
.upload-card {
    background: white; border-radius: 24px;
    border: 2px dashed #e2e8f0;
    padding: 2rem 1.5rem; text-align: center;
    transition: border-color .2s;
}
.upload-card:hover { border-color: #6366f1; }
.card-num { font-size: .65rem; font-weight:700; color:#94a3b8; text-transform:uppercase; letter-spacing:.1em; margin-bottom:.9rem; }
.card-icon { font-size: 2.2rem; margin-bottom: 1rem; }
.file-label {
    display: inline-block; padding: .45rem 1.1rem;
    border-radius: 12px; font-size: .82rem; font-weight: 700; cursor: pointer;
    margin-bottom: .5rem;
}
.file-label-purple { background: #eef2ff; color: #4338ca; }
.file-label-green  { background: #ecfdf5; color: #047857; }
.file-label-orange { background: #fffbeb; color: #b45309; }
.file-status { font-size: .62rem; font-weight:700; color:#94a3b8; text-transform:uppercase; letter-spacing:.1em; margin-top:.4rem; }
.file-status.ok { color: #22c55e; }
.row-badge { display:inline-block; margin-top:.35rem; font-size:.65rem; font-weight:700;
    padding:.2rem .7rem; border-radius:999px; letter-spacing:.04em; }
.gen-btn-wrap { text-align:center; margin-top: 2rem; }

/* ── Dashboard ── */
.dash-wrap  { max-width: 1280px; margin: 0 auto; padding: 1.5rem; }

/* KPI cards */
.kpi-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:1rem; margin-bottom:1.2rem; }
.kpi-card {
    background: white; border-radius: 16px; padding: 1.3rem 1.5rem;
    border: 1px solid #f1f5f9; box-shadow: 0 1px 3px rgba(0,0,0,.04);
}
.kpi-card.accent { background: #4f46e5; border-color: #4f46e5; }
.kpi-label { font-size: .62rem; font-weight:700; color:#94a3b8; text-transform:uppercase; letter-spacing:.1em; margin-bottom:.3rem; }
.kpi-card.accent .kpi-label { color:#a5b4fc; }
.kpi-value { font-size: 1.7rem; font-weight:900; color:#1e293b; }
.kpi-card.accent .kpi-value { color: white; }

/* Controls row */
.controls-card {
    background: white; border-radius: 16px; padding: 1.3rem 1.5rem;
    border: 1px solid #f1f5f9; box-shadow: 0 1px 3px rgba(0,0,0,.04);
    margin-bottom: 1.2rem;
}
.ctrl-label { font-size:.62rem; font-weight:700; color:#94a3b8; text-transform:uppercase; letter-spacing:.1em; margin-bottom:.4rem; }

/* Chart cards */
.chart-grid { display:grid; grid-template-columns:1fr 1fr; gap:1.2rem; margin-bottom:1.2rem; }
.chart-card {
    background:white; border-radius:16px; padding:1.6rem;
    border:1px solid #f1f5f9; box-shadow:0 1px 3px rgba(0,0,0,.04);
}
.chart-title { font-size:.65rem; font-weight:900; color:#1e293b; text-transform:uppercase; letter-spacing:.1em; margin-bottom:1rem; }

/* Heatmap card */
.heatmap-card {
    background:white; border-radius:16px; padding:1.6rem;
    border:1px solid #f1f5f9; box-shadow:0 1px 3px rgba(0,0,0,.04);
    margin-bottom:1.2rem;
}

/* Override Streamlit widget chrome */
[data-testid="stFileUploader"] { margin: 0 !important; }
[data-testid="stFileUploader"] section { border:none !important; padding:0 !important; background:transparent !important; }
[data-testid="stFileUploaderDropzoneInstructions"] { display:none !important; }
[data-testid="stFileUploader"] label { display:none !important; }
div.stSelectbox > label { font-size:.62rem !important; font-weight:700 !important; color:#94a3b8 !important; text-transform:uppercase !important; letter-spacing:.1em !important; }
div.stSelectbox select, div.stSelectbox [data-baseweb="select"] {
    border-radius:12px !important; border:1px solid #e2e8f0 !important;
    background:#f8fafc !important; font-weight:700 !important; font-size:.85rem !important;
}
div.stRadio > label { font-size:.62rem !important; font-weight:700 !important; color:#94a3b8 !important; text-transform:uppercase !important; }
[data-testid="stSidebar"] { display:none !important; }
</style>
""", unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────────────────────
def detect_col(cols, keywords, numeric_only=False, df_ref=None):
    for kw in keywords:
        for c in cols:
            if kw in c.lower():
                if numeric_only and df_ref is not None:
                    if pd.to_numeric(df_ref[c], errors="coerce").notna().sum() == 0:
                        continue
                return c
    return None

def safe_sum(series):
    return pd.to_numeric(series, errors="coerce").sum()

def file_status_html(f, color):
    """Return the status HTML for an upload card."""
    if f is None:
        return '<div class="file-status">No File</div>'
    try:
        f.seek(0)
        n = sum(1 for _ in f) - 1   # subtract header
        f.seek(0)
    except Exception:
        n = "?"
    return (f'<div class="file-status ok">✓ {f.name}</div>'
            f'<div class="row-badge" style="background:{color}1a;color:{color}">'
            f'{n:,} rows</div>')

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT = {
    "orders":  "Copy of orders_rev_df.csv",
    "items":   "Copy of df_OrderItems.csv",
    "products":"Copy of df_Products.csv",
    "customers":"Copy of df_Customers.csv",
    "payments":"Copy of df_Payments.csv",
}
has_demo = all(os.path.exists(os.path.join(DATA_DIR, f)) for f in DEFAULT.values())

# ── Header ────────────────────────────────────────────────────────────────────
ready = "dashboard_ready" in st.session_state
status_cls = "green" if ready else ""
status_txt = "Dashboard Ready" if ready else "Waiting for files..."

st.markdown(f"""
<div class="top-header">
  <div class="brand">
    <div class="logo">
      <svg width="20" height="20" fill="none" stroke="white" stroke-width="2" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" d="M11 3.055A9.001 9.001 0 1020.945 13H11V3.055z"/>
        <path stroke-linecap="round" stroke-linejoin="round" d="M20.488 9H15V3.512A9.025 9.025 0 0120.488 9z"/>
      </svg>
    </div>
    <h1>Logistics &amp; Product Pro</h1>
  </div>
  <div class="status-pill"><div class="pulse-dot {status_cls}"></div>{status_txt}</div>
</div>
""", unsafe_allow_html=True)

# ── Upload page ───────────────────────────────────────────────────────────────
if not ready:
    st.markdown("""
    <div class="upload-wrap">
      <div class="upload-title">
        <h2>Connect Your Datasets</h2>
        <p>Upload all three CSV files to enable the master analytics view.</p>
      </div>
      <div class="upload-cards">
        <div class="upload-card">
          <div class="card-num">1. Orders File</div>
          <div class="card-icon" style="color:#4f46e5">
            <svg width="40" height="40" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
            </svg>
          </div>
    """, unsafe_allow_html=True)
    f_main = st.file_uploader("Upload Orders", type="csv", key="fu_main", label_visibility="collapsed")
    st.markdown(file_status_html(f_main, "#4f46e5") + '</div>', unsafe_allow_html=True)

    st.markdown("""
        <div class="upload-card">
          <div class="card-num">2. Order Items File</div>
          <div class="card-icon" style="color:#059669">
            <svg width="40" height="40" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z"/>
            </svg>
          </div>
    """, unsafe_allow_html=True)
    f_items = st.file_uploader("Upload Items", type="csv", key="fu_items", label_visibility="collapsed")
    st.markdown(file_status_html(f_items, "#059669") + '</div>', unsafe_allow_html=True)

    st.markdown("""
        <div class="upload-card">
          <div class="card-num">3. Products File</div>
          <div class="card-icon" style="color:#d97706">
            <svg width="40" height="40" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"/>
            </svg>
          </div>
    """, unsafe_allow_html=True)
    f_prods = st.file_uploader("Upload Products", type="csv", key="fu_prods", label_visibility="collapsed")
    st.markdown(file_status_html(f_prods, "#d97706") + '</div></div></div>', unsafe_allow_html=True)

    # Optional files
    with st.expander("➕ Optional: Customers & Payments CSV"):
        oc1, oc2 = st.columns(2)
        with oc1: f_cust = st.file_uploader("Customers CSV", type="csv", key="fu_cust")
        with oc2: f_pay  = st.file_uploader("Payments CSV",  type="csv", key="fu_pay")

    _, gc, _ = st.columns([1.5, 2, 1.5])
    with gc:
        can_go = f_main or f_items or f_prods or has_demo
        generate = st.button("Generate Analytics Dashboard", type="primary",
                             use_container_width=True, disabled=not can_go)

    if generate:
        st.session_state.update({
            "dashboard_ready": True,
            "fu_main": f_main, "fu_items": f_items, "fu_prods": f_prods,
            "fu_cust": locals().get("f_cust"), "fu_pay": locals().get("f_pay"),
        })
        st.rerun()
    st.stop()

# ── Restore uploaded files from session ───────────────────────────────────────
f_main  = st.session_state.get("fu_main")
f_items = st.session_state.get("fu_items")
f_prods = st.session_state.get("fu_prods")
f_cust  = st.session_state.get("fu_cust")
f_pay   = st.session_state.get("fu_pay")

# ── Load CSVs ─────────────────────────────────────────────────────────────────
@st.cache_data
def read_csv(path_or_bytes):
    if isinstance(path_or_bytes, str):
        return pd.read_csv(path_or_bytes)
    path_or_bytes.seek(0)
    return pd.read_csv(path_or_bytes)

def load(uploaded, default_key):
    if uploaded: return read_csv(uploaded)
    p = os.path.join(DATA_DIR, DEFAULT[default_key])
    return read_csv(p) if os.path.exists(p) else None

df_orders  = load(f_main,  "orders")
df_items   = load(f_items, "items")
df_prods   = load(f_prods, "products")
df_cust    = load(f_cust,  "customers")
df_pay     = load(f_pay,   "payments")

if df_orders is None:
    st.error("Could not load orders data.")
    st.stop()

all_cols = list(df_orders.columns)

# Detect columns
date_col   = detect_col(all_cols, ["timestamp","purchase","date","time","created"])
order_col  = detect_col(all_cols, ["order_id","order","id"])
cust_col   = detect_col(all_cols, ["customer_id","customer"])
status_col = detect_col(all_cols, ["status"])
deliv_col  = detect_col(all_cols, ["delivered_timestamp","delivered"])
estim_col  = detect_col(all_cols, ["estimated","estimate"])

# Merge payments
df = df_orders.copy()
rev_col = None
if df_pay is not None and order_col:
    po = detect_col(list(df_pay.columns), ["order_id","order"])
    pv = detect_col(list(df_pay.columns), ["value","payment","amount","price","total"],
                    numeric_only=True, df_ref=df_pay)
    if po and pv:
        agg = df_pay.groupby(po)[pv].sum().reset_index()
        agg.columns = [order_col, "_rev"]
        df = df.merge(agg, on=order_col, how="left")
        rev_col = "_rev"
if rev_col is None:
    rev_col = detect_col(all_cols, ["price","revenue","amount","value","total"],
                         numeric_only=True, df_ref=df)

# Merge city from customers
if df_cust is not None and cust_col:
    cid = detect_col(list(df_cust.columns), ["customer_id","customer"])
    cit = detect_col(list(df_cust.columns), ["city","location"])
    if cid and cit:
        df = df.merge(df_cust[[cid, cit]].rename(columns={cid: cust_col, cit: "_city"}),
                      on=cust_col, how="left")

# Parse date
if date_col and date_col in df.columns:
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df["_month"]   = df[date_col].dt.to_period("M").dt.to_timestamp()
    df["_week"]    = df[date_col].dt.to_period("W").dt.to_timestamp()
    df["_hour"]    = df[date_col].dt.hour
    df["_dow"]     = df[date_col].dt.day_name()
    has_date = df["_month"].notna().any()
else:
    has_date = False

# Late deliveries
if deliv_col and estim_col and deliv_col in df.columns and estim_col in df.columns:
    df["_late"] = pd.to_datetime(df[deliv_col], errors="coerce") > \
                  pd.to_datetime(df[estim_col], errors="coerce")
else:
    df["_late"] = False

# ── Dashboard controls (top of dash, not sidebar) ─────────────────────────────
st.markdown('<div class="dash-wrap">', unsafe_allow_html=True)

# Controls row
st.markdown('<div class="controls-card"><div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:1rem">', unsafe_allow_html=True)
cc1, cc2, cc3 = st.columns(3)
with cc1:
    metric_opt = st.selectbox("Metric Type", [
        "Total Purchases (Count)", "Total Revenue (Sum)", "Late Deliveries (Count)"
    ], label_visibility="visible")
with cc2:
    granularity = st.selectbox("Time Granularity", ["Monthly View", "Weekly View"], label_visibility="visible")
with cc3:
    date_col_sel = st.selectbox("Reference Date Column",
        [c for c in all_cols if "date" in c.lower() or "time" in c.lower()] or all_cols,
        label_visibility="visible")
# Back button
if st.button("← New Upload", key="back"):
    for k in list(st.session_state.keys()): st.session_state.pop(k)
    st.rerun()
st.markdown('</div></div>', unsafe_allow_html=True)

# ── KPI Cards ─────────────────────────────────────────────────────────────────
total_rev   = safe_sum(df[rev_col]) if rev_col and rev_col in df.columns else 0
total_ord   = df[order_col].nunique() if order_col else len(df)
total_cust  = df[cust_col].nunique() if cust_col and cust_col in df.columns else 0
late_count  = int(df["_late"].sum())

st.markdown(f"""
<div class="kpi-grid">
  <div class="kpi-card">
    <div class="kpi-label">Late Deliveries</div>
    <div class="kpi-value">{late_count:,}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Total Purchases</div>
    <div class="kpi-value">{total_ord:,}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Total Customers</div>
    <div class="kpi-value">{total_cust:,}</div>
  </div>
  <div class="kpi-card accent">
    <div class="kpi-label">Total Revenue</div>
    <div class="kpi-value">R$ {float(total_rev):,.0f}</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Charts ────────────────────────────────────────────────────────────────────
time_col   = "_month" if "Monthly" in granularity else "_week"
time_label = "Month"  if "Monthly" in granularity else "Week"

ch1, ch2 = st.columns(2)

with ch1:
    st.markdown('<div class="chart-card"><div class="chart-title">Trend Analysis</div>', unsafe_allow_html=True)
    if has_date:
        if "Revenue" in metric_opt:
            trend = df.groupby(time_col).apply(
                lambda g: pd.to_numeric(g[rev_col], errors="coerce").sum()
            ).reset_index() if rev_col else pd.DataFrame()
            y_label = "Revenue (R$)"
        elif "Late" in metric_opt:
            trend = df.groupby(time_col)["_late"].sum().reset_index()
            y_label = "Late Orders"
        else:
            trend = df.groupby(time_col)[order_col].nunique().reset_index()
            y_label = "Purchases"
        if len(trend):
            trend.columns = [time_label, y_label]
            fig = px.line(trend, x=time_label, y=y_label, markers=True,
                          color_discrete_sequence=["#4f46e5"], template="plotly_white")
            fig.update_traces(line_width=2.5, marker_size=6,
                              fill="tozeroy", fillcolor="rgba(79,70,229,0.08)")
            fig.update_layout(margin=dict(l=0,r=0,t=5,b=0), hovermode="x unified",
                              plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No date column detected.")
    st.markdown('</div>', unsafe_allow_html=True)

with ch2:
    st.markdown('<div class="chart-card"><div class="chart-title">Top Product Categories</div>', unsafe_allow_html=True)
    cat_col = None
    cat_df  = None
    if df_items is not None and df_prods is not None:
        io = detect_col(list(df_items.columns), ["order_id","order"])
        ip = detect_col(list(df_items.columns), ["product_id","product"])
        pp = detect_col(list(df_prods.columns), ["product_id","product"])
        pc = detect_col(list(df_prods.columns), ["category","type"])
        if io and ip and pp and pc:
            merged = df_items.merge(df_prods[[pp, pc]], left_on=ip, right_on=pp, how="left")
            cat_df = (merged.groupby(pc)[io].count()
                      .reset_index().rename(columns={io:"Count", pc:"Category"})
                      .sort_values("Count", ascending=True).tail(10))
            cat_col = "Category"
    if cat_df is not None and len(cat_df):
        fig2 = px.bar(cat_df, x="Count", y="Category", orientation="h",
                      color="Count", color_continuous_scale=[[0,"#e0e7ff"],[1,"#4f46e5"]],
                      template="plotly_white")
        fig2.update_layout(coloraxis_showscale=False, margin=dict(l=0,r=0,t=5,b=0),
                           plot_bgcolor="white", paper_bgcolor="white",
                           yaxis_title="")
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("Upload Order Items + Products files to see categories.")
    st.markdown('</div>', unsafe_allow_html=True)

# ── Heatmap ────────────────────────────────────────────────────────────────────
st.markdown('<div class="heatmap-card"><div class="chart-title">Customer Ordering Heatmap</div>', unsafe_allow_html=True)
if has_date and "_hour" in df.columns and "_dow" in df.columns:
    day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    hmap = (df.groupby(["_dow","_hour"])[order_col].count()
              .reset_index().rename(columns={order_col:"Orders"}))
    pivot = (hmap.pivot(index="_dow", columns="_hour", values="Orders")
                 .reindex([d for d in day_order if d in hmap["_dow"].values])
                 .fillna(0))
    fig3 = go.Figure(go.Heatmap(
        z=pivot.values,
        x=[f"{h:02d}" for h in range(24)],
        y=pivot.index.tolist(),
        colorscale=[[0,"#eef2ff"],[0.5,"#818cf8"],[1,"#3730a3"]],
        hoverongaps=False,
        hovertemplate="Day: %{y}<br>Hour: %{x}:00<br>Orders: %{z}<extra></extra>",
        showscale=False,
    ))
    fig3.update_layout(
        template="plotly_white", height=260,
        margin=dict(l=0,r=0,t=5,b=0),
        xaxis=dict(title="Hour of Day", tickmode="array",
                   tickvals=list(range(24)), ticktext=[f"{h:02d}" for h in range(24)],
                   tickfont=dict(size=9, color="#94a3b8")),
        yaxis=dict(tickfont=dict(size=10, color="#64748b")),
        plot_bgcolor="white", paper_bgcolor="white",
    )
    st.plotly_chart(fig3, use_container_width=True)
else:
    st.info("No timestamp data found for heatmap.")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)  # close dash-wrap
st.markdown("<p style='text-align:center;color:#cbd5e1;font-size:.72rem;padding:1rem'>Logistics & Product Pro · Built with Streamlit</p>", unsafe_allow_html=True)

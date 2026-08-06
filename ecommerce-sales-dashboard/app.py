"""
E-commerce Sales Dashboard
==========================
A premium Streamlit dashboard for the UCI Online Retail dataset.
Features KPI cards, interactive Plotly charts, and dynamic slicers.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from datetime import datetime

# ─── Page Config ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="E-commerce Sales Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────────
st.markdown("""
<style>
    /* ── Import Google Fonts ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ── Global Overrides ── */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 1rem;
        max-width: 1400px;
    }

    /* ── Sidebar Styling ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #12141D 0%, #1A1D29 100%);
        border-right: 1px solid rgba(108, 99, 255, 0.15);
    }

    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #FFFFFF;
    }

    /* ── Header Banner ── */
    .dashboard-header {
        background: linear-gradient(135deg, #6C63FF 0%, #3F3D99 50%, #2D2B70 100%);
        border-radius: 16px;
        padding: 2rem 2.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 32px rgba(108, 99, 255, 0.25);
        position: relative;
        overflow: hidden;
    }
    .dashboard-header::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -20%;
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, rgba(255,255,255,0.08) 0%, transparent 70%);
        border-radius: 50%;
    }
    .dashboard-header h1 {
        color: #FFFFFF;
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .dashboard-header p {
        color: rgba(255,255,255,0.75);
        font-size: 1rem;
        margin: 0.3rem 0 0 0;
        font-weight: 400;
    }

    /* ── KPI Card ── */
    .kpi-card {
        background: linear-gradient(145deg, #1E2130 0%, #171924 100%);
        border: 1px solid rgba(108, 99, 255, 0.12);
        border-radius: 16px;
        padding: 1.5rem 1.8rem;
        text-align: left;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 20px rgba(0,0,0,0.2);
        position: relative;
        overflow: hidden;
    }
    .kpi-card::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        border-radius: 16px 16px 0 0;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 40px rgba(108, 99, 255, 0.2);
        border-color: rgba(108, 99, 255, 0.3);
    }
    .kpi-card .kpi-icon {
        font-size: 1.8rem;
        margin-bottom: 0.5rem;
        display: inline-block;
    }
    .kpi-card .kpi-label {
        color: #8B8FA3;
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        margin-bottom: 0.35rem;
    }
    .kpi-card .kpi-value {
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
        line-height: 1.1;
    }
    .kpi-card .kpi-sub {
        color: #6B7280;
        font-size: 0.78rem;
        margin-top: 0.4rem;
        font-weight: 400;
    }

    /* Card accent colors */
    .kpi-revenue::after  { background: linear-gradient(90deg, #6C63FF, #A78BFA); }
    .kpi-revenue .kpi-value { color: #A78BFA; }

    .kpi-orders::after   { background: linear-gradient(90deg, #10B981, #34D399); }
    .kpi-orders .kpi-value  { color: #34D399; }

    .kpi-aov::after      { background: linear-gradient(90deg, #F59E0B, #FBBF24); }
    .kpi-aov .kpi-value     { color: #FBBF24; }

    .kpi-customers::after { background: linear-gradient(90deg, #EC4899, #F472B6); }
    .kpi-customers .kpi-value { color: #F472B6; }

    /* ── Section Title ── */
    .section-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #E0E0E0;
        margin: 1.8rem 0 0.8rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid rgba(108, 99, 255, 0.2);
        letter-spacing: -0.3px;
    }

    /* ── Chart Card ── */
    .chart-card {
        background: linear-gradient(145deg, #1E2130 0%, #171924 100%);
        border: 1px solid rgba(108, 99, 255, 0.08);
        border-radius: 16px;
        padding: 1.2rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    }

    /* ── Footer ── */
    .footer {
        text-align: center;
        padding: 2rem 0 1rem;
        color: #4B5563;
        font-size: 0.8rem;
    }
    .footer a { color: #6C63FF; text-decoration: none; }

    /* ── Hide Streamlit branding ── */
    #MainMenu { visibility: hidden; }
    header { visibility: hidden; }
    footer { visibility: hidden; }

    /* ── Dataframe styling ── */
    .stDataFrame { border-radius: 12px; overflow: hidden; }

    /* ── Divider ── */
    hr { border-color: rgba(108, 99, 255, 0.1); }
</style>
""", unsafe_allow_html=True)


# ─── Data Loading ────────────────────────────────────────────────────
@st.cache_data(ttl=600)
def load_data():
    """Load the cleaned dataset."""
    base = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base, "data", "processed", "online_retail_cleaned.csv")
    if not os.path.exists(path):
        st.error(
            "⚠️ Cleaned data not found. Please run `python scripts/clean_data.py` first."
        )
        st.stop()
    df = pd.read_csv(path, parse_dates=["InvoiceDate"])
    return df


df = load_data()

# ─── Sidebar ─────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🛒 Dashboard Controls")
    st.markdown("---")

    # Date Range Slicer
    st.markdown("### 📅 Date Range")
    min_date = df["InvoiceDate"].min().date()
    max_date = df["InvoiceDate"].max().date()
    date_range = st.date_input(
        "Select date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="date_range",
    )

    st.markdown("---")

    # Country Slicer
    st.markdown("### 🌍 Country Filter")
    all_countries = sorted(df["Country"].unique().tolist())
    selected_countries = st.multiselect(
        "Select countries",
        options=all_countries,
        default=[],
        placeholder="All countries",
        key="countries",
    )

    st.markdown("---")
    st.markdown(
        "<p style='color:#4B5563;font-size:0.75rem;text-align:center;'>"
        "Built with Streamlit + Plotly<br/>UCI Online Retail Dataset</p>",
        unsafe_allow_html=True,
    )

# ─── Apply Filters ───────────────────────────────────────────────────
filtered = df.copy()

# Date filter
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
    filtered = filtered[
        (filtered["InvoiceDate"].dt.date >= start)
        & (filtered["InvoiceDate"].dt.date <= end)
    ]

# Country filter
if selected_countries:
    filtered = filtered[filtered["Country"].isin(selected_countries)]


# ─── Helpers ─────────────────────────────────────────────────────────
def format_currency(val):
    if val >= 1_000_000:
        return f"${val/1_000_000:.2f}M"
    elif val >= 1_000:
        return f"${val/1_000:.1f}K"
    return f"${val:.2f}"


def format_number(val):
    if val >= 1_000_000:
        return f"{val/1_000_000:.2f}M"
    elif val >= 1_000:
        return f"{val/1_000:.1f}K"
    return f"{val:,.0f}"


PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#E0E0E0", size=12),
    margin=dict(l=40, r=20, t=40, b=40),
    xaxis=dict(gridcolor="rgba(108,99,255,0.06)", zerolinecolor="rgba(108,99,255,0.1)"),
    yaxis=dict(gridcolor="rgba(108,99,255,0.06)", zerolinecolor="rgba(108,99,255,0.1)"),
    hoverlabel=dict(bgcolor="#1E2130", font_size=13, font_family="Inter"),
)


# ─── Header ──────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="dashboard-header">
        <h1>📊 E-commerce Sales Dashboard</h1>
        <p>UCI Online Retail Dataset &nbsp;·&nbsp; Interactive Analytics &nbsp;·&nbsp; Real-time Filtering</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── KPI Cards ───────────────────────────────────────────────────────
total_revenue = filtered["TotalAmount"].sum()
total_orders = filtered["InvoiceNo"].nunique()
aov = total_revenue / total_orders if total_orders > 0 else 0
unique_customers = filtered[filtered["CustomerID"] != -1]["CustomerID"].nunique()

k1, k2, k3, k4 = st.columns(4, gap="medium")

with k1:
    st.markdown(
        f"""
        <div class="kpi-card kpi-revenue">
            <div class="kpi-icon">💰</div>
            <div class="kpi-label">Total Revenue</div>
            <div class="kpi-value">{format_currency(total_revenue)}</div>
            <div class="kpi-sub">{filtered.shape[0]:,} line items</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with k2:
    st.markdown(
        f"""
        <div class="kpi-card kpi-orders">
            <div class="kpi-icon">📦</div>
            <div class="kpi-label">Total Orders</div>
            <div class="kpi-value">{format_number(total_orders)}</div>
            <div class="kpi-sub">Unique invoices</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with k3:
    st.markdown(
        f"""
        <div class="kpi-card kpi-aov">
            <div class="kpi-icon">🎯</div>
            <div class="kpi-label">Avg Order Value</div>
            <div class="kpi-value">{format_currency(aov)}</div>
            <div class="kpi-sub">Per invoice</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with k4:
    st.markdown(
        f"""
        <div class="kpi-card kpi-customers">
            <div class="kpi-icon">👥</div>
            <div class="kpi-label">Unique Customers</div>
            <div class="kpi-value">{format_number(unique_customers)}</div>
            <div class="kpi-sub">Excluding unknown</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ─── Charts Row 1: Monthly Revenue Trend ────────────────────────────
st.markdown('<div class="section-title">📈 Revenue Trends</div>', unsafe_allow_html=True)

monthly = (
    filtered.groupby(filtered["InvoiceDate"].dt.to_period("M"))["TotalAmount"]
    .sum()
    .reset_index()
)
monthly["InvoiceDate"] = monthly["InvoiceDate"].dt.to_timestamp()
monthly.columns = ["Month", "Revenue"]

fig_monthly = go.Figure()
fig_monthly.add_trace(
    go.Scatter(
        x=monthly["Month"],
        y=monthly["Revenue"],
        mode="lines+markers",
        name="Revenue",
        line=dict(color="#6C63FF", width=3, shape="spline"),
        marker=dict(size=8, color="#A78BFA", line=dict(width=2, color="#6C63FF")),
        fill="tozeroy",
        fillcolor="rgba(108,99,255,0.08)",
        hovertemplate="<b>%{x|%b %Y}</b><br>Revenue: $%{y:,.0f}<extra></extra>",
    )
)
fig_monthly.update_layout(
    **PLOTLY_LAYOUT,
    title=dict(text="Monthly Revenue", font=dict(size=16, color="#E0E0E0")),
    height=380,
    showlegend=False,
    xaxis_title="",
    yaxis_title="Revenue ($)",
)

st.markdown('<div class="chart-card">', unsafe_allow_html=True)
st.plotly_chart(fig_monthly, use_container_width=True, key="monthly_revenue")
st.markdown("</div>", unsafe_allow_html=True)

# ─── Charts Row 2: Top Products + Orders by Hour ────────────────────
st.markdown(
    '<div class="section-title">🔍 Product & Temporal Analysis</div>',
    unsafe_allow_html=True,
)

col_left, col_right = st.columns(2, gap="medium")

# Top 10 Best-Selling Products
with col_left:
    top_products = (
        filtered.groupby("Description")["Quantity"]
        .sum()
        .nlargest(10)
        .reset_index()
        .sort_values("Quantity", ascending=True)
    )

    fig_products = go.Figure()
    fig_products.add_trace(
        go.Bar(
            y=top_products["Description"],
            x=top_products["Quantity"],
            orientation="h",
            marker=dict(
                color=top_products["Quantity"],
                colorscale=[
                    [0, "#2D2B70"],
                    [0.5, "#6C63FF"],
                    [1, "#A78BFA"],
                ],
                line=dict(width=0),
                cornerradius=6,
            ),
            hovertemplate="<b>%{y}</b><br>Qty Sold: %{x:,.0f}<extra></extra>",
        )
    )
    fig_products.update_layout(
        **PLOTLY_LAYOUT,
        title=dict(text="Top 10 Best-Selling Products", font=dict(size=15, color="#E0E0E0")),
        height=420,
        showlegend=False,
        xaxis_title="Quantity Sold",
        yaxis_title="",
    )
    fig_products.update_layout(
        yaxis=dict(
            gridcolor="rgba(108,99,255,0.06)",
            tickfont=dict(size=10),
        ),
    )
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(fig_products, use_container_width=True, key="top_products")
    st.markdown("</div>", unsafe_allow_html=True)

# Orders by Hour of Day
with col_right:
    filtered_hour = filtered.copy()
    filtered_hour["Hour"] = filtered_hour["InvoiceDate"].dt.hour
    hourly_orders = (
        filtered_hour.groupby("Hour")["InvoiceNo"]
        .nunique()
        .reindex(range(24), fill_value=0)
        .reset_index()
    )
    hourly_orders.columns = ["Hour", "Orders"]

    # Color bars by intensity
    max_orders = hourly_orders["Orders"].max()
    colors = [
        f"rgba(108,99,255,{0.3 + 0.7*(v/max_orders)})" if max_orders > 0 else "rgba(108,99,255,0.5)"
        for v in hourly_orders["Orders"]
    ]

    fig_hourly = go.Figure()
    fig_hourly.add_trace(
        go.Bar(
            x=hourly_orders["Hour"],
            y=hourly_orders["Orders"],
            marker=dict(color=colors, cornerradius=4),
            hovertemplate="<b>%{x}:00</b><br>Orders: %{y:,.0f}<extra></extra>",
        )
    )
    fig_hourly.update_layout(
        **PLOTLY_LAYOUT,
        title=dict(text="Orders by Hour of Day", font=dict(size=15, color="#E0E0E0")),
        height=420,
        showlegend=False,
        xaxis_title="Hour of Day",
        yaxis_title="Number of Orders",
    )
    fig_hourly.update_layout(
        xaxis=dict(
            tickmode="linear",
            dtick=2,
            gridcolor="rgba(108,99,255,0.06)",
        ),
    )
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(fig_hourly, use_container_width=True, key="hourly_orders")
    st.markdown("</div>", unsafe_allow_html=True)


# ─── Charts Row 3: Country Breakdown + Revenue Distribution ─────────
st.markdown(
    '<div class="section-title">🌍 Geographic & Distribution Insights</div>',
    unsafe_allow_html=True,
)

col_geo, col_dist = st.columns(2, gap="medium")

# Revenue by Country (Top 10)
with col_geo:
    country_revenue = (
        filtered.groupby("Country")["TotalAmount"]
        .sum()
        .nlargest(10)
        .reset_index()
        .sort_values("TotalAmount", ascending=True)
    )

    fig_country = go.Figure()
    fig_country.add_trace(
        go.Bar(
            y=country_revenue["Country"],
            x=country_revenue["TotalAmount"],
            orientation="h",
            marker=dict(
                color=country_revenue["TotalAmount"],
                colorscale=[[0, "#064E3B"], [0.5, "#10B981"], [1, "#34D399"]],
                cornerradius=6,
            ),
            hovertemplate="<b>%{y}</b><br>Revenue: $%{x:,.0f}<extra></extra>",
        )
    )
    fig_country.update_layout(
        **PLOTLY_LAYOUT,
        title=dict(text="Revenue by Country (Top 10)", font=dict(size=15, color="#E0E0E0")),
        height=400,
        showlegend=False,
        xaxis_title="Revenue ($)",
        yaxis_title="",
    )
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(fig_country, use_container_width=True, key="country_revenue")
    st.markdown("</div>", unsafe_allow_html=True)

# Revenue Distribution (Histogram of order values)
with col_dist:
    order_values = (
        filtered.groupby("InvoiceNo")["TotalAmount"].sum().reset_index()
    )
    # Cap at 99th percentile for better visualization
    cap = order_values["TotalAmount"].quantile(0.99)
    order_values_capped = order_values[order_values["TotalAmount"] <= cap]

    fig_dist = go.Figure()
    fig_dist.add_trace(
        go.Histogram(
            x=order_values_capped["TotalAmount"],
            nbinsx=50,
            marker=dict(
                color="rgba(245, 158, 11, 0.6)",
                line=dict(color="rgba(251, 191, 36, 0.8)", width=1),
            ),
            hovertemplate="Range: $%{x}<br>Orders: %{y}<extra></extra>",
        )
    )
    fig_dist.update_layout(
        **PLOTLY_LAYOUT,
        title=dict(text="Order Value Distribution", font=dict(size=15, color="#E0E0E0")),
        height=400,
        showlegend=False,
        xaxis_title="Order Value ($)",
        yaxis_title="Number of Orders",
    )
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(fig_dist, use_container_width=True, key="order_distribution")
    st.markdown("</div>", unsafe_allow_html=True)

# ─── Data Preview ────────────────────────────────────────────────────
st.markdown(
    '<div class="section-title">📋 Data Preview</div>',
    unsafe_allow_html=True,
)

with st.expander("View raw data sample", expanded=False):
    st.dataframe(
        filtered.head(100).style.format({"TotalAmount": "${:.2f}", "UnitPrice": "${:.2f}"}),
        use_container_width=True,
        height=400,
    )

# ─── Footer ──────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="footer">
        <p>
            🛒 E-commerce Sales Dashboard &nbsp;·&nbsp;
            Powered by <a href="https://streamlit.io" target="_blank">Streamlit</a> &
            <a href="https://plotly.com" target="_blank">Plotly</a> &nbsp;·&nbsp;
            Data: UCI Online Retail Dataset
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

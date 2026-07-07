"""
Sales Performance Dashboard
---------------------------
A single-file Streamlit app that reads data.csv and renders an interactive
sales & profit dashboard: KPIs, regional/category breakdowns, monthly trend,
top products, and cross-cutting filters. Built with Plotly for visuals.

Run locally:
    pip install -r requirements.txt
    streamlit run app.py

Deploy (1-click, free):
    Push this folder to a GitHub repo, then deploy on
    https://share.streamlit.io  (Streamlit Community Cloud) pointing to app.py.
"""

import pandas as pd
import plotly.express as px
import streamlit as st

# ----------------------------------------------------------------------------
# PAGE CONFIG & STYLE
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Sales Performance Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #eaeaea;
        border-radius: 12px;
        padding: 14px 18px 10px 18px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    div[data-testid="stMetricLabel"] {font-size: 0.85rem; color: #6b7280;}
    section[data-testid="stSidebar"] {background-color: #f7f8fa;}
    h1, h2, h3 {font-family: 'Segoe UI', sans-serif;}
    .footer-note {color: #9ca3af; font-size: 0.8rem; margin-top: 2rem;}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

PLOTLY_TEMPLATE = "plotly_white"
COLOR_SEQ = px.colors.qualitative.Set2


# ----------------------------------------------------------------------------
# DATA LOADING
# ----------------------------------------------------------------------------
@st.cache_data
def load_data(path: str = "data.csv") -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Order_Date"])
    df["Month"] = df["Order_Date"].dt.to_period("M").dt.to_timestamp()
    df["Month_Label"] = df["Order_Date"].dt.strftime("%b %Y")
    return df


try:
    raw_df = load_data()
except FileNotFoundError:
    st.error("`data.csv` not found. Make sure it sits next to app.py in the project folder.")
    st.stop()

if raw_df.empty:
    st.warning("The dataset is empty — nothing to show yet.")
    st.stop()

# ----------------------------------------------------------------------------
# SIDEBAR — FILTERS
# ----------------------------------------------------------------------------
st.sidebar.title("🔎 Filters")

min_date, max_date = raw_df["Order_Date"].min(), raw_df["Order_Date"].max()
date_range = st.sidebar.date_input(
    "Order date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
# Guard against a single date being selected mid-interaction
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

region_options = sorted(raw_df["Region"].unique())
selected_regions = st.sidebar.multiselect("Region", region_options, default=region_options)

category_options = sorted(raw_df["Category"].unique())
selected_categories = st.sidebar.multiselect("Category", category_options, default=category_options)

st.sidebar.markdown("---")
st.sidebar.caption("Built with Streamlit + Plotly · Demo retail dataset (2024–2025)")

# ----------------------------------------------------------------------------
# APPLY FILTERS
# ----------------------------------------------------------------------------
mask = (
    (raw_df["Order_Date"] >= pd.to_datetime(start_date))
    & (raw_df["Order_Date"] <= pd.to_datetime(end_date))
    & (raw_df["Region"].isin(selected_regions))
    & (raw_df["Category"].isin(selected_categories))
)
df = raw_df.loc[mask].copy()

st.title("📊 Sales Performance Dashboard")
st.caption("Track revenue, profitability, and demand patterns across regions, categories, and time.")

if df.empty:
    st.info("No records match the current filters. Try widening the date range or selections.")
    st.stop()

# ----------------------------------------------------------------------------
# KPI ROW
# ----------------------------------------------------------------------------
total_revenue = df["Sales"].sum()
total_profit = df["Profit"].sum()
profit_margin = (total_profit / total_revenue * 100) if total_revenue else 0
total_orders = len(df)
avg_order_value = total_revenue / total_orders if total_orders else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("💰 Total Revenue", f"${total_revenue:,.0f}")
k2.metric("📈 Total Profit", f"${total_profit:,.0f}")
k3.metric("🧮 Profit Margin", f"{profit_margin:.1f}%")
k4.metric("🧾 Orders", f"{total_orders:,}")
k5.metric("🛒 Avg Order Value", f"${avg_order_value:,.0f}")

st.markdown("---")

# ----------------------------------------------------------------------------
# ROW 1 — Sales by Region | Sales by Category
# ----------------------------------------------------------------------------
c1, c2 = st.columns(2)

with c1:
    st.subheader("Sales by Region")
    region_df = df.groupby("Region", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
    fig_region = px.bar(
        region_df, x="Region", y="Sales", text_auto=".2s",
        color="Region", color_discrete_sequence=COLOR_SEQ, template=PLOTLY_TEMPLATE,
    )
    fig_region.update_layout(showlegend=False, yaxis_title="Revenue ($)", xaxis_title="")
    st.plotly_chart(fig_region, use_container_width=True)

with c2:
    st.subheader("Sales by Category")
    cat_df = df.groupby("Category", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
    fig_cat = px.pie(
        cat_df, names="Category", values="Sales", hole=0.45,
        color_discrete_sequence=COLOR_SEQ, template=PLOTLY_TEMPLATE,
    )
    fig_cat.update_traces(textinfo="percent+label")
    st.plotly_chart(fig_cat, use_container_width=True)

# ----------------------------------------------------------------------------
# ROW 2 — Monthly Trend
# ----------------------------------------------------------------------------
st.subheader("Monthly Revenue & Profit Trend")
trend_df = df.groupby("Month", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
trend_df = trend_df.sort_values("Month")
fig_trend = px.line(
    trend_df, x="Month", y=["Sales", "Profit"], markers=True,
    template=PLOTLY_TEMPLATE, color_discrete_sequence=["#2563eb", "#16a34a"],
)
fig_trend.update_layout(yaxis_title="Amount ($)", xaxis_title="Month", legend_title="")
st.plotly_chart(fig_trend, use_container_width=True)

# ----------------------------------------------------------------------------
# ROW 3 — Top Products
# ----------------------------------------------------------------------------
st.subheader("Top 10 Products by Revenue")
top_products = (
    df.groupby("Product", as_index=False)
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Units=("Quantity", "sum"))
    .sort_values("Sales", ascending=False)
    .head(10)
)
fig_top = px.bar(
    top_products.sort_values("Sales"), x="Sales", y="Product", orientation="h",
    text_auto=".2s", color="Sales", color_continuous_scale="Blues", template=PLOTLY_TEMPLATE,
)
fig_top.update_layout(xaxis_title="Revenue ($)", yaxis_title="", coloraxis_showscale=False)
st.plotly_chart(fig_top, use_container_width=True)

# ----------------------------------------------------------------------------
# DETAIL TABLE (optional, collapsible — keeps things simple for the user)
# ----------------------------------------------------------------------------
with st.expander("🔍 View filtered raw data"):
    st.dataframe(
        df.sort_values("Order_Date", ascending=False)
        .drop(columns=["Month", "Month_Label"])
        .reset_index(drop=True),
        use_container_width=True,
    )
    st.download_button(
        "Download filtered data as CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="filtered_sales_data.csv",
        mime="text/csv",
    )

st.markdown(
    '<p class="footer-note">Sales Dashboard · Demo project · Data is synthetic, generated for '
    'educational / prototyping purposes.</p>',
    unsafe_allow_html=True,
)

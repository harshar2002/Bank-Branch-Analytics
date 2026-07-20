import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent

DB_NAME = os.getenv("MYSQL_DB_NAME", "bank_branch_analytics")
DB_USER = os.getenv("MYSQL_USER", "root")
DB_PASSWORD = os.getenv("MYSQL_PASSWORD", "password")
DB_HOST = os.getenv("MYSQL_HOST", "localhost")
DB_PORT = os.getenv("MYSQL_PORT", "3306")

ENGINE = create_engine(
    f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

st.set_page_config(page_title="Bank Branch Performance Dashboard", layout="wide")
st.title("Bank Branch Performance Dashboard")
st.caption("Synthetic branch analytics for a retail bank finance team")

# Small CSS tweaks to improve responsive layout and prevent element overlap
st.markdown(
    """
    <style>
    /* add some top padding to main container */
    .block-container{padding-top:1rem; padding-bottom:2rem;}
    /* ensure long metric labels wrap instead of overlapping */
    .stMetric > div {white-space: normal !important;}
    /* make metric cards have a sensible min width so they don't collapse */
    .stMetric {min-width: 160px;}
    /* reduce spacing for small screens */
    @media (max-width: 800px) {
        .stMetric {min-width: 120px;}
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def load_data():
    try:
        with ENGINE.connect() as connection:
            branches = pd.read_sql_query("SELECT * FROM branches", connection)
            monthly = pd.read_sql_query("SELECT * FROM monthly_performance", connection)
    except Exception as exc:
        csv_path = ROOT / "data" / "bank_branch_performance_cleaned.csv"
        if not csv_path.exists():
            raise RuntimeError(f"MySQL connection failed and fallback CSV is missing: {exc}") from exc

        st.warning("MySQL was not available, so the dashboard is using the cleaned CSV file instead.")
        df = pd.read_csv(csv_path)
        df["month"] = pd.to_datetime(df["month"])
        branches = df[["branch_id", "branch_name", "city", "region"]].drop_duplicates().copy()
        monthly = df[
            [
                "branch_id",
                "month",
                "transaction_count",
                "transaction_volume",
                "total_deposits",
                "deposit_growth_pct",
                "occupancy_cost",
                "headcount",
                "customer_satisfaction_score",
                "occupancy_cost_outlier",
            ]
        ].copy()

    merged = monthly.merge(branches, on="branch_id", how="left")
    merged["month"] = pd.to_datetime(merged["month"])
    return branches, merged


try:
    branches, monthly = load_data()
except Exception as exc:
    st.error(f"Could not load dashboard data. Please run load_to_mysql.py or ensure the cleaned CSV exists. Error: {exc}")
    st.stop()

# Sidebar filters
cities = sorted(branches["city"].dropna().unique().tolist())
regions = sorted(branches["region"].dropna().unique().tolist())

selected_city = st.sidebar.multiselect("City", cities, default=cities)
selected_region = st.sidebar.multiselect("Region", regions, default=regions)
min_month = monthly["month"].min().to_pydatetime()
max_month = monthly["month"].max().to_pydatetime()
selected_date_range = st.sidebar.date_input(
    "Month range",
    value=(min_month, max_month),
    min_value=min_month,
    max_value=max_month,
)

if isinstance(selected_date_range, tuple) and len(selected_date_range) == 2:
    start_date, end_date = selected_date_range
else:
    start_date, end_date = min_month, max_month

filtered = monthly[
    (monthly["city"].isin(selected_city))
    & (monthly["region"].isin(selected_region))
    & (monthly["month"] >= pd.Timestamp(start_date))
    & (monthly["month"] <= pd.Timestamp(end_date))
]

# KPI cards (use explicit containers to improve responsive behavior)
kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns([1, 1, 1, 1])
with kpi_col1:
    st.metric("Total Deposits", f"₹{filtered['total_deposits'].sum():,.0f}")
with kpi_col2:
    st.metric("Total Transactions", f"{filtered['transaction_count'].sum():,.0f}")
with kpi_col3:
    st.metric("Avg Occupancy Cost", f"₹{filtered['occupancy_cost'].mean():,.0f}")

# At-risk branches
at_risk = []
for branch_id, branch_data in filtered.groupby("branch_id"):
    growth_values = branch_data.sort_values("month")["deposit_growth_pct"].tolist()
    negative_streak = 0
    max_streak = 0
    for value in growth_values:
        if value < 0:
            negative_streak += 1
            max_streak = max(max_streak, negative_streak)
        else:
            negative_streak = 0
    if max_streak >= 2:
        at_risk.append(branch_id)

with kpi_col4:
    st.metric("At-Risk Branches", len(at_risk))

# small spacer to avoid overlap with the charts below
st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

# Charts
st.subheader("Transaction volume by branch")
branch_volume = (
    filtered.groupby(["branch_name", "branch_id"], as_index=False)["transaction_volume"].sum()
)
branch_volume = branch_volume.sort_values("transaction_volume", ascending=False)
fig_bar = px.bar(
    branch_volume,
    x="branch_name",
    y="transaction_volume",
    color="transaction_volume",
    title="Transaction Volume by Branch",
)
# Adjust layout to reduce label overlap on small screens
fig_bar.update_layout(margin=dict(l=40, r=20, t=60, b=140), autosize=True, height=520)
fig_bar.update_xaxes(tickangle=-45, tickfont=dict(size=10), automargin=True)
st.plotly_chart(fig_bar, use_container_width=True)

st.subheader("Deposit growth trend")
region_choice = st.selectbox("Select region for trend", regions)
region_data = filtered[filtered["region"] == region_choice].copy()
trend = region_data.groupby("month", as_index=False)["deposit_growth_pct"].mean()
fig_line = px.line(
    trend,
    x="month",
    y="deposit_growth_pct",
    markers=True,
    title=f"Deposit Growth Trend for {region_choice}",
)
fig_line.update_layout(margin=dict(l=40, r=20, t=60, b=40), autosize=True, height=360)
fig_line.update_yaxes(title="Deposit Growth %")
fig_line.update_xaxes(title="Month")
st.plotly_chart(fig_line, use_container_width=True)

st.subheader("Cost efficiency")
scatter_df = filtered.groupby(["branch_name", "branch_id"], as_index=False).agg(
    transaction_volume=("transaction_volume", "sum"),
    occupancy_cost=("occupancy_cost", "mean"),
)
fig_scatter = px.scatter(
    scatter_df,
    x="transaction_volume",
    y="occupancy_cost",
    hover_name="branch_name",
    title="Occupancy Cost vs Transaction Volume",
)
# hide point text by default to avoid clutter; users can hover to see branch names
fig_scatter.update_traces(textposition="top center", marker=dict(size=8))
fig_scatter.update_layout(margin=dict(l=40, r=20, t=60, b=80), autosize=True, height=480)
st.plotly_chart(fig_scatter, use_container_width=True)

st.subheader("At-risk branches")
at_risk_df = []
for branch_id, branch_data in filtered.groupby("branch_id"):
    branch_data = branch_data.sort_values("month")
    growth_values = branch_data["deposit_growth_pct"].tolist()
    negative_streak = 0
    max_streak = 0
    for value in growth_values:
        if value < 0:
            negative_streak += 1
            max_streak = max(max_streak, negative_streak)
        else:
            negative_streak = 0
    if max_streak >= 2:
        at_risk_df.append(
            {
                "branch_name": branch_data["branch_name"].iloc[0],
                "city": branch_data["city"].iloc[0],
                "region": branch_data["region"].iloc[0],
                "latest_deposit_growth_pct": branch_data["deposit_growth_pct"].iloc[-1],
                "avg_occupancy_cost": branch_data["occupancy_cost"].mean(),
                "total_transaction_volume": branch_data["transaction_volume"].sum(),
            }
        )

if at_risk_df:
    st.dataframe(pd.DataFrame(at_risk_df), use_container_width=True, height=300)
else:
    st.info("No at-risk branches in the current selection.")

import sys
import os

# -------------------------------------------------------
# FIX IMPORT PATH
# -------------------------------------------------------
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import plotly.express as px

from utils.recommendations import generate_recommendations

# -------------------------------------------------------
# CONFIG
# -------------------------------------------------------

st.set_page_config(layout="wide")
st.title("📊 Demand Command Center")
st.caption("AI-Powered Demand Forecasting & Inventory Optimization")

# -------------------------------------------------------
# LOAD DATA
# -------------------------------------------------------

BASE_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

weekly = pd.read_csv(os.path.join(BASE_PATH, "data/forecasts/weekly_forecast.csv"))
monthly = pd.read_csv(os.path.join(BASE_PATH, "data/forecasts/monthly_forecast.csv"))
inventory = pd.read_csv(os.path.join(BASE_PATH, "data/forecasts/inventory_recommendations.csv"))
meta = pd.read_csv(os.path.join(BASE_PATH, "data/processed/meta.csv"))

weekly["date"] = pd.to_datetime(weekly["date"])
last_actual_date = pd.to_datetime(meta["last_actual_date"].iloc[0])

# -------------------------------------------------------
# ₹ FORMAT
# -------------------------------------------------------

def format_currency(x):
    return f"₹{round(x/1e5,1)} L" if x < 1e7 else f"₹{round(x/1e7,2)} Cr"

# -------------------------------------------------------
# FORECAST HORIZON
# -------------------------------------------------------

forecast_start = weekly["date"].min()
forecast_end = weekly["date"].max()

st.subheader(
    f"📌 Forecast Horizon | {forecast_start.strftime('%d %b %Y')} → {forecast_end.strftime('%d %b %Y')}"
)

st.success(f"""
Forecast is generated based on latest available data.

📊 Last Actual Data:
**{last_actual_date.strftime('%d %b %Y')}**

🔮 Forecast Period:
**{forecast_start.strftime('%d %b %Y')} → {forecast_end.strftime('%d %b %Y')}**

All values below represent **future expected demand (Units)**.
""")

# -------------------------------------------------------
# COST
# -------------------------------------------------------

cost_col = next((c for c in ["cost", "unit_cost"] if c in inventory.columns), None)

if cost_col:
    inventory["inventory_value"] = inventory["safety_stock"] * inventory[cost_col]
else:
    inventory["inventory_value"] = inventory["safety_stock"] * 100

# -------------------------------------------------------
# KPI
# -------------------------------------------------------

total_demand = weekly["forecast"].sum()
inventory_value = inventory["inventory_value"].sum()
total_skus = weekly["sku"].nunique()
total_stores = weekly["store"].nunique()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Forecasted Demand (Units)", f"{int(total_demand):,} Units")
col2.metric("Safety Stock Required", format_currency(inventory_value))
col3.metric("Active SKUs", total_skus)
col4.metric("Stores", total_stores)

st.divider()

# -------------------------------------------------------
# 💼 BUSINESS IMPACT INSIGHTS
# -------------------------------------------------------

st.subheader("💼 Business Impact Insights")

# Revenue Calculation
if cost_col:
    weekly["revenue"] = weekly["forecast"] * weekly[cost_col]
else:
    weekly["revenue"] = weekly["forecast"] * 100

# -------------------------------
# TOP REVENUE SKUs
# -------------------------------

top_revenue = weekly.groupby("sku")["revenue"].sum().sort_values(ascending=False).head(5)

top_rev_df = top_revenue.reset_index()
top_rev_df["Revenue (₹)"] = top_rev_df["revenue"].round(0)

st.markdown("### 💰 Top Revenue Generating SKUs")
st.dataframe(top_rev_df[["sku", "Revenue (₹)"]])

# -------------------------------
# LOSS / LOW EFFICIENCY (ENHANCED)
# -------------------------------

inv_summary = inventory.groupby("sku")["inventory_value"].sum().reset_index()
demand_summary = weekly.groupby("sku")["forecast"].sum().reset_index()

merged = inv_summary.merge(demand_summary, on="sku")

# revenue
if cost_col:
    cost_map = inventory.groupby("sku")[cost_col].mean().reset_index()
    merged = merged.merge(cost_map, on="sku", how="left")
    merged["expected_revenue"] = merged["forecast"] * merged[cost_col]
else:
    merged["expected_revenue"] = merged["forecast"] * 100

# potential loss
merged["potential_loss"] = merged["inventory_value"] - merged["expected_revenue"]

# efficiency
merged["efficiency"] = merged["forecast"] / (merged["inventory_value"] + 1)

# classification
merged["status"] = merged.apply(
    lambda x: "Dead Stock" if x["forecast"] < 1 else "Slow Moving",
    axis=1
)

def get_action(row):
    if row["forecast"] == 0:
        return "Stop Procurement"
    elif row["efficiency"] < 0.01:
        return "Reduce Inventory"
    else:
        return "Monitor"

merged["recommended_action"] = merged.apply(get_action, axis=1)

# -------------------------------------------------------
# PLANNING HEALTH SCORE
# -------------------------------------------------------

high_risk_count = len(
    inventory[
        inventory["reorder_point"]
        >
        inventory["reorder_point"].quantile(0.90)
    ]
)

excess_inventory_count = len(
    merged[
        merged["recommended_action"]
        ==
        "Reduce Inventory"
    ]
)

forecast_score = 85

inventory_score = max(
    50,
    100 - (excess_inventory_count * 3)
)

stockout_score = max(
    50,
    100 - (high_risk_count * 5)
)

data_quality_score = 100

planning_score = round(
    (
        forecast_score * 0.4 +
        inventory_score * 0.3 +
        stockout_score * 0.2 +
        data_quality_score * 0.1
    ),
    1
)

inventory_risk_value = (
    merged["potential_loss"]
    .clip(lower=0)
    .sum()
)


loss_skus = merged.sort_values("potential_loss", ascending=False).head(5)

display_df = loss_skus.copy()

display_df["Forecast (Units)"] = display_df["forecast"].round(2)
display_df["Inventory Value (₹)"] = display_df["inventory_value"].round(0)
display_df["Expected Revenue (₹)"] = display_df["expected_revenue"].round(0)
display_df["Potential Loss (₹)"] = display_df["potential_loss"].round(0)

st.markdown("### 📉 High Risk / Loss Making SKUs")

st.dataframe(display_df[[
    "sku",
    "Forecast (Units)",
    "Inventory Value (₹)",
    "Expected Revenue (₹)",
    "Potential Loss (₹)",
    "status",
    "recommended_action"
]])

st.caption("""
Potential Loss = Inventory Value – Expected Revenue  
Indicates capital at risk due to low demand.
""")

st.divider()

st.subheader("🏥 Planning Health")

col_health, col_status = st.columns([1, 3])

col_health.metric(
    "Planning Score",
    f"{planning_score}/100"
)

if planning_score >= 85:
    col_status.success("Excellent Planning Health")
elif planning_score >= 70:
    col_status.warning("Moderate Planning Health")
else:
    col_status.error("High Planning Risk")

st.subheader("🎯 Executive Summary")

st.info(
    f"Reduce inventory for {excess_inventory_count} SKUs"
)

st.info(
    f"Review {format_currency(inventory_risk_value)} inventory at risk"
)

st.info(
    f"Maintain safety stock worth {format_currency(inventory_value)}"
)

if high_risk_count > 0:
    st.info(
        f"Increase stock coverage for {high_risk_count} high-risk SKUs"
    )


# -------------------------------
# STOCKOUT RISK
# -------------------------------

risk_skus = inventory.sort_values("reorder_point", ascending=False).head(5)

st.markdown("### ⚠️ High Stockout Risk SKUs")

risk_df = risk_skus.copy()
risk_df["Reorder Point (Units)"] = risk_df["reorder_point"]
risk_df["Safety Stock (Units)"] = risk_df["safety_stock"]

st.dataframe(risk_df[[
    "sku",
    "Reorder Point (Units)",
    "Safety Stock (Units)"
]])

st.divider()

# -------------------------------------------------------
# DEMAND TREND
# -------------------------------------------------------

st.subheader("📈 Forecasted Demand Trend")

trend = weekly.groupby("date")["forecast"].sum().reset_index()

fig = px.area(trend, x="date", y="forecast")
st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------------
# DECISION RECOMMENDATIONS
# -------------------------------------------------------

st.subheader("🎯 Decision Recommendations")

recommendations = generate_recommendations(weekly, inventory)

high_priority = recommendations[recommendations["action"] != "Maintain"]

st.dataframe(high_priority.sort_values("forecast_demand", ascending=False))

st.divider()

# -------------------------------------------------------
# MONTHLY FORECAST
# -------------------------------------------------------

st.subheader("📅 Monthly Forecast")

fig = px.bar(monthly, x="month", y="forecast", color="store")
st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------------
# DATA
# -------------------------------------------------------

st.subheader("Data")
st.dataframe(weekly)
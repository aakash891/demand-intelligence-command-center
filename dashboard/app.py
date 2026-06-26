import streamlit as st
import pandas as pd
import plotly.express as px
import os

# -------------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------------

st.set_page_config(
    page_title="Demand Planning Command Center",
    layout="wide"
)

st.title("📊 Demand Intelligence Command Center")

# -------------------------------------------------------
# FILE PATHS
# -------------------------------------------------------

BASE_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

forecast_path = os.path.join(BASE_PATH, "data/forecasts/weekly_forecast.csv")
monthly_path = os.path.join(BASE_PATH, "data/forecasts/monthly_forecast.csv")
inventory_path = os.path.join(BASE_PATH, "data/forecasts/inventory_recommendations.csv")

if not os.path.exists(forecast_path):
    st.warning("Run the pipeline first.")
    st.stop()

# -------------------------------------------------------
# LOAD DATA
# -------------------------------------------------------

weekly = pd.read_csv(forecast_path)
monthly = pd.read_csv(monthly_path)
inventory = pd.read_csv(inventory_path)

weekly["date"] = pd.to_datetime(weekly["date"])

# -------------------------------------------------------
# EXECUTIVE KPIs
# -------------------------------------------------------

st.subheader("Executive Overview")

total_demand = weekly["forecast"].sum()
total_skus = weekly["sku"].nunique()
total_stores = weekly["store"].nunique()
inventory_buffer = inventory["safety_stock"].sum()

store_forecast = (
    weekly.groupby("store")["forecast"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)

top_store = store_forecast.iloc[0]["store"]

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Forecast Demand", f"{int(total_demand):,}")
col2.metric("Active SKUs", total_skus)
col3.metric("Stores", total_stores)
col4.metric("Inventory Buffer Units", f"{int(inventory_buffer):,}")

st.divider()

# -------------------------------------------------------
# DEMAND TREND
# -------------------------------------------------------

st.subheader("Demand Outlook")

trend = weekly.groupby("date")["forecast"].sum().reset_index()

fig = px.area(
    trend,
    x="date",
    y="forecast",
    title="Demand Trend"
)

st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------------
# DEMAND INSIGHTS
# -------------------------------------------------------

trend["growth"] = trend["forecast"].pct_change()

latest_growth = trend["growth"].iloc[-1]

st.subheader("Demand Insight Engine")

if latest_growth > 0.2:

    st.success("Demand Spike Detected")

    st.write(f"""
Demand increased by **{round(latest_growth*100,1)}%** compared to the previous period.

Possible Causes:

• Seasonal demand increase  
• Promotions or marketing campaigns  
• New product launches  
• Supply restocking  

Recommended Actions:

• Increase inventory buffer for top SKUs  
• Increase supplier orders  
• Monitor high-demand stores closely  
• Prepare stores for higher sales volume
""")

elif latest_growth < -0.2:

    st.warning("Demand Decline Detected")

    st.write(f"""
Demand decreased by **{round(abs(latest_growth)*100,1)}%**.

Possible Causes:

• End of promotional period  
• Seasonal demand drop  
• Inventory shortages  

Recommended Actions:

• Reduce procurement volume  
• Run targeted promotions  
• Investigate stock availability
""")

else:

    st.info("Demand trend is stable.")

st.divider()

# -------------------------------------------------------
# STORE PERFORMANCE
# -------------------------------------------------------

st.subheader("Store Demand Contribution")

fig = px.bar(
    store_forecast,
    x="store",
    y="forecast",
    title="Demand by Store"
)

st.plotly_chart(fig, use_container_width=True)

st.write(f"""
**Insight**

Store **{top_store}** is currently generating the highest demand.

Recommended Actions:

• Ensure adequate inventory allocation  
• Study customer demand patterns in this store  
• Replicate successful strategies in other stores
""")

st.divider()

# -------------------------------------------------------
# TOP SKU DRIVERS
# -------------------------------------------------------

st.subheader("Top Demand Drivers")

top_skus = (
    weekly.groupby("sku")["forecast"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig = px.bar(
    top_skus,
    x="sku",
    y="forecast",
    title="Top 10 SKUs Driving Demand"
)

st.plotly_chart(fig, use_container_width=True)

st.write("""
**Insight**

A small group of SKUs is driving the majority of demand.

Recommended Actions:

• Prioritize forecasting accuracy for these SKUs  
• Maintain strong supplier relationships  
• Ensure high stock availability
""")

st.divider()

# -------------------------------------------------------
# INVENTORY RISK
# -------------------------------------------------------

st.subheader("Inventory Risk Analysis")

risk = inventory.sort_values("reorder_point", ascending=False).head(10)

fig = px.bar(
    risk,
    x="sku",
    y="reorder_point",
    title="Highest Inventory Risk SKUs"
)

st.plotly_chart(fig, use_container_width=True)

highest_risk_sku = risk.iloc[0]["sku"]

st.write(f"""
**Insight**

SKU **{highest_risk_sku}** requires the highest reorder point.

Recommended Actions:

• Monitor demand volatility for this SKU  
• Increase safety stock if stockouts occur  
• Review supplier lead time
""")

st.divider()

# -------------------------------------------------------
# MONTHLY DEMAND OUTLOOK
# -------------------------------------------------------

st.subheader("Monthly Demand Outlook")

fig = px.bar(
    monthly,
    x="month",
    y="forecast",
    color="store",
    title="Monthly Demand Forecast"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# -------------------------------------------------------
# DEMAND CONCENTRATION
# -------------------------------------------------------

st.subheader("Demand Concentration (Pareto)")

sku_demand = (
    weekly.groupby("sku")["forecast"]
    .sum()
    .sort_values(ascending=False)
)

sku_df = sku_demand.reset_index()

sku_df["cum_pct"] = sku_df["forecast"].cumsum() / sku_df["forecast"].sum()

fig = px.line(
    sku_df,
    x=sku_df.index,
    y="cum_pct",
    title="Pareto Demand Distribution"
)

st.plotly_chart(fig, use_container_width=True)

top_20 = int(len(sku_demand) * 0.2)
pareto_share = sku_demand.head(top_20).sum() / sku_demand.sum()

st.write(f"""
**Insight**

Top 20% of SKUs generate **{round(pareto_share*100,1)}%** of total demand.

Recommended Actions:

• Focus forecasting accuracy on top SKUs  
• Maintain strong supplier reliability for these products  
• Reduce inventory investment in long-tail SKUs
""")

st.divider()

# -------------------------------------------------------
# DATA VIEW
# -------------------------------------------------------

st.subheader("Forecast Data")

st.dataframe(weekly)
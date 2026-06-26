import pandas as pd
from preprocessing.data_layer import build_time_series
from features.feature_engineering import create_features
from models.rf_engine import train_models, forecast
from inventory.safety_stock import safety_stock
from core.portfolio_kpis import portfolio_kpis
from reporting.executive_report import build_report

print("Running Enterprise Forecasting Platform v6")

# -------------------------------------------------------
# 1. BUILD TIME SERIES (RAW → STRUCTURED)
# -------------------------------------------------------

ts = build_time_series("data/raw")
ts["date"] = pd.to_datetime(ts["date"])

ts = ts.sort_values("date")  # 🔥 ensure correct ordering

ts.to_csv("data/processed/time_series.csv", index=False)

# -------------------------------------------------------
# 2. CAPTURE TRUE LAST ACTUAL DATE (CRITICAL FIX)
# -------------------------------------------------------

last_actual_date = ts["date"].iloc[-1]   # 🔥 safer than max()

print("✅ LAST ACTUAL DATE:", last_actual_date)

pd.DataFrame({
    "last_actual_date": [last_actual_date]
}).to_csv("data/processed/meta.csv", index=False)

# -------------------------------------------------------
# 3. FEATURE ENGINEERING
# -------------------------------------------------------

ml = create_features(ts)

# 🔥 ensure date consistency
ml["date"] = pd.to_datetime(ml["date"])

# carry cost if exists
if "cost" in ts.columns:
    ml = ml.merge(
        ts[["sku", "store", "date", "cost"]],
        on=["sku", "store", "date"],
        how="left"
    )

ml.to_csv("data/processed/ml_data.csv", index=False)

# -------------------------------------------------------
# 4. TRAIN MODELS
# -------------------------------------------------------

models = train_models(ml)

# -------------------------------------------------------
# 5. FORECAST (TRUE FUTURE FIX)
# -------------------------------------------------------

print("🚀 Starting Forecast...")

fc = forecast(
    models,
    ml,
    periods=4,
    last_date=last_actual_date   # 🔥 critical
)

# 🔥 DEBUG CHECK (VERY IMPORTANT)
print("📅 Forecast date range:", fc["date"].min(), "→", fc["date"].max())

# attach cost
if "cost" in ml.columns:
    cost_map = ml.groupby("sku")["cost"].mean().reset_index()
    fc = fc.merge(cost_map, on="sku", how="left")

fc.to_csv("data/forecasts/weekly_forecast.csv", index=False)

# -------------------------------------------------------
# 6. MONTHLY FORECAST
# -------------------------------------------------------

fc["month"] = pd.to_datetime(fc["date"]).dt.to_period("M")

monthly = (
    fc.groupby(["store", "sku", "month"])["forecast"]
    .sum()
    .reset_index()
)

monthly.to_csv("data/forecasts/monthly_forecast.csv", index=False)

# -------------------------------------------------------
# 7. INVENTORY OPTIMIZATION
# -------------------------------------------------------

inv = safety_stock(ml)

if "cost" in ml.columns:
    cost_map = ml.groupby("sku")["cost"].mean().reset_index()
    inv = inv.merge(cost_map, on="sku", how="left")

inv.to_csv("data/forecasts/inventory_recommendations.csv", index=False)

# -------------------------------------------------------
# 8. KPI & REPORT
# -------------------------------------------------------

kpis = portfolio_kpis(fc)
build_report("data/forecasts/executive_report.pdf", kpis)

print("✅ Pipeline completed successfully")
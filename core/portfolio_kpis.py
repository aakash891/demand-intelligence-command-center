
def portfolio_kpis(forecast_df):
    total = forecast_df["forecast"].sum()
    by_store = forecast_df.groupby("store")["forecast"].sum().to_dict()
    return {"total_forecast": total, "store_split": by_store}

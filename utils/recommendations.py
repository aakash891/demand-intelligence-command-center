import pandas as pd


def generate_recommendations(forecast_df, inventory_df):

    # aggregate forecast per SKU
    demand = (
        forecast_df.groupby("sku")["forecast"]
        .sum()
        .reset_index()
        .rename(columns={"forecast": "forecast_demand"})
    )

    # merge with inventory
    df = inventory_df.merge(demand, on="sku", how="left")

    df["forecast_demand"] = df["forecast_demand"].fillna(0)

    recommendations = []

    for _, row in df.iterrows():

        sku = row["sku"]
        demand_val = row["forecast_demand"]
        stock = row["safety_stock"]

        if stock > demand_val * 1.5:
            action = "Reduce Inventory"
            reason = "Excess stock relative to forecast demand"
            impact = "Capital locked / risk of dead stock"

        elif demand_val > stock * 1.5:
            action = "Increase Inventory"
            reason = "Demand exceeds available buffer"
            impact = "Risk of stockout / lost sales"

        else:
            action = "Maintain"
            reason = "Inventory aligned with demand"
            impact = "Optimal balance"

        recommendations.append({
            "sku": sku,
            "forecast_demand": round(demand_val, 2),
            "safety_stock": stock,
            "action": action,
            "reason": reason,
            "impact": impact
        })

    return pd.DataFrame(recommendations)
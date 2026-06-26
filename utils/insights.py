# utils/insights.py

import pandas as pd

def detect_column(df, possible_names):
    for col in possible_names:
        if col in df.columns:
            return col
    return None


def demand_change_analysis(df):
    df = df.copy()

    # Detect columns dynamically
    sku_col = detect_column(df, ['sku', 'SKU', 'item_id', 'product_id'])
    store_col = detect_column(df, ['store', 'store_id', 'location'])
    month_col = detect_column(df, ['month', 'Month'])
    forecast_col = detect_column(df, ['forecast', 'prediction'])

    if not all([month_col, forecast_col]):
        return None

    months = sorted(df[month_col].unique())

    if len(months) < 2:
        return None

    prev_month = months[-2]
    curr_month = months[-1]

    prev = df[df[month_col] == prev_month]
    curr = df[df[month_col] == curr_month]

    prev_total = prev[forecast_col].sum()
    curr_total = curr[forecast_col].sum()

    change_pct = ((curr_total - prev_total) / prev_total) * 100

    # Default values (in case columns missing)
    top_sku = "N/A"
    top_store = "N/A"

    # SKU contribution
    if sku_col:
        sku_change = (
            curr.groupby(sku_col)[forecast_col].sum() -
            prev.groupby(sku_col)[forecast_col].sum()
        ).sort_values()

        if not sku_change.empty:
            top_sku = sku_change.index[0]

    # Store contribution
    if store_col:
        store_change = (
            curr.groupby(store_col)[forecast_col].sum() -
            prev.groupby(store_col)[forecast_col].sum()
        ).sort_values()

        if not store_change.empty:
            top_store = store_change.index[0]

    return {
        "change_pct": round(change_pct, 1),
        "prev_month": prev_month,
        "curr_month": curr_month,
        "top_sku": top_sku,
        "top_store": top_store
    }
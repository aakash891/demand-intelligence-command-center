# utils/metrics.py

import pandas as pd

def calculate_forecast_metrics(df):
    df = df.copy()

    if 'actual' not in df.columns:
        # fallback for demo
        df['actual'] = df['forecast'] * 0.9

    df['error'] = df['actual'] - df['forecast']
    df['abs_error'] = abs(df['error'])

    wape = df['abs_error'].sum() / df['actual'].sum()
    bias = df['error'].sum() / df['actual'].sum()

    return round(wape, 3), round(bias, 3)


def calculate_inventory_value(df):
    df = df.copy()

    if 'unit_cost' not in df.columns:
        df['unit_cost'] = 100  # demo assumption

    df['inventory_value'] = df['safety_stock'] * df['unit_cost']

    return df['inventory_value'].sum()
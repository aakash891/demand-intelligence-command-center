# utils/summary.py

def generate_summary(change, wape, bias, inventory):

    direction = "increased" if change > 0 else "declined"

    return f"""
    Demand {direction} by {abs(change)}% month-over-month.

    Forecast accuracy (WAPE): {wape*100:.1f}%.
    Bias: {bias*100:.1f}%.

    Total inventory value is ₹{round(inventory/1e7,2)} Cr.

    Key Risk:
    {'Over-forecasting leading to excess inventory' if bias < 0 else 'Stockout risk due to under-forecasting'}

    Recommended Actions:
    - Adjust procurement based on demand trend
    - Rebalance inventory across stores
    - Focus on high-impact SKUs
    """
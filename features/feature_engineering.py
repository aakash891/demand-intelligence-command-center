
def create_features(df):
    df = df.sort_values(["store","sku","date"])
    df["lag1"] = df.groupby(["store","sku"])["sales"].shift(1)
    df["lag2"] = df.groupby(["store","sku"])["sales"].shift(2)
    df["lag3"] = df.groupby(["store","sku"])["sales"].shift(3)
    df["roll4"] = df.groupby(["store","sku"])["sales"].rolling(4).mean().reset_index(level=[0,1],drop=True)
    df["month"] = df["date"].dt.month
    df = df.dropna()
    return df

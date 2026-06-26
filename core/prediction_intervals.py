
def add_intervals(df, residual_std, z=1.28):
    df["lower"] = df["forecast"] - z * residual_std
    df["upper"] = df["forecast"] + z * residual_std
    return df

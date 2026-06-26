import pandas as pd
import os
from glob import glob


def build_time_series(folder, freq="W-MON"):
    files = glob(os.path.join(folder, "*.csv"))
    frames = []

    for f in files:
        df = pd.read_csv(f)

        df["date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
        df["store"] = df["Branch"]
        df["sku"] = df["Product Code"]

        df["sales"] = pd.to_numeric(df["Qty"], errors="coerce")
        df["sales"] = df["sales"].fillna(0)

        frames.append(df[["date", "store", "sku", "sales"]])

    df = pd.concat(frames)

    df = (
        df.groupby([pd.Grouper(key="date", freq=freq), "store", "sku"])["sales"]
        .sum()
        .reset_index()
    )

    return df
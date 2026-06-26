from sklearn.ensemble import RandomForestRegressor
import pandas as pd


# -------------------------------------------------------
# TRAIN MODELS
# -------------------------------------------------------

def train_models(df):

    models = {}
    feats = ["lag1", "lag2", "lag3", "roll4", "month"]

    for (store, sku), g in df.groupby(["store", "sku"]):

        g = g.sort_values("date").dropna()

        if len(g) < 8:
            continue

        X = g[feats]
        y = g["sales"]

        model = RandomForestRegressor(
            n_estimators=200,
            max_depth=10,
            random_state=42
        )

        model.fit(X, y)
        models[(store, sku)] = model

    return models


# -------------------------------------------------------
# FORECAST (FINAL FIX - TRUE FUTURE HORIZON)
# -------------------------------------------------------

def forecast(models, df, periods=4, last_date=None):

    feats = ["lag1", "lag2", "lag3", "roll4", "month"]
    rows = []

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")

    # -------------------------------------------------------
    # TRUE LAST DATE (FROM RAW DATA VIA PIPELINE)
    # -------------------------------------------------------

    if last_date is None:
        global_last_date = df["date"].iloc[-1]
    else:
        global_last_date = pd.to_datetime(last_date)

    print("📌 Using last actual date:", global_last_date)

    # -------------------------------------------------------
    # GENERATE FUTURE DATES (NO WEEKLY ANCHOR ISSUE)
    # -------------------------------------------------------

    future_dates = [
        global_last_date + pd.Timedelta(weeks=i)
        for i in range(1, periods + 1)
    ]

    # -------------------------------------------------------
    # FORECAST PER SKU-STORE
    # -------------------------------------------------------

    for (store, sku), model in models.items():

        g = df[(df.store == store) & (df.sku == sku)].sort_values("date").copy()

        if len(g) < 4:
            continue

        history = g.copy()

        for future_date in future_dates:

            # -------------------------------
            # CREATE FEATURES
            # -------------------------------

            lag1 = history["sales"].iloc[-1]
            lag2 = history["sales"].iloc[-2]
            lag3 = history["sales"].iloc[-3]

            roll4 = history["sales"].tail(4).mean()

            month = future_date.month

            X = pd.DataFrame([{
                "lag1": lag1,
                "lag2": lag2,
                "lag3": lag3,
                "roll4": roll4,
                "month": month
            }])

            # -------------------------------
            # PREDICT
            # -------------------------------

            pred = model.predict(X)[0]
            pred = max(0, pred)

            # -------------------------------
            # STORE RESULT
            # -------------------------------

            rows.append({
                "store": store,
                "sku": sku,
                "date": future_date,
                "forecast": pred
            })

            # -------------------------------
            # UPDATE HISTORY (RECURSIVE)
            # -------------------------------

            new_row = {
                "store": store,
                "sku": sku,
                "date": future_date,
                "sales": pred
            }

            history = pd.concat([history, pd.DataFrame([new_row])], ignore_index=True)

    return pd.DataFrame(rows)
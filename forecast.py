"""Next-day AQI forecast using the saved model (same features as notebook 04)."""
import joblib
import pandas as pd

SEASONS = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Summer", 4: "Summer",
           5: "Summer", 6: "Monsoon", 7: "Monsoon", 8: "Monsoon", 9: "Monsoon"}


def build_features(df):
    """One row per city and date; forecast_date is the day being predicted."""
    d = df.sort_values(["city", "date"]).reset_index(drop=True)
    aqi = d.groupby("city")["india_aqi_pm"]
    for lag in [1, 2, 3, 7, 14, 30]:
        d[f"aqi_lag_{lag}"] = aqi.shift(lag)
    for window in [7, 14]:
        d[f"aqi_rolling_mean_{window}"] = aqi.transform(
            lambda x: x.shift(1).rolling(window).mean())
    d["current_aqi"] = d["india_aqi_pm"]
    d["forecast_date"] = d["date"] + pd.Timedelta(days=1)
    d["year"] = d["forecast_date"].dt.year
    d["month"] = d["forecast_date"].dt.month
    d["day"] = d["forecast_date"].dt.day
    d["day_of_week"] = d["forecast_date"].dt.dayofweek
    d["season"] = d["month"].map(SEASONS).fillna("Post-Monsoon")
    return d


def load_model(path):
    return joblib.load(path)


def predict(model, rows):
    x = rows[list(model.feature_names_in_)].copy()
    x["weather_code"] = x["weather_code"].astype(str)
    return model.predict(x)

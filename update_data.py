"""Rebuild the dashboard data from data/raw (same merge steps as notebooks 01 and 02)."""
import pandas as pd

air = pd.read_csv("data/raw/air_quality_daily.csv")
weather = pd.read_csv("data/raw/weather_daily.csv")
cities = pd.read_csv("data/raw/cities.csv")

data = air.merge(weather, on=["date", "city"], how="inner", validate="one_to_one")
data = data.merge(cities, on="city", how="left", validate="many_to_one")
data = data.sort_values(["city", "date"]).reset_index(drop=True)

data.to_csv("data/interim/india_aqi_integrated.csv", index=False)
data.to_csv("data/processed/india_aqi_processed.csv", index=False)
print("Rows:", len(data), "| Latest date:", data["date"].max())

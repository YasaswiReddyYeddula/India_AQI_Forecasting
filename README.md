# India Air Quality Dashboard

A Streamlit app for exploring historical daily AQI across Indian cities, pollutant
levels, and the relationship between AQI and observed weather. It also provides
an indicative short-term AQI forecast for a selected city.

## Run locally

From the project root, install the dependencies and start Streamlit:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app\streamlit_app.py
```

The app reads `data\raw\air_quality_daily.csv` and
`data\raw\weather_daily.csv`. A `data\raw\cities.csv` file is optional.

## Forecast notes

The random-forest forecast uses historical AQI lags, trailing averages, and
calendar patterns. Its 30-day mean absolute error is measured on a chronological
holdout, with forecasts generated recursively. Future weather is not supplied to
the model, so forecasts are indicative and are not official AQI predictions.

## Tests

```powershell
python -m unittest discover -s tests
```

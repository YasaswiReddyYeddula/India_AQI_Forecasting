# 🌍 AirAware India: Air Quality Dashboard

An interactive dashboard that analyses air quality in 50 Indian cities and forecasts the next day's AQI. The data refreshes automatically through GitHub Actions.

### 📖 About the Project

Air pollution affects people's health, but raw pollution readings are hard to understand. This project turns daily air quality data from 50 Indian cities into a simple dashboard. Users can see which cities are more polluted, how air quality has changed over time and what the next day's AQI may be.

### 🌫️ What is AQI?

The **Air Quality Index (AQI)** is a single number that describes how polluted the air is. **The higher the number, the worse the air.**

| AQI | Category | Possible health impact |
|---|---|---|
| 0–50 | Good | Minimal impact |
| 51–100 | Satisfactory | Minor breathing discomfort for sensitive people |
| 101–200 | Moderate | Discomfort for people with lung or heart disease, children and older adults |
| 201–300 | Poor | Breathing discomfort for most people on long exposure |
| 301–400 | Very Poor | Respiratory illness on long exposure |
| 401–500 | Severe | Affects healthy people and seriously affects those with existing diseases |

Common pollutants include PM2.5, PM10, NO₂, SO₂, CO and ozone. This project uses a **particulate matter (PM) based AQI**, so its values can differ from the official CPCB AQI.

### 🎯 Objectives

- Explore AQI patterns across Indian cities
- Compare cities and spot pollution trends
- Forecast the next day's AQI using machine learning
- Keep the dashboard data updated automatically


### 🚀 Live Demo

**https://india-aqi-forecasting.onrender.com**

> Hosted on Render's free plan, so the first load can take a little while.

### 📸 Screenshots

#### Overview
<img width="1228" height="882" alt="Screenshot 2027-01-01 132414" src="https://github.com/user-attachments/assets/cb896a19-21a3-43e7-9350-e8d5fb1d3219" />
<img width="1222" height="880" alt="Screenshot 2027-01-01 132459" src="https://github.com/user-attachments/assets/1a9d7d5a-19a5-4c71-a15f-9082f720640c" />
<img width="1230" height="887" alt="Screenshot 2027-01-01 132518" src="https://github.com/user-attachments/assets/3bdaf882-ce2c-4799-b5f4-d4007e1d842e" />


#### Forecast
<img width="1223" height="876" alt="Screenshot 2027-01-01 131853" src="https://github.com/user-attachments/assets/9514bac9-f61b-4c30-9208-cb9f29823932" />
<img width="1230" height="885" alt="Screenshot 2027-01-01 131915" src="https://github.com/user-attachments/assets/af861ae8-179f-4ad4-b335-01762ba05e10" />


### ✨ Features

#### 1. Overview
A quick summary of air quality across India: key figures (cities, average, highest and lowest AQI), an AQI category pie chart, a historical trend chart and a city map with **Latest day** and **Historical average** views.

#### 2. Historical Analysis
Shows how AQI has changed over time, with summary statistics such as average, maximum, minimum and date range.

#### 3. City Analysis
Compares cities by historical average AQI. Select one city to see its average, highest and lowest AQI and its trend.

#### 4. Forecast
Predicts the next day's AQI and category for a selected city, and compares actual with predicted AQI for the last 60 days.

### 🛠️ Tech Stack

- **Language:** Python
- **Data:** pandas
- **Machine learning:** scikit-learn, XGBoost
- **Dashboard:** Streamlit, Plotly
- **Automation:** GitHub Actions, Kaggle API
- **Deployment:** Render

### 📊 Dataset

- **Source:** [India Daily Weather and Air Quality (Kaggle)](https://www.kaggle.com/datasets/akshaykarthickms007/india-daily-weather-and-air-quality)
- **Coverage:** 50 cities, daily records from 5 August 2022 onwards
- **Content:** air quality and weather measurements, joined with city details

### 🔄 Project Workflow

1. **Data understanding:** explore and merge the raw files.
2. **Preprocessing:** clean and check the merged data.
3. **EDA:** study trends and city-wise patterns.
4. **Feature engineering:** lag values, rolling averages, date and season features.
5. **Model training:** compare models using a time-based train/test split.
6. **Evaluation:** check errors by city and AQI category.
7. **Dashboard:** serve the analysis and forecast in Streamlit.

### 📈 Model Results

Test period: 13 February 2026 to 24 December 2026.

| Model | MAE | RMSE | R² |
|---|---|---|---|
| **XGBoost** | **16.42** | **29.72** | **0.852** |
| Random Forest | 16.66 | 30.20 | 0.847 |
| Linear Regression | 16.89 | 30.78 | 0.841 |
| Gradient Boosting | 16.91 | 30.38 | 0.845 |
| Baseline (same as previous day) | 17.33 | 32.89 | 0.818 |

XGBoost has about 5% lower MAE than the baseline. Errors grow with pollution level: MAE is about 8 on Good days and 94 on Severe days.

### ⏱️ Daily Auto-Update

A GitHub Actions workflow (`.github/workflows/update.yml`) is scheduled once a day. It downloads the latest Kaggle data, runs `update_data.py` and commits the processed file if it has changed. Scheduled runs can be delayed, and new data appears only when the Kaggle dataset is updated. The model is not retrained automatically.

### 📁 Project Structure

```
India_AQI_Forecasting/
├── .github/workflows/update.yml
├── .streamlit/config.toml
├── data/
│   ├── raw/            # cities.csv (other raw files come from Kaggle)
│   └── processed/      # data used by the dashboard
├── models/best_aqi_model.pkl
├── notebooks/          # 01 to 06
├── reports/            # model results
|── app.py              # Streamlit dashboard
├── forecast.py         # features and prediction
├── update_data.py      # rebuilds the dashboard data
└── requirements.txt

```

### 💻 Run Locally

```bash
git clone https://github.com/YasaswiReddyYeddula/India_AQI_Forecasting.git
cd India_AQI_Forecasting
pip install -r requirements.txt
streamlit run app.py
```

### ⚠️ Limitations

- AQI here is a PM-based estimate from a Kaggle dataset, **not the official CPCB AQI**. Check CPCB for health decisions.
- Forecasts are weak when AQI rises or falls suddenly.
- Map borders may differ from India's official boundaries.

### 🔮 Future Improvements

- Add weather forecasts as model inputs
- Train with official CPCB station data
- Schedule model retraining
- Add Docker support

### 👤 Author

**Yasaswi Reddy Yeddula**: [GitHub](https://github.com/YasaswiReddyYeddula)
- Aspiring Data Scientist & Data Analyst | Gen AI

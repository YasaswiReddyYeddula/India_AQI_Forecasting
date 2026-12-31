import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ==========================================================
# 1. PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="AirAware India | AQI Analytics",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "processed" / "india_aqi_processed.csv"

# ==========================================================
# 2. THEME
# ==========================================================

BG = "#061426"
SIDEBAR_BG = "#081B31"
PANEL = "#0B213A"
PANEL_BORDER = "#173B5C"
TEXT = "#F4F8FC"
MUTED = "#9CB0C5"
BLUE = "#22C7F2"

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
    }}

    .stApp {{
        background: linear-gradient(135deg, #041020 0%, {BG} 55%, #07182B 100%);
        color: {TEXT};
    }}

    [data-testid="stHeader"] {{
        background: rgba(4, 16, 32, 0.92);
    }}

    [data-testid="stSidebar"] {{
        background: {SIDEBAR_BG};
        border-right: 1px solid #17324D;
    }}

    [data-testid="stSidebar"] > div:first-child {{
        padding-top: 1.6rem;
    }}

    .block-container {{
        max-width: 1700px;
        padding-top: 1.6rem;
        padding-bottom: 2.2rem;
    }}

    h1, h2, h3, h4 {{
        color: {TEXT} !important;
        letter-spacing: -0.35px;
    }}

    p, label, .stCaption {{
        color: {MUTED};
    }}

    [data-testid="stMetric"] {{
        background: linear-gradient(145deg, #0D2947, #0A2038);
        border: 1px solid #19436A;
        border-radius: 15px;
        padding: 17px 19px;
        min-height: 112px;
        box-shadow: 0 8px 22px rgba(0,0,0,0.14);
    }}

    [data-testid="stMetricLabel"] {{
        color: #B7C9DC !important;
        font-weight: 600;
    }}

    [data-testid="stMetricValue"] {{
        color: #F8FBFF !important;
        font-weight: 800;
    }}

    [data-testid="stPlotlyChart"] {{
        background: linear-gradient(145deg, #0B213A, #0A1D34);
        border: 1px solid {PANEL_BORDER};
        border-radius: 16px;
        padding: 8px 8px 2px 8px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.13);
    }}

    div[data-testid="stSelectbox"] > div,
    div[data-testid="stMultiSelect"] > div {{
        background-color: #0D2947;
    }}

    .hero-subtitle {{
        color: #A9BED2;
        font-size: 0.98rem;
        margin-top: -9px;
    }}

    .latest-pill {{
        display: inline-block;
        padding: 8px 13px;
        border: 1px solid #1B4A70;
        border-radius: 22px;
        background: #0C2948;
        color: #D9EAF8;
        font-size: 0.82rem;
        font-weight: 600;
    }}

    .section-note {{
        color: #9CB0C5;
        font-size: 0.84rem;
        padding-top: 8px;
    }}

    .sidebar-brand {{
        color: #F5F9FD;
        font-size: 1.35rem;
        font-weight: 800;
        white-space: nowrap;
    }}

    .sidebar-subtitle {{
        color: #829BB3;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.7px;
        margin-top: 7px;
    }}

    .dataset-info {{
        display: flex;
        flex-direction: column;
        gap: 15px;
        padding-top: 5px;
        color: #AFC2D5;
        font-size: 0.88rem;
    }}

    .dataset-row {{
        display: flex;
        align-items: center;
        gap: 10px;
        line-height: 1.45;
    }}

    .dataset-icon {{
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 19px;
        color: #69C8F2;
        font-size: 1rem;
    }}

    .dataset-row b {{
        color: #E5F0FA;
        font-weight: 600;
    }}

    hr {{
        border-color: #1B3854;
    }}

    .maplibregl-ctrl-attrib {{
        font-size: 9px;
        opacity: 0.55;
        background: transparent !important;
    }}

    footer {{
        visibility: hidden;
    }}

    #MainMenu {{
        visibility: hidden;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# ==========================================================
# 3. LOAD DATA
# ==========================================================

@st.cache_data
def load_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    data = pd.read_csv(DATA_PATH)

    required_columns = ["date", "city", "india_aqi_pm"]
    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["india_aqi_pm"] = pd.to_numeric(data["india_aqi_pm"], errors="coerce")
    data["city"] = data["city"].astype("string").str.strip()

    data = data.dropna(subset=["date", "city", "india_aqi_pm"])
    data = data[data["city"] != ""]
    data = data.sort_values(["city", "date"]).reset_index(drop=True)

    return data


try:
    df = load_data()
except Exception as error:
    st.error(f"Unable to load the dataset: {error}")
    st.stop()

# ==========================================================
# 4. AQI CATEGORIES AND SUMMARY VALUES
# ==========================================================

def get_aqi_category(aqi):
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Satisfactory"
    elif aqi <= 200:
        return "Moderate"
    elif aqi <= 300:
        return "Poor"
    elif aqi <= 400:
        return "Very Poor"
    return "Severe"


category_order = [
    "Good", "Satisfactory", "Moderate",
    "Poor", "Very Poor", "Severe"
]

category_colors = {
    "Good": "#10C978",
    "Satisfactory": "#91D51C",
    "Moderate": "#F5C400",
    "Poor": "#FF851B",
    "Very Poor": "#F0444E",
    "Severe": "#A91D2B"
}

df["aqi_category"] = df["india_aqi_pm"].apply(get_aqi_category)

latest_date = df["date"].max()
first_date = df["date"].min()
latest_data = df[df["date"] == latest_date].copy()

total_cities = int(latest_data["city"].nunique())
average_aqi = latest_data["india_aqi_pm"].mean()
highest_aqi = latest_data["india_aqi_pm"].max()
lowest_aqi = latest_data["india_aqi_pm"].min()

# ==========================================================
# 5. SIDEBAR
# ==========================================================

with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">🌍 AirAware India</div>
        <div class="sidebar-subtitle">INDIA AIR QUALITY ANALYTICS</div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)
    st.divider()

    st.markdown("### Navigation")
    page = st.radio(
        "Select Page",
        ["Overview", "Historical Analysis", "City Analysis",
            "Forecast"],
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("### Dataset Information")

    st.markdown(
        f"""
        <div class="dataset-info">
            <div class="dataset-row">
                <span class="dataset-icon">🏙️</span>
                <span>Cities: <b>{df['city'].nunique():,}</b></span>
            </div>
            <div class="dataset-row">
                <span class="dataset-icon">🗃️</span>
                <span>Records: <b>{len(df):,}</b></span>
            </div>
            <div class="dataset-row">
                <span class="dataset-icon">📅</span>
                <span>From: <b>{first_date:%d %b %Y}</b></span>
            </div>
            <div class="dataset-row">
                <span class="dataset-icon">📅</span>
                <span>To: <b>{latest_date:%d %b %Y}</b></span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()
    st.caption("Historical project dataset")

# ==========================================================
# 6. HEADER
# ==========================================================

header_left, header_right = st.columns([4, 1.5], vertical_alignment="center")

with header_left:
    st.markdown("# 🌿 India Air Quality Dashboard")
    st.markdown(
        '<div class="hero-subtitle">Explore historical air quality patterns, '
        'pollution levels and city-wise AQI across India.</div>',
        unsafe_allow_html=True
    )

with header_right:
    st.markdown(
        f'<div style="text-align:right"><span class="latest-pill">'
        f'▣ Latest Data: {latest_date:%d %B %Y}</span></div>',
        unsafe_allow_html=True
    )

st.divider()

# ==========================================================
# 7. KPI CARDS
# ==========================================================

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.metric("🏙️ Cities Covered", f"{total_cities:,}")
with k2:
    st.metric("📊 Average AQI", f"{average_aqi:.1f}")
with k3:
    st.metric("⚠️ Highest AQI", f"{highest_aqi:.1f}")
with k4:
    st.metric("🟢 Lowest AQI", f"{lowest_aqi:.1f}")

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# Shared chart styling
def style_plotly(fig, height=430):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Arial", color=TEXT, size=11),
        margin=dict(t=35, b=55, l=55, r=25),
        hoverlabel=dict(
            bgcolor="#102A45",
            bordercolor="#2A587E",
            font_color=TEXT
        )
    )
    fig.update_xaxes(tickfont_color=TEXT, title_font_color=TEXT)
    fig.update_yaxes(tickfont_color=TEXT, title_font_color=TEXT)
    return fig

# ==========================================================
# 8. OVERVIEW PAGE
# ==========================================================

if page == "Overview":
    st.markdown("## Air Quality Insights")

    chart_col1, chart_col2 = st.columns([1.05, 1.55], gap="large")

    # AQI CATEGORY DONUT
    with chart_col1:
        st.markdown("### AQI Category Distribution")

        category_counts = (
            df["aqi_category"]
            .value_counts()
            .reindex(category_order, fill_value=0)
        )

        total_records = int(category_counts.sum())

        donut = go.Figure(
            data=[
                go.Pie(
                    labels=category_counts.index.tolist(),
                    values=category_counts.values.tolist(),
                    hole=0.62,
                    sort=False,
                    direction="clockwise",
                    marker=dict(
                        colors=[category_colors[c] for c in category_order],
                        line=dict(color=PANEL, width=2)
                    ),
                    textinfo="percent",
                    textposition="outside",
                    textfont=dict(size=12, color=TEXT),
                    automargin=True,
                    showlegend=True,
                    hovertemplate=(
                        "<b>%{label}</b><br>"
                        "Records: %{value:,}<br>"
                        "Share: %{percent}<extra></extra>"
                    )
                )
            ]
        )

        donut.add_annotation(
            x=0.5,
            y=0.5,
            text=(
                f"<b>{total_records:,}</b>"
                "<br><span style='font-size:11px'>Total Records</span>"
            ),
            showarrow=False,
            font=dict(size=17, color=TEXT)
        )

        donut.update_layout(
            height=455,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, Arial", color=TEXT),
            uniformtext=dict(minsize=10, mode="hide"),
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.10,
                xanchor="center",
                x=0.5,
                font=dict(size=10, color="#D4E1ED"),
                bgcolor="rgba(0,0,0,0)",
                traceorder="normal"
            ),
            margin=dict(t=35, b=90, l=35, r=35)
        )

        st.plotly_chart(
            donut,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    # HISTORICAL AQI TREND
    with chart_col2:
        st.markdown("### Historical AQI Trend")

        daily_aqi = (
            df.groupby("date", as_index=False)["india_aqi_pm"]
            .mean()
            .sort_values("date")
            .rename(columns={"india_aqi_pm": "daily_average_aqi"})
        )

        trend = go.Figure()

        trend.add_trace(
            go.Scatter(
                x=daily_aqi["date"],
                y=daily_aqi["daily_average_aqi"],
                mode="lines",
                name="Daily AQI",
                line=dict(color="#22C7F2", width=1.8),
                fill="tozeroy",
                fillcolor="rgba(34,199,242,0.07)",
                hovertemplate=(
                    "Date: %{x|%d %b %Y}<br>"
                    "Average AQI: %{y:.1f}<extra></extra>"
                )
            )
        )

        trend.update_layout(
            height=455,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, Arial", color=TEXT),
            margin=dict(t=35, b=55, l=55, r=25),
            hovermode="x unified",
            showlegend=False,
            xaxis=dict(
                title="Date",
                showgrid=False,
                color=MUTED,
                linecolor="#24415D",
                tickfont=dict(color="#AFC2D5")
            ),
            yaxis=dict(
                title="Average AQI",
                gridcolor="#1D3852",
                zeroline=False,
                color=MUTED,
                rangemode="tozero"
            )
        )

        st.plotly_chart(
            trend,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    st.markdown(
        '<div class="section-note">AQI distribution represents all historical records. '
        'The trend represents the daily average AQI across all cities.</div>',
        unsafe_allow_html=True
    )

    # INDIA CITY MAP
    st.markdown("### AQI Across Indian Cities")

    map_view = st.radio(
        "Map data",
        ["Latest day", "Historical average"],
        horizontal=True,
        label_visibility="collapsed"
    )

    map_source = latest_data if map_view == "Latest day" else df
    map_data = (
        map_source.groupby(["city", "state", "latitude", "longitude"], as_index=False)
        ["india_aqi_pm"]
        .mean()
    )
    map_data["aqi_category"] = map_data["india_aqi_pm"].apply(get_aqi_category)

    india_map = px.scatter_map(
        map_data,
        lat="latitude",
        lon="longitude",
        color="aqi_category",
        color_discrete_map=category_colors,
        category_orders={"aqi_category": category_order},
        size="india_aqi_pm",
        size_max=22,
        hover_name="city",
        hover_data={
            "state": True,
            "india_aqi_pm": ":.1f",
            "aqi_category": True,
            "latitude": False,
            "longitude": False
        },
        labels={
            "state": "State",
            "india_aqi_pm": "AQI",
            "aqi_category": "Category"
        },
        center={"lat": 22.5, "lon": 82.0},
        zoom=3.6,
        map_style="carto-darkmatter"
    )
    style_plotly(india_map, 650)
    india_map.update_layout(
        margin=dict(t=10, b=10, l=10, r=10),
        legend=dict(orientation="h", y=-0.02, x=0.5, xanchor="center", title_text="")
    )

    st.plotly_chart(
        india_map,
        use_container_width=True,
        config={"displayModeBar": False, "scrollZoom": True}
    )

# ==========================================================
# 9. HISTORICAL ANALYSIS PAGE
# ==========================================================

elif page == "Historical Analysis":
    st.markdown("## Historical AQI Analysis")
    st.markdown(
        "Explore long-term changes in India's average AQI over time."
    )

    monthly_aqi = (
        df.assign(month=df["date"].dt.to_period("M").dt.to_timestamp())
        .groupby("month", as_index=False)["india_aqi_pm"]
        .mean()
    )

    monthly_fig = px.line(
        monthly_aqi,
        x="month",
        y="india_aqi_pm",
        markers=True,
        labels={
            "month": "Month",
            "india_aqi_pm": "Average AQI"
        }
    )

    monthly_fig.update_traces(
        line=dict(color=BLUE, width=3),
        marker=dict(size=5, color=BLUE),
        hovertemplate=(
            "Month: %{x|%b %Y}<br>"
            "Average AQI: %{y:.1f}<extra></extra>"
        )
    )

    monthly_fig.update_layout(
        xaxis=dict(showgrid=False, color=MUTED),
        yaxis=dict(title="Average AQI", gridcolor="#1D3852", color=MUTED)
    )
    style_plotly(monthly_fig, 440)

    st.plotly_chart(
        monthly_fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    st.markdown("### Historical AQI Statistics")

    stats = pd.DataFrame({
        "Metric": [
            "Average AQI",
            "Maximum AQI",
            "Minimum AQI",
            "Total Records",
            "Cities Covered",
            "Start Date",
            "End Date"
        ],
        "Value": [
            f"{df['india_aqi_pm'].mean():.2f}",
            f"{df['india_aqi_pm'].max():.2f}",
            f"{df['india_aqi_pm'].min():.2f}",
            f"{len(df):,}",
            f"{df['city'].nunique():,}",
            first_date.strftime("%d %b %Y"),
            latest_date.strftime("%d %b %Y")
        ]
    })

    st.dataframe(
        stats,
        use_container_width=True,
        hide_index=True
    )

# ==========================================================
# 10. CITY ANALYSIS PAGE
# ==========================================================

elif page == "City Analysis":
    st.markdown("## City-wise AQI Analysis")
    st.markdown(
        "Compare historical AQI levels across the 50 cities in the dataset."
    )

    city_aqi = (
        df.groupby("city", as_index=False)["india_aqi_pm"]
        .mean()
        .sort_values("india_aqi_pm", ascending=False)
    )

    city_fig = px.bar(
        city_aqi,
        x="india_aqi_pm",
        y="city",
        orientation="h",
        color="india_aqi_pm",
        color_continuous_scale=[
            "#10C978", "#91D51C", "#F5C400",
            "#FF851B", "#F0444E", "#A91D2B"
        ],
        labels={
            "india_aqi_pm": "Historical Average AQI",
            "city": "City"
        },
        hover_data={"india_aqi_pm": ":.1f"}
    )

    city_fig.update_layout(
        yaxis=dict(categoryorder="total ascending", color=MUTED),
        xaxis=dict(title="Historical Average AQI", gridcolor="#1D3852", color=MUTED),
        coloraxis_showscale=False
    )
    style_plotly(city_fig, 850)

    st.plotly_chart(
        city_fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

    st.markdown("### Individual City Analysis")

    selected_city = st.selectbox(
        "Select a city",
        sorted(df["city"].unique())
    )

    city_data = (
        df[df["city"] == selected_city]
        .sort_values("date")
        .copy()
    )

    city_average = city_data["india_aqi_pm"].mean()
    city_highest = city_data["india_aqi_pm"].max()
    city_lowest = city_data["india_aqi_pm"].min()

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric("Historical Average AQI", f"{city_average:.1f}")
    with c2:
        st.metric("Highest AQI", f"{city_highest:.1f}")
    with c3:
        st.metric("Lowest AQI", f"{city_lowest:.1f}")

    city_fig = px.line(
        city_data,
        x="date",
        y="india_aqi_pm",
        labels={"date": "Date", "india_aqi_pm": "AQI"}
    )

    city_fig.update_traces(
        line=dict(color=BLUE, width=2),
        hovertemplate=(
            "Date: %{x|%d %b %Y}<br>"
            "AQI: %{y:.1f}<extra></extra>"
        )
    )

    city_fig.update_layout(
        xaxis=dict(showgrid=False, color=MUTED),
        yaxis=dict(title="AQI", gridcolor="#1D3852", color=MUTED)
    )
    style_plotly(city_fig, 420)

    st.plotly_chart(
        city_fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

elif page == "Forecast":

    from forecast import build_features, load_model, predict

    st.markdown("## Next-Day AQI Forecast")

    model = st.cache_resource(load_model)("models/best_aqi_model.pkl")
    features = build_features(df)

    city = st.selectbox("Select city", sorted(features["city"].unique()))
    city_rows = features[features["city"] == city]
    latest_row = city_rows.tail(1)

    forecast_value = float(predict(model, latest_row)[0])
    current_value = float(latest_row["current_aqi"].iloc[0])
    forecast_day = latest_row["forecast_date"].iloc[0]

    col1, col2, col3 = st.columns(3)
    col1.metric(f"AQI on {latest_row['date'].iloc[0]:%d %b %Y}", f"{current_value:.0f}")
    col2.metric(
        f"Forecast for {forecast_day:%d %b %Y}",
        f"{forecast_value:.0f}",
        f"{forecast_value - current_value:+.0f}",
        delta_color="inverse"
    )
    col3.metric("Forecast category", get_aqi_category(forecast_value))

    st.markdown("### Actual vs Predicted (last 60 days)")

    recent = city_rows.iloc[-61:-1].copy()
    recent["Predicted"] = predict(model, recent)
    recent["Actual"] = city_rows["india_aqi_pm"].shift(-1).loc[recent.index]

    check_fig = px.line(
        recent,
        x="forecast_date",
        y=["Actual", "Predicted"],
        labels={"forecast_date": "Date", "value": "AQI", "variable": ""}
    )
    style_plotly(check_fig)
    st.plotly_chart(check_fig, width="stretch", config={"displayModeBar": False})

    st.caption("Forecasts are estimates. Errors are larger on highly polluted days.")

# ==========================================================
# 11. FOOTER
# ==========================================================

st.markdown("---")
st.caption(
    "AirAware India | Historical air quality analytics | "
    "AQI values are based on the project's PM-based AQI dataset."
)
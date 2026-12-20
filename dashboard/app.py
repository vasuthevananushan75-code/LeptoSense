import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]

DISEASE_FILE = ROOT / "data/processed/leptospirosis_monthly_long.csv"
WEATHER_FILE = ROOT / "data/raw/weather_all_districts.csv"
PREDICTION_FILE = ROOT / "data/processed/leptosense_risk_predictions.csv"

st.set_page_config(
    page_title="LeptoSense | Early Warning System",
    page_icon="🦠",
    layout="wide",
)

st.title("🦠 LeptoSense")
st.subheader("Leptospirosis Early Warning & Forecasting Dashboard")

st.caption(
    "AI-powered historical disease and environmental data analysis"
)


@st.cache_data
def load_data():

    disease = pd.read_csv(DISEASE_FILE)
    weather = pd.read_csv(WEATHER_FILE)
    predictions = pd.read_csv(PREDICTION_FILE)

    disease["month"] = pd.to_datetime(disease["month"])
    weather["date"] = pd.to_datetime(weather["date"])
    predictions["target_month"] = pd.to_datetime(
        predictions["target_month"]
    )

    return disease, weather, predictions


try:
    disease, weather, predictions = load_data()

except Exception as error:
    st.error(f"Unable to load project datasets: {error}")
    st.stop()


# Sidebar filters
st.sidebar.header("Dashboard Filters")

districts = ["All Districts"] + sorted(
    disease["district"].unique().tolist()
)

selected_district = st.sidebar.selectbox(
    "Select District",
    districts,
)

risk_options = ["All Risks"] + sorted(
    predictions["risk_level"].unique().tolist()
)

selected_risk = st.sidebar.selectbox(
    "Select Risk Level",
    risk_options,
)


# Filter disease data
if selected_district != "All Districts":
    disease_view = disease[
        disease["district"] == selected_district
    ]
    weather_view = weather[
        weather["district"] == selected_district
    ]
    prediction_view = predictions[
        predictions["district"] == selected_district
    ]
else:
    disease_view = disease.copy()
    weather_view = weather.copy()
    prediction_view = predictions.copy()


if selected_risk != "All Risks":
    prediction_view = prediction_view[
        prediction_view["risk_level"] == selected_risk
    ]


# Main metrics
st.markdown("### 📊 Historical Disease Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Reported Cases",
        f"{int(disease_view['cases'].sum()):,}",
    )

with col2:
    st.metric(
        "Districts",
        disease_view["district"].nunique(),
    )

with col3:
    st.metric(
        "Average Rainfall",
        f"{weather_view['rainfall_mm'].mean():.1f} mm",
    )

with col4:
    st.metric(
        "Prediction Records",
        len(prediction_view),
    )


st.divider()

# Historical disease trend
st.markdown("### 📈 Leptospirosis Historical Trend")

monthly = (
    disease_view.groupby("month", as_index=False)["cases"]
    .sum()
)

fig = px.line(
    monthly,
    x="month",
    y="cases",
    markers=True,
    title="Monthly Reported Leptospirosis Cases",
)

fig.update_layout(
    xaxis_title="Month",
    yaxis_title="Reported Cases",
)

st.plotly_chart(fig, use_container_width=True)


# District comparison
if selected_district == "All Districts":

    st.markdown("### 🏙️ District-wise Disease Comparison")

    district_summary = (
        disease_view.groupby("district", as_index=False)["cases"]
        .sum()
        .sort_values("cases", ascending=False)
    )

    fig = px.bar(
        district_summary,
        x="district",
        y="cases",
        title="Total Reported Cases by District",
    )

    st.plotly_chart(fig, use_container_width=True)


# Weather analysis
st.markdown("### 🌧️ Environmental Analysis")

weather_monthly = (
    weather_view.assign(
        month=weather_view["date"].dt.to_period("M").dt.to_timestamp()
    )
    .groupby("month", as_index=False)
    .agg(
        rainfall_mm=("rainfall_mm", "sum"),
        temperature_c=("temperature_mean_c", "mean"),
        humidity_pct=("humidity_mean_pct", "mean"),
    )
)

weather_col1, weather_col2 = st.columns(2)

with weather_col1:

    fig = px.line(
        weather_monthly,
        x="month",
        y="rainfall_mm",
        title="Monthly Rainfall",
    )

    st.plotly_chart(fig, use_container_width=True)

with weather_col2:

    fig = px.line(
        weather_monthly,
        x="month",
        y="temperature_c",
        title="Average Monthly Temperature",
    )

    st.plotly_chart(fig, use_container_width=True)


# Risk predictions
st.markdown("### 🚨 Historical Holdout Risk Predictions")

st.caption(
    "These are retrospective model predictions for the validation period, "
    "not live or officially issued public-health alerts."
)

if not prediction_view.empty:

    risk_summary = (
        prediction_view.groupby("risk_level")
        .size()
        .reset_index(name="records")
    )

    fig = px.bar(
        risk_summary,
        x="risk_level",
        y="records",
        color="risk_level",
        title="Predicted Risk Category Distribution",
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        prediction_view[
            [
                "district",
                "target_month",
                "predicted_cases",
                "risk_level",
            ]
        ].sort_values(
            "predicted_cases",
            ascending=False,
        ),
        use_container_width=True,
        hide_index=True,
    )

else:
    st.info("No prediction records available for the selected filters.")






# DISTRICT-WISE FORECAST ANALYSIS

st.divider()
st.markdown("### 📊 District-wise Forecast Analysis")

if not prediction_view.empty:

    analysis = prediction_view.copy()

    analysis["absolute_error"] = (
        analysis["actual_cases"] - analysis["predicted_cases"]
    ).abs()

    # 1. Actual vs Predicted monthly trend.
    monthly_comparison = (
        analysis.groupby("target_month", as_index=False)
        .agg(
            actual_cases=("actual_cases", "sum"),
            predicted_cases=("predicted_cases", "sum"),
        )
    )

    trend_data = monthly_comparison.melt(
        id_vars="target_month",
        value_vars=["actual_cases", "predicted_cases"],
        var_name="type",
        value_name="cases",
    )

    fig = px.line(
        trend_data,
        x="target_month",
        y="cases",
        color="type",
        markers=True,
        title="Actual vs Predicted Monthly Cases",
    )

    st.plotly_chart(fig, use_container_width=True)

    # 2. Actual vs Predicted scatter plot.
    fig = px.scatter(
        analysis,
        x="actual_cases",
        y="predicted_cases",
        color="risk_level",
        hover_name="district",
        hover_data=["target_month"],
        title="Actual vs Predicted Cases by District",
    )

    st.plotly_chart(fig, use_container_width=True)

    # 3. Latest district predictions.
    latest_month = analysis["target_month"].max()

    latest = analysis[
        analysis["target_month"] == latest_month
    ].copy()

    latest = latest.sort_values(
        "predicted_cases",
        ascending=False,
    )

    st.markdown(
        f"#### Top District Predictions – {latest_month:%B %Y}"
    )

    st.dataframe(
        latest[
            [
                "district",
                "actual_cases",
                "predicted_cases",
                "absolute_error",
                "risk_level",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )

    # 4. Error metrics.
    from sklearn.metrics import mean_absolute_error, mean_squared_error
    import numpy as np

    mae = mean_absolute_error(
        analysis["actual_cases"],
        analysis["predicted_cases"],
    )

    rmse = np.sqrt(
        mean_squared_error(
            analysis["actual_cases"],
            analysis["predicted_cases"],
        )
    )

    error_col1, error_col2 = st.columns(2)

    error_col1.metric("Holdout MAE", f"{mae:.2f} cases")
    error_col2.metric("Holdout RMSE", f"{rmse:.2f} cases")

    st.caption(
        "Evaluation uses historical holdout predictions, not future live forecasts."
    )

else:
    st.info("No forecast records available for the selected filters.")


# SRI LANKA INTERACTIVE RISK MAP

st.divider()
st.markdown("### 🗺️ Sri Lanka Interactive Disease Risk Map")

st.caption(
    "District-level retrospective forecast visualization. "
    "Markers represent district reference coordinates, not exact outbreak locations."
)

COORDINATE_FILE = ROOT / "data/processed/district_coordinates.csv"

coordinates = pd.read_csv(COORDINATE_FILE)

if not prediction_view.empty:

    latest_map = (
        prediction_view.sort_values("target_month")
        .groupby("district")
        .tail(1)
        .copy()
    )

    map_data = latest_map.merge(
        coordinates,
        on="district",
        how="inner",
        validate="one_to_one",
    )

    if not map_data.empty:

        risk_colors = {
            "LOW": "#2EAD67",
            "MODERATE": "#F2C94C",
            "HIGH": "#F2994A",
            "VERY HIGH": "#D62828",
        }

        fig_map = px.scatter_geo(
            map_data,
            lat="latitude",
            lon="longitude",
            color="risk_level",
            size="predicted_cases",
            size_max=25,
            color_discrete_map=risk_colors,
            hover_name="district",
            hover_data={
                "latitude": False,
                "longitude": False,
                "predicted_cases": ":.1f",
                "target_month": True,
                "risk_level": True,
            },
            scope="asia",
            title="Leptospirosis Risk by District",
        )

        fig_map.update_geos(
            scope="asia",
            fitbounds="locations",
            visible=True,
            showcountries=True,
            showland=True,
            showocean=True,
            landcolor="#E8EDEF",
            oceancolor="#DCEAF4",
            countrycolor="#777777",
        )

        fig_map.update_layout(
            height=650,
            margin={"l": 0, "r": 0, "t": 50, "b": 0},
            legend_title_text="Risk Category",
        )

        st.plotly_chart(
            fig_map,
            use_container_width=True,
        )

        st.markdown("#### District Forecast Summary")

        st.dataframe(
            map_data[
                [
                    "district",
                    "target_month",
                    "predicted_cases",
                    "risk_level",
                ]
            ].sort_values(
                "predicted_cases",
                ascending=False,
            ),
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            f"Mapped districts: {map_data['district'].nunique()} / 25"
        )

    else:
        st.warning("No matching district coordinates found.")

else:
    st.info("No predictions available for the selected filters.")




# LEPTOSENSE LIVE API INTEGRATION

st.divider()
st.markdown("### 🔌 LeptoSense Live ML Prediction API")

import requests

API_URL = os.getenv("LEPTOSENSE_API_URL", "http://127.0.0.1:8000")

try:
    health_response = requests.get(
        f"{API_URL}/health",
        timeout=5,
    )
    health_response.raise_for_status()
    health = health_response.json()

    if health.get("model_loaded"):
        st.success("FastAPI Connected | ML Model Loaded")
    else:
        st.warning("API connected, but model is not loaded.")

except requests.RequestException:
    st.error(
        "FastAPI is offline. Start the API server on port 8000."
    )
    health = None

if health:

    st.caption(
        "Enter historical input features to request a model-based estimate."
    )

    with st.form("live_prediction_form"):

        st.markdown("#### Prediction Input")

        district_input = st.selectbox(
            "District",
            sorted(disease["district"].unique().tolist()),
            key="api_district",
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            cases_1 = st.number_input(
                "Cases – Previous Month",
                min_value=0.0,
                value=100.0,
            )

            cases_2 = st.number_input(
                "Cases – 2 Months Ago",
                min_value=0.0,
                value=90.0,
            )

            cases_3 = st.number_input(
                "Cases – 3 Months Ago",
                min_value=0.0,
                value=85.0,
            )

        with c2:
            rolling_3 = st.number_input(
                "3-Month Average Cases",
                min_value=0.0,
                value=91.67,
            )

            rolling_6 = st.number_input(
                "6-Month Average Cases",
                min_value=0.0,
                value=80.0,
            )

            rainfall = st.number_input(
                "Previous Month Rainfall (mm)",
                min_value=0.0,
                value=25.0,
            )

        with c3:
            rainfall_3 = st.number_input(
                "3-Month Rainfall (mm)",
                min_value=0.0,
                value=60.0,
            )

            temperature = st.number_input(
                "Previous Month Temperature (°C)",
                value=28.0,
            )

            humidity = st.number_input(
                "Previous Month Humidity (%)",
                min_value=0.0,
                max_value=100.0,
                value=80.0,
            )

        month_number = st.selectbox(
            "Prediction Month",
            list(range(1, 13)),
            index=11,
        )

        quarter = ((month_number - 1) // 3) + 1

        submitted = st.form_submit_button(
            "Generate ML Prediction",
            type="primary",
        )

    if submitted:

        payload = {
            "district": district_input,
            "cases_lag_1": cases_1,
            "cases_lag_2": cases_2,
            "cases_lag_3": cases_3,
            "cases_rolling_3": rolling_3,
            "cases_rolling_6": rolling_6,
            "rainfall_lag_1": rainfall,
            "rainfall_rolling_3": rainfall_3,
            "temperature_mean_c_lag_1": temperature,
            "humidity_mean_pct_lag_1": humidity,
            "month_number": month_number,
            "quarter": quarter,
        }

        try:
            response = requests.post(
                f"{API_URL}/predict",
                json=payload,
                timeout=15,
            )

            response.raise_for_status()
            result = response.json()

            st.markdown("#### Prediction Result")

            result_col1, result_col2 = st.columns(2)

            result_col1.metric(
                "Predicted Cases",
                result["predicted_cases"],
            )

            result_col2.metric(
                "Risk Category",
                result["risk_level"],
            )

            st.json(result)

        except requests.RequestException as error:
            st.error(f"Prediction API error: {error}")

        except (KeyError, ValueError) as error:
            st.error(f"Invalid API response: {error}")

    st.caption(
        "Research prototype. Estimates depend on user-entered historical "
        "features and are not official public-health alerts."
    )


# Data downloads
st.markdown("### 📥 Download Datasets")

download_col1, download_col2 = st.columns(2)

with download_col1:
    st.download_button(
        "Download Disease Data",
        disease_view.to_csv(index=False).encode("utf-8"),
        "leptosense_disease_data.csv",
        "text/csv",
    )

with download_col2:
    st.download_button(
        "Download Predictions",
        prediction_view.to_csv(index=False).encode("utf-8"),
        "leptosense_predictions.csv",
        "text/csv",
    )


st.divider()

st.caption(
    "LeptoSense | Research Prototype | Not an official medical "
    "diagnosis or public-health warning system."
)


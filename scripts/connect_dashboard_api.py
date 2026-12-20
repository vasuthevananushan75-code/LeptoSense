from pathlib import Path

p = Path("dashboard/app.py")
content = p.read_text(encoding="utf-8")

if "LEPTOSENSE LIVE API INTEGRATION" in content:
    print("API integration already exists.")
    raise SystemExit(0)

marker = "# Data downloads"

if marker not in content:
    raise SystemExit("Data downloads section not found.")

api_code = r'''

# LEPTOSENSE LIVE API INTEGRATION

st.divider()
st.markdown("### 🔌 LeptoSense Live ML Prediction API")

import requests

API_URL = "http://127.0.0.1:8000"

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

'''

content = content.replace(
    marker,
    api_code + "\n" + marker,
    1,
)

p.write_text(content, encoding="utf-8")

print("SUCCESS: Streamlit and FastAPI integration added.")

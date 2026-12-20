from fastapi.testclient import TestClient

from leptosense.api.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["project"] == "LeptoSense"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["model_loaded"] is True


def test_districts():
    response = client.get("/districts")
    assert response.status_code == 200
    assert response.json()["total_districts"] == 25


def test_predictions():
    response = client.get("/predictions?limit=10")
    assert response.status_code == 200
    assert len(response.json()["predictions"]) <= 10


def test_predict():
    payload = {
        "district": "Colombo",
        "cases_lag_1": 100,
        "cases_lag_2": 90,
        "cases_lag_3": 85,
        "cases_rolling_3": 91.67,
        "cases_rolling_6": 80,
        "rainfall_lag_1": 25,
        "rainfall_rolling_3": 60,
        "temperature_mean_c_lag_1": 28,
        "humidity_mean_pct_lag_1": 80,
        "month_number": 12,
        "quarter": 4,
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 200

    result = response.json()

    assert result["district"] == "Colombo"
    assert result["predicted_cases"] >= 0
    assert result["risk_level"] in [
        "LOW",
        "MODERATE",
        "HIGH",
        "VERY HIGH",
    ]


def test_invalid_prediction():
    payload = {
        "district": "Colombo",
        "cases_lag_1": -10,
        "cases_lag_2": 90,
        "cases_lag_3": 85,
        "cases_rolling_3": 91,
        "cases_rolling_6": 80,
        "rainfall_lag_1": 25,
        "rainfall_rolling_3": 60,
        "temperature_mean_c_lag_1": 28,
        "humidity_mean_pct_lag_1": 80,
        "month_number": 12,
        "quarter": 4,
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 422

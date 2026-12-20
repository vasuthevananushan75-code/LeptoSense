from pathlib import Path
import logging

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from leptosense.api.database import init_db, save_prediction

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)

logger = logging.getLogger("leptosense.api")

ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = ROOT / "models/leptosense_gradient_boosting.joblib"
PREDICTION_FILE = ROOT / "data/processed/leptosense_risk_predictions.csv"
COORDINATE_FILE = ROOT / "data/processed/district_coordinates.csv"

FEATURES = [
    "cases_lag_1",
    "cases_lag_2",
    "cases_lag_3",
    "cases_rolling_3",
    "cases_rolling_6",
    "rainfall_lag_1",
    "rainfall_rolling_3",
    "temperature_mean_c_lag_1",
    "humidity_mean_pct_lag_1",
    "month_number",
    "quarter",
]

limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])

app = FastAPI(
    title="LeptoSense API",
    description=(
        "Leptospirosis historical analysis and "
        "machine learning prediction API for Sri Lanka."
    ),
    version="1.0.0",
)

@app.on_event("startup")
def startup_event():
    init_db()
    logger.info("Database initialized successfully.")

logger.info("Loading LeptoSense ML model")

model = joblib.load(MODEL_PATH)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

logger.info("ML model loaded successfully: %s", type(model).__name__)


class PredictionInput(BaseModel):

    district: str = Field(min_length=1, max_length=100)

    cases_lag_1: float = Field(ge=0)
    cases_lag_2: float = Field(ge=0)
    cases_lag_3: float = Field(ge=0)
    cases_rolling_3: float = Field(ge=0)
    cases_rolling_6: float = Field(ge=0)

    rainfall_lag_1: float = Field(ge=0)
    rainfall_rolling_3: float = Field(ge=0)

    temperature_mean_c_lag_1: float
    humidity_mean_pct_lag_1: float = Field(ge=0, le=100)

    month_number: int = Field(ge=1, le=12)
    quarter: int = Field(ge=1, le=4)


def get_thresholds():

    feature_file = ROOT / "data/processed/leptosense_features.csv"

    if not feature_file.exists():
        raise FileNotFoundError("Feature dataset not found.")

    df = pd.read_csv(feature_file)

    if "target_next_month_cases" not in df.columns:
        raise ValueError("Target column not found.")

    predictions = pd.read_csv(PREDICTION_FILE)
    predictions["target_month"] = pd.to_datetime(
        predictions["target_month"]
    )

    test_start = predictions["target_month"].min()

    df["month"] = pd.to_datetime(df["month"])
    training = df[df["month"] < test_start]

    if training.empty:
        raise ValueError("Training data is empty.")

    q = training["target_next_month_cases"].quantile(
        [0.25, 0.50, 0.75]
    )

    return {
        "low": float(q.loc[0.25]),
        "moderate": float(q.loc[0.50]),
        "high": float(q.loc[0.75]),
    }


def classify_risk(value, thresholds):

    if value <= thresholds["low"]:
        return "LOW"

    if value <= thresholds["moderate"]:
        return "MODERATE"

    if value <= thresholds["high"]:
        return "HIGH"

    return "VERY HIGH"


@app.get("/")
def home():

    return {
        "project": "LeptoSense",
        "description": "Leptospirosis Early Warning System",
        "version": "1.0.0",
        "status": "running",
        "documentation": "/docs",
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "model_type": type(model).__name__,
    }


@app.get("/districts")
def get_districts():

    if not COORDINATE_FILE.exists():
        logger.error("District coordinate file is missing")

        raise HTTPException(
            status_code=500,
            detail="District coordinates unavailable.",
        )

    df = pd.read_csv(COORDINATE_FILE)

    return {
        "total_districts": len(df),
        "districts": df.to_dict(orient="records"),
    }


@app.get("/predictions")
@limiter.limit("60/minute")
def get_predictions(request: Request,
    district: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
):

    if not PREDICTION_FILE.exists():
        logger.error("Prediction dataset is missing")

        raise HTTPException(
            status_code=500,
            detail="Prediction dataset unavailable.",
        )

    df = pd.read_csv(PREDICTION_FILE)

    if district:
        df = df[
            df["district"].str.casefold() == district.casefold()
        ]

    df = df.sort_values("target_month", ascending=False).head(limit)

    return {
        "total_records": len(df),
        "predictions": df.fillna("").to_dict(orient="records"),
    }


@app.post("/predict")
@limiter.limit("10/minute")
def predict(request: Request, data: PredictionInput):

    try:

        input_data = pd.DataFrame(
            [
                {
                    feature: getattr(data, feature)
                    for feature in FEATURES
                }
            ],
            columns=FEATURES,
        )

        prediction = float(model.predict(input_data)[0])
        prediction = max(0.0, prediction)

        thresholds = get_thresholds()
        risk = classify_risk(prediction, thresholds)

        prediction_id = save_prediction(
            district=data.district,
            predicted_cases=round(prediction, 2),
            risk_level=risk,
            thresholds=thresholds,
        )

        logger.info(
            "Prediction generated successfully for district: %s",
            data.district,
        )

        return {
            "project": "LeptoSense",
            "district": data.district,
            "predicted_cases": round(prediction, 2),
            "risk_level": risk,
            "thresholds": thresholds,
            "prediction_type": "model_based_estimate",
            "database_record_id": prediction_id,
            "warning": (
                "Research prototype only. "
                "Not an official public-health alert."
            ),
        }

    except Exception:
        logger.exception(
            "Prediction failed for district: %s",
            data.district,
        )

        raise HTTPException(
            status_code=500,
            detail="Prediction could not be generated. Please try again.",
        )






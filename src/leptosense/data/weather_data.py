from datetime import date
from pathlib import Path

import pandas as pd
import requests

from leptosense.utils.logger import get_logger

logger = get_logger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[3]

WEATHER_API_URL = "https://archive-api.open-meteo.com/v1/archive"


def fetch_weather_data(
    latitude: float,
    longitude: float,
    start_date: date,
    end_date: date,
) -> pd.DataFrame:
    """Fetch historical daily weather data from Open-Meteo."""

    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude.")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude.")

    if start_date > end_date:
        raise ValueError("Start date must not exceed end date.")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "hourly": [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
        ],
        "timezone": "Asia/Colombo",
    }

    logger.info("Requesting historical weather data from Open-Meteo")

    response = requests.get(
        WEATHER_API_URL,
        params=params,
        timeout=60,
    )

    response.raise_for_status()

    data = response.json()

    if "hourly" not in data:
        raise ValueError("Weather API response has no hourly data.")

    hourly = data["hourly"]

    df = pd.DataFrame({
        "datetime": pd.to_datetime(hourly["time"]),
        "temperature_c": hourly["temperature_2m"],
        "humidity_pct": hourly["relative_humidity_2m"],
        "precipitation_mm": hourly["precipitation"],
    })

    daily = (
        df.assign(date=df["datetime"].dt.date)
        .groupby("date", as_index=False)
        .agg(
            temperature_mean_c=("temperature_c", "mean"),
            humidity_mean_pct=("humidity_pct", "mean"),
            rainfall_mm=("precipitation_mm", "sum"),
        )
    )

    daily["date"] = pd.to_datetime(daily["date"])

    logger.info(
        "Weather data collection successful: %s daily records",
        len(daily),
    )

    return daily


def save_weather_data(
    df: pd.DataFrame,
    filename: str = "weather_data.csv",
) -> Path:
    """Save collected weather data to the raw data directory."""

    output_dir = PROJECT_ROOT / "data" / "raw"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / filename

    df.to_csv(output_path, index=False)

    logger.info("Weather data saved to %s", output_path)

    return output_path

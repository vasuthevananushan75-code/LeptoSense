from pathlib import Path

import pandas as pd

from leptosense.utils.logger import get_logger

logger = get_logger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DISEASE_FILE = (
    PROJECT_ROOT / "data" / "processed"
    / "leptospirosis_monthly_long.csv"
)

WEATHER_FILE = (
    PROJECT_ROOT / "data" / "raw"
    / "weather_all_districts.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "processed"
    / "leptosense_modeling_dataset.csv"
)


def integrate_disease_weather():

    print("Loading disease and weather datasets...")

    disease = pd.read_csv(DISEASE_FILE)
    weather = pd.read_csv(WEATHER_FILE)

    disease["month"] = pd.to_datetime(
        disease["month"], errors="raise"
    )

    weather["date"] = pd.to_datetime(
        weather["date"], errors="raise"
    )

    # Aggregate daily weather into monthly weather.
    weather["month"] = (
        weather["date"].dt.to_period("M").dt.to_timestamp()
    )

    monthly_weather = (
        weather.groupby(["district", "month"], as_index=False)
        .agg(
            temperature_mean_c=("temperature_mean_c", "mean"),
            humidity_mean_pct=("humidity_mean_pct", "mean"),
            rainfall_mm=("rainfall_mm", "sum"),
            weather_days=("date", "nunique"),
        )
    )

    # Merge using district and month.
    merged = disease.merge(
        monthly_weather,
        on=["district", "month"],
        how="inner",
        validate="one_to_one",
    )

    merged = merged.sort_values(
        ["district", "month"]
    ).reset_index(drop=True)

    # Check data quality.
    if merged.empty:
        raise ValueError("No overlapping disease and weather records.")

    if merged.duplicated(["district", "month"]).any():
        raise ValueError("Duplicate district-month records found.")

    if merged.isnull().any().any():
        raise ValueError("Missing values found after integration.")

    # Save final dataset.
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    merged.to_csv(OUTPUT_FILE, index=False)

    print("\nINTEGRATION COMPLETED")
    print("=" * 45)
    print("Total records:", len(merged))
    print("Districts:", merged["district"].nunique())
    print("Start month:", merged["month"].min())
    print("End month:", merged["month"].max())
    print("Missing values:", merged.isnull().sum().sum())
    print("\nColumns:")
    print(merged.columns.tolist())
    print("\nFirst 10 records:")
    print(merged.head(10).to_string(index=False))
    print("\nSaved:", OUTPUT_FILE)


if __name__ == "__main__":
    integrate_disease_weather()

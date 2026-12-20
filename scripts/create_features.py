from pathlib import Path

import pandas as pd

from leptosense.utils.logger import get_logger

logger = get_logger(__name__)

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data/processed/leptosense_modeling_dataset.csv"
OUTPUT_FILE = ROOT / "data/processed/leptosense_features.csv"


def create_features():

    print("Loading integrated dataset...")

    df = pd.read_csv(INPUT_FILE)

    df["month"] = pd.to_datetime(df["month"])

    df = df.sort_values(
        ["district", "month"]
    ).reset_index(drop=True)

    grouped = df.groupby("district", sort=False)

    # Disease case lag features.
    for lag in [1, 2, 3]:
        df[f"cases_lag_{lag}"] = (
            grouped["cases"].shift(lag)
        )

    # Previous-month rolling averages.
    for window in [3, 6]:
        df[f"cases_rolling_{window}"] = (
            grouped["cases"]
            .transform(
                lambda x: x.shift(1).rolling(
                    window=window,
                    min_periods=window,
                ).mean()
            )
        )

    # Rainfall lag and rolling features.
    df["rainfall_lag_1"] = (
        grouped["rainfall_mm"].shift(1)
    )

    df["rainfall_rolling_3"] = (
        grouped["rainfall_mm"]
        .transform(
            lambda x: x.shift(1).rolling(
                window=3,
                min_periods=3,
            ).sum()
        )
    )

    # Weather lag features.
    for column in [
        "temperature_mean_c",
        "humidity_mean_pct",
    ]:
        df[f"{column}_lag_1"] = (
            grouped[column].shift(1)
        )

    # Calendar features.
    df["month_number"] = df["month"].dt.month
    df["quarter"] = df["month"].dt.quarter
    df["year"] = df["month"].dt.year

    # Target: next month's disease cases.
    df["target_next_month_cases"] = (
        grouped["cases"].shift(-1)
    )

    # Remove rows without complete historical features or target.
    feature_columns = [
        "cases_lag_1",
        "cases_lag_2",
        "cases_lag_3",
        "cases_rolling_3",
        "cases_rolling_6",
        "rainfall_lag_1",
        "rainfall_rolling_3",
        "temperature_mean_c_lag_1",
        "humidity_mean_pct_lag_1",
        "target_next_month_cases",
    ]

    processed = df.dropna(
        subset=feature_columns
    ).copy()

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    processed.to_csv(
        OUTPUT_FILE,
        index=False,
    )

    print("\nFEATURE ENGINEERING COMPLETED")
    print("=" * 45)
    print("Original records:", len(df))
    print("Final records:", len(processed))
    print("Districts:", processed["district"].nunique())
    print("Feature columns:", len(processed.columns))
    print("Missing values:", processed.isnull().sum().sum())
    print("Target:", "Next month's disease cases")
    print("\nFeatures:")
    print(processed.columns.tolist())
    print("\nFirst 5 records:")
    print(processed.head().to_string(index=False))
    print("\nSaved:", OUTPUT_FILE)

    logger.info("Feature engineering completed successfully.")


if __name__ == "__main__":
    create_features()

from pathlib import Path

import pandas as pd

from leptosense.utils.logger import get_logger

logger = get_logger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

REQUIRED_COLUMNS = [
    "date",
    "district",
    "cases",
]


def validate_disease_data(df: pd.DataFrame) -> pd.DataFrame:
    """Validate the structure and values of disease records."""

    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    df = df.copy()

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["district"] = df["district"].astype("string").str.strip()
    df["cases"] = pd.to_numeric(df["cases"], errors="coerce")

    if df["date"].isna().any():
        raise ValueError("Invalid or missing dates found.")

    if df["district"].isna().any() or df["district"].eq("").any():
        raise ValueError("Missing district names found.")

    if df["cases"].isna().any():
        raise ValueError("Invalid or missing case counts found.")

    if (df["cases"] < 0).any():
        raise ValueError("Case counts cannot be negative.")

    if (df["cases"] % 1 != 0).any():
        raise ValueError("Case counts must be whole numbers.")

    df["cases"] = df["cases"].astype("int64")

    logger.info("Disease data validation successful: %s records", len(df))

    return df


def load_disease_data(file_path: str | Path) -> pd.DataFrame:
    """Load and validate disease records from a CSV file."""

    file_path = Path(file_path)

    if not file_path.is_absolute():
        file_path = PROJECT_ROOT / file_path

    if not file_path.exists():
        raise FileNotFoundError(
            f"Disease dataset not found: {file_path}"
        )

    logger.info("Loading disease dataset: %s", file_path.name)

    df = pd.read_csv(file_path)

    return validate_disease_data(df)

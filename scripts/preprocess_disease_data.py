import pandas as pd

from pathlib import Path

from leptosense.data.districts import get_district_names
from leptosense.utils.logger import get_logger

logger = get_logger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "leptospirosis_monthly_by_district.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "leptospirosis_monthly_long.csv"
)


def preprocess_disease_data():

    print("Loading disease dataset...")

    df = pd.read_csv(INPUT_FILE)

    df.columns = df.columns.str.strip()

    print("Original shape:", df.shape)

    # Parse monthly dates.
    df["month"] = pd.to_datetime(
        df["month"],
        format="%m/%d/%Y",
        errors="coerce",
    )

    if df["month"].isna().any():
        raise ValueError("Invalid monthly dates found.")

    # Identify official district columns.
    district_names = get_district_names()

    missing = [
        name for name in district_names
        if name not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing district columns: {missing}"
        )

    # Convert wide format into long format.
    long_df = df.melt(
        id_vars=["month"],
        value_vars=district_names,
        var_name="district",
        value_name="cases",
    )

    # Validate case counts.
    long_df["cases"] = pd.to_numeric(
        long_df["cases"],
        errors="coerce",
    )

    if long_df["cases"].isna().any():
        raise ValueError("Missing or invalid case counts found.")

    if (long_df["cases"] < 0).any():
        raise ValueError("Negative case counts found.")

    if (long_df["cases"] % 1 != 0).any():
        raise ValueError("Non-integer case counts found.")

    long_df["cases"] = long_df["cases"].astype("int64")

    # Sort records.
    long_df = long_df.sort_values(
        ["district", "month"]
    ).reset_index(drop=True)

    # Check duplicate district-month records.
    duplicates = long_df.duplicated(
        ["district", "month"]
    ).sum()

    if duplicates:
        raise ValueError(
            f"Duplicate district-month records: {duplicates}"
        )

    # Save processed dataset.
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    long_df.to_csv(
        OUTPUT_FILE,
        index=False,
    )

    print("\nPREPROCESSING COMPLETED")
    print("=" * 45)
    print("Total records:", len(long_df))
    print("Total districts:", long_df["district"].nunique())
    print("Start month:", long_df["month"].min())
    print("End month:", long_df["month"].max())
    print("Duplicate records:", duplicates)
    print("Missing values:", long_df.isnull().sum().sum())
    print("\nRecords per district:")
    print(long_df.groupby("district").size())
    print("\nFirst 10 records:")
    print(long_df.head(10).to_string(index=False))
    print("\nSaved:", OUTPUT_FILE)


if __name__ == "__main__":
    preprocess_disease_data()


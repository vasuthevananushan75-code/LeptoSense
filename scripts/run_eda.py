from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from leptosense.utils.logger import get_logger

logger = get_logger(__name__)

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data/processed/leptosense_modeling_dataset.csv"
OUTPUT_DIR = ROOT / "docs/eda"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")


def run_eda():

    print("Loading integrated dataset...")

    df = pd.read_csv(INPUT_FILE)
    df["month"] = pd.to_datetime(df["month"])

    # 1. Monthly disease trend.
    monthly = (
        df.groupby("month")["cases"]
        .sum()
        .reset_index()
    )

    plt.figure(figsize=(12, 5))
    plt.plot(monthly["month"], monthly["cases"])
    plt.title("Monthly Leptospirosis Cases - Sri Lanka")
    plt.xlabel("Month")
    plt.ylabel("Reported Cases")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "monthly_disease_trend.png", dpi=150)
    plt.close()

    # 2. District-wise total cases.
    district_cases = (
        df.groupby("district")["cases"]
        .sum()
        .sort_values()
    )

    plt.figure(figsize=(11, 8))
    district_cases.plot(kind="barh")
    plt.title("Total Leptospirosis Cases by District")
    plt.xlabel("Reported Cases")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "district_cases.png", dpi=150)
    plt.close()

    # 3. Monthly rainfall trend.
    rainfall = (
        df.groupby("month")["rainfall_mm"]
        .mean()
        .reset_index()
    )

    plt.figure(figsize=(12, 5))
    plt.plot(rainfall["month"], rainfall["rainfall_mm"])
    plt.title("Average Monthly Rainfall")
    plt.xlabel("Month")
    plt.ylabel("Rainfall (mm)")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "rainfall_trend.png", dpi=150)
    plt.close()

    # 4. Disease vs rainfall.
    plt.figure(figsize=(8, 6))
    sns.scatterplot(
        data=df,
        x="rainfall_mm",
        y="cases",
        alpha=0.6,
    )
    plt.title("Leptospirosis Cases vs Rainfall")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "disease_vs_rainfall.png", dpi=150)
    plt.close()

    # 5. Correlation heatmap.
    numeric = df[
        [
            "cases",
            "temperature_mean_c",
            "humidity_mean_pct",
            "rainfall_mm",
        ]
    ]

    correlation = numeric.corr()

    plt.figure(figsize=(8, 6))
    sns.heatmap(
        correlation,
        annot=True,
        cmap="coolwarm",
        fmt=".2f",
    )
    plt.title("Disease and Weather Correlation")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "correlation_heatmap.png", dpi=150)
    plt.close()

    # 6. Summary report.
    print("\nDATASET SUMMARY")
    print("=" * 45)
    print("Records:", len(df))
    print("Districts:", df["district"].nunique())
    print("Date range:", df["month"].min(), "to", df["month"].max())

    print("\nDisease statistics:")
    print(df["cases"].describe())

    print("\nWeather statistics:")
    print(df[[
        "rainfall_mm",
        "temperature_mean_c",
        "humidity_mean_pct",
    ]].describe())

    print("\nCorrelation with disease cases:")
    print(correlation["cases"])

    print("\nEDA GRAPHS SAVED:")
    for file in OUTPUT_DIR.glob("*.png"):
        print(file)

    logger.info("Exploratory data analysis completed.")


if __name__ == "__main__":
    run_eda()

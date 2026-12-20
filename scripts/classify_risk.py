from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

FEATURE_FILE = ROOT / "data/processed/leptosense_features.csv"
PREDICTION_FILE = ROOT / "data/processed/validated_predictions.csv"
OUTPUT_FILE = ROOT / "data/processed/leptosense_risk_predictions.csv"


def classify_risk(value, low, moderate, high):
    if value <= low:
        return "LOW"
    elif value <= moderate:
        return "MODERATE"
    elif value <= high:
        return "HIGH"
    return "VERY HIGH"


def main():

    print("Starting LeptoSense Risk Classification...")

    df = pd.read_csv(FEATURE_FILE)
    predictions = pd.read_csv(PREDICTION_FILE)

    df["month"] = pd.to_datetime(df["month"])
    predictions["target_month"] = pd.to_datetime(
        predictions["target_month"]
    )

    test_start = predictions["target_month"].min()

    training = df[df["month"] < test_start]

    if training.empty:
        raise ValueError("Training data is empty.")

    thresholds = training["target_next_month_cases"].quantile(
        [0.25, 0.50, 0.75]
    )

    low = thresholds.loc[0.25]
    moderate = thresholds.loc[0.50]
    high = thresholds.loc[0.75]

    predictions["risk_level"] = predictions[
        "predicted_cases"
    ].apply(
        lambda value: classify_risk(
            value, low, moderate, high
        )
    )

    predictions.to_csv(OUTPUT_FILE, index=False)

    print("\nRisk thresholds:")
    print("LOW:", round(low, 2))
    print("MODERATE:", round(moderate, 2))
    print("HIGH:", round(high, 2))

    print("\nRisk distribution:")
    print(predictions["risk_level"].value_counts())

    print("\nDistrict predictions:")
    print(
        predictions.groupby("district")[
            "risk_level"
        ].value_counts()
    )

    print("\nSUCCESS! Risk dataset saved:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()

from pathlib import Path
import pandas as pd

p = Path("src/leptosense/api/main.py")
s = p.read_text(encoding="utf-8")

start = s.index("def get_thresholds():")
end = s.index("\ndef classify_risk(", start)

replacement = '''def get_thresholds():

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

'''

s = s[:start] + replacement + s[end:]

p.write_text(s, encoding="utf-8")

print("SUCCESS: Original training-based thresholds added to API.")

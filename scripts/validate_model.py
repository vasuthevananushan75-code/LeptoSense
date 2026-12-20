from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "data/processed/leptosense_features.csv"
RESULTS = ROOT / "data/processed"
MODELS = ROOT / "models"
GRAPHS = ROOT / "docs/model_evaluation"

MODELS.mkdir(parents=True, exist_ok=True)
GRAPHS.mkdir(parents=True, exist_ok=True)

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

TARGET = "target_next_month_cases"


def main():

    df = pd.read_csv(INPUT)
    df["month"] = pd.to_datetime(df["month"])

    # The target belongs to the following calendar month.
    df["target_month"] = (
        df["month"] + pd.offsets.MonthBegin(1)
    )

    df = df.sort_values(
        ["month", "district"]
    ).reset_index(drop=True)

    target_months = sorted(df["target_month"].unique())

    split_index = int(len(target_months) * 0.8)
    cutoff = target_months[split_index - 1]

    train = df[df["target_month"] <= cutoff].copy()
    test = df[df["target_month"] > cutoff].copy()

    if train.empty or test.empty:
        raise ValueError("Invalid chronological split.")

    # Verify no target-month overlap.
    assert train["target_month"].max() < test["target_month"].min()

    X_train = train[FEATURES]
    y_train = train[TARGET]

    X_test = test[FEATURES]
    y_test = test[TARGET]

    model = GradientBoostingRegressor(
        n_estimators=200,
        learning_rate=0.03,
        max_depth=3,
        min_samples_leaf=4,
        random_state=42,
    )

    print("Training final validation model...")
    model.fit(X_train, y_train)

    predictions = np.maximum(model.predict(X_test), 0)

    mae = mean_absolute_error(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    r2 = r2_score(y_test, predictions)

    print("\nCHRONOLOGICAL VALIDATION")
    print("=" * 45)
    print("Training records:", len(train))
    print("Testing records:", len(test))
    print("Training target ends:", cutoff)
    print("Testing target starts:", test["target_month"].min())
    print("MAE:", round(mae, 3))
    print("RMSE:", round(rmse, 3))
    print("R2:", round(r2, 3))

    # Save predictions.
    output = test[["month", "target_month", "district"]].copy()
    output["actual_cases"] = y_test.to_numpy()
    output["predicted_cases"] = predictions

    output.to_csv(
        RESULTS / "validated_predictions.csv",
        index=False,
    )

    # Feature importance.
    importance = pd.DataFrame({
        "feature": FEATURES,
        "importance": model.feature_importances_,
    }).sort_values("importance", ascending=False)

    importance.to_csv(
        RESULTS / "feature_importance.csv",
        index=False,
    )

    plt.figure(figsize=(10, 6))
    plt.barh(
        importance["feature"],
        importance["importance"],
    )
    plt.gca().invert_yaxis()
    plt.title("Gradient Boosting Feature Importance")
    plt.xlabel("Importance")
    plt.tight_layout()
    plt.savefig(GRAPHS / "feature_importance.png", dpi=150)
    plt.close()

    # Actual vs predicted.
    plt.figure(figsize=(7, 7))
    plt.scatter(y_test, predictions, alpha=0.5)

    maximum = max(float(y_test.max()), float(predictions.max()))
    plt.plot([0, maximum], [0, maximum], linestyle="--")

    plt.xlabel("Actual Cases")
    plt.ylabel("Predicted Cases")
    plt.title("Actual vs Predicted Leptospirosis Cases")
    plt.tight_layout()
    plt.savefig(GRAPHS / "actual_vs_predicted.png", dpi=150)
    plt.close()

    # Save model.
    joblib.dump(
        model,
        MODELS / "leptosense_gradient_boosting.joblib",
    )

    print("\nTOP FEATURES:")
    print(importance.to_string(index=False))

    print("\nFILES SAVED:")
    print("models/leptosense_gradient_boosting.joblib")
    print("data/processed/validated_predictions.csv")
    print("data/processed/feature_importance.csv")
    print("docs/model_evaluation/")

    print("\nValidation completed.")


if __name__ == "__main__":
    main()

from pathlib import Path

import pandas as pd
import numpy as np

from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
)
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)

from xgboost import XGBRegressor

from leptosense.utils.logger import get_logger

logger = get_logger(__name__)

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data/processed/leptosense_features.csv"

RESULT_DIR = ROOT / "data/processed"
MODEL_DIR = ROOT / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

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


def train_models():

    print("Loading feature dataset...")

    df = pd.read_csv(INPUT_FILE)
    df["month"] = pd.to_datetime(df["month"])

    df = df.sort_values(
        ["month", "district"]
    ).reset_index(drop=True)

    # Chronological split.
    unique_months = sorted(df["month"].unique())

    split_index = int(len(unique_months) * 0.8)

    train_months = unique_months[:split_index]
    test_months = unique_months[split_index:]

    train_df = df[df["month"].isin(train_months)]
    test_df = df[df["month"].isin(test_months)]

    X_train = train_df[FEATURES]
    y_train = train_df[TARGET]

    X_test = test_df[FEATURES]
    y_test = test_df[TARGET]

    print("Training records:", len(train_df))
    print("Testing records:", len(test_df))

    models = {
        "Random Forest": RandomForestRegressor(
            n_estimators=300,
            max_depth=10,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        ),

        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=200,
            learning_rate=0.05,
            max_depth=3,
            random_state=42,
        ),

        "XGBoost": XGBRegressor(
            n_estimators=300,
            learning_rate=0.05,
            max_depth=5,
            subsample=0.8,
            colsample_bytree=0.8,
            objective="reg:squarederror",
            random_state=42,
            n_jobs=-1,
        ),
    }

    results = []

    for name, model in models.items():

        print(f"\nTraining {name}...")

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        mae = mean_absolute_error(
            y_test, predictions
        )

        rmse = np.sqrt(
            mean_squared_error(
                y_test, predictions
            )
        )

        r2 = r2_score(
            y_test, predictions
        )

        results.append({
            "model": name,
            "MAE": mae,
            "RMSE": rmse,
            "R2": r2,
        })

        print("MAE:", round(mae, 3))
        print("RMSE:", round(rmse, 3))
        print("R2:", round(r2, 3))

    results_df = pd.DataFrame(results)

    results_df.to_csv(
        RESULT_DIR / "model_comparison.csv",
        index=False,
    )

    print("\nMODEL COMPARISON")
    print("=" * 45)
    print(results_df.to_string(index=False))

    logger.info("Model comparison completed.")


if __name__ == "__main__":
    train_models()

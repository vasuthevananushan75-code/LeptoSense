from pathlib import Path

import pandas as pd
import numpy as np

from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data/processed/leptosense_features.csv"
OUTPUT_FILE = ROOT / "data/processed/tuned_model_results.csv"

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


def tune_model():

    df = pd.read_csv(INPUT_FILE)
    df["month"] = pd.to_datetime(df["month"])

    df = df.sort_values(["month", "district"]).reset_index(drop=True)

    unique_months = sorted(df["month"].unique())

    split = int(len(unique_months) * 0.8)

    train_months = unique_months[:split]
    test_months = unique_months[split:]

    train = df[df["month"].isin(train_months)]
    test = df[df["month"].isin(test_months)]

    X_train = train[FEATURES]
    y_train = train[TARGET]

    X_test = test[FEATURES]
    y_test = test[TARGET]

    base_model = GradientBoostingRegressor(random_state=42)

    parameters = {
        "n_estimators": [100, 200],
        "learning_rate": [0.03, 0.05, 0.1],
        "max_depth": [2, 3],
        "min_samples_leaf": [2, 4],
    }

    cv = TimeSeriesSplit(n_splits=3)

    search = GridSearchCV(
        estimator=base_model,
        param_grid=parameters,
        cv=cv,
        scoring="neg_mean_absolute_error",
        n_jobs=-1,
        verbose=1,
    )

    print("Starting hyperparameter tuning...")

    search.fit(X_train, y_train)

    best_model = search.best_estimator_

    predictions = best_model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    r2 = r2_score(y_test, predictions)

    print("\nBEST PARAMETERS:")
    print(search.best_params_)

    print("\nTUNED MODEL PERFORMANCE:")
    print("MAE:", round(mae, 3))
    print("RMSE:", round(rmse, 3))
    print("R2:", round(r2, 3))

    results = pd.DataFrame([{
        "model": "Tuned Gradient Boosting",
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2,
        "best_parameters": str(search.best_params_),
    }])

    results.to_csv(OUTPUT_FILE, index=False)

    print("\nSaved:", OUTPUT_FILE)


if __name__ == "__main__":
    tune_model()

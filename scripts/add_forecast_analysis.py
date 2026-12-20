from pathlib import Path

app_file = Path("dashboard/app.py")
content = app_file.read_text(encoding="utf-8")

marker = "# SRI LANKA INTERACTIVE RISK MAP"

if "DISTRICT-WISE FORECAST ANALYSIS" in content:
    print("Forecast analysis already exists.")
    raise SystemExit(0)

if marker not in content:
    raise SystemExit("Map section not found in dashboard/app.py")

analysis_code = r'''

# DISTRICT-WISE FORECAST ANALYSIS

st.divider()
st.markdown("### 📊 District-wise Forecast Analysis")

if not prediction_view.empty:

    analysis = prediction_view.copy()

    analysis["absolute_error"] = (
        analysis["actual_cases"] - analysis["predicted_cases"]
    ).abs()

    # 1. Actual vs Predicted monthly trend.
    monthly_comparison = (
        analysis.groupby("target_month", as_index=False)
        .agg(
            actual_cases=("actual_cases", "sum"),
            predicted_cases=("predicted_cases", "sum"),
        )
    )

    trend_data = monthly_comparison.melt(
        id_vars="target_month",
        value_vars=["actual_cases", "predicted_cases"],
        var_name="type",
        value_name="cases",
    )

    fig = px.line(
        trend_data,
        x="target_month",
        y="cases",
        color="type",
        markers=True,
        title="Actual vs Predicted Monthly Cases",
    )

    st.plotly_chart(fig, use_container_width=True)

    # 2. Actual vs Predicted scatter plot.
    fig = px.scatter(
        analysis,
        x="actual_cases",
        y="predicted_cases",
        color="risk_level",
        hover_name="district",
        hover_data=["target_month"],
        title="Actual vs Predicted Cases by District",
    )

    st.plotly_chart(fig, use_container_width=True)

    # 3. Latest district predictions.
    latest_month = analysis["target_month"].max()

    latest = analysis[
        analysis["target_month"] == latest_month
    ].copy()

    latest = latest.sort_values(
        "predicted_cases",
        ascending=False,
    )

    st.markdown(
        f"#### Top District Predictions – {latest_month:%B %Y}"
    )

    st.dataframe(
        latest[
            [
                "district",
                "actual_cases",
                "predicted_cases",
                "absolute_error",
                "risk_level",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )

    # 4. Error metrics.
    from sklearn.metrics import mean_absolute_error, mean_squared_error
    import numpy as np

    mae = mean_absolute_error(
        analysis["actual_cases"],
        analysis["predicted_cases"],
    )

    rmse = np.sqrt(
        mean_squared_error(
            analysis["actual_cases"],
            analysis["predicted_cases"],
        )
    )

    error_col1, error_col2 = st.columns(2)

    error_col1.metric("Holdout MAE", f"{mae:.2f} cases")
    error_col2.metric("Holdout RMSE", f"{rmse:.2f} cases")

    st.caption(
        "Evaluation uses historical holdout predictions, not future live forecasts."
    )

else:
    st.info("No forecast records available for the selected filters.")

'''

content = content.replace(
    marker,
    analysis_code + "\n" + marker,
    1,
)

app_file.write_text(content, encoding="utf-8")

print("SUCCESS: District-wise forecast analysis added.")

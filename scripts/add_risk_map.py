from pathlib import Path

app_file = Path("dashboard/app.py")

content = app_file.read_text(encoding="utf-8")

if "SRI LANKA INTERACTIVE RISK MAP" in content:
    print("Risk map section already exists.")
    raise SystemExit(0)

map_code = r'''

# SRI LANKA INTERACTIVE RISK MAP

st.divider()
st.markdown("### 🗺️ Sri Lanka Interactive Disease Risk Map")

st.caption(
    "District-level retrospective forecast visualization. "
    "Markers represent district reference coordinates, not exact outbreak locations."
)

COORDINATE_FILE = ROOT / "data/processed/district_coordinates.csv"

coordinates = pd.read_csv(COORDINATE_FILE)

if not prediction_view.empty:

    latest_map = (
        prediction_view.sort_values("target_month")
        .groupby("district")
        .tail(1)
        .copy()
    )

    map_data = latest_map.merge(
        coordinates,
        on="district",
        how="inner",
        validate="one_to_one",
    )

    if not map_data.empty:

        risk_colors = {
            "LOW": "#2EAD67",
            "MODERATE": "#F2C94C",
            "HIGH": "#F2994A",
            "VERY HIGH": "#D62828",
        }

        fig_map = px.scatter_mapbox(
            map_data,
            lat="latitude",
            lon="longitude",
            color="risk_level",
            size="predicted_cases",
            size_max=25,
            color_discrete_map=risk_colors,
            hover_name="district",
            hover_data={
                "latitude": False,
                "longitude": False,
                "predicted_cases": ":.1f",
                "target_month": True,
                "risk_level": True,
            },
            zoom=6.2,
            center={
                "lat": 7.8731,
                "lon": 80.7718,
            },
            mapbox_style="open-street-map",
            title="Leptospirosis Risk by District",
        )

        fig_map.update_layout(
            height=650,
            margin={"l": 0, "r": 0, "t": 50, "b": 0},
            legend_title_text="Risk Category",
        )

        st.plotly_chart(
            fig_map,
            use_container_width=True,
        )

        st.markdown("#### District Forecast Summary")

        st.dataframe(
            map_data[
                [
                    "district",
                    "target_month",
                    "predicted_cases",
                    "risk_level",
                ]
            ].sort_values(
                "predicted_cases",
                ascending=False,
            ),
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            f"Mapped districts: {map_data['district'].nunique()} / 25"
        )

    else:
        st.warning("No matching district coordinates found.")

else:
    st.info("No predictions available for the selected filters.")

'''

marker = "# Data downloads"

if marker not in content:
    raise ValueError("Could not find Data downloads section in app.py")

content = content.replace(
    marker,
    map_code + "\n" + marker,
    1,
)

app_file.write_text(content, encoding="utf-8")

print("Interactive Sri Lanka risk map added successfully.")

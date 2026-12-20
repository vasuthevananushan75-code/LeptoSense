from pathlib import Path

app_file = Path("dashboard/app.py")
content = app_file.read_text(encoding="utf-8")

content = content.replace(
    "px.scatter_mapbox(",
    "px.scatter_geo("
)

content = content.replace(
    '            zoom=6.2,\n'
    '            center={\n'
    '                "lat": 7.8731,\n'
    '                "lon": 80.7718,\n'
    '            },\n'
    '            mapbox_style="open-street-map",\n',
    '            scope="asia",\n'
)

content = content.replace(
    '        fig_map.update_layout(\n',
    '        fig_map.update_geos(\n'
    '            scope="asia",\n'
    '            center={"lat": 7.8731, "lon": 80.7718},\n'
    '            projection_type="mercator",\n'
    '            projection_scale=15,\n'
    '            showcountries=True,\n'
    '            showland=True,\n'
    '        )\n'
    '\n'
    '        fig_map.update_layout(\n'
)

if "px.scatter_mapbox(" in content:
    raise SystemExit("ERROR: Old map function still exists.")

app_file.write_text(content, encoding="utf-8")

print("SUCCESS: Map function updated to scatter_geo.")

from pathlib import Path

p = Path("dashboard/app.py")
s = p.read_text(encoding="utf-8")

old = '''        fig_map.update_geos(
            scope="asia",
            center={"lat": 7.8731, "lon": 80.7718},
            projection_type="mercator",
            projection_scale=15,
            showcountries=True,
            showland=True,
        )'''

new = '''        fig_map.update_geos(
            scope="asia",
            fitbounds="locations",
            visible=True,
            showcountries=True,
            showland=True,
            showocean=True,
            landcolor="#E8EDEF",
            oceancolor="#DCEAF4",
            countrycolor="#777777",
        )'''

if old not in s:
    print("Map settings block not found. No changes made.")
else:
    s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")
    print("Map zoom and display settings updated successfully.")

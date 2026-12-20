from pathlib import Path
import pandas as pd

from leptosense.data.districts import get_district_names
from leptosense.data.district_weather import get_district_coordinates

ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "data/processed/district_coordinates.csv"

records = []

print("LEPTOSENSE - DISTRICT COORDINATES")
print("=" * 45)

for index, district in enumerate(get_district_names(), 1):

    print(f"[{index}/25] {district}")

    try:
        location = get_district_coordinates(district)

        records.append({
            "district": district,
            "latitude": location["latitude"],
            "longitude": location["longitude"],
        })

        print("SUCCESS")

    except Exception as error:
        print("FAILED:", district, error)

df = pd.DataFrame(records)

if df["district"].nunique() != 25:
    raise ValueError(
        f"Expected 25 districts, found {df['district'].nunique()}"
    )

df.to_csv(OUTPUT, index=False)

print("\nCOORDINATES COLLECTION COMPLETED")
print("Total districts:", len(df))
print("Saved:", OUTPUT)
print(df.to_string(index=False))

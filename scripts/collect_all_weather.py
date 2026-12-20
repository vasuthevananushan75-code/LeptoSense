import time
import pandas as pd

from datetime import date

from leptosense.data.district_weather import (
    get_district_coordinates,
)
from leptosense.data.districts import get_district_names
from leptosense.data.weather_data import fetch_weather_data
from leptosense.utils.logger import get_logger

logger = get_logger(__name__)

all_weather = []
failed_districts = []

districts = get_district_names()

print("=" * 55)
print("LEPTOSENSE - WEATHER DATA COLLECTION")
print("=" * 55)

for index, district in enumerate(districts, start=1):

    print(f"\n[{index}/25] Collecting: {district}")

    try:
        location = get_district_coordinates(district)

        weather = fetch_weather_data(
            latitude=location["latitude"],
            longitude=location["longitude"],
            start_date=date(2020, 1, 1),
            end_date=date(2025, 12, 31),
        )

        weather.insert(1, "district", district)

        all_weather.append(weather)

        print(f"SUCCESS: {district} - {len(weather)} records")

    except Exception as error:
        failed_districts.append(district)
        logger.exception("Failed to collect %s", district)
        print(f"FAILED: {district} - {error}")

    time.sleep(1)

if all_weather:

    combined = pd.concat(all_weather, ignore_index=True)

    output_path = "data/raw/weather_all_districts.csv"

    combined.to_csv(output_path, index=False)

    print("\n" + "=" * 55)
    print("WEATHER COLLECTION COMPLETED")
    print("=" * 55)

    print("Successful districts:", len(all_weather))
    print("Failed districts:", failed_districts)
    print("Total records:", len(combined))
    print("Saved file:", output_path)

    print("\nDistrict record counts:")
    print(combined.groupby("district").size())

else:
    print("No weather data collected.")

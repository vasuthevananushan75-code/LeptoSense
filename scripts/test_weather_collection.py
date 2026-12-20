from datetime import date

from leptosense.data.district_weather import get_district_coordinates
from leptosense.data.weather_data import (
    fetch_weather_data,
    save_weather_data,
)

print("Starting Colombo weather data collection...")

location = get_district_coordinates("Colombo")

weather = fetch_weather_data(
    latitude=location["latitude"],
    longitude=location["longitude"],
    start_date=date(2020, 1, 1),
    end_date=date(2025, 12, 31),
)

weather.insert(1, "district", "Colombo")

output = save_weather_data(
    weather,
    filename="colombo_weather.csv",
)

print("\nWeather collection completed!")
print("District: Colombo")
print("Total records:", len(weather))
print("Saved file:", output)
print("\nFirst 5 records:")
print(weather.head())
print("\nMissing values:")
print(weather.isnull().sum())

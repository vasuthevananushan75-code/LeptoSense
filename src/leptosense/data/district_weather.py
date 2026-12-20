import requests

from leptosense.data.districts import get_district_names
from leptosense.utils.logger import get_logger

logger = get_logger(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

DISTRICT_ALIASES = {
    "Mullaitivu": ["Mullaitivu", "Mullaittivu"],
}


def get_district_coordinates(district_name: str) -> dict:
    """Find a district location in Sri Lanka."""

    search_names = DISTRICT_ALIASES.get(
        district_name,
        [district_name],
    )

    for search_name in search_names:
        response = requests.get(
            GEOCODING_URL,
            params={
                "name": search_name,
                "count": 100,
                "language": "en",
                "format": "json",
            },
            timeout=30,
        )

        response.raise_for_status()

        results = response.json().get("results", [])

        for item in results:
            if (
                item.get("country_code") == "LK"
                and item.get("name", "").casefold()
                == search_name.casefold()
            ):
                result = {
                    "district": district_name,
                    "latitude": item["latitude"],
                    "longitude": item["longitude"],
                    "country": item.get("country"),
                }

                logger.info(
                    "Coordinates found for %s",
                    district_name,
                )

                return result

    raise ValueError(
        f"No exact Sri Lankan location found for {district_name}"
    )


def check_all_districts():
    """Check coordinates for all 25 districts."""

    results = []

    for district in get_district_names():
        try:
            location = get_district_coordinates(district)
            results.append(location)
            print(f"FOUND: {district}")

        except (ValueError, requests.RequestException) as error:
            print(f"NOT FOUND: {district} - {error}")

    print(
        f"\nSuccessfully located: {len(results)}/25 districts"
    )

    return results

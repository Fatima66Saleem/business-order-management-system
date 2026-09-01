from functools import lru_cache

import requests


PAKISTAN_CITY_DELIVERY_FEES = {
    "Karachi": 250,
    "Lahore": 300,
    "Islamabad": 300,
    "Rawalpindi": 300,
    "Faisalabad": 350,
    "Multan": 350,
    "Peshawar": 350,
    "Quetta": 350,
    "Hyderabad": 350,
    "Sialkot": 350,
    "Gujranwala": 350,
    "Bahawalpur": 350,
}
OTHER_PAKISTAN_CITY_DELIVERY_FEE = 450


@lru_cache(maxsize=256)
def verified_pakistan_city(value: str | None) -> str | None:
    """Verify a city against the geocoding API and return its Pakistan name."""
    if not value:
        return None
    candidate = value.split(",", 1)[0].strip()
    if not candidate:
        return None
    try:
        response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": candidate, "count": 5, "countryCode": "PK"},
            timeout=5,
        )
        response.raise_for_status()
        results = response.json().get("results", [])
    except requests.RequestException:
        return None

    for result in results:
        if result.get("country_code") == "PK" and result.get("name", "").casefold() == candidate.casefold():
            return result["name"]
    return None


def delivery_fee_for_city(city: str | None) -> float | None:
    if not city:
        return None
    for named_city, fee in PAKISTAN_CITY_DELIVERY_FEES.items():
        if named_city.casefold() == city.casefold():
            return float(fee)
    return float(OTHER_PAKISTAN_CITY_DELIVERY_FEE)
import requests


def get_usd_to_pkr_rate():
    try:
        response = requests.get("https://api.exchangerate-api.com/v4/latest/USD", timeout=5)
        response.raise_for_status()
        data = response.json()
        rate = data["rates"]["PKR"]
        return rate
    except requests.exceptions.RequestException as e:
        print(f"Error fetching exchange rate: {e}")
        return None
    except (KeyError, TypeError):
        print("Unexpected response format from exchange rate API.")
        return None


def get_city_info(city_name):
    try:
        response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city_name, "count": 1},
            timeout=5
        )
        response.raise_for_status()
        data = response.json()

        if "results" not in data or len(data["results"]) == 0:
            return None

        result = data["results"][0]
        city_info = {
            "name": result["name"],
            "country": result["country"],
            "latitude": result["latitude"],
            "longitude": result["longitude"]
        }
        return city_info

    except requests.exceptions.RequestException as e:
        print(f"Error fetching location data: {e}")
        return None
    except (KeyError, IndexError, TypeError):
        print("Unexpected response format from location API.")
        return None
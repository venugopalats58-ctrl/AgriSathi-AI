
import requests


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def get_weather(location: str):
    """
    Get real-time weather and a 7-day forecast
    using the Open-Meteo API.
    """

    if not location or not location.strip():
        raise ValueError("Please provide a city or district name.")

    try:
        # Find location coordinates
        geo_response = requests.get(
            GEOCODING_URL,
            params={
                "name": location.strip(),
                "count": 1,
                "language": "en",
                "format": "json"
            },
            timeout=15
        )

        geo_response.raise_for_status()
        geo_data = geo_response.json()

        results = geo_data.get("results", [])

        if not results:
            raise ValueError("Location not found. Check the city or district name.")

        place = results[0]
        latitude = place["latitude"]
        longitude = place["longitude"]

        # Get current weather and forecast
        weather_response = requests.get(
            WEATHER_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": [
                    "temperature_2m",
                    "relative_humidity_2m",
                    "apparent_temperature",
                    "precipitation",
                    "weather_code",
                    "wind_speed_10m"
                ],
                "daily": [
                    "temperature_2m_max",
                    "temperature_2m_min",
                    "precipitation_probability_max",
                    "precipitation_sum",
                    "weather_code"
                ],
                "timezone": "auto",
                "forecast_days": 7
            },
            timeout=20
        )

        weather_response.raise_for_status()
        data = weather_response.json()

        return {
            "location": place.get("name"),
            "district": place.get("admin2"),
            "state": place.get("admin1"),
            "country": place.get("country"),
            "current": data.get("current", {}),
            "daily": data.get("daily", {})
        }

    except requests.exceptions.Timeout:
        raise RuntimeError("Weather service timed out. Please try again.")

    except requests.exceptions.RequestException:
        raise RuntimeError("Unable to connect to the weather service.")

import os
from typing import Dict, Optional

import requests


DEFAULT_WEATHER_API_BASE_URL = "https://api.open-meteo.com/v1/forecast"


def _read_float(value, name: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("{} must be a valid number".format(name)) from exc


def fetch_live_weather(latitude: float, longitude: float) -> Dict:
    """Fetch real-time weather values for a location using Open-Meteo.

    Returns temperature and rainfall in mm for direct use in recommendation.
    """
    lat = _read_float(latitude, "latitude")
    lon = _read_float(longitude, "longitude")

    if not -90 <= lat <= 90:
        raise ValueError("latitude must be between -90 and 90")
    if not -180 <= lon <= 180:
        raise ValueError("longitude must be between -180 and 180")

    base_url = os.getenv("WEATHER_API_BASE_URL", DEFAULT_WEATHER_API_BASE_URL)
    timeout_seconds = int(os.getenv("WEATHER_API_TIMEOUT_SECONDS", "15"))

    response = requests.get(
        base_url,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,precipitation,rain",
            "timezone": "auto",
        },
        timeout=timeout_seconds,
    )
    response.raise_for_status()

    payload = response.json()
    current = payload.get("current", {})

    temperature_c = float(current.get("temperature_2m", 0.0))
    precipitation = float(current.get("precipitation", 0.0))
    rain = float(current.get("rain", precipitation))

    rainfall_mm = max(precipitation, rain)

    return {
        "latitude": lat,
        "longitude": lon,
        "temperature_c": round(temperature_c, 2),
        "rainfall_mm": round(rainfall_mm, 2),
        "raw_current": current,
        "provider": "open-meteo",
    }

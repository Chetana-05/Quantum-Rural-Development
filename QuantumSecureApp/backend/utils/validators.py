from typing import Dict, Tuple


def validate_farm_input(payload: Dict) -> Tuple[bool, str]:
    required = ["land_acres", "water_units", "budget", "risk_tolerance"]
    for key in required:
        if key not in payload:
            return False, f"Missing field: {key}"

    try:
        land = float(payload["land_acres"])
        water = float(payload["water_units"])
        budget = float(payload["budget"])
        risk = float(payload["risk_tolerance"])
    except (TypeError, ValueError):
        return False, "All numeric inputs must be valid numbers."

    if land <= 0 or water <= 0 or budget <= 0:
        return False, "Land, water, and budget must be positive values."
    if not 0 <= risk <= 1:
        return False, "Risk tolerance must be between 0 and 1."

    return True, ""


def validate_recommendation_input(payload: Dict) -> Tuple[bool, str]:
    required = ["soil_type", "rainfall_mm", "water_availability", "land_size_acres"]
    for key in required:
        if key not in payload:
            return False, f"Missing field: {key}"

    soil_type = str(payload.get("soil_type", "")).strip()
    water_availability = str(payload.get("water_availability", "")).strip().lower()

    if not soil_type:
        return False, "soil_type must not be empty."
    if water_availability not in {"low", "medium", "high"}:
        return False, "water_availability must be one of: low, medium, high."

    try:
        rainfall = float(payload["rainfall_mm"])
        land_size = float(payload["land_size_acres"])
    except (TypeError, ValueError):
        return False, "rainfall_mm and land_size_acres must be numeric values."

    if rainfall < 0:
        return False, "rainfall_mm must be >= 0."
    if land_size <= 0:
        return False, "land_size_acres must be > 0."

    return True, ""


def validate_location_input(payload: Dict) -> Tuple[bool, str]:
    required = ["latitude", "longitude"]
    for key in required:
        if key not in payload:
            return False, f"Missing field: {key}"

    try:
        latitude = float(payload["latitude"])
        longitude = float(payload["longitude"])
    except (TypeError, ValueError):
        return False, "latitude and longitude must be numeric values."

    if not -90 <= latitude <= 90:
        return False, "latitude must be between -90 and 90."
    if not -180 <= longitude <= 180:
        return False, "longitude must be between -180 and 180."

    return True, ""

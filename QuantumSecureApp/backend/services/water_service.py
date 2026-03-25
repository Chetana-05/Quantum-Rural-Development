def estimate_water_feasibility(required: float, available: float) -> float:
    if required <= 0:
        return 1.0
    if available <= 0:
        return 0.0
    return min(1.0, available / required)

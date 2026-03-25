from typing import Dict, Tuple


def resource_usage(crop_a: Dict, crop_b: Dict, ratio_a: float, land_acres: float) -> Tuple[float, float, float]:
    ratio_b = 1.0 - ratio_a
    area_a = land_acres * ratio_a
    area_b = land_acres * ratio_b

    water = (area_a * crop_a["water_per_acre"]) + (area_b * crop_b["water_per_acre"])
    budget = (area_a * crop_a["cost_per_acre"]) + (area_b * crop_b["cost_per_acre"])
    yield_tons = (area_a * crop_a["yield_ton_per_acre"]) + (area_b * crop_b["yield_ton_per_acre"])
    return water, budget, yield_tons

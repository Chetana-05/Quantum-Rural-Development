def soil_match_score(crop_a_score: float, crop_b_score: float, ratio_a: float) -> float:
    ratio_b = 1.0 - ratio_a
    return (crop_a_score * ratio_a) + (crop_b_score * ratio_b)

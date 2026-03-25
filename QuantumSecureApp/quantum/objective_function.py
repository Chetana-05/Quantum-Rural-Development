from typing import Dict


def compute_objective(
    profit: float,
    water_used: float,
    water_available: float,
    risk_score: float,
    risk_tolerance: float,
    weights: Dict[str, float],
) -> float:
    profit_norm = min(1.0, max(0.0, profit / 150000.0))
    water_eff = 1.0 - min(1.0, max(0.0, water_used / max(1.0, water_available)))

    # Lower risk_score is better. Penalty grows if risk exceeds tolerance.
    risk_penalty = max(0.0, risk_score - risk_tolerance)

    score = (
        weights["profit"] * profit_norm
        + weights["water"] * water_eff
        - weights["risk"] * risk_penalty
    )
    return score

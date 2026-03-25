from itertools import combinations
from typing import Dict, List

from quantum.constraints import resource_usage
from quantum.objective_function import compute_objective
from quantum.sampler import quantum_state_score


def _ratio_steps(max_splits: int) -> List[float]:
    return [i / (max_splits - 1) for i in range(max_splits)]


def optimize_crop_mix(
    crops: List[Dict],
    farm_input,
    config,
) -> List[Dict]:
    weights = {
        "profit": config["WEIGHT_PROFIT"],
        "water": config["WEIGHT_WATER_EFFICIENCY"],
        "risk": config["WEIGHT_RISK_PENALTY"],
    }

    candidates = []
    for crop_a, crop_b in combinations(crops, 2):
        for ratio_a in _ratio_steps(config["MAX_CANDIDATE_SPLITS"]):
            water_used, budget_used, yield_tons = resource_usage(
                crop_a, crop_b, ratio_a, farm_input.land_acres
            )
            if water_used > farm_input.water_units:
                continue
            if budget_used > farm_input.budget:
                continue

            ratio_b = 1.0 - ratio_a
            revenue = (
                farm_input.land_acres
                * ((ratio_a * crop_a["market_price_per_ton"] * crop_a["yield_ton_per_acre"]) +
                   (ratio_b * crop_b["market_price_per_ton"] * crop_b["yield_ton_per_acre"]))
            )
            profit = revenue - budget_used
            risk_score = (ratio_a * crop_a["risk_index"]) + (ratio_b * crop_b["risk_index"])

            classical_score = compute_objective(
                profit=profit,
                water_used=water_used,
                water_available=farm_input.water_units,
                risk_score=risk_score,
                risk_tolerance=farm_input.risk_tolerance,
                weights=weights,
            )
            quantum_confidence = quantum_state_score(classical_score)

            combined = (0.7 * classical_score) + (0.3 * quantum_confidence)
            candidates.append(
                {
                    "crop_a": crop_a["name"],
                    "crop_b": crop_b["name"],
                    "ratio_a": ratio_a,
                    "ratio_b": ratio_b,
                    "water_used": round(water_used, 2),
                    "budget_used": round(budget_used, 2),
                    "expected_yield_tons": round(yield_tons, 2),
                    "expected_profit": round(profit, 2),
                    "risk_score": round(risk_score, 3),
                    "classical_score": round(classical_score, 3),
                    "quantum_confidence": round(quantum_confidence, 3),
                    "final_score": round(combined, 3),
                }
            )

    ranked = sorted(candidates, key=lambda x: x["final_score"], reverse=True)
    return ranked[: config["MAX_SOLUTIONS_RETURNED"]]

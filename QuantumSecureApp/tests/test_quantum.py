from types import SimpleNamespace

from quantum.qiskit_optimizer import optimize_crop_mix


def test_optimizer_returns_list():
    crops = [
        {
            "name": "A",
            "water_per_acre": 100,
            "cost_per_acre": 100,
            "yield_ton_per_acre": 1,
            "market_price_per_ton": 200,
            "risk_index": 0.2,
        },
        {
            "name": "B",
            "water_per_acre": 120,
            "cost_per_acre": 110,
            "yield_ton_per_acre": 1.1,
            "market_price_per_ton": 210,
            "risk_index": 0.3,
        },
    ]
    farm = SimpleNamespace(land_acres=10, water_units=2000, budget=2000, risk_tolerance=0.5)
    config = {
        "WEIGHT_PROFIT": 0.55,
        "WEIGHT_WATER_EFFICIENCY": 0.25,
        "WEIGHT_RISK_PENALTY": 0.2,
        "MAX_CANDIDATE_SPLITS": 5,
        "MAX_SOLUTIONS_RETURNED": 3,
    }
    out = optimize_crop_mix(crops, farm, config)
    assert isinstance(out, list)

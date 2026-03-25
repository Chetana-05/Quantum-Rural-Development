from backend.services.water_service import estimate_water_feasibility


def test_water_feasibility_bounds():
    assert estimate_water_feasibility(100, 100) == 1.0
    assert estimate_water_feasibility(200, 100) == 0.5

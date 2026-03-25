"""Quantum-inspired crop recommendation using Qiskit.

This module simulates a simple optimization process:
1. Build a suitability score for each crop from farm conditions.
2. Encode that score into a 1-qubit circuit with an RY rotation.
3. Measure the qubit many times; P(|1>) acts as the quantum fitness score.
4. Return the crop with the highest score.

The goal is educational and beginner-friendly while still using real Qiskit circuits.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

from backend.services.agri_data_service import (
    get_model_summary,
    get_trained_suitability_model,
    score_crop_from_trained_model,
)


CROPS = ["Rice", "Wheat", "Millet", "Pulses"]


@dataclass(frozen=True)
class CropProfile:
    name: str
    preferred_soils: List[str]
    ideal_rainfall_mm: float
    ideal_water_level: str
    min_land_acres: float
    ideal_temperature_c: float


CROP_PROFILES = {
    "Rice": CropProfile(
        name="Rice",
        preferred_soils=["Clayey", "Silty"],
        ideal_rainfall_mm=1200,
        ideal_water_level="high",
        min_land_acres=2.0,
        ideal_temperature_c=28.0,
    ),
    "Wheat": CropProfile(
        name="Wheat",
        preferred_soils=["Loamy", "Clayey"],
        ideal_rainfall_mm=700,
        ideal_water_level="medium",
        min_land_acres=1.5,
        ideal_temperature_c=22.0,
    ),
    "Millet": CropProfile(
        name="Millet",
        preferred_soils=["Sandy", "Loamy"],
        ideal_rainfall_mm=450,
        ideal_water_level="low",
        min_land_acres=1.0,
        ideal_temperature_c=30.0,
    ),
    "Pulses": CropProfile(
        name="Pulses",
        preferred_soils=["Loamy", "Silty"],
        ideal_rainfall_mm=600,
        ideal_water_level="medium",
        min_land_acres=1.0,
        ideal_temperature_c=24.0,
    ),
}


def _normalize_water_level(water_availability: str) -> str:
    value = (water_availability or "").strip().lower()
    if value in {"low", "medium", "high"}:
        return value
    return "medium"


def _soil_score(soil_type: str, profile: CropProfile) -> float:
    if soil_type in profile.preferred_soils:
        return 1.0
    return 0.45


def _rainfall_score(rainfall_mm: float, profile: CropProfile) -> float:
    # Higher score when rainfall is closer to the crop's ideal rainfall.
    gap = abs(rainfall_mm - profile.ideal_rainfall_mm)
    score = 1.0 - (gap / 1200.0)
    return max(0.0, min(1.0, score))


def _water_score(water_availability: str, profile: CropProfile) -> float:
    if water_availability == profile.ideal_water_level:
        return 1.0
    if {water_availability, profile.ideal_water_level} in [
        {"low", "medium"},
        {"medium", "high"},
    ]:
        return 0.7
    return 0.35


def _land_score(land_size_acres: float, profile: CropProfile) -> float:
    if land_size_acres >= profile.min_land_acres:
        return 1.0
    if land_size_acres <= 0:
        return 0.0
    return max(0.0, land_size_acres / profile.min_land_acres)


def _temperature_score(temperature_c: Optional[float], profile: CropProfile) -> float:
    if temperature_c is None:
        return 0.7
    gap = abs(float(temperature_c) - profile.ideal_temperature_c)
    score = 1.0 - (gap / 20.0)
    return max(0.0, min(1.0, score))


def _classical_suitability(
    soil_type: str,
    rainfall_mm: float,
    water_availability: str,
    land_size_acres: float,
    profile: CropProfile,
    temperature_c: Optional[float] = None,
) -> float:
    # Weighted average of condition fit scores.
    s_soil = _soil_score(soil_type, profile)
    s_rain = _rainfall_score(rainfall_mm, profile)
    s_water = _water_score(water_availability, profile)
    s_land = _land_score(land_size_acres, profile)
    s_temp = _temperature_score(temperature_c, profile)

    score = (0.25 * s_soil) + (0.25 * s_rain) + (0.20 * s_water) + (0.15 * s_land) + (0.15 * s_temp)
    return max(0.0, min(1.0, score))


def _factor_breakdown(
    soil_type: str,
    rainfall_mm: float,
    water_availability: str,
    land_size_acres: float,
    profile: CropProfile,
    temperature_c: Optional[float] = None,
) -> Dict[str, float]:
    return {
        "soil_fit": round(_soil_score(soil_type, profile), 4),
        "rainfall_fit": round(_rainfall_score(rainfall_mm, profile), 4),
        "water_fit": round(_water_score(water_availability, profile), 4),
        "land_fit": round(_land_score(land_size_acres, profile), 4),
        "temperature_fit": round(_temperature_score(temperature_c, profile), 4),
    }


def _estimate_water_usage(crop_name: str, land_size_acres: float, final_score: float) -> float:
    water_per_acre = {
        "Rice": 1800,
        "Wheat": 1200,
        "Millet": 700,
        "Pulses": 900,
    }.get(crop_name, 1000)
    return round(water_per_acre * land_size_acres * (0.75 + final_score * 0.4), 2)


def _estimate_yield(crop_name: str, land_size_acres: float, final_score: float) -> float:
    yield_per_acre = {
        "Rice": 2.4,
        "Wheat": 1.8,
        "Millet": 1.2,
        "Pulses": 1.0,
    }.get(crop_name, 1.2)
    return round(yield_per_acre * land_size_acres * (0.7 + final_score * 0.5), 2)


def _build_advisory(best_crop: str, water_availability: str, rainfall_mm: float) -> List[str]:
    notes = [f"Focus on {best_crop} for the current season based on suitability and quantum score."]
    if water_availability == "low":
        notes.append("Use drip irrigation and staggered watering to reduce water stress.")
    if rainfall_mm < 500:
        notes.append("Prepare a contingency plan for dry spells and reserve drought-tolerant seeds.")
    if rainfall_mm > 1000:
        notes.append("Create drainage channels to avoid waterlogging risk.")
    notes.append("Review market prices before sowing to maximize revenue.")
    return notes


def _quantum_score_from_classical(classical_score: float, shots: int = 512) -> float:
    """Encode a classical score into a qubit and estimate fitness via measurement.

    If theta = pi * classical_score and we apply RY(theta) on |0>, then:
    P(|1>) = sin^2(theta/2)
    We estimate this probability by simulation.
    """
    score = max(0.0, min(1.0, classical_score))
    theta = 3.141592653589793 * score

    qc = QuantumCircuit(1, 1)
    qc.ry(theta, 0)
    qc.measure(0, 0)

    backend = AerSimulator()
    result = backend.run(qc, shots=shots).result()
    counts = result.get_counts()
    return counts.get("1", 0) / shots


def recommend_crop(
    soil_type: str,
    rainfall_mm: float,
    water_availability: str,
    land_size_acres: float,
    budget: Optional[float] = None,
    shots: int = 512,
    temperature_c: Optional[float] = None,
) -> Dict:
    """Return the best crop recommendation among Rice, Wheat, Millet, Pulses.

    Parameters
    - soil_type: e.g., "Loamy", "Clayey", "Sandy", "Silty"
    - rainfall_mm: annual/seasonal rainfall in mm
    - water_availability: "low", "medium", or "high"
    - land_size_acres: available land in acres
    - shots: simulation shots for the quantum circuit
    """
    if rainfall_mm < 0:
        raise ValueError("rainfall_mm must be >= 0")
    if land_size_acres <= 0:
        raise ValueError("land_size_acres must be > 0")

    normalized_soil = (soil_type or "").strip().title()
    normalized_water = _normalize_water_level(water_availability)
    trained_model = get_trained_suitability_model()

    scored = []
    for crop_name in CROPS:
        profile = CROP_PROFILES[crop_name]

        heuristic_score = _classical_suitability(
            soil_type=normalized_soil,
            rainfall_mm=rainfall_mm,
            water_availability=normalized_water,
            land_size_acres=land_size_acres,
            profile=profile,
            temperature_c=temperature_c,
        )
        data_score = None
        if trained_model:
            data_score = score_crop_from_trained_model(
                trained_model=trained_model,
                crop_name=crop_name,
                soil_type=normalized_soil,
                rainfall_mm=rainfall_mm,
                water_availability=normalized_water,
                land_size_acres=land_size_acres,
            )

        classical = heuristic_score if data_score is None else ((0.6 * heuristic_score) + (0.4 * data_score))
        quantum = _quantum_score_from_classical(classical, shots=shots)

        # Blend classical + quantum signal for a stable recommendation.
        final_score = (0.65 * classical) + (0.35 * quantum)
        factors = _factor_breakdown(
            soil_type=normalized_soil,
            rainfall_mm=rainfall_mm,
            water_availability=normalized_water,
            land_size_acres=land_size_acres,
            profile=profile,
            temperature_c=temperature_c,
        )
        scored.append(
            {
                "crop": crop_name,
                "classical_score": round(classical, 4),
                "heuristic_score": round(heuristic_score, 4),
                "data_score": round(data_score, 4) if data_score is not None else None,
                "quantum_score": round(quantum, 4),
                "final_score": round(final_score, 4),
                "factors": factors,
                "estimated_water_usage": _estimate_water_usage(crop_name, land_size_acres, final_score),
                "estimated_yield": _estimate_yield(crop_name, land_size_acres, final_score),
            }
        )

    ranking = sorted(scored, key=lambda x: x["final_score"], reverse=True)
    best = ranking[0]
    resilience_index = round((best["factors"]["water_fit"] + best["factors"]["rainfall_fit"]) / 2, 4)
    sustainability_score = round((best["factors"]["soil_fit"] + best["factors"]["water_fit"]) / 2, 4)

    return {
        "recommended_crop": best["crop"],
        "best_score": best["final_score"],
        "explainability": {
            "top_factors": best["factors"],
            "resilience_index": resilience_index,
            "sustainability_score": sustainability_score,
            "advisory": _build_advisory(best["crop"], normalized_water, rainfall_mm),
        },
        "ranking": ranking,
        "input": {
            "soil_type": normalized_soil,
            "rainfall_mm": rainfall_mm,
            "water_availability": normalized_water,
            "land_size_acres": land_size_acres,
            "budget": budget,
            "shots": shots,
            "temperature_c": temperature_c,
        },
        "data_model": get_model_summary(),
    }


if __name__ == "__main__":
    demo = recommend_crop(
        soil_type="Loamy",
        rainfall_mm=780,
        water_availability="medium",
        land_size_acres=12,
        shots=1024,
    )
    print("Recommended crop:", demo["recommended_crop"])
    print("Ranking:")
    for row in demo["ranking"]:
        print(row)

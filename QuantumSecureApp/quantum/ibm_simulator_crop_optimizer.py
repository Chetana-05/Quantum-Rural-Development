"""IBM Quantum simulator based crop optimization.

This module models crop recommendation as a 4-choice optimization problem:
- 4 crops are mapped to 2-qubit basis states.
- Classical suitability scores are converted to amplitudes.
- A 2-qubit circuit is executed on IBM Quantum cloud simulator.
- The crop tied to the highest measured probability is returned.
"""

import os
from math import sqrt
from typing import Dict, List

from qiskit import QuantumCircuit, execute
from qiskit.providers.ibmq import IBMQ
from qiskit.providers.ibmq.exceptions import IBMQAccountError

from quantum.crop_recommender import (
    CROP_PROFILES,
    CROPS,
    _classical_suitability,
    _normalize_water_level,
)


_CROP_TO_STATE = {
    "Rice": "00",
    "Wheat": "01",
    "Millet": "10",
    "Pulses": "11",
}

_STATE_TO_CROP = {state: crop for crop, state in _CROP_TO_STATE.items()}


def _read_positive_int(var_name: str, default: int) -> int:
    raw = os.getenv(var_name, str(default)).strip()
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError("{} must be an integer, got '{}'".format(var_name, raw)) from exc
    if value <= 0:
        raise ValueError("{} must be positive, got {}".format(var_name, value))
    return value


def _load_provider(token: str):
    hub = os.getenv("IBM_QUANTUM_HUB")
    group = os.getenv("IBM_QUANTUM_GROUP")
    project = os.getenv("IBM_QUANTUM_PROJECT")

    try:
        provider = IBMQ.enable_account(token=token, hub=hub, group=group, project=project)
        return provider
    except TypeError:
        pass

    try:
        IBMQ.save_account(token=token, overwrite=True)
    except IBMQAccountError:
        # Existing account in local storage is fine.
        pass

    IBMQ.load_account()
    if hub and group and project:
        return IBMQ.get_provider(hub=hub, group=group, project=project)
    return IBMQ.get_provider()


def _compute_classical_scores(
    soil_type: str,
    rainfall_mm: float,
    water_availability: str,
    land_size_acres: float,
) -> Dict[str, float]:
    normalized_soil = (soil_type or "").strip().title()
    normalized_water = _normalize_water_level(water_availability)

    scores: Dict[str, float] = {}
    for crop in CROPS:
        profile = CROP_PROFILES[crop]
        score = _classical_suitability(
            soil_type=normalized_soil,
            rainfall_mm=rainfall_mm,
            water_availability=normalized_water,
            land_size_acres=land_size_acres,
            profile=profile,
        )
        scores[crop] = max(0.0, min(1.0, float(score)))

    return scores


def _scores_to_amplitudes(scores: Dict[str, float]) -> List[float]:
    # Add tiny epsilon to avoid all-zero edge case.
    epsilon = 1e-9
    ordered_scores = [scores["Rice"], scores["Wheat"], scores["Millet"], scores["Pulses"]]
    total = sum(ordered_scores)

    if total <= 0:
        uniform = 0.5
        return [uniform, uniform, uniform, uniform]

    normalized = [(s + epsilon) / (total + (4 * epsilon)) for s in ordered_scores]
    return [sqrt(x) for x in normalized]


def optimize_crop_on_ibm_simulator(
    token: str,
    soil_type: str,
    rainfall_mm: float,
    water_availability: str,
    land_size_acres: float,
    shots: int = None,
) -> Dict:
    """Run crop optimization on IBM Quantum cloud simulator.

    Returns the crop with highest measured probability and detailed probabilities.
    """
    if rainfall_mm < 0:
        raise ValueError("rainfall_mm must be >= 0")
    if land_size_acres <= 0:
        raise ValueError("land_size_acres must be > 0")

    effective_shots = shots if shots is not None else _read_positive_int("IBM_QUANTUM_SHOTS", 1024)
    if effective_shots <= 0:
        raise ValueError("shots must be > 0")

    provider = _load_provider(token)
    backend = provider.get_backend("ibmq_qasm_simulator")

    classical_scores = _compute_classical_scores(
        soil_type=soil_type,
        rainfall_mm=rainfall_mm,
        water_availability=water_availability,
        land_size_acres=land_size_acres,
    )
    amplitudes = _scores_to_amplitudes(classical_scores)

    qc = QuantumCircuit(2, 2)
    qc.initialize(amplitudes, [0, 1])
    qc.measure([0, 1], [0, 1])

    job = execute(qc, backend=backend, shots=effective_shots)
    result = job.result()
    counts = result.get_counts()

    crop_probabilities: Dict[str, float] = {}
    for crop, state in _CROP_TO_STATE.items():
        crop_probabilities[crop] = counts.get(state, 0) / float(effective_shots)

    recommended_crop = max(crop_probabilities.items(), key=lambda item: item[1])[0]

    return {
        "recommended_crop": recommended_crop,
        "backend": backend.name(),
        "job_id": job.job_id(),
        "shots": effective_shots,
        "crop_probabilities": {k: round(v, 4) for k, v in crop_probabilities.items()},
        "counts": counts,
        "classical_scores": {k: round(v, 4) for k, v in classical_scores.items()},
        "state_mapping": _CROP_TO_STATE,
        "input": {
            "soil_type": str(soil_type).strip().title(),
            "rainfall_mm": float(rainfall_mm),
            "water_availability": _normalize_water_level(water_availability),
            "land_size_acres": float(land_size_acres),
        },
    }

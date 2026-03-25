"""Run crop optimization circuit on an IBM Quantum hardware backend.

Flow:
1) Load IBM Quantum account.
2) Select a real, operational backend.
3) Submit the crop optimization quantum job.
4) Monitor job execution until terminal status.
5) Retrieve measurement counts and return best crop.
"""

import os
import time
from math import sqrt
from typing import Dict, List, Optional

from qiskit import QuantumCircuit, execute
from qiskit.providers.ibmq import IBMQ, least_busy
from qiskit.providers.ibmq.exceptions import IBMQAccountError
from qiskit.providers.jobstatus import JobStatus

from quantum.crop_recommender import (
    CROP_PROFILES,
    CROPS,
    _classical_suitability,
    _normalize_water_level,
)


CROP_TO_STATE = {
    "Rice": "00",
    "Wheat": "01",
    "Millet": "10",
    "Pulses": "11",
}


def _read_positive_int(var_name: str, default: int) -> int:
    raw = os.getenv(var_name, str(default)).strip()
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError("{} must be an integer, got '{}'".format(var_name, raw)) from exc
    if value <= 0:
        raise ValueError("{} must be positive, got {}".format(var_name, value))
    return value


def _read_non_negative_int(var_name: str, default: int) -> int:
    raw = os.getenv(var_name, str(default)).strip()
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError("{} must be an integer, got '{}'".format(var_name, raw)) from exc
    if value < 0:
        raise ValueError("{} must be non-negative, got {}".format(var_name, value))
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
    epsilon = 1e-9
    ordered_scores = [scores["Rice"], scores["Wheat"], scores["Millet"], scores["Pulses"]]
    total = sum(ordered_scores)

    if total <= 0:
        return [0.5, 0.5, 0.5, 0.5]

    normalized = [(s + epsilon) / (total + (4 * epsilon)) for s in ordered_scores]
    return [sqrt(x) for x in normalized]


def _select_backend(provider, backend_name: Optional[str] = None):
    if backend_name:
        backend = provider.get_backend(backend_name)
        if backend.configuration().simulator:
            raise ValueError("backend_name must refer to a real quantum backend, not a simulator")
        return backend

    candidates = provider.backends(
        filters=lambda backend: (not backend.configuration().simulator)
        and backend.status().operational
        and backend.configuration().n_qubits >= 2
    )
    if not candidates:
        raise RuntimeError("No operational IBM hardware backend with at least 2 qubits found")
    return least_busy(candidates)


def _monitor_job(job, poll_interval_seconds: int, timeout_seconds: int) -> Dict[str, str]:
    started = time.time()
    last_status = None

    while True:
        status = job.status()
        if status != last_status:
            last_status = status

        if status in (JobStatus.DONE, JobStatus.CANCELLED, JobStatus.ERROR):
            return {
                "final_status": str(status),
                "status_name": status.name,
            }

        if timeout_seconds > 0 and (time.time() - started) > timeout_seconds:
            raise TimeoutError("IBM Quantum job monitoring timed out after {} seconds".format(timeout_seconds))

        time.sleep(poll_interval_seconds)


def run_crop_optimization_on_ibm_backend(
    token: str,
    soil_type: str,
    rainfall_mm: float,
    water_availability: str,
    land_size_acres: float,
    shots: Optional[int] = None,
    backend_name: Optional[str] = None,
    poll_interval_seconds: Optional[int] = None,
    timeout_seconds: Optional[int] = None,
) -> Dict:
    """Run crop optimization circuit on IBM Quantum hardware and return results."""
    if rainfall_mm < 0:
        raise ValueError("rainfall_mm must be >= 0")
    if land_size_acres <= 0:
        raise ValueError("land_size_acres must be > 0")

    effective_shots = shots if shots is not None else _read_positive_int("IBM_QUANTUM_SHOTS", 1024)
    if effective_shots <= 0:
        raise ValueError("shots must be > 0")

    effective_poll_interval = (
        poll_interval_seconds if poll_interval_seconds is not None else _read_positive_int("IBM_QUANTUM_POLL_INTERVAL_SECONDS", 5)
    )
    effective_timeout = (
        timeout_seconds if timeout_seconds is not None else _read_non_negative_int("IBM_QUANTUM_JOB_TIMEOUT_SECONDS", 900)
    )

    provider = _load_provider(token)
    backend = _select_backend(provider, backend_name=backend_name)

    classical_scores = _compute_classical_scores(
        soil_type=soil_type,
        rainfall_mm=rainfall_mm,
        water_availability=water_availability,
        land_size_acres=land_size_acres,
    )
    amplitudes = _scores_to_amplitudes(classical_scores)

    circuit = QuantumCircuit(2, 2)
    circuit.initialize(amplitudes, [0, 1])
    circuit.measure([0, 1], [0, 1])

    job = execute(circuit, backend=backend, shots=effective_shots)
    monitor = _monitor_job(
        job,
        poll_interval_seconds=effective_poll_interval,
        timeout_seconds=effective_timeout,
    )

    if monitor["status_name"] != "DONE":
        raise RuntimeError("IBM job did not complete successfully. Final status: {}".format(monitor["final_status"]))

    result = job.result()
    counts = result.get_counts()

    crop_probabilities: Dict[str, float] = {}
    for crop, state in CROP_TO_STATE.items():
        crop_probabilities[crop] = counts.get(state, 0) / float(effective_shots)

    recommended_crop = max(crop_probabilities.items(), key=lambda item: item[1])[0]

    return {
        "recommended_crop": recommended_crop,
        "backend": backend.name(),
        "job_id": job.job_id(),
        "job_status": monitor["status_name"],
        "shots": effective_shots,
        "counts": counts,
        "crop_probabilities": {name: round(prob, 4) for name, prob in crop_probabilities.items()},
        "classical_scores": {name: round(score, 4) for name, score in classical_scores.items()},
        "state_mapping": CROP_TO_STATE,
        "input": {
            "soil_type": str(soil_type).strip().title(),
            "rainfall_mm": float(rainfall_mm),
            "water_availability": _normalize_water_level(water_availability),
            "land_size_acres": float(land_size_acres),
        },
    }

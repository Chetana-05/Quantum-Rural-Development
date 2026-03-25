"""Run a simple circuit on an IBM Quantum real backend.

Usage (PowerShell):
  $env:IBM_QUANTUM_API_TOKEN = "your_token_here"
  c:/Users/cheta/OneDrive/Documents/QuantumSecureApp/.venv/Scripts/python.exe -m quantum.ibm_cloud_runner

Optional environment variables:
  IBM_QUANTUM_HUB
  IBM_QUANTUM_GROUP
  IBM_QUANTUM_PROJECT
  IBM_QUANTUM_MIN_QUBITS (default: 2)
  IBM_QUANTUM_SHOTS (default: 1024)
"""

import os
from typing import Optional

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, execute, transpile
from qiskit.providers.ibmq import IBMQ, least_busy
from qiskit.providers.ibmq.exceptions import IBMQAccountError


def _build_bell_circuit() -> QuantumCircuit:
    qreg = QuantumRegister(2, "q")
    creg = ClassicalRegister(2, "c")
    circuit = QuantumCircuit(qreg, creg, name="bell_state")
    circuit.h(qreg[0])
    circuit.cx(qreg[0], qreg[1])
    circuit.measure(qreg, creg)
    return circuit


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

    # Try in-memory account first; if not supported in this release, fall back to persisted account.
    try:
        provider = IBMQ.enable_account(token=token, hub=hub, group=group, project=project)
        return provider
    except TypeError:
        pass

    try:
        IBMQ.save_account(token=token, overwrite=True)
    except IBMQAccountError:
        # Account may already exist in older provider behavior; continue to load.
        pass

    IBMQ.load_account()
    if hub and group and project:
        return IBMQ.get_provider(hub=hub, group=group, project=project)
    return IBMQ.get_provider()


def run_on_ibm_quantum(token: str) -> dict:
    provider = _load_provider(token)

    min_qubits = _read_positive_int("IBM_QUANTUM_MIN_QUBITS", 2)
    shots = _read_positive_int("IBM_QUANTUM_SHOTS", 1024)

    candidates = provider.backends(
        filters=lambda b: (not b.configuration().simulator)
        and b.configuration().n_qubits >= min_qubits
        and b.status().operational
    )
    if not candidates:
        raise RuntimeError("No operational real backend found with at least {} qubits".format(min_qubits))

    backend = least_busy(candidates)

    circuit = _build_bell_circuit()
    transpiled = transpile(circuit, backend=backend)
    job = execute(transpiled, backend=backend, shots=shots)
    result = job.result()
    counts = result.get_counts()

    return {
        "backend": backend.name(),
        "job_id": job.job_id(),
        "shots": shots,
        "counts": counts,
    }


def main() -> int:
    token = os.getenv("IBM_QUANTUM_API_TOKEN", "").strip()
    if not token:
        print("ERROR: IBM_QUANTUM_API_TOKEN is not set.")
        print("Set it in PowerShell: $env:IBM_QUANTUM_API_TOKEN = 'your_token_here'")
        return 1

    try:
        output = run_on_ibm_quantum(token)
    except Exception as exc:  # pragma: no cover - diagnostic path
        print("Cloud run failed:", str(exc))
        return 2

    print("IBM Quantum run completed")
    print("Backend:", output["backend"])
    print("Job ID:", output["job_id"])
    print("Shots:", output["shots"])
    print("Counts:", output["counts"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

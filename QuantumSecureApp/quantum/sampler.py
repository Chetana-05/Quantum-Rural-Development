from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


def quantum_state_score(score: float, shots: int = 256) -> float:
    """Map classical score to a quantum-sampled confidence value in [0,1]."""
    clipped = max(0.0, min(1.0, score))

    qc = QuantumCircuit(1, 1)
    # Rotation encodes score into measurement probability.
    theta = clipped * 3.141592653589793
    qc.ry(theta, 0)
    qc.measure(0, 0)

    backend = AerSimulator()
    result = backend.run(qc, shots=shots).result()
    counts = result.get_counts()

    ones = counts.get("1", 0)
    return ones / shots

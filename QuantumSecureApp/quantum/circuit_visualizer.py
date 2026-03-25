"""
===========================================================================
Quantum Circuit Visualizer — Crop Optimization Educational Tool
===========================================================================

AUTHOR: Quantum Rural Resource Optimizer (educational module)
PURPOSE:
    Visualize and explain every quantum circuit used in this project so
    that a newcomer to quantum computing can understand exactly how farm
    data flows into qubits and how measurements produce a crop recommendation.

THREE CIRCUITS ARE SHOWN
────────────────────────
  Circuit A │ Single-qubit RY  (sampler.py)
            │ Encodes ONE classical suitability score into a rotation angle.
            │ P(|1⟩) = sin²(θ/2) acts as the quantum fitness value.

  Circuit B │ 2-qubit Amplitude Encoding  (ibm_simulator_crop_optimizer.py)
            │ Encodes FOUR crop scores as probability amplitudes.
            │ Each 2-bit basis state represents one crop choice.
            │   |00⟩ → Rice    |01⟩ → Wheat
            │   |10⟩ → Millet  |11⟩ → Pulses

  Circuit C │ 4-qubit Parallel RY  (new educational extension)
            │ One dedicated qubit per crop. All four are prepared in
            │ parallel, measured, and their P(|1⟩) values compared.
            │ The most-probable |1⟩ qubit wins the recommendation.

HOW TO RUN
──────────
    .\.venv\Scripts\python.exe quantum/circuit_visualizer.py

OUTPUT FILES (saved to quantum/visualizer_output/)
──────────────────────────────────────────────────
    circuit_A_ry_single.png        — Circuit A diagram
    circuit_A_ry_probabilities.png — Circuit A probability bar chart
    circuit_B_2qubit_encoding.png  — Circuit B diagram
    circuit_B_2qubit_probs.png     — Circuit B probability histogram
    circuit_C_4qubit_parallel.png  — Circuit C diagram
    circuit_C_4qubit_probs.png     — Circuit C probability bar chart
    bloch_sphere_single_qubit.png  — Bloch sphere for Circuit A example qubit
"""

from __future__ import annotations

import math
import os
import sys
import textwrap
from typing import Dict, List, Tuple

# ── Make sure the project root is on sys.path so backend imports work. ──
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import matplotlib
matplotlib.use("Agg")          # headless backend — works without a display
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer import AerSimulator

# ── Optional Bloch sphere (part of qiskit-terra visualization extras) ──
try:
    from qiskit.visualization import plot_bloch_vector
    _BLOCH_AVAILABLE = True
except ImportError:
    _BLOCH_AVAILABLE = False

# ── Project crop profiles ──
from quantum.crop_recommender import (
    CROP_PROFILES,
    CROPS,
    _classical_suitability,
    _normalize_water_level,
)


# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION  — Edit these values to explore different farm scenarios
# ═══════════════════════════════════════════════════════════════════════════

DEMO_FARM = {
    "soil_type": "Loamy",
    "rainfall_mm": 600.0,
    "water_availability": "medium",
    "land_size_acres": 5.0,
    "temperature_c": 26.0,
}

SHOTS = 1024          # Number of quantum measurement shots
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "visualizer_output")

# Crop colours used consistently across all charts
CROP_COLORS = {
    "Rice":   "#4CAF50",   # green
    "Wheat":  "#FF9800",   # amber
    "Millet": "#9C27B0",   # purple
    "Pulses": "#2196F3",   # blue
}

PI = math.pi


# ═══════════════════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════════════════

def _ensure_output_dir() -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def _compute_all_scores(farm: dict) -> Dict[str, float]:
    """Return classical suitability scores (0–1) for each crop."""
    scores = {}
    for crop in CROPS:
        profile = CROP_PROFILES[crop]
        scores[crop] = _classical_suitability(
            soil_type=farm["soil_type"],
            rainfall_mm=farm["rainfall_mm"],
            water_availability=_normalize_water_level(farm["water_availability"]),
            land_size_acres=farm["land_size_acres"],
            temperature_c=farm.get("temperature_c"),
            profile=profile,
        )
    return scores


def _run_circuit(qc: QuantumCircuit) -> Dict[str, int]:
    """Simulate a circuit and return raw counts."""
    backend = AerSimulator()
    result = backend.run(qc, shots=SHOTS).result()
    return result.get_counts()


def _counts_to_probs(counts: Dict[str, int]) -> Dict[str, float]:
    total = sum(counts.values())
    return {state: count / total for state, count in sorted(counts.items())}


def _save(fig: plt.Figure, filename: str) -> str:
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)
    print(f"  ✔  Saved  →  {path}")
    return path


# ═══════════════════════════════════════════════════════════════════════════
# ─── CIRCUIT A: Single-Qubit RY Encoder  (from sampler.py) ────────────────
# ═══════════════════════════════════════════════════════════════════════════

def _build_ry_circuit(score: float, label: str = "") -> QuantumCircuit:
    """
    Build the same 1-qubit RY circuit used in sampler.quantum_state_score().

    The rotation angle θ = score × π maps:
        score = 0  →  θ = 0       →  state |0⟩  →  P(|1⟩) = 0
        score = 0.5→  θ = π/2     →  equal super →  P(|1⟩) = 0.5
        score = 1  →  θ = π       →  state |1⟩  →  P(|1⟩) = 1
    """
    clipped = max(0.0, min(1.0, score))
    theta = clipped * PI

    qr = QuantumRegister(1, name="q")
    cr = ClassicalRegister(1, name="c")
    qc = QuantumCircuit(qr, cr, name=label or f"RY(θ={theta:.3f})")

    # Start in ground state |0⟩ (default) — no preparation gate needed.
    qc.barrier(label="Ground state |0⟩")
    qc.ry(theta, 0)
    qc.barrier(label="After RY(θ)")
    qc.measure(qr[0], cr[0])

    return qc


def circuit_a_single_qubit_ry(scores: Dict[str, float]) -> None:
    """
    ─────────────────────────────────────────────────────────────────────
    CIRCUIT A — Single-Qubit RY Encoder
    ─────────────────────────────────────────────────────────────────────
    Used in: quantum/sampler.py → quantum_state_score()

    The idea:
      Each crop gets its own *independent* 1-qubit circuit.
      The classical suitability score s ∈ [0, 1] is encoded as:

            θ = s × π   (rotation angle in radians)

      After RY(θ), the qubit is in state:

            |ψ⟩ = cos(θ/2)|0⟩  +  sin(θ/2)|1⟩

      Measuring this qubit gives |1⟩ with probability:

            P(|1⟩) = sin²(θ/2)

      This probability IS the quantum fitness score.
    """
    header("CIRCUIT A  ·  Single-Qubit RY Encoder")
    explain("""
    Each crop gets a dedicated 1-qubit circuit.
    A classical suitability score s ∈ [0,1] is converted to a rotation:

        θ = s × π  radians

    The qubit starts in |0⟩, is rotated by RY(θ), then measured.
    Higher score → larger θ → higher P(|1⟩).
    The probability P(|1⟩) = sin²(θ/2) is the quantum fitness value.
    """)

    # ── Draw circuit for the best-scoring crop ──────────────────────────
    best_crop = max(scores, key=scores.get)
    best_score = scores[best_crop]

    qc = _build_ry_circuit(best_score, label=f"RY — {best_crop}")
    fig_circuit = qc.draw(output="mpl", style="bw", fold=40)
    fig_circuit.suptitle(
        f"Circuit A: Single-Qubit RY  |  Crop = {best_crop}  |  Score = {best_score:.4f}  |  θ = {best_score * PI:.4f} rad",
        fontsize=11, fontweight="bold", y=1.02,
    )
    _save(fig_circuit, "circuit_A_ry_single.png")

    # ── Probability comparison across all crops ──────────────────────────
    print("\n  Simulating Circuit A for all 4 crops …")
    prob_ones: Dict[str, float] = {}
    for crop, score in scores.items():
        qc_c = _build_ry_circuit(score)
        counts = _run_circuit(qc_c)
        probs = _counts_to_probs(counts)
        p1 = probs.get("1", 0.0)
        prob_ones[crop] = p1
        theta = score * PI
        print(
            f"    {crop:8s}  score={score:.4f}  θ={theta:.4f}rad"
            f"  P(|1⟩) measured={p1:.4f}"
            f"  P(|1⟩) theoretical={math.sin(theta / 2)**2:.4f}"
        )

    fig_bar, ax = plt.subplots(figsize=(8, 4.5))
    crops_sorted = sorted(prob_ones, key=prob_ones.get, reverse=True)
    bars = ax.bar(
        crops_sorted,
        [prob_ones[c] for c in crops_sorted],
        color=[CROP_COLORS[c] for c in crops_sorted],
        edgecolor="white",
        linewidth=1.2,
        width=0.55,
    )
    # Theoretical overlay
    theo = [math.sin(scores[c] * PI / 2) ** 2 for c in crops_sorted]
    ax.scatter(crops_sorted, theo, color="black", zorder=5, s=60,
               label="Theoretical P(|1⟩)", marker="D")

    for bar, val in zip(bars, [prob_ones[c] for c in crops_sorted]):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.01,
                f"{val:.3f}", ha="center", va="bottom", fontsize=9, fontweight="bold")

    ax.set_ylim(0, 1.12)
    ax.set_ylabel("P(|1⟩) — Quantum Fitness Score", fontsize=10)
    ax.set_xlabel("Crop", fontsize=10)
    ax.set_title(
        "Circuit A: Measurement Probabilities vs Classical Scores\n"
        f"Farm: {DEMO_FARM['soil_type']} soil · {DEMO_FARM['rainfall_mm']}mm rain · "
        f"{DEMO_FARM['temperature_c']}°C · {SHOTS} shots",
        fontsize=10,
    )
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Annotate classical score inside bar
    for i, crop in enumerate(crops_sorted):
        ax.text(i, 0.03, f"Classical\n{scores[crop]:.3f}",
                ha="center", va="bottom", fontsize=7.5, color="white", fontweight="bold")

    _save(fig_bar, "circuit_A_ry_probabilities.png")

    # ── Bloch sphere for best crop ───────────────────────────────────────
    if _BLOCH_AVAILABLE:
        theta_best = best_score * PI
        bx = math.sin(theta_best)    # x component on Bloch sphere
        by = 0.0
        bz = math.cos(theta_best)    # z component
        bloch_fig = plot_bloch_vector(
            [bx, by, bz],
            title=f"Bloch Sphere  —  {best_crop}  (θ={theta_best:.3f} rad)",
        )
        _save(bloch_fig, "bloch_sphere_single_qubit.png")
    else:
        print("  ℹ  qiskit.visualization.plot_bloch_vector not available — skipping Bloch sphere.")


# ═══════════════════════════════════════════════════════════════════════════
# ─── CIRCUIT B: 2-Qubit Amplitude Encoding  (ibm_simulator_crop_optimizer) ─
# ═══════════════════════════════════════════════════════════════════════════

# Crop ↔ 2-bit state mapping (must match ibm_simulator_crop_optimizer.py)
_STATE_TO_CROP = {"00": "Rice", "01": "Wheat", "10": "Millet", "11": "Pulses"}
_CROP_TO_STATE = {v: k for k, v in _STATE_TO_CROP.items()}


def _scores_to_amplitudes(scores: Dict[str, float]) -> List[float]:
    """
    Convert 4 suitability scores into a valid 4-element state vector.

    Each score becomes an amplitude for the corresponding basis state:
        amplitude(crop) = sqrt(score)   after L2-normalisation

    L2-normalisation ensures Σ|αᵢ|² = 1  (Born rule requirement).
    """
    raw = [math.sqrt(max(0.0, scores[crop])) for crop in ["Rice", "Wheat", "Millet", "Pulses"]]
    norm = math.sqrt(sum(a ** 2 for a in raw)) or 1.0
    return [a / norm for a in raw]


def circuit_b_2qubit_amplitude(scores: Dict[str, float]) -> None:
    """
    ─────────────────────────────────────────────────────────────────────
    CIRCUIT B — 2-Qubit Amplitude Encoding
    ─────────────────────────────────────────────────────────────────────
    Used in: quantum/ibm_simulator_crop_optimizer.py

    QUBIT-TO-CROP MAPPING
    ─────────────────────
      Two qubits are used. Their combined basis states enumerate all
      4 crops:

          Qubit1 Qubit0 │ 2-bit state │ Crop
          ─────────────┼─────────────┼───────
             0      0   │     00      │ Rice
             0      1   │     01      │ Wheat
             1      0   │     10      │ Millet
             1      1   │     11      │ Pulses

      The 4 classical suitability scores are converted to amplitudes
      via  α_i = sqrt(score_i) / ‖α‖  and loaded with qc.initialize().

      The circuit then measures both qubits. The 2-bit outcome with the
      highest frequency is decoded back to the winning crop.
    """
    header("CIRCUIT B  ·  2-Qubit Amplitude Encoding")
    explain("""
    Two qubits → 4 basis states → 4 crop choices.

    QUBIT ENCODING TABLE
    ────────────────────
      |q1 q0⟩ = |00⟩  →  Rice
      |q1 q0⟩ = |01⟩  →  Wheat
      |q1 q0⟩ = |10⟩  →  Millet
      |q1 q0⟩ = |11⟩  →  Pulses

    AMPLITUDE ENCODING
    ──────────────────
      Each suitability score s_i is turned into a quantum amplitude:
          α_i = sqrt(s_i)   then L2-normalise so  Σ|α_i|² = 1.

      The circuit is initialised with qc.initialize([α₀, α₁, α₂, α₃]).
      After measurement, P(state_i) ≈ α_i² ≈ s_i / Σ s_j.
      The most-measured state gives the recommended crop.
    """)

    amplitudes = _scores_to_amplitudes(scores)
    print(f"\n  Amplitude encoding (after L2-norm):")
    for crop, amp in zip(["Rice", "Wheat", "Millet", "Pulses"], amplitudes):
        state = _CROP_TO_STATE[crop]
        print(f"    |{state}⟩  {crop:8s}  α={amp:.5f}  P={amp**2:.5f}  classical_score={scores[crop]:.4f}")

    # Build circuit
    qr = QuantumRegister(2, name="q")
    cr = ClassicalRegister(2, name="c")
    qc = QuantumCircuit(qr, cr, name="2-Qubit Amplitude Encoding")
    qc.initialize(amplitudes, [qr[0], qr[1]])
    qc.barrier(label="Amplitude encoded")
    qc.measure(qr, cr)

    # Draw
    fig_circ = qc.draw(output="mpl", style="bw", fold=60)
    fig_circ.suptitle(
        "Circuit B: 2-Qubit Amplitude Encoding\n"
        "|00⟩→Rice  |01⟩→Wheat  |10⟩→Millet  |11⟩→Pulses",
        fontsize=11, fontweight="bold", y=1.03,
    )
    _save(fig_circ, "circuit_B_2qubit_encoding.png")

    # Simulate
    print(f"\n  Simulating Circuit B with {SHOTS} shots …")
    counts = _run_circuit(qc)
    probs = _counts_to_probs(counts)
    print(f"  Raw counts : {counts}")

    # Map states → crops
    crop_probs = {_STATE_TO_CROP.get(state, state): p for state, p in probs.items()}
    recommended = max(crop_probs, key=crop_probs.get)
    print(f"\n  Measurement probabilities:")
    for state, p in sorted(probs.items()):
        crop = _STATE_TO_CROP.get(state, "?")
        bar = "█" * int(p * 40)
        marker = " ← RECOMMENDED" if crop == recommended else ""
        print(f"    |{state}⟩ {crop:8s}  {p:.4f}  {bar}{marker}")

    # Plot histogram
    fig_hist, ax = plt.subplots(figsize=(8, 4.5))
    states_sorted = ["00", "01", "10", "11"]
    crops_in_order = [_STATE_TO_CROP[s] for s in states_sorted]
    probs_in_order = [probs.get(s, 0.0) for s in states_sorted]

    bars = ax.bar(
        [f"|{s}⟩\n{_STATE_TO_CROP[s]}" for s in states_sorted],
        probs_in_order,
        color=[CROP_COLORS[c] for c in crops_in_order],
        edgecolor="white",
        linewidth=1.2,
        width=0.55,
    )

    # Theoretical amplitudes² overlay
    amp_sq = [a ** 2 for a in amplitudes]
    ax.scatter(range(4), amp_sq, color="black", zorder=5, s=60,
               label="Theoretical P (α²)", marker="D")

    for bar, val in zip(bars, probs_in_order):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.008,
                f"{val:.3f}", ha="center", va="bottom", fontsize=9, fontweight="bold")

    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Measurement Probability", fontsize=10)
    ax.set_xlabel("Basis State  |Qubit₁ Qubit₀⟩ → Crop", fontsize=10)
    ax.set_title(
        f"Circuit B: 2-Qubit Measurement Probabilities  ({SHOTS} shots)\n"
        f"Recommended: {recommended}  |  Farm: {DEMO_FARM['soil_type']} soil · {DEMO_FARM['rainfall_mm']}mm",
        fontsize=10,
    )
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Highlight winner
    winner_idx = ["00", "01", "10", "11"].index(_CROP_TO_STATE[recommended])
    bars[winner_idx].set_edgecolor("gold")
    bars[winner_idx].set_linewidth(3)
    ax.annotate("★ Winner", xy=(winner_idx, probs_in_order[winner_idx] + 0.04),
                ha="center", fontsize=9, color="goldenrod", fontweight="bold")

    _save(fig_hist, "circuit_B_2qubit_probs.png")


# ═══════════════════════════════════════════════════════════════════════════
# ─── CIRCUIT C: 4-Qubit Parallel RY  (educational extension) ──────────────
# ═══════════════════════════════════════════════════════════════════════════

def circuit_c_4qubit_parallel_ry(scores: Dict[str, float]) -> None:
    """
    ─────────────────────────────────────────────────────────────────────
    CIRCUIT C — 4-Qubit Parallel RY  (new educational circuit)
    ─────────────────────────────────────────────────────────────────────
    Concept: assign one dedicated qubit to each crop.

    QUBIT-TO-CROP TABLE
    ───────────────────
      Qubit 0  →  Rice
      Qubit 1  →  Wheat
      Qubit 2  →  Millet
      Qubit 3  →  Pulses

    Each qubit is rotated independently:
        θᵢ = scoreᵢ × π

    All 4 qubits are prepared in parallel, then measured simultaneously.
    The qubit that most often collapses to |1⟩ corresponds to the best crop.

    This circuit is MORE TRANSPARENT than Circuit B because qubit identity
    is preserved — you can see each crop's qubit directly on the diagram.
    """
    header("CIRCUIT C  ·  4-Qubit Parallel RY Encoder (Educational Extension)")
    explain("""
    One dedicated qubit per crop. All 4 are prepared in parallel.

    QUBIT ASSIGNMENT
    ────────────────
      q[0] = Rice    q[1] = Wheat    q[2] = Millet    q[3] = Pulses

    Each qubit is rotated by its own θ_i = score_i × π.
    After measurement:
        P(qubit_i = |1⟩) = sin²(θ_i / 2) ≈ quantum fitness of crop_i.

    The highest P(|1⟩) across the 4 qubits identifies the best crop.
    """)

    qr = QuantumRegister(4, name="crop")
    cr = ClassicalRegister(4, name="m")
    qc = QuantumCircuit(qr, cr, name="4-Qubit Parallel RY")

    crop_order = ["Rice", "Wheat", "Millet", "Pulses"]
    print(f"\n  Qubit assignment and rotation angles:")
    for i, crop in enumerate(crop_order):
        s = scores[crop]
        theta = s * PI
        qc.ry(theta, qr[i])
        print(f"    q[{i}] = {crop:8s}  score={s:.4f}  θ={theta:.4f} rad  "
              f"P(|1⟩)_theoretical={math.sin(theta/2)**2:.4f}")

    qc.barrier(label="All rotations applied")
    qc.measure(qr, cr)

    # Draw
    fig_circ = qc.draw(output="mpl", style="bw", fold=60)
    fig_circ.suptitle(
        "Circuit C: 4-Qubit Parallel RY\n"
        "q[0]=Rice  q[1]=Wheat  q[2]=Millet  q[3]=Pulses",
        fontsize=11, fontweight="bold", y=1.03,
    )
    _save(fig_circ, "circuit_C_4qubit_parallel.png")

    # Simulate
    print(f"\n  Simulating Circuit C with {SHOTS} shots …")
    counts = _run_circuit(qc)

    # Extract per-qubit P(1) from 4-bit count strings
    # Qiskit returns bits in little-endian order: string[-1] = q[0]
    total = sum(counts.values())
    qubit_ones = [0, 0, 0, 0]
    for bitstring, count in counts.items():
        # Pad to 4 bits
        bits = bitstring.zfill(4)
        for qi in range(4):
            # bits is big-endian: rightmost char = q[0]
            if bits[-(qi + 1)] == "1":
                qubit_ones[qi] += count

    qubit_p1 = [n / total for n in qubit_ones]

    print(f"\n  Per-qubit P(|1⟩):")
    recommended = crop_order[int(np.argmax(qubit_p1))]
    for i, crop in enumerate(crop_order):
        bar = "█" * int(qubit_p1[i] * 40)
        marker = " ← RECOMMENDED" if crop == recommended else ""
        print(f"    q[{i}] {crop:8s}  P(|1⟩)={qubit_p1[i]:.4f}  {bar}{marker}")

    # Plot
    fig_bar, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(
        crop_order,
        qubit_p1,
        color=[CROP_COLORS[c] for c in crop_order],
        edgecolor="white",
        linewidth=1.2,
        width=0.55,
    )

    theo = [math.sin(scores[c] * PI / 2) ** 2 for c in crop_order]
    ax.scatter(range(4), theo, color="black", zorder=5, s=60,
               label="Theoretical P(|1⟩)", marker="D")

    for bar, val in zip(bars, qubit_p1):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.01,
                f"{val:.3f}", ha="center", va="bottom", fontsize=9, fontweight="bold")

    ax.set_ylim(0, 1.12)
    ax.set_ylabel("P(qubit = |1⟩)  ·  Quantum Fitness", fontsize=10)
    ax.set_xlabel("Crop  (each has its own dedicated qubit)", fontsize=10)
    ax.set_title(
        f"Circuit C: 4-Qubit Parallel RY Probabilities  ({SHOTS} shots)\n"
        f"Recommended: {recommended}  |  Farm: {DEMO_FARM['soil_type']} soil · {DEMO_FARM['rainfall_mm']}mm · {DEMO_FARM['temperature_c']}°C",
        fontsize=10,
    )
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for i, crop in enumerate(crop_order):
        ax.text(i, 0.03, f"q[{i}]", ha="center", va="bottom",
                fontsize=8, color="white", fontweight="bold")

    winner_idx = crop_order.index(recommended)
    bars[winner_idx].set_edgecolor("gold")
    bars[winner_idx].set_linewidth(3)
    ax.annotate("★ Winner", xy=(winner_idx, qubit_p1[winner_idx] + 0.045),
                ha="center", fontsize=9, color="goldenrod", fontweight="bold")

    _save(fig_bar, "circuit_C_4qubit_probs.png")


# ═══════════════════════════════════════════════════════════════════════════
# ─── CIRCUIT COMPARISON SUMMARY CHART ─────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════════

def _comparison_summary(scores: Dict[str, float]) -> None:
    """Side-by-side comparison of classical scores vs quantum P(|1⟩) for each circuit."""
    header("SUMMARY  ·  Classical vs Quantum Scores")

    fig, axes = plt.subplots(1, 3, figsize=(15, 5), sharey=True)
    crop_list = ["Rice", "Wheat", "Millet", "Pulses"]
    classical = [scores[c] for c in crop_list]

    panels = [
        ("Circuit A\nSingle-Qubit RY", [math.sin(scores[c] * PI / 2) ** 2 for c in crop_list]),
        ("Circuit B\n2-Qubit Amplitude", [scores[c] / sum(scores.values()) for c in crop_list]),
        ("Circuit C\n4-Qubit Parallel", [math.sin(scores[c] * PI / 2) ** 2 for c in crop_list]),
    ]

    for ax, (title, q_probs) in zip(axes, panels):
        x = np.arange(len(crop_list))
        width = 0.38
        bars_c = ax.bar(x - width / 2, classical, width, label="Classical Score",
                        color=[CROP_COLORS[c] for c in crop_list], alpha=0.65, edgecolor="white")
        bars_q = ax.bar(x + width / 2, q_probs, width, label="Quantum P(|1⟩)",
                        color=[CROP_COLORS[c] for c in crop_list], alpha=1.0, edgecolor="white",
                        hatch="//")
        ax.set_xticks(x)
        ax.set_xticklabels(crop_list, fontsize=9)
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.set_ylim(0, 1.1)
        ax.grid(axis="y", alpha=0.3)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    axes[0].set_ylabel("Score / Probability", fontsize=10)
    legend_patches = [
        mpatches.Patch(facecolor="grey", alpha=0.65, label="Classical Score"),
        mpatches.Patch(facecolor="grey", hatch="//", label="Quantum P(|1⟩)"),
    ]
    fig.legend(handles=legend_patches, loc="upper right", fontsize=9)
    fig.suptitle(
        f"Quantum Circuit Comparison  —  Farm: {DEMO_FARM['soil_type']} · {DEMO_FARM['rainfall_mm']}mm · {DEMO_FARM['temperature_c']}°C",
        fontsize=12, fontweight="bold",
    )
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    _save(fig, "summary_comparison.png")


# ═══════════════════════════════════════════════════════════════════════════
# PRINT HELPERS
# ═══════════════════════════════════════════════════════════════════════════

def header(text: str) -> None:
    border = "═" * (len(text) + 4)
    print(f"\n{border}")
    print(f"  {text}")
    print(border)


def explain(text: str) -> None:
    for line in textwrap.dedent(text).strip().splitlines():
        print(f"  {line}")


# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

def main() -> None:
    _ensure_output_dir()

    print("""
╔══════════════════════════════════════════════════════════════════╗
║   QUANTUM CIRCUIT VISUALIZER — Crop Optimization Educational     ║
╚══════════════════════════════════════════════════════════════════╝

DEMO FARM PARAMETERS
────────────────────""")
    for k, v in DEMO_FARM.items():
        print(f"  {k:25s}: {v}")

    # ── Compute classical suitability scores ──────────────────────────────
    print("\nComputing classical suitability scores …")
    scores = _compute_all_scores(DEMO_FARM)
    print("\n  SUITABILITY SCORES (classical, 5-factor weighted)")
    print(f"  {'Crop':10s}  {'Score':>8s}  {'Visual'}")
    print(f"  {'─'*10}  {'─'*8}  {'─'*30}")
    for crop in CROPS:
        bar = "▓" * int(scores[crop] * 30)
        print(f"  {crop:10s}  {scores[crop]:>8.4f}  {bar}")

    # ── Run all three circuit visualizations ──────────────────────────────
    circuit_a_single_qubit_ry(scores)
    circuit_b_2qubit_amplitude(scores)
    circuit_c_4qubit_parallel_ry(scores)
    _comparison_summary(scores)

    # ── Final summary ─────────────────────────────────────────────────────
    header("VISUAL OUTPUT FILES")
    output_files = [
        ("circuit_A_ry_single.png",         "Circuit A — RY gate diagram (best-scoring crop)"),
        ("circuit_A_ry_probabilities.png",   "Circuit A — P(|1⟩) bar chart for all 4 crops"),
        ("bloch_sphere_single_qubit.png",    "Bloch sphere — qubit state after RY rotation"),
        ("circuit_B_2qubit_encoding.png",    "Circuit B — 2-qubit amplitude encoding diagram"),
        ("circuit_B_2qubit_probs.png",       "Circuit B — Measurement probability histogram"),
        ("circuit_C_4qubit_parallel.png",    "Circuit C — 4-qubit parallel RY diagram"),
        ("circuit_C_4qubit_probs.png",       "Circuit C — Per-qubit P(|1⟩) bar chart"),
        ("summary_comparison.png",           "Summary — Classical vs Quantum score comparison"),
    ]
    for fname, desc in output_files:
        fpath = os.path.join(OUTPUT_DIR, fname)
        exists = "✔" if os.path.exists(fpath) else "✗"
        print(f"  {exists}  {fname:42s} — {desc}")

    print(f"\n  All files saved to:  {OUTPUT_DIR}\n")


if __name__ == "__main__":
    main()

# ──────────────────────────────────────────────────────────────────────────────
#  QuantumShield – Quantum Computing Academy
#  Modules: Theory · Circuits · Algorithms · Cryptography · Playground
# ──────────────────────────────────────────────────────────────────────────────
import io
import sys
import random

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import matplotlib
matplotlib.use("Agg")          # headless backend before any pyplot import
import matplotlib.pyplot as plt
import streamlit as st
from qiskit import QuantumCircuit, Aer, execute

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="QuantumShield – Quantum Computing Academy",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.concept-box {
    background: linear-gradient(135deg, #0f0c29cc, #302b63cc);
    border-left: 4px solid #a78bfa;
    padding: 1.1rem 1.4rem;
    border-radius: 8px;
    margin-bottom: 0.9rem;
    color: #e2e8f0;
}
.formula-box {
    background: #0d1117;
    border: 1px solid #30363d;
    padding: 0.75rem 1rem;
    border-radius: 6px;
    font-family: 'Courier New', monospace;
    color: #58a6ff;
    margin: 0.5rem 0;
}
</style>
""", unsafe_allow_html=True)

# ── Shared helpers ────────────────────────────────────────────────────────────
def _draw_circuit(qc: QuantumCircuit):
    """Return a Matplotlib Figure of the circuit (Qiskit mpl style)."""
    fig = qc.draw(output="mpl")
    plt.tight_layout()
    return fig


def _simulate(qc: QuantumCircuit, shots: int = 1024) -> dict:
    """Run the circuit on the qasm_simulator and return the counts dict."""
    simulator = Aer.get_backend("qasm_simulator")
    result = execute(qc, simulator, shots=shots).result()
    return result.get_counts()


def _prob_chart(counts: dict, title: str = "Measurement Results"):
    """Plotly bar chart of measurement probabilities."""
    total = sum(counts.values())
    states = list(counts.keys())
    probs = [v / total for v in counts.values()]
    fig = px.bar(
        x=states, y=probs,
        labels={"x": "Basis State", "y": "Probability"},
        title=title,
        color=probs,
        color_continuous_scale="Viridis",
    )
    fig.update_layout(coloraxis_showscale=False, height=360)
    return fig


# ── Sidebar navigation ────────────────────────────────────────────────────────
st.sidebar.markdown("# ⚛️ QuantumShield")
st.sidebar.markdown("*Quantum Computing Academy*")
st.sidebar.divider()

page = st.sidebar.radio(
    "📌 Module",
    [
        "🏠 Home",
        "📚 1 · Quantum Theory",
        "⚡ 2 · Quantum Circuits",
        "🔬 3 · Quantum Algorithms",
        "🔐 4 · Quantum Cryptography",
        "🎮 5 · Quantum Playground",
    ],
)
st.sidebar.divider()
st.sidebar.caption("Powered by Qiskit + Streamlit")


# ══════════════════════════════════════════════════════════════════════════════
#  HOME
# ══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Home":
    st.markdown(
        "<h1 style='text-align:center'>⚛️ QuantumShield</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<h3 style='text-align:center;color:#a78bfa'>"
        "Quantum Computing Academy — Theory to Practice</h3>",
        unsafe_allow_html=True,
    )
    st.divider()

    c1, c2, c3 = st.columns(3)
    c1.info("📚 **Theory**\n\nLearn the mathematics & physics of quantum computing from first principles.")
    c2.success("⚡ **Circuits**\n\nBuild and simulate real quantum circuits inside your browser using Qiskit.")
    c3.warning("🔐 **Applications**\n\nExplore quantum algorithms and quantum-secure cryptography protocols.")

    st.divider()
    st.subheader("🗺️ Learning Path")

    modules = [
        ("Module 1 — Quantum Theory",      "Qubits · Superposition · Entanglement · Quantum Gates · Measurement"),
        ("Module 2 — Quantum Circuits",     "Single-qubit circuits · Bell states · Quantum Teleportation · GHZ State"),
        ("Module 3 — Quantum Algorithms",   "Deutsch-Jozsa · Bernstein-Vazirani · Grover's Search Algorithm"),
        ("Module 4 — Quantum Cryptography", "BB84 QKD Protocol · Quantum Key Generation · Eavesdropping Detection"),
        ("Module 5 — Quantum Playground",  "Free circuit builder · Qiskit code sandbox"),
    ]
    for title, desc in modules:
        st.markdown(
            f"<div class='concept-box'><strong>{title}</strong><br>"
            f"<span style='color:#94a3b8'>{desc}</span></div>",
            unsafe_allow_html=True,
        )

    st.divider()
    st.subheader("⚡ Quick Demo — Quantum Coin Flip")
    st.markdown(
        "A **Hadamard gate** puts a qubit into equal superposition of |0⟩ and |1⟩. "
        "Each measurement gives a truly random 0 or 1."
    )
    if st.button("Flip a Quantum Coin"):
        qc = QuantumCircuit(1, 1)
        qc.h(0)
        qc.measure(0, 0)
        counts = _simulate(qc, shots=512)
        ca, cb = st.columns(2)
        with ca:
            st.pyplot(_draw_circuit(qc))
        with cb:
            st.plotly_chart(_prob_chart(counts, "Quantum Coin — 512 flips"), use_container_width=True)
        st.success("Each result is physically random — not pseudo-random. Welcome to quantum computing!")


# ══════════════════════════════════════════════════════════════════════════════
#  MODULE 1 – QUANTUM THEORY
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📚 1 · Quantum Theory":
    st.title("📚 Module 1 — Quantum Theory")
    st.caption("From classical bits to qubits, superposition, entanglement, and quantum gates.")

    t1, t2, t3, t4, t5 = st.tabs([
        "🖥️ Classical vs Quantum",
        "🌀 Qubits & Superposition",
        "🔗 Entanglement",
        "🚪 Quantum Gates",
        "📏 Measurement",
    ])

    # ── Tab 1 ─────────────────────────────────────────────────────────────────
    with t1:
        st.subheader("Classical vs Quantum Computing")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### 💻 Classical Computer")
            st.markdown("""<div class='concept-box'>
• Uses <strong>bits</strong>: strictly 0 or 1<br>
• State is deterministic at all times<br>
• Operations can be irreversible<br>
• Parallelism via multiple processors<br>
• Runtime scales <em>polynomially</em> only for easy problems
</div>""", unsafe_allow_html=True)
        with c2:
            st.markdown("#### ⚛️ Quantum Computer")
            st.markdown("""<div class='concept-box'>
• Uses <strong>qubits</strong>: 0, 1, or <em>both simultaneously</em><br>
• State is probabilistic until measured<br>
• All operations are reversible (unitary)<br>
• Inherent quantum parallelism via superposition<br>
• Exponential speedup for <em>specific</em> problem classes
</div>""", unsafe_allow_html=True)

        st.subheader("🚀 Where Quantum Beats Classical")
        rows = [
            ("Factoring large numbers", "Exponential", "Polynomial — Shor's Algorithm", "🔐 Cryptography"),
            ("Unstructured search",     "O(N)",         "O(√N) — Grover's Algorithm",    "🔍 Search"),
            ("Quantum simulation",      "Exponential",  "Polynomial",                    "🧪 Chemistry / Physics"),
        ]
        for prob, cls, qnt, domain in rows:
            st.markdown(
                f"<div class='concept-box'><strong>{domain} · {prob}</strong><br>"
                f"🖥️ Classical: <span style='color:#f87171'>{cls}</span> &nbsp;|&nbsp; "
                f"⚛️ Quantum: <span style='color:#34d399'>{qnt}</span></div>",
                unsafe_allow_html=True,
            )

    # ── Tab 2 ─────────────────────────────────────────────────────────────────
    with t2:
        st.subheader("What Is a Qubit?")
        c1, c2 = st.columns([1.3, 1])
        with c1:
            st.markdown("""
A **qubit** is the fundamental unit of quantum information.
Unlike a bit (0 or 1), a qubit can exist in a **superposition** of both:
""")
            st.markdown("""<div class='formula-box'>
|ψ⟩ = α|0⟩ + β|1⟩<br><br>
α, β ∈ ℂ &nbsp;(complex amplitudes)<br>
Constraint: |α|² + |β|² = 1<br><br>
P(measure |0⟩) = |α|²<br>
P(measure |1⟩) = |β|²
</div>""", unsafe_allow_html=True)
        with c2:
            theta = st.slider("θ — polar angle", 0.0, float(np.pi), float(np.pi / 4), 0.01)
            phi   = st.slider("φ — azimuthal angle", 0.0, 2 * float(np.pi), 0.0, 0.01)
            a2 = np.cos(theta / 2) ** 2
            b2 = np.sin(theta / 2) ** 2
            st.metric("P(|0⟩) = |α|²", f"{a2:.3f}")
            st.metric("P(|1⟩) = |β|²", f"{b2:.3f}")

        st.divider()
        st.subheader("📐 Interactive Bloch Sphere")
        st.caption("Every single-qubit state maps to a point on the unit sphere.")

        u = np.linspace(0, 2 * np.pi, 60)
        v = np.linspace(0, np.pi, 60)
        xs = np.outer(np.cos(u), np.sin(v))
        ys = np.outer(np.sin(u), np.sin(v))
        zs = np.outer(np.ones_like(u), np.cos(v))
        xp = np.sin(theta) * np.cos(phi)
        yp = np.sin(theta) * np.sin(phi)
        zp = np.cos(theta)

        fig_b = go.Figure()
        fig_b.add_trace(go.Surface(x=xs, y=ys, z=zs, opacity=0.12,
                                   colorscale="Blues", showscale=False))
        for (ex, ey, ez), lbl, clr in [
            ([1, 0, 0], "X", "#f87171"), ([0, 1, 0], "Y", "#34d399"),
            ([0, 0, 1], "|0⟩", "#60a5fa"), ([0, 0, -1], "|1⟩", "#a78bfa"),
        ]:
            fig_b.add_trace(go.Scatter3d(x=[0, ex], y=[0, ey], z=[0, ez],
                                         mode="lines+text", text=["", lbl],
                                         textposition="top center",
                                         line=dict(color=clr, width=3)))
        fig_b.add_trace(go.Scatter3d(x=[0, xp], y=[0, yp], z=[0, zp],
                                     mode="lines+markers",
                                     line=dict(color="#fbbf24", width=5),
                                     marker=dict(size=[0, 10], color="#fbbf24"),
                                     name="|ψ⟩"))
        fig_b.update_layout(height=480, margin=dict(l=0, r=0, t=20, b=0),
                            scene=dict(xaxis_title="X", yaxis_title="Y", zaxis_title="Z"))
        st.plotly_chart(fig_b, use_container_width=True)

    # ── Tab 3 ─────────────────────────────────────────────────────────────────
    with t3:
        st.subheader("🔗 Quantum Entanglement")
        st.markdown("""
**Entanglement** is a correlation between qubits stronger than anything classically possible.
Measuring one qubit *instantly* determines the correlated outcome of the other — no matter
how far apart they are.
""")
        st.markdown("""<div class='concept-box'>
<strong>Bell States</strong> — the four maximally entangled 2-qubit states:<br><br>
<span style='color:#60a5fa'>|Φ⁺⟩ = (|00⟩ + |11⟩) / √2</span><br>
<span style='color:#34d399'>|Φ⁻⟩ = (|00⟩ − |11⟩) / √2</span><br>
<span style='color:#f87171'>|Ψ⁺⟩ = (|01⟩ + |10⟩) / √2</span><br>
<span style='color:#a78bfa'>|Ψ⁻⟩ = (|01⟩ − |10⟩) / √2</span>
</div>""", unsafe_allow_html=True)

        st.subheader("🧪 Live Bell-State Demo")
        bell = st.selectbox("Bell state:", ["Φ⁺ (|00⟩+|11⟩)", "Φ⁻ (|00⟩−|11⟩)",
                                            "Ψ⁺ (|01⟩+|10⟩)", "Ψ⁻ (|01⟩−|10⟩)"])
        shots_b = st.slider("Shots", 128, 2048, 1024, key="bell_shots")
        if st.button("Run Bell-State Circuit"):
            qc = QuantumCircuit(2, 2)
            qc.h(0)
            if "Φ⁻" in bell or "Ψ⁻" in bell:
                qc.z(0)
            if "Ψ" in bell:
                qc.x(1)
            qc.cx(0, 1)
            qc.measure([0, 1], [0, 1])
            counts = _simulate(qc, shots_b)
            ca, cb = st.columns(2)
            with ca:
                st.pyplot(_draw_circuit(qc))
            with cb:
                st.plotly_chart(_prob_chart(counts, f"Bell State {bell}"), use_container_width=True)
            st.info("Only correlated outcomes appear — the qubits are **entangled**!")

    # ── Tab 4 ─────────────────────────────────────────────────────────────────
    with t4:
        st.subheader("🚪 Quantum Gates")
        st.markdown(
            "Quantum gates are **reversible** (unitary) linear transformations on qubit states. "
            "They are the quantum analogue of classical logic gates."
        )
        gates_info = {
            "Hadamard (H)":  {"matrix": "1/√2 · [[1, 1], [1, −1]]",
                              "effect": "Creates equal superposition: H|0⟩ = (|0⟩+|1⟩)/√2",
                              "use":    "Foundation of nearly every quantum algorithm"},
            "Pauli-X (NOT)": {"matrix": "[[0, 1], [1, 0]]",
                              "effect": "Bit flip: X|0⟩=|1⟩, X|1⟩=|0⟩",
                              "use":    "Quantum NOT gate, qubit initialization"},
            "Pauli-Z":       {"matrix": "[[1, 0], [0, −1]]",
                              "effect": "Phase flip: Z|1⟩ = −|1⟩",
                              "use":    "Phase kickback, error correction"},
            "Pauli-Y":       {"matrix": "[[0, −i], [i, 0]]",
                              "effect": "Combined bit+phase flip",
                              "use":    "Error channels, operator algebra"},
            "CNOT (CX)":     {"matrix": "2-qubit: flips target iff control=|1⟩",
                              "effect": "CX(control, target)",
                              "use":    "Entanglement, Bell states, classical XOR"},
            "T Gate (π/8)":  {"matrix": "[[1, 0], [0, e^(iπ/4)]]",
                              "effect": "π/4 phase rotation on |1⟩",
                              "use":    "Universal gate sets"},
            "S Gate":        {"matrix": "[[1, 0], [0, i]]",
                              "effect": "π/2 phase rotation on |1⟩",
                              "use":    "QFT, phase estimation"},
        }
        sel = st.selectbox("Select a gate to explore:", list(gates_info.keys()))
        g = gates_info[sel]
        st.markdown(
            f"<div class='concept-box'><strong>{sel}</strong><br><br>"
            f"📐 <strong>Matrix:</strong> <div class='formula-box'>{g['matrix']}</div>"
            f"✨ <strong>Effect:</strong> {g['effect']}<br>"
            f"🔧 <strong>Use:</strong> {g['use']}</div>",
            unsafe_allow_html=True,
        )

        st.subheader("🧪 Interactive Single-Gate Demo")
        demo_gate = st.selectbox("Gate to apply on |0⟩:", ["H", "X", "Y", "Z", "S", "T"], key="gate_demo")
        if st.button("Simulate Gate on |0⟩"):
            qc = QuantumCircuit(1, 1)
            getattr(qc, demo_gate.lower())(0)
            qc.measure(0, 0)
            counts = _simulate(qc, 1024)
            ca, cb = st.columns(2)
            with ca:
                st.pyplot(_draw_circuit(qc))
            with cb:
                st.plotly_chart(_prob_chart(counts, f"{demo_gate}|0⟩ measurement"), use_container_width=True)

    # ── Tab 5 ─────────────────────────────────────────────────────────────────
    with t5:
        st.subheader("📏 Quantum Measurement")
        st.markdown("""
- **Collapses** superposition to a definite classical value  
- Outcome is **probabilistic** (governed by the Born rule)  
- **Destructive**: the original quantum state is irretrievably lost  
- Cannot be cloned (no-cloning theorem)
""")
        st.markdown("""<div class='concept-box'>
<strong>Born Rule</strong><br>
<div class='formula-box'>P(|0⟩) = |α|² &nbsp;&nbsp; P(|1⟩) = |β|²</div>
The probability equals the <strong>square of the absolute amplitude</strong>.
</div>""", unsafe_allow_html=True)

        st.subheader("📊 Measurement Statistics Demo")
        angle  = st.slider("RY rotation angle θ (radians)", 0.0, float(np.pi), float(np.pi / 3), 0.05)
        shots_m = st.slider("Shots", 100, 5000, 1000, key="meas_shots")
        if st.button("Run Measurement Demo"):
            qc = QuantumCircuit(1, 1)
            qc.ry(2 * angle, 0)
            qc.measure(0, 0)
            counts = _simulate(qc, shots_m)
            total = sum(counts.values())
            p0m = counts.get("0", 0) / total
            p1m = counts.get("1", 0) / total
            p0t = np.cos(angle) ** 2
            p1t = np.sin(angle) ** 2
            ca, cb = st.columns(2)
            with ca:
                st.pyplot(_draw_circuit(qc))
                st.metric("Measured P(|0⟩)", f"{p0m:.3f}", delta=f"theory {p0t:.3f}")
                st.metric("Measured P(|1⟩)", f"{p1m:.3f}", delta=f"theory {p1t:.3f}")
            with cb:
                fig = go.Figure(data=[
                    go.Bar(name="Measured",    x=["|0⟩","|1⟩"], y=[p0m, p1m], marker_color=["#60a5fa","#f87171"]),
                    go.Bar(name="Theoretical", x=["|0⟩","|1⟩"], y=[p0t, p1t], marker_color=["#93c5fd","#fca5a5"]),
                ])
                fig.update_layout(barmode="group", title="Measured vs Theory", height=360)
                st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  MODULE 2 – QUANTUM CIRCUITS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "⚡ 2 · Quantum Circuits":
    st.title("⚡ Module 2 — Quantum Circuits (Practical Lab)")
    st.caption("Build and simulate real quantum circuits step by step.")

    t1, t2, t3, t4 = st.tabs([
        "🔰 First Circuit",
        "🔔 Bell State",
        "📡 Teleportation",
        "🌀 GHZ State",
    ])

    # ── First circuit ─────────────────────────────────────────────────────────
    with t1:
        st.subheader("🔰 Your First Quantum Circuit")
        st.markdown("""
Every circuit starts with all qubits in **|0⟩**.
Pick a gate for each qubit, hit **Simulate**, and see what happens.
""")
        n_q = st.slider("Number of qubits", 1, 4, 1)
        gate_opts = ["(none)", "H", "X", "Y", "Z", "S", "T"]
        cols = st.columns(n_q)
        gates_to_apply = []
        for i, col in enumerate(cols):
            g = col.selectbox(f"Qubit {i}", gate_opts, key=f"fq_g{i}")
            gates_to_apply.append((i, g))

        if st.button("Build & Simulate"):
            qc = QuantumCircuit(n_q, n_q)
            for qi, gate in gates_to_apply:
                if gate != "(none)":
                    getattr(qc, gate.lower())(qi)
            qc.measure(list(range(n_q)), list(range(n_q)))
            counts = _simulate(qc, 1024)
            ca, cb = st.columns(2)
            with ca:
                st.subheader("Circuit Diagram")
                st.pyplot(_draw_circuit(qc))
            with cb:
                st.subheader("Results")
                st.plotly_chart(_prob_chart(counts), use_container_width=True)
            with st.expander("OpenQASM 2.0 code"):
                try:
                    st.code(qc.qasm(), language="qasm")
                except Exception:
                    st.code(str(qc.draw()), language="text")

    # ── Bell state ────────────────────────────────────────────────────────────
    with t2:
        st.subheader("🔔 Building a Bell State")
        st.markdown("""
**Steps to create |Φ⁺⟩:**
1. Initialize both qubits: |00⟩  
2. Apply **H** to qubit 0 → (|0⟩+|1⟩)/√2 ⊗ |0⟩  
3. Apply **CNOT** with qubit 0 as control → **(|00⟩+|11⟩)/√2**
""")
        if st.button("Create & Simulate Bell State"):
            qc = QuantumCircuit(2, 2)
            qc.h(0)
            qc.cx(0, 1)
            qc.measure([0, 1], [0, 1])
            counts = _simulate(qc, 2048)
            ca, cb = st.columns(2)
            with ca:
                st.pyplot(_draw_circuit(qc))
            with cb:
                st.plotly_chart(_prob_chart(counts, "Bell State |Φ⁺⟩"), use_container_width=True)
            st.success("Only |00⟩ and |11⟩ appear — the qubits are maximally entangled!")

    # ── Teleportation ─────────────────────────────────────────────────────────
    with t3:
        st.subheader("📡 Quantum Teleportation Protocol")
        st.markdown("""
Transfers an **unknown qubit state** from Alice to Bob using an entangled pair and 2 classical bits.
No physical qubit travels — only measurement results are communicated classically.

**Protocol overview (3 qubits):**
| Qubit | Owner | Role |
|-------|-------|------|
| q0 | Alice | State to teleport |
| q1 | Alice | Her half of Bell pair |
| q2 | Bob   | His half of Bell pair |
""")
        state_choice = st.selectbox("State to teleport:", ["|0⟩", "|1⟩", "|+⟩ (superposition)", "|−⟩"])
        if st.button("Run Teleportation Circuit"):
            qc = QuantumCircuit(3, 3)
            if state_choice == "|1⟩":
                qc.x(0)
            elif state_choice == "|+⟩ (superposition)":
                qc.h(0)
            elif state_choice == "|−⟩":
                qc.h(0); qc.z(0)
            qc.barrier()
            qc.h(1); qc.cx(1, 2)           # Bell pair
            qc.barrier()
            qc.cx(0, 1); qc.h(0)           # Alice's ops
            qc.barrier()
            qc.measure(0, 0); qc.measure(1, 1)
            qc.cx(1, 2); qc.cz(0, 2)       # Bob's corrections
            qc.measure(2, 2)
            counts = _simulate(qc, 1024)
            ca, cb = st.columns([1.6, 1])
            with ca:
                st.pyplot(_draw_circuit(qc))
            with cb:
                st.plotly_chart(_prob_chart(counts, "Teleportation Output"), use_container_width=True)
                st.info("Bit 2 (Bob's qubit) reflects the teleported state.")

    # ── GHZ state ────────────────────────────────────────────────────────────
    with t4:
        st.subheader("🌀 GHZ State — Multi-Qubit Entanglement")
        st.markdown("""
The **Greenberger–Horne–Zeilinger state** extends Bell entanglement to *n* qubits:

**|GHZ_n⟩ = (|00…0⟩ + |11…1⟩) / √2**

All qubits share a single quantum state — measuring any one instantly determines all others.
""")
        n_ghz = st.slider("Number of qubits", 2, 8, 3)
        if st.button("Generate GHZ State"):
            qc = QuantumCircuit(n_ghz, n_ghz)
            qc.h(0)
            for i in range(1, n_ghz):
                qc.cx(0, i)
            qc.measure(list(range(n_ghz)), list(range(n_ghz)))
            counts = _simulate(qc, 2048)
            ca, cb = st.columns(2)
            with ca:
                st.pyplot(_draw_circuit(qc))
            with cb:
                st.plotly_chart(_prob_chart(counts, f"{n_ghz}-qubit GHZ State"), use_container_width=True)
            st.success(
                f"Only |{'0'*n_ghz}⟩ and |{'1'*n_ghz}⟩ appear — "
                f"{n_ghz} qubits are maximally entangled!"
            )


# ══════════════════════════════════════════════════════════════════════════════
#  MODULE 3 – QUANTUM ALGORITHMS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔬 3 · Quantum Algorithms":
    st.title("🔬 Module 3 — Quantum Algorithms")
    st.caption("Hands-on implementations of foundational quantum algorithms with live simulation.")

    t1, t2, t3 = st.tabs(["🎲 Deutsch-Jozsa", "🔎 Bernstein-Vazirani", "🔍 Grover's Search"])

    # ── Deutsch-Jozsa ─────────────────────────────────────────────────────────
    with t1:
        st.subheader("🎲 Deutsch-Jozsa Algorithm")
        st.markdown("""
**Problem:** Given black-box function *f*:{0,1}ⁿ→{0,1}, decide in **one quantum query**
whether *f* is **constant** (all-0 or all-1) or **balanced** (half 0, half 1).

| Approach | Queries needed |
|----------|---------------|
| Classical (worst case) | 2ⁿ⁻¹ + 1 |
| **Quantum (Deutsch-Jozsa)** | **1** |
""")
        n_dj = st.slider("Input size n", 1, 4, 2, key="dj_n")
        oracle = st.radio("Oracle type:", ["Constant-0", "Constant-1", "Balanced"], horizontal=True)
        if st.button("Run Deutsch-Jozsa"):
            qc = QuantumCircuit(n_dj + 1, n_dj)
            qc.x(n_dj)
            qc.h(range(n_dj + 1))
            qc.barrier()
            if oracle == "Constant-1":
                qc.x(n_dj)
            elif oracle == "Balanced":
                for i in range(n_dj):
                    qc.cx(i, n_dj)
            qc.barrier()
            qc.h(range(n_dj))
            qc.measure(range(n_dj), range(n_dj))
            counts = _simulate(qc, 1024)
            ca, cb = st.columns(2)
            with ca:
                st.pyplot(_draw_circuit(qc))
            with cb:
                st.plotly_chart(_prob_chart(counts, "Deutsch-Jozsa Result"), use_container_width=True)
            all_zero = "0" * n_dj
            if all_zero in counts and len(counts) == 1:
                st.success(f"✅ **CONSTANT** — all measurements gave |{'0'*n_dj}⟩")
            else:
                st.error("✅ **BALANCED** — non-zero basis states observed")

    # ── Bernstein-Vazirani ────────────────────────────────────────────────────
    with t2:
        st.subheader("🔎 Bernstein-Vazirani Algorithm")
        st.markdown("""
**Problem:** Oracle computes *f(x)* = **s·x** (mod 2) for hidden string **s**.
Find **s** with as few queries as possible.

| Approach | Queries |
|----------|---------|
| Classical | n (one per bit) |
| **Quantum (B-V)** | **1** |
""")
        bv_n = st.slider("Bits in secret string", 2, 6, 3, key="bv_n")
        secret = st.text_input(f"Secret string ({bv_n} bits — 0s and 1s):",
                               value="1" * bv_n, max_chars=bv_n)
        secret = (secret[:bv_n] + "0" * bv_n)[:bv_n]
        if st.button("Run Bernstein-Vazirani"):
            if not all(c in "01" for c in secret):
                st.error("Secret must contain only 0s and 1s.")
            else:
                qc = QuantumCircuit(bv_n + 1, bv_n)
                qc.x(bv_n)
                qc.h(range(bv_n + 1))
                qc.barrier()
                for i, bit in enumerate(reversed(secret)):
                    if bit == "1":
                        qc.cx(i, bv_n)
                qc.barrier()
                qc.h(range(bv_n))
                qc.measure(range(bv_n), range(bv_n))
                counts = _simulate(qc, 1024)
                ca, cb = st.columns(2)
                with ca:
                    st.pyplot(_draw_circuit(qc))
                with cb:
                    st.plotly_chart(_prob_chart(counts, "B-V Result"), use_container_width=True)
                recovered = max(counts, key=counts.get)[::-1]
                st.success(f"🎯 Recovered secret: **{recovered}** (input was: {secret})")

    # ── Grover's search ───────────────────────────────────────────────────────
    with t3:
        st.subheader("🔍 Grover's Search Algorithm")
        st.markdown("""
**Problem:** Search an unordered database of **N = 2ⁿ** items for a marked element.

| Approach | Queries |
|----------|---------|
| Classical (average) | N/2 |
| **Quantum (Grover)** | **O(√N)** |

Grover's algorithm uses **amplitude amplification** — each iteration boosts the
probability of the target state while suppressing all others.
""")
        grover_n = st.slider("Qubits n  (database size = 2ⁿ)", 1, 4, 2, key="grover_n")
        max_tgt  = 2 ** grover_n - 1
        target   = st.slider(f"Target item (0 – {max_tgt})", 0, max_tgt, 1)
        tbin     = format(target, f"0{grover_n}b")

        if st.button("Run Grover's Search"):
            # ── Oracle sub-circuit ──────────────────────────────────────────
            oracle_qc = QuantumCircuit(grover_n)
            for i, bit in enumerate(reversed(tbin)):
                if bit == "0":
                    oracle_qc.x(i)
            if grover_n == 1:
                oracle_qc.z(0)
            elif grover_n == 2:
                oracle_qc.h(1); oracle_qc.cx(0, 1); oracle_qc.h(1)
            else:
                oracle_qc.h(grover_n - 1)
                oracle_qc.mcx(list(range(grover_n - 1)), grover_n - 1)
                oracle_qc.h(grover_n - 1)
            for i, bit in enumerate(reversed(tbin)):
                if bit == "0":
                    oracle_qc.x(i)
            oracle_gate = oracle_qc.to_gate(label="Oracle")

            # ── Diffusion operator ──────────────────────────────────────────
            def diffusion(n):
                dqc = QuantumCircuit(n)
                dqc.h(range(n)); dqc.x(range(n))
                if n == 1:
                    dqc.z(0)
                elif n == 2:
                    dqc.h(1); dqc.cx(0, 1); dqc.h(1)
                else:
                    dqc.h(n - 1)
                    dqc.mcx(list(range(n - 1)), n - 1)
                    dqc.h(n - 1)
                dqc.x(range(n)); dqc.h(range(n))
                return dqc.to_gate(label="Diffusion")

            n_iter = max(1, round(np.pi / 4 * np.sqrt(2 ** grover_n)))
            full_qc = QuantumCircuit(grover_n, grover_n)
            full_qc.h(range(grover_n))
            full_qc.barrier()
            for _ in range(n_iter):
                full_qc.append(oracle_gate, range(grover_n))
                full_qc.append(diffusion(grover_n), range(grover_n))
                full_qc.barrier()
            full_qc.measure(range(grover_n), range(grover_n))

            counts = _simulate(full_qc, 2048)
            ca, cb = st.columns(2)
            with ca:
                st.pyplot(_draw_circuit(full_qc))
            with cb:
                st.plotly_chart(_prob_chart(counts, f"Grover — target |{tbin}⟩"), use_container_width=True)

            top = max(counts, key=counts.get)
            if int(top, 2) == target:
                st.success(f"🎯 Found **{target}** (|{tbin}⟩) after {n_iter} Grover iteration(s)!")
            else:
                st.warning(f"Top result: |{top}⟩ = {int(top,2)}. Try more shots or a larger n.")


# ══════════════════════════════════════════════════════════════════════════════
#  MODULE 4 – QUANTUM CRYPTOGRAPHY
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔐 4 · Quantum Cryptography":
    st.title("🔐 Module 4 — Quantum Cryptography")
    st.caption("BB84 Quantum Key Distribution and quantum-random key generation.")

    t1, t2 = st.tabs(["🛡️ BB84 QKD Protocol", "🔑 Quantum Key Generator"])

    # ── BB84 ─────────────────────────────────────────────────────────────────
    with t1:
        st.subheader("🛡️ BB84 — Quantum Key Distribution")
        st.markdown("""
**BB84** (Bennett & Brassard, 1984) lets Alice and Bob create a **provably secure** shared key.
Any eavesdropping by Eve disturbs the quantum states and is detectable.

**Encoding:**
| Bit | Basis + (rectilinear) | Basis × (diagonal) |
|-----|----------------------|---------------------|
| 0   | \\|0⟩                | \\|+⟩ = (\\|0⟩+\\|1⟩)/√2 |
| 1   | \\|1⟩                | \\|−⟩ = (\\|0⟩−\\|1⟩)/√2 |
""")
        n_bb84   = st.slider("Qubit count", 8, 128, 32, key="bb84_n")
        eavesdrop = st.checkbox("Simulate eavesdropper (Eve) 🕵️")
        if st.button("Run BB84 Protocol"):
            alice_bits  = [random.randint(0, 1) for _ in range(n_bb84)]
            alice_bases = [random.randint(0, 1) for _ in range(n_bb84)]
            eve_bases   = [random.randint(0, 1) for _ in range(n_bb84)] if eavesdrop else None
            bob_bases   = [random.randint(0, 1) for _ in range(n_bb84)]

            bob_results = []
            for i in range(n_bb84):
                transmitted = alice_bits[i]
                if eavesdrop and eve_bases[i] != alice_bases[i]:
                    transmitted = random.randint(0, 1)
                bob_results.append(transmitted if bob_bases[i] == alice_bases[i]
                                   else random.randint(0, 1))

            alice_sifted = [alice_bits[i]  for i in range(n_bb84) if alice_bases[i] == bob_bases[i]]
            bob_sifted   = [bob_results[i] for i in range(n_bb84) if alice_bases[i] == bob_bases[i]]

            check = max(1, len(alice_sifted) // 3)
            err   = sum(a != b for a, b in zip(alice_sifted[:check], bob_sifted[:check]))
            err_rate = err / check
            final_key = alice_sifted[check:]

            c1, c2 = st.columns(2)
            c1.metric("Qubits sent",       n_bb84)
            c1.metric("Sifted key length", len(alice_sifted))
            c1.metric("Final key length",  len(final_key))
            c2.metric("Error rate",   f"{err_rate:.1%}",
                      delta="⚠️ Eavesdropping likely" if err_rate > 0.1 else "✅ Channel secure")
            c2.metric("Key efficiency", f"{len(final_key)/n_bb84:.1%}")

            if final_key:
                key_str = "".join(map(str, final_key))
                st.subheader("🔑 Shared Secret Key")
                st.code(" ".join(key_str[i:i+8] for i in range(0, len(key_str), 8)))
                st.caption(f"Hex: {hex(int(key_str,2))[2:].upper()}")

            if eavesdrop and err_rate > 0.1:
                st.error("⚠️ High error rate — Eve detected! Discard key and retry.")
            elif not eavesdrop:
                st.success("✅ Key exchange successful — no eavesdropping detected.")
            else:
                st.warning("Eve was present but error rate is low (lucky basis alignment). Use more qubits.")

            with st.expander("📊 Basis comparison table"):
                bsym = {0: "+", 1: "×"}
                df = pd.DataFrame({
                    "Qubit #":       range(1, n_bb84 + 1),
                    "Alice bit":     alice_bits,
                    "Alice basis":   [bsym[b] for b in alice_bases],
                    "Bob basis":     [bsym[b] for b in bob_bases],
                    "Bases match":   ["✅" if a == b else "❌" for a, b in zip(alice_bases, bob_bases)],
                    "Bob result":    bob_results,
                })
                st.dataframe(df, use_container_width=True)

    # ── Quantum key generator ─────────────────────────────────────────────────
    with t2:
        st.subheader("🔑 Quantum Random Key Generator")
        st.markdown("""
Generate cryptographic-quality random keys using **quantum superposition**.
Unlike PRNG algorithms, quantum randomness is fundamentally unpredictable and
grounded in the laws of physics.
""")
        num_bits = st.slider("Key length (bits)", 8, 256, 64)
        if st.button("Generate Quantum Key"):
            qc = QuantumCircuit(1, 1)
            qc.h(0)
            qc.measure(0, 0)
            simulator = Aer.get_backend("qasm_simulator")
            key_bits = []
            for _ in range(num_bits):
                r = execute(qc, simulator, shots=1).result()
                key_bits.append(list(r.get_counts().keys())[0])
            key_str = "".join(key_bits)
            key_hex = hex(int(key_str, 2))[2:].upper().zfill(num_bits // 4)

            ca, cb = st.columns(2)
            with ca:
                st.subheader("Binary")
                st.code(" ".join(key_str[i:i+8] for i in range(0, len(key_str), 8)))
            with cb:
                st.subheader("Hexadecimal")
                st.code(" ".join(key_hex[i:i+4] for i in range(0, len(key_hex), 4)))

            ones  = key_str.count("1")
            zeros = key_str.count("0")
            fig_p = px.pie(values=[zeros, ones], names=["0 bits", "1 bits"],
                           title="Key Bit Distribution",
                           color_discrete_sequence=["#60a5fa", "#f87171"])
            st.plotly_chart(fig_p, use_container_width=True)
            st.caption(f"Entropy: {(-zeros/num_bits*np.log2(zeros/num_bits+1e-9) - ones/num_bits*np.log2(ones/num_bits+1e-9)):.4f} bits/bit")


# ══════════════════════════════════════════════════════════════════════════════
#  MODULE 5 – QUANTUM PLAYGROUND
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🎮 5 · Quantum Playground":
    st.title("🎮 Module 5 — Quantum Playground")
    st.caption("Build and run your own circuits freely, or write Qiskit code directly.")

    t1, t2 = st.tabs(["🏗️ Circuit Builder", "💻 Code Sandbox"])

    # ── Circuit builder ───────────────────────────────────────────────────────
    with t1:
        st.subheader("🏗️ Drag-and-Drop Circuit Builder")
        n_play  = st.slider("Qubits", 1, 5, 2, key="play_n")
        n_shots = st.slider("Shots",  256, 4096, 1024, key="play_shots")
        st.divider()

        if "circuit_ops" not in st.session_state:
            st.session_state.circuit_ops = []

        ca, cb, cc = st.columns(3)
        gate_sel  = ca.selectbox("Gate", ["H","X","Y","Z","S","T","CX","CZ","SWAP"], key="pg_gate")
        tgt_qubit = cb.number_input("Target qubit", 0, n_play - 1, 0, key="pg_tgt")
        ctrl_qubit = None
        if gate_sel in ["CX", "CZ", "SWAP"]:
            ctrl_qubit = cc.number_input("Control qubit", 0, n_play - 1,
                                          min(1, n_play - 1), key="pg_ctrl")

        cx, cy = st.columns(2)
        if cx.button("➕ Add Gate"):
            st.session_state.circuit_ops.append((gate_sel, int(tgt_qubit), ctrl_qubit))
            st.rerun()
        if cy.button("🗑️ Clear All"):
            st.session_state.circuit_ops = []
            st.rerun()

        if st.session_state.circuit_ops:
            st.markdown("**Queued gates:**")
            for idx, (g, q, c) in enumerate(st.session_state.circuit_ops):
                label = f"{idx+1}. `{g}` on qubit {q}" + (f" (ctrl: {c})" if c is not None else "")
                st.markdown(label)

        if st.button("▶️ Run Circuit", type="primary"):
            qc = QuantumCircuit(n_play, n_play)
            for (g, q, c) in st.session_state.circuit_ops:
                try:
                    if   g == "H":    qc.h(q)
                    elif g == "X":    qc.x(q)
                    elif g == "Y":    qc.y(q)
                    elif g == "Z":    qc.z(q)
                    elif g == "S":    qc.s(q)
                    elif g == "T":    qc.t(q)
                    elif g == "CX":   qc.cx(c, q)
                    elif g == "CZ":   qc.cz(c, q)
                    elif g == "SWAP": qc.swap(c, q)
                except Exception as err:
                    st.error(f"Gate error: {err}")
                    st.stop()
            qc.measure(range(n_play), range(n_play))
            counts = _simulate(qc, n_shots)
            cda, cdb = st.columns(2)
            with cda:
                st.pyplot(_draw_circuit(qc))
            with cdb:
                st.plotly_chart(_prob_chart(counts), use_container_width=True)
            with st.expander("OpenQASM 2.0 code"):
                try:
                    st.code(qc.qasm(), language="qasm")
                except Exception:
                    st.code(str(qc.draw()), language="text")

    # ── Code sandbox ─────────────────────────────────────────────────────────
    with t2:
        st.subheader("💻 Qiskit Code Sandbox")
        st.info("Write any Qiskit code below and click **Run**. "
                "The available namespace includes `QuantumCircuit`, `Aer`, `execute`, `np`, and `random`.")

        default_code = (
            "from qiskit import QuantumCircuit, Aer, execute\n\n"
            "# Create a 2-qubit Bell state circuit\n"
            "qc = QuantumCircuit(2, 2)\n"
            "qc.h(0)\n"
            "qc.cx(0, 1)\n"
            "qc.measure([0, 1], [0, 1])\n\n"
            "# Simulate\n"
            "simulator = Aer.get_backend('qasm_simulator')\n"
            "result = execute(qc, simulator, shots=1024).result()\n"
            "counts = result.get_counts()\n\n"
            "print('Counts:', counts)\n"
            "print(qc.draw())\n"
        )
        user_code = st.text_area("Python / Qiskit code:", value=default_code, height=340)

        if st.button("▶️ Run Code", type="primary"):
            sandbox_ns = {
                "__builtins__": {
                    "print": print, "range": range, "len": len, "list": list,
                    "dict": dict, "int": int, "float": float, "str": str,
                    "bool": bool, "abs": abs, "round": round, "sum": sum,
                    "min": min, "max": max, "enumerate": enumerate, "zip": zip,
                    "map": map, "filter": filter, "sorted": sorted,
                    "True": True, "False": False, "None": None,
                },
                "QuantumCircuit": QuantumCircuit,
                "Aer": Aer,
                "execute": execute,
                "np": np,
                "random": random,
            }
            buf = io.StringIO()
            old_stdout = sys.stdout
            sys.stdout = buf
            try:
                exec(user_code, sandbox_ns)   # noqa: S102 — local educational sandbox
                sys.stdout = old_stdout
                output = buf.getvalue()
                st.subheader("Output")
                st.code(output or "(no output)", language="text")
            except Exception as err:
                sys.stdout = old_stdout
                st.error(f"Error: {err}")
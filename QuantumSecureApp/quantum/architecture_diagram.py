"""
===========================================================================
System Architecture Diagram — Quantum Rural Resource Optimizer
===========================================================================

Generates a publication-quality architecture diagram saved to:
    quantum/visualizer_output/system_architecture.png

Run:
    .\.venv\Scripts\python.exe quantum/architecture_diagram.py
"""

from __future__ import annotations

import os
import sys

_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.patheffects as pe
import numpy as np

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "visualizer_output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Colour palette ──────────────────────────────────────────────────────────
C = {
    "bg":           "#0F1923",   # canvas background
    "lane_farmer":  "#0D2137",   # farmer lane tint
    "lane_ui":      "#0B2A1A",   # frontend lane
    "lane_backend": "#1A1A0D",   # backend lane
    "lane_quantum": "#1A0D2A",   # quantum lane
    "lane_ibm":     "#0D1A2A",   # IBM cloud lane
    "lane_data":    "#1A1A1A",   # data lane
    "farmer":       "#4FC3F7",   # actor blue
    "ui_box":       "#2E7D32",   # green — frontend
    "backend_box":  "#E65100",   # orange — backend
    "service_box":  "#BF360C",   # darker orange — services
    "quantum_box":  "#6A1B9A",   # purple — quantum core
    "ibm_sim":      "#1565C0",   # blue — IBM simulator
    "ibm_hw":       "#0D47A1",   # darker blue — IBM hardware
    "data_box":     "#37474F",   # grey-blue — data
    "ext_api":      "#004D40",   # teal — external API
    "arrow":        "#90A4AE",   # arrow colour
    "arrow_data":   "#FFB300",   # data flow arrow (amber)
    "arrow_quantum":"#CE93D8",   # quantum flow (lavender)
    "arrow_cloud":  "#64B5F6",   # cloud flow (light blue)
    "text_main":    "#ECEFF1",
    "text_dim":     "#90A4AE",
    "text_ui":      "#A5D6A7",
    "text_q":       "#CE93D8",
    "text_ibm":     "#90CAF9",
    "text_data":    "#B0BEC5",
    "badge_bg":     "#263238",
}

# ── Canvas ───────────────────────────────────────────────────────────────────
FIG_W, FIG_H = 22, 14
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
fig.patch.set_facecolor(C["bg"])
ax.set_facecolor(C["bg"])
ax.set_xlim(0, FIG_W)
ax.set_ylim(0, FIG_H)
ax.axis("off")


# ═══════════════════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════════════════

def box(x, y, w, h, color, radius=0.25, alpha=1.0, linewidth=1.5,
        edge_color=None, zorder=3):
    """Draw a rounded rectangle."""
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        linewidth=linewidth,
        edgecolor=edge_color or color,
        facecolor=(*plt.matplotlib.colors.to_rgb(color), alpha),
        zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def label(x, y, text, size=8, color=C["text_main"], bold=False,
          ha="center", va="center", zorder=5, wrap=False):
    weight = "bold" if bold else "normal"
    ax.text(x, y, text, fontsize=size, color=color, ha=ha, va=va,
            fontweight=weight, zorder=zorder, wrap=wrap,
            fontfamily="monospace")


def sublabel(x, y, text, size=6.8, color=C["text_dim"]):
    ax.text(x, y, text, fontsize=size, color=color, ha="center", va="center",
            zorder=5, style="italic")


def arrow(x1, y1, x2, y2, color=C["arrow"], lw=1.5, style="->",
          connectionstyle="arc3,rad=0.0", zorder=4, label_text="", label_color=None):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle=style,
            color=color,
            lw=lw,
            connectionstyle=connectionstyle,
        ),
        zorder=zorder,
    )
    if label_text:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my + 0.12, label_text, fontsize=6.5,
                color=label_color or color, ha="center", va="bottom",
                fontfamily="monospace", zorder=6)


def lane_bg(y_bot, y_top, color, label_text, label_color):
    """Horizontal swim-lane background."""
    rect = plt.Rectangle((0.1, y_bot), FIG_W - 0.2, y_top - y_bot,
                          facecolor=color, alpha=0.25, zorder=1, linewidth=0)
    ax.add_patch(rect)
    ax.text(0.45, (y_bot + y_top) / 2, label_text,
            fontsize=7.5, color=label_color, ha="center", va="center",
            fontweight="bold", rotation=90, fontfamily="monospace", zorder=2)


def section_divider(y, color=C["text_dim"], alpha=0.3):
    ax.axhline(y=y, xmin=0.025, xmax=0.975, color=color, lw=0.8,
               linestyle="--", alpha=alpha, zorder=2)


def badge(x, y, text, bg=C["badge_bg"], tc=C["text_dim"]):
    """Small pill badge."""
    ax.text(x, y, f" {text} ", fontsize=5.8, color=tc, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.15", facecolor=bg, edgecolor=tc, lw=0.6),
            zorder=6, fontfamily="monospace")


# ═══════════════════════════════════════════════════════════════════════════
# SWIM LANES  (bottom → top)
# ═══════════════════════════════════════════════════════════════════════════
#   y range:  0 – 14
#   Lane 1 (IBM Cloud):   0.2 – 2.5
#   Lane 2 (Quantum):     2.6 – 5.1
#   Lane 3 (Backend):     5.2 – 8.1
#   Lane 4 (Frontend/UI): 8.2 – 11.0
#   Lane 5 (Farmer):     11.1 – 13.5
#   Data layer (right sidebar): 0.2 – 8.1

lane_bg(0.2,   2.5,  C["lane_ibm"],     "IBM\nQUANTUM\nCLOUD",  C["text_ibm"])
lane_bg(2.6,   5.1,  C["lane_quantum"], "QUANTUM\nMODULE",      C["text_q"])
lane_bg(5.2,   8.1,  C["lane_backend"], "FLASK\nBACKEND",       C["text_main"])
lane_bg(8.2,  11.0,  C["lane_ui"],      "FRONTEND\n(UI)",        C["text_ui"])
lane_bg(11.1, 13.5,  C["lane_farmer"],  "FARMER\nACTOR",        C["text_ibm"])

section_divider(2.5)
section_divider(5.1)
section_divider(8.1)
section_divider(11.0)

# ── Vertical data sidebar line ───────────────────────────────────────────────
ax.axvline(x=17.8, ymin=0.015, ymax=0.59, color=C["text_dim"],
           lw=0.8, linestyle="--", alpha=0.4, zorder=2)
ax.text(19.85, 4.7, "DATA LAYER", fontsize=7.5, color=C["text_data"],
        ha="center", va="center", fontweight="bold", rotation=90,
        fontfamily="monospace", zorder=2)


# ═══════════════════════════════════════════════════════════════════════════
# TITLE BLOCK
# ═══════════════════════════════════════════════════════════════════════════
ax.text(FIG_W / 2, 13.78,
        "QUANTUM RURAL RESOURCE OPTIMIZER  —  System Architecture",
        fontsize=13, color=C["text_main"], ha="center", va="center",
        fontweight="bold", fontfamily="monospace", zorder=10)
ax.text(FIG_W / 2, 13.45,
        "Flask  ·  Qiskit  ·  IBM Quantum Cloud  ·  Open-Meteo API  ·  Chart.js",
        fontsize=8, color=C["text_dim"], ha="center", va="center",
        fontfamily="monospace", zorder=10)


# ═══════════════════════════════════════════════════════════════════════════
# LAYER 5 — FARMER ACTOR
# ═══════════════════════════════════════════════════════════════════════════
# Farmer icon (circle + stick figure approximation using text symbol)
farmer_x, farmer_y = 3.8, 12.1
# Head
circle = plt.Circle((farmer_x, farmer_y + 0.62), 0.30, color=C["farmer"],
                     zorder=5, linewidth=0)
ax.add_patch(circle)
# Body (line)
ax.plot([farmer_x, farmer_x], [farmer_y + 0.32, farmer_y - 0.05],
        color=C["farmer"], lw=2.5, zorder=5, solid_capstyle="round")
# Arms
ax.plot([farmer_x - 0.28, farmer_x + 0.28], [farmer_y + 0.16, farmer_y + 0.16],
        color=C["farmer"], lw=2.0, zorder=5)
# Legs
ax.plot([farmer_x, farmer_x - 0.2], [farmer_y - 0.05, farmer_y - 0.35],
        color=C["farmer"], lw=2.0, zorder=5)
ax.plot([farmer_x, farmer_x + 0.2], [farmer_y - 0.05, farmer_y - 0.35],
        color=C["farmer"], lw=2.0, zorder=5)
# Hat brim
ax.plot([farmer_x - 0.32, farmer_x + 0.32], [farmer_y + 0.79, farmer_y + 0.79],
        color=C["farmer"], lw=2.5, zorder=5)
# Hat crown
patch_hat = plt.Rectangle((farmer_x - 0.18, farmer_y + 0.79), 0.36, 0.22,
                           color=C["farmer"], zorder=5)
ax.add_patch(patch_hat)
label(farmer_x, farmer_y - 0.0, "Farmer / Agronomist", size=9,
      color=C["farmer"], bold=True)
sublabel(farmer_x, farmer_y - 0.32, "interacts via browser")

# Farmer action badges
for bx, bt in [(2.2, "enters farm data"), (3.8, "views recommendation"), (5.4, "fetches live weather")]:
    badge(bx, 11.55, bt, bg="#0D2137", tc=C["text_ibm"])


# ═══════════════════════════════════════════════════════════════════════════
# LAYER 4 — FRONTEND / UI
# ═══════════════════════════════════════════════════════════════════════════
ui_pages = [
    (1.0, 9.6, 2.6, 1.0,  "#1B5E20", "Dashboard\n/dashboard",
     "dashboard.html\ndashboard.js · Chart.js 4.4\nLive weather sync · form input"),
    (4.0, 9.6, 2.6, 1.0,  "#1B5E20", "Optimizer\n/optimizer",
     "optimizer.html\nmain.js · charts.js\nCrop-mix UI"),
    (7.0, 9.6, 2.6, 1.0,  "#1B5E20", "Home\n/",
     "index.html\nbase.html\nNav · Manrope font"),
    (10.1, 9.6, 2.6, 1.0, "#1B5E20", "CSS / JS Assets\nstatic/",
     "style.css · ui-effects.js\ndark theme · animations\nresponsive 980px"),
]
for (bx, by, bw, bh, bc, title, sub) in ui_pages:
    box(bx, by, bw, bh, bc, radius=0.2, alpha=0.85,
        edge_color=C["ui_box"], linewidth=1.2)
    lines = title.split("\n")
    label(bx + bw/2, by + bh*0.68, lines[0], size=8.5,
          color=C["text_ui"], bold=True)
    if len(lines) > 1:
        label(bx + bw/2, by + bh*0.45, lines[1], size=7.5,
              color=C["text_ui"])
    for i, sline in enumerate(sub.split("\n")):
        sublabel(bx + bw/2, by + bh*0.25 - i*0.14, sline)

# Flask-managed template label
label(13.5, 10.1, "Jinja2 Templates + Flask url_for()", size=7,
      color=C["text_dim"])


# ═══════════════════════════════════════════════════════════════════════════
# LAYER 3 — FLASK BACKEND
# ═══════════════════════════════════════════════════════════════════════════

# ── Flask App factory ─────────────────────────────────────────────────────
box(1.0, 7.1, 2.2, 0.75, "#212121", radius=0.18, alpha=0.9,
    edge_color=C["backend_box"], linewidth=1.5)
label(2.1, 7.52, "Flask App Factory", size=8, color=C["text_main"], bold=True)
sublabel(2.1, 7.22, "backend/__init__.py · Flask-CORS · Blueprints")

# ── Routes ───────────────────────────────────────────────────────────────
box(3.6, 7.1, 3.2, 0.75, "#212121", radius=0.18, alpha=0.9,
    edge_color=C["backend_box"], linewidth=1.5)
label(5.2, 7.52, "Routes Blueprint  (main_bp)", size=8,
      color=C["text_main"], bold=True)
sublabel(5.2, 7.28, "GET /  ·  GET /dashboard  ·  GET /optimizer")
sublabel(5.2, 7.14, "POST /api/recommend-crop  ·  GET /api/weather")

# ── Services row ──────────────────────────────────────────────────────────
services = [
    (1.0, 5.5, "CropService",     "load_crop_profiles()\ncrop_profiles.json"),
    (3.3, 5.5, "WeatherService",  "fetch_live_weather(lat,lon)\nOpen-Meteo API"),
    (5.6, 5.5, "AgriDataService", "train_model(CSV)\nscore_crop_from_trained_model()"),
    (7.9, 5.5, "SoilService",     "soil validation\n& enrichment"),
    (10.2,5.5, "WaterService",    "water units\nconversion"),
]
for si, (sx, sy, stitle, ssub) in enumerate(services):
    box(sx, sy, 2.0, 0.88, C["service_box"], radius=0.15, alpha=0.8,
        edge_color="#FF6D00", linewidth=1.0)
    label(sx+1.0, sy+0.65, stitle, size=7.8, color="#FFCCBC", bold=True)
    for li, sline in enumerate(ssub.split("\n")):
        sublabel(sx+1.0, sy+0.40 - li*0.18, sline)

# ── Models & Validators ───────────────────────────────────────────────────
box(12.5, 5.5, 2.0, 0.88, "#263238", radius=0.15, alpha=0.9,
    edge_color="#546E7A", linewidth=1.0)
label(13.5, 6.20, "FarmInput", size=7.8, color=C["text_main"], bold=True)
sublabel(13.5, 5.94, "models/farm_input.py")
sublabel(13.5, 5.80, "@dataclass · soil · rainfall")

box(14.8, 5.5, 2.0, 0.88, "#263238", radius=0.15, alpha=0.9,
    edge_color="#546E7A", linewidth=1.0)
label(15.8, 6.20, "Validators", size=7.8, color=C["text_main"], bold=True)
sublabel(15.8, 5.94, "utils/validators.py")
sublabel(15.8, 5.80, "validate_farm_input()")


# ── API endpoint badges ───────────────────────────────────────────────────
endpoints = [
    (2.0, 5.2, "GET /api/data-model-summary"),
    (4.5, 5.2, "GET /api/weather"),
    (6.8, 5.2, "POST /api/recommend-crop"),
    (9.2, 5.2, "POST /api/recommend-crop-live-weather"),
    (12.0,5.2, "POST /api/ibm-quantum-run"),
    (14.8,5.2, "POST /api/optimize"),
]
for ex, ey, et in endpoints:
    badge(ex, ey, et, bg="#1A1A0D", tc="#FFB74D")


# ═══════════════════════════════════════════════════════════════════════════
# LAYER 2 — QUANTUM MODULE
# ═══════════════════════════════════════════════════════════════════════════

quantum_modules = [
    (1.0, 3.0, "CropRecommender",
     "crop_recommender.py\n5-factor suitability · RY circuit\nHeuristic(60%) + Data(40%) blend"),
    (4.0, 3.0, "QiskitOptimizer",
     "qiskit_optimizer.py\nCrop-mix LP with Qiskit\ncombinations · ratio steps"),
    (7.0, 3.0, "Sampler",
     "sampler.py\nquantum_state_score()\nRY(θ) · AerSimulator"),
    (10.0,3.0, "IBMSimulatorOptimizer",
     "ibm_simulator_crop_optimizer.py\n2-qubit amplitude encoding\n|00⟩Rice |01⟩Wheat |10⟩Millet |11⟩Pulses"),
    (13.2,3.0, "IBMBackendRunner",
     "ibm_backend_crop_runner.py\nleast_busy() real device\njob monitor · poll interval"),
]
for mx, my, mtitle, msub in quantum_modules:
    bw = 2.7
    box(mx, my, bw, 1.7, "#1A0A2E", radius=0.2, alpha=0.9,
        edge_color=C["quantum_box"], linewidth=1.4)
    label(mx+bw/2, my+1.42, mtitle, size=8.2, color=C["text_q"], bold=True)
    for li, sline in enumerate(msub.split("\n")):
        sublabel(mx+bw/2, my+1.15 - li*0.22, sline)
    # Qiskit badge
    badge(mx+0.55, my+0.22, "Qiskit 0.39.5", bg="#1A0A2E", tc="#CE93D8")

# Constraints / Objective function (small helper boxes)
box(1.0, 2.65, 1.3, 0.28, "#1A0A2E", radius=0.1, alpha=0.9,
    edge_color="#7B1FA2", linewidth=0.8)
label(1.65, 2.79, "constraints.py", size=6.5, color="#CE93D8")

box(2.5, 2.65, 1.6, 0.28, "#1A0A2E", radius=0.1, alpha=0.9,
    edge_color="#7B1FA2", linewidth=0.8)
label(3.3, 2.79, "objective_function.py", size=6.5, color="#CE93D8")

# Circuit visualizer badge
box(1.0, 2.72, 4.2, 0.22, "#0D0017", radius=0.08, alpha=0.6,
    edge_color="#4A148C", linewidth=0.7)
label(3.1, 2.83, "circuit_visualizer.py  ·  EducationalModule", size=6,
      color="#9C27B0", bold=False)


# ═══════════════════════════════════════════════════════════════════════════
# LAYER 1 — IBM QUANTUM CLOUD
# ═══════════════════════════════════════════════════════════════════════════

# IBM Cloud container
box(0.7, 0.3, 12.0, 1.95, "#0A1929", radius=0.3, alpha=0.9,
    edge_color="#1565C0", linewidth=2.0)
label(6.7, 2.08, "IBM QUANTUM CLOUD", size=9, color=C["text_ibm"], bold=True)

# Simulator
box(1.2, 0.55, 3.5, 1.15, "#0D2952", radius=0.2, alpha=0.95,
    edge_color="#1E88E5", linewidth=1.5)
label(2.95, 1.37, "ibmq_qasm_simulator", size=8.5, color="#90CAF9", bold=True)
sublabel(2.95, 1.12, "IBM Quantum Cloud Simulator")
sublabel(2.95, 0.92, "2-qubit amplitude circuit")
sublabel(2.95, 0.74, "Executes via IBMQ provider · REST API")
badge(2.95, 0.62, "Qiskit IBMQ Provider", bg="#0D2952", tc="#64B5F6")

# Real Hardware
box(5.2, 0.55, 3.5, 1.15, "#0A1A3A", radius=0.2, alpha=0.95,
    edge_color="#0D47A1", linewidth=1.5)
label(6.95, 1.37, "IBM Real Hardware", size=8.5, color="#90CAF9", bold=True)
sublabel(6.95, 1.12, "least_busy(≥2 qubits, real device)")
sublabel(6.95, 0.92, "job.status() polling · timeout 900s")
sublabel(6.95, 0.74, "get_counts() → crop probabilities")
badge(6.95, 0.62, "5-step job flow", bg="#0A1A3A", tc="#42A5F5")

# AerSimulator local
box(9.2, 0.55, 3.0, 1.15, "#102030", radius=0.2, alpha=0.95,
    edge_color="#0288D1", linewidth=1.5)
label(10.7, 1.37, "AerSimulator (Local)", size=8.5, color="#90CAF9", bold=True)
sublabel(10.7, 1.12, "qiskit-aer 0.11.2")
sublabel(10.7, 0.92, "Statevector simulation")
sublabel(10.7, 0.74, "sampler.py · visualizer.py")
badge(10.7, 0.62, "shots=256–1024", bg="#102030", tc="#29B6F6")


# ═══════════════════════════════════════════════════════════════════════════
# DATA LAYER  (right sidebar)
# ═══════════════════════════════════════════════════════════════════════════
data_items = [
    (18.2, 7.1, "crop_profiles.json",        "5 crops · market price\nyield · risk · water"),
    (18.2, 6.0, "agri_historical_data.csv",   "20 rows · 4 crops\ntrained suitability model"),
    (18.2, 4.9, "sample_farm_data.csv",        "legacy optimizer\n3-row reference"),
    (18.2, 3.8, "weather_mock.json",           "mock weather fallback\noffline testing"),
]
for dx, dy, dtitle, dsub in data_items:
    box(dx, dy, 3.5, 0.72, "#1C2833", radius=0.15, alpha=0.9,
        edge_color=C["data_box"], linewidth=1.0)
    label(dx+1.75, dy+0.52, dtitle, size=7.5, color=C["text_data"], bold=True)
    for li, sline in enumerate(dsub.split("\n")):
        sublabel(dx+1.75, dy+0.28 - li*0.17, sline)

# data/ folder label
box(18.0, 2.78, 3.9, 0.3, "#0F1923", radius=0.1, alpha=0.9,
    edge_color="#455A64", linewidth=0.8)
label(19.95, 2.93, "data/  folder", size=7, color=C["text_dim"], bold=True)

# External API
box(18.2, 1.7, 3.5, 0.85, "#00251A", radius=0.2, alpha=0.95,
    edge_color=C["ext_api"], linewidth=1.5)
label(19.95, 2.35, "Open-Meteo API", size=8.5, color="#80CBC4", bold=True)
sublabel(19.95, 2.10, "api.open-meteo.com/v1/forecast")
sublabel(19.95, 1.92, "temperature_2m · precipitation · rain")
badge(19.95, 1.79, "Free · No API key · Timeout 15s", bg="#00251A", tc="#4DB6AC")


# ═══════════════════════════════════════════════════════════════════════════
# ARROWS — Data flow connections
# ═══════════════════════════════════════════════════════════════════════════

# ── Farmer → Dashboard (HTTP GET) ─────────────────────────────────────────
arrow(3.8, 11.1, 3.8, 11.0, color=C["farmer"], lw=2.0,
      label_text="browser request", label_color=C["farmer"])

# ── Farmer → Optimizer ────────────────────────────────────────────────────
arrow(4.5, 11.1, 5.3, 11.0, color=C["farmer"], lw=1.5,
      connectionstyle="arc3,rad=-0.2")

# ── Dashboard → Flask Routes (HTTP POST) ──────────────────────────────────
arrow(2.3, 9.6, 2.3, 7.87, color=C["text_ui"], lw=1.8,
      label_text="POST /api/recommend-crop", label_color=C["text_ui"])
arrow(5.3, 9.6, 5.3, 7.87, color=C["text_ui"], lw=1.5,
      label_text="GET /api/weather", label_color=C["text_ui"])
arrow(8.3, 9.6, 7.5, 7.87, color=C["text_ui"], lw=1.2,
      connectionstyle="arc3,rad=0.15")

# ── Routes → Services ─────────────────────────────────────────────────────
for rx, ry in [(2.0, 7.1), (4.5, 7.1), (6.6, 7.1), (8.9, 7.1), (11.2, 7.1)]:
    arrow(rx, ry, rx, 6.38, color=C["arrow"], lw=1.2)

# ── Routes → Models/Validators ────────────────────────────────────────────
arrow(7.2, 7.1, 13.5, 6.38, color=C["arrow"], lw=1.0,
      connectionstyle="arc3,rad=-0.3")
arrow(7.8, 7.1, 15.8, 6.38, color=C["arrow"], lw=1.0,
      connectionstyle="arc3,rad=-0.35")

# ── App Factory → Routes ──────────────────────────────────────────────────
arrow(3.2, 7.47, 3.6, 7.47, color=C["backend_box"], lw=1.5,
      label_text="register_blueprint()", label_color="#FF8A65")

# ── Services → Quantum ────────────────────────────────────────────────────
arrow(2.0, 5.5, 2.35, 4.70, color=C["arrow_quantum"], lw=1.5,
      label_text="recommend_crop()", label_color=C["arrow_quantum"])
arrow(4.5, 5.5, 5.35, 4.70, color=C["arrow_quantum"], lw=1.2)
arrow(6.8, 5.5, 8.35, 4.70, color=C["arrow_quantum"], lw=1.2)
arrow(9.2, 5.5, 11.35, 4.70, color=C["arrow_quantum"], lw=1.2)
arrow(12.0,5.5, 14.55, 4.70, color=C["arrow_quantum"], lw=1.2)

# ── CropRecommender → Sampler (uses quantum_state_score) ─────────────────
arrow(3.7, 3.85, 7.0, 3.85, color=C["arrow_quantum"], lw=1.2,
      label_text="quantum_state_score(score)", label_color=C["arrow_quantum"])

# ── Sampler → AerSimulator ────────────────────────────────────────────────
arrow(9.2, 3.15, 10.7, 2.48, color=C["arrow_cloud"], lw=1.5,
      label_text="execute(RY circuit, shots)", label_color=C["arrow_cloud"])

# ── IBMSimulator → IBM Cloud ─────────────────────────────────────────────
arrow(11.65, 3.0, 6.95, 2.48, color=C["arrow_cloud"], lw=1.8,
      label_text="IBMQ.enable_account(token)", label_color=C["arrow_cloud"])

# ── IBMBackendRunner → IBM Real Hardware ─────────────────────────────────
arrow(14.55, 3.0, 6.95, 2.48, color=C["arrow_cloud"], lw=1.8,
      connectionstyle="arc3,rad=0.25",
      label_text="least_busy() → job.result()", label_color=C["arrow_cloud"])

# ── WeatherService → Open-Meteo API ──────────────────────────────────────
arrow(4.45, 5.5, 19.95, 2.55, color=C["ext_api"], lw=1.6,
      connectionstyle="arc3,rad=-0.25",
      label_text="GET ?latitude=&longitude=", label_color="#80CBC4")

# ── Data files → Services ─────────────────────────────────────────────────
for dy_center, sx in [(7.46, 6.6), (6.36, 2.0), (5.26, 4.5)]:
    arrow(18.2, dy_center, sx+2.0, dy_center, color=C["arrow_data"],
          lw=1.2, label_text="load()", label_color=C["arrow_data"])

# ── Response back up (dashed style via double arrow) ──────────────────────
# quantum → backend response (right side annotation)
ax.annotate("", xy=(16.5, 7.5), xytext=(16.5, 3.0),
            arrowprops=dict(arrowstyle="->", color="#66BB6A", lw=1.5,
                            linestyle="dashed",
                            connectionstyle="arc3,rad=0.0"), zorder=4)
ax.text(16.75, 5.2, "JSON\nresponse", fontsize=6.5, color="#66BB6A",
        ha="left", va="center", fontfamily="monospace", zorder=5, rotation=90)
ax.annotate("", xy=(16.5, 9.5), xytext=(16.5, 7.9),
            arrowprops=dict(arrowstyle="->", color="#66BB6A", lw=1.5,
                            linestyle="dashed",
                            connectionstyle="arc3,rad=0.0"), zorder=4)
ax.text(16.75, 8.7, "render HTML\n/ JSON", fontsize=6.5, color="#66BB6A",
        ha="left", va="center", fontfamily="monospace", zorder=5, rotation=90)
ax.annotate("", xy=(3.8, 12.9), xytext=(3.8, 11.15),
            arrowprops=dict(arrowstyle="->", color="#66BB6A", lw=1.5,
                            linestyle="dashed",
                            connectionstyle="arc3,rad=0.0"), zorder=4)
ax.text(4.1, 12.0, "crop\nrecommendation", fontsize=6, color="#66BB6A",
        ha="left", va="center", fontfamily="monospace", zorder=5, rotation=90)


# ═══════════════════════════════════════════════════════════════════════════
# LEGEND
# ═══════════════════════════════════════════════════════════════════════════
legend_x, legend_y = 18.1, 13.5
box(legend_x - 0.15, legend_y - 1.1, 3.85, 1.5,
    "#0F1923", radius=0.2, alpha=0.95, edge_color="#455A64", linewidth=0.8)

ax.text(legend_x + 1.75, legend_y + 0.23, "LEGEND", fontsize=7.5,
        color=C["text_dim"], ha="center", fontweight="bold",
        fontfamily="monospace", zorder=6)

legend_items = [
    (C["text_ui"],        "Frontend / UI layer"),
    (C["backend_box"],    "Flask backend layer"),
    (C["arrow_quantum"],  "Quantum data flow"),
    (C["arrow_cloud"],    "IBM Cloud / local sim"),
    (C["arrow_data"],     "Data file read"),
    ("#80CBC4",           "External API call"),
    ("#66BB6A",           "HTTP response (dashed)"),
]
for li, (lc, lt) in enumerate(legend_items):
    lx = legend_x + 0.05
    ly = legend_y - 0.05 - li * 0.16
    ax.plot([lx, lx + 0.35], [ly, ly], color=lc, lw=2.0, zorder=6)
    ax.text(lx + 0.45, ly, lt, fontsize=6, color=C["text_dim"],
            va="center", fontfamily="monospace", zorder=6)


# ═══════════════════════════════════════════════════════════════════════════
# TECH STACK FOOTER
# ═══════════════════════════════════════════════════════════════════════════
tech_stack = [
    ("Python 3.7", "#FFD54F"),
    ("Flask 2.2.5", "#FF8A65"),
    ("Flask-CORS 4.0", "#FF8A65"),
    ("Qiskit 0.39.5", "#CE93D8"),
    ("qiskit-aer 0.11.2", "#CE93D8"),
    ("qiskit-ibmq-provider 0.19.2", "#90CAF9"),
    ("pandas 1.1.5", "#A5D6A7"),
    ("numpy 1.19.5", "#A5D6A7"),
    ("Chart.js 4.4.4", "#80DEEA"),
    ("gunicorn 21.2.0", "#FFAB91"),
    ("matplotlib 3.5.3", "#B39DDB"),
]
ax.text(0.7, 0.14, "TECH STACK:", fontsize=6, color=C["text_dim"],
        va="center", fontfamily="monospace", zorder=6)
tx = 2.4
for tname, tcolor in tech_stack:
    ax.text(tx, 0.14, tname, fontsize=5.8, color=tcolor, va="center",
            fontfamily="monospace", zorder=6,
            bbox=dict(boxstyle="round,pad=0.12", facecolor="#1C2833",
                      edgecolor=tcolor, lw=0.5))
    tx += len(tname) * 0.105 + 0.35


# ═══════════════════════════════════════════════════════════════════════════
# SAVE
# ═══════════════════════════════════════════════════════════════════════════
fig.tight_layout(pad=0)
output_path = os.path.join(OUTPUT_DIR, "system_architecture.png")
fig.savefig(output_path, dpi=150, bbox_inches="tight",
            facecolor=C["bg"], edgecolor="none")
plt.close(fig)
print(f"\n  ✔  Architecture diagram saved → {output_path}\n")

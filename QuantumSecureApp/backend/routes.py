import os
import subprocess
import sys

from flask import Blueprint, current_app, jsonify, render_template, request, send_file

from backend.models.farm_input import FarmInput
from backend.services.agri_data_service import get_model_summary
from backend.services.crop_service import load_crop_profiles
from backend.services.weather_service import fetch_live_weather
from backend.utils.validators import validate_farm_input, validate_location_input, validate_recommendation_input
from quantum.crop_recommender import recommend_crop
from quantum.ibm_backend_crop_runner import run_crop_optimization_on_ibm_backend
from quantum.ibm_cloud_runner import run_on_ibm_quantum
from quantum.ibm_simulator_crop_optimizer import optimize_crop_on_ibm_simulator
from quantum.qiskit_optimizer import optimize_crop_mix

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    return render_template("index.html")


@main_bp.get("/optimizer")
def optimizer_page():
    return render_template("optimizer.html")


@main_bp.get("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")


@main_bp.get("/architecture")
def architecture_page():
    return render_template("architecture.html")


@main_bp.get("/api/architecture-diagram")
def architecture_diagram_api():
    """Serve the system architecture PNG."""
    _ARCH_PNG = os.path.join(
        os.path.dirname(__file__), "..", "quantum", "visualizer_output", "system_architecture.png"
    )
    png_path = os.path.abspath(_ARCH_PNG)
    if not os.path.exists(png_path):
        return jsonify({"ok": False, "error": "Diagram not found. Use POST /api/regenerate-architecture to build it."}), 404
    return send_file(png_path, mimetype="image/png", as_attachment=False)


@main_bp.post("/api/regenerate-architecture")
def regenerate_architecture_api():
    """Re-run architecture_diagram.py and return status."""
    script = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "quantum", "architecture_diagram.py")
    )
    try:
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        result = subprocess.run(
            [sys.executable, script],
            capture_output=True, text=True, timeout=60,
            encoding="utf-8", errors="replace",
            env=env,
        )
        if result.returncode != 0:
            return jsonify({"ok": False, "error": result.stderr[-800:]}), 500
        return jsonify({"ok": True, "message": "Architecture diagram regenerated."})
    except subprocess.TimeoutExpired:
        return jsonify({"ok": False, "error": "Diagram generation timed out."}), 504
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@main_bp.get("/api/data-model-summary")
def data_model_summary_api():
    """Return status/details of dataset-trained suitability model."""
    return jsonify({"ok": True, "model": get_model_summary()})


@main_bp.get("/api/weather")
def weather_api():
    """Return live weather for latitude/longitude from weather provider."""
    payload = {
        "latitude": request.args.get("latitude"),
        "longitude": request.args.get("longitude"),
    }
    valid, msg = validate_location_input(payload)
    if not valid:
        return jsonify({"ok": False, "error": msg}), 400

    try:
        weather = fetch_live_weather(
            latitude=float(payload["latitude"]),
            longitude=float(payload["longitude"]),
        )
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 502

    return jsonify({"ok": True, "weather": weather})


@main_bp.post("/api/recommend-crop-live-weather")
def recommend_crop_live_weather_api():
    """Fetch live weather and run dynamic crop recommendation."""
    payload = request.get_json(silent=True) or {}

    required = ["soil_type", "water_availability", "land_size_acres", "latitude", "longitude"]
    for key in required:
        if key not in payload:
            return jsonify({"ok": False, "error": f"Missing field: {key}"}), 400

    valid_loc, loc_msg = validate_location_input(payload)
    if not valid_loc:
        return jsonify({"ok": False, "error": loc_msg}), 400

    try:
        land_size_acres = float(payload["land_size_acres"])
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "land_size_acres must be numeric."}), 400
    if land_size_acres <= 0:
        return jsonify({"ok": False, "error": "land_size_acres must be > 0."}), 400

    try:
        weather = fetch_live_weather(
            latitude=float(payload["latitude"]),
            longitude=float(payload["longitude"]),
        )

        recommendation = recommend_crop(
            soil_type=str(payload["soil_type"]),
            rainfall_mm=float(weather["rainfall_mm"]),
            water_availability=str(payload["water_availability"]),
            land_size_acres=land_size_acres,
            budget=float(payload.get("budget", 0)) if payload.get("budget") is not None else None,
            shots=int(payload.get("shots", 512)),
            temperature_c=float(weather["temperature_c"]),
        )
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 502

    return jsonify({"ok": True, "weather": weather, "result": recommendation})


@main_bp.post("/api/optimize")
def optimize_api():
    payload = request.get_json(silent=True) or {}
    valid, msg = validate_farm_input(payload)
    if not valid:
        return jsonify({"ok": False, "error": msg}), 400

    farm_input = FarmInput.from_payload(payload)
    crops = load_crop_profiles()
    results = optimize_crop_mix(crops, farm_input, current_app.config)

    if not results:
        return jsonify(
            {
                "ok": False,
                "error": "No feasible solution found. Increase budget/water or reduce land.",
            }
        ), 200

    return jsonify({"ok": True, "results": results})


@main_bp.post("/api/recommend-crop")
def recommend_crop_api():
    """Receive farmer inputs and return best crop recommendation as JSON."""
    payload = request.get_json(silent=True) or {}
    valid, msg = validate_recommendation_input(payload)
    if not valid:
        return jsonify({"ok": False, "error": msg}), 400

    recommendation = recommend_crop(
        soil_type=str(payload["soil_type"]),
        rainfall_mm=float(payload["rainfall_mm"]),
        water_availability=str(payload["water_availability"]),
        land_size_acres=float(payload["land_size_acres"]),
        budget=float(payload.get("budget", 0)) if payload.get("budget") is not None else None,
        shots=int(payload.get("shots", 512)),
        temperature_c=float(payload["temperature_c"]) if payload.get("temperature_c") is not None else None,
    )

    return jsonify({"ok": True, "result": recommendation})


@main_bp.post("/api/scenario-lab")
def scenario_lab_api():
    """Run multiple climate/resource scenarios for quick comparison in expo demos."""
    payload = request.get_json(silent=True) or {}
    valid, msg = validate_recommendation_input(payload)
    if not valid:
        return jsonify({"ok": False, "error": msg}), 400

    base_rainfall = float(payload["rainfall_mm"])
    land = float(payload["land_size_acres"])
    soil = str(payload["soil_type"])
    budget = float(payload.get("budget", 0)) if payload.get("budget") is not None else None

    scenarios = [
        {"name": "Current Season", "rainfall_mm": base_rainfall, "water_availability": str(payload["water_availability"])},
        {"name": "Dry Spell", "rainfall_mm": max(0.0, base_rainfall * 0.7), "water_availability": "low"},
        {"name": "Good Monsoon", "rainfall_mm": base_rainfall * 1.2, "water_availability": "high"},
    ]

    out = []
    for scenario in scenarios:
        rec = recommend_crop(
            soil_type=soil,
            rainfall_mm=scenario["rainfall_mm"],
            water_availability=scenario["water_availability"],
            land_size_acres=land,
            budget=budget,
            shots=int(payload.get("shots", 384)),
        )
        out.append(
            {
                "scenario": scenario["name"],
                "recommended_crop": rec["recommended_crop"],
                "best_score": rec["best_score"],
                "resilience_index": rec["explainability"]["resilience_index"],
                "sustainability_score": rec["explainability"]["sustainability_score"],
            }
        )

    return jsonify({"ok": True, "scenarios": out})


@main_bp.post("/api/ibm-quantum-run")
def ibm_quantum_run_api():
    """Run a simple Bell circuit on IBM Quantum real hardware and return counts."""
    payload = request.get_json(silent=True) or {}
    token = str(payload.get("token", "")).strip() or os.getenv("IBM_QUANTUM_API_TOKEN", "").strip()

    if not token:
        return jsonify(
            {
                "ok": False,
                "error": "IBM token is missing. Set IBM_QUANTUM_API_TOKEN or send {token} in request body.",
            }
        ), 400

    try:
        output = run_on_ibm_quantum(token)
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500

    return jsonify({"ok": True, "result": output})


@main_bp.post("/api/recommend-crop-ibm-simulator")
def recommend_crop_ibm_simulator_api():
    """Run crop optimization on IBM Quantum cloud simulator and return best crop."""
    payload = request.get_json(silent=True) or {}
    valid, msg = validate_recommendation_input(payload)
    if not valid:
        return jsonify({"ok": False, "error": msg}), 400

    token = str(payload.get("token", "")).strip() or os.getenv("IBM_QUANTUM_API_TOKEN", "").strip()
    if not token:
        return jsonify(
            {
                "ok": False,
                "error": "IBM token is missing. Set IBM_QUANTUM_API_TOKEN or send {token} in request body.",
            }
        ), 400

    try:
        shots = int(payload.get("shots", 1024))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "shots must be an integer."}), 400
    if shots <= 0:
        return jsonify({"ok": False, "error": "shots must be > 0."}), 400

    try:
        result = optimize_crop_on_ibm_simulator(
            token=token,
            soil_type=str(payload["soil_type"]),
            rainfall_mm=float(payload["rainfall_mm"]),
            water_availability=str(payload["water_availability"]),
            land_size_acres=float(payload["land_size_acres"]),
            shots=shots,
        )
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500

    return jsonify({"ok": True, "result": result})


@main_bp.post("/api/recommend-crop-ibm-backend")
def recommend_crop_ibm_backend_api():
    """Run crop optimization on IBM Quantum hardware backend and return best crop."""
    payload = request.get_json(silent=True) or {}
    valid, msg = validate_recommendation_input(payload)
    if not valid:
        return jsonify({"ok": False, "error": msg}), 400

    token = str(payload.get("token", "")).strip() or os.getenv("IBM_QUANTUM_API_TOKEN", "").strip()
    if not token:
        return jsonify(
            {
                "ok": False,
                "error": "IBM token is missing. Set IBM_QUANTUM_API_TOKEN or send {token} in request body.",
            }
        ), 400

    try:
        shots = int(payload.get("shots", 1024))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "shots must be an integer."}), 400
    if shots <= 0:
        return jsonify({"ok": False, "error": "shots must be > 0."}), 400

    backend_name = payload.get("backend_name")
    backend_name = str(backend_name).strip() if backend_name is not None else None
    if backend_name == "":
        backend_name = None

    try:
        result = run_crop_optimization_on_ibm_backend(
            token=token,
            soil_type=str(payload["soil_type"]),
            rainfall_mm=float(payload["rainfall_mm"]),
            water_availability=str(payload["water_availability"]),
            land_size_acres=float(payload["land_size_acres"]),
            shots=shots,
            backend_name=backend_name,
        )
    except TimeoutError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 504
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500

    return jsonify({"ok": True, "result": result})

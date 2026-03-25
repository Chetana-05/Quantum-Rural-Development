# Quantum Rural Resource Optimizer

A beginner-friendly web application that helps rural farmers choose crop mix and resource allocation (land + water + budget) using a quantum-inspired optimization approach built with Qiskit.

## Tech Stack
- Frontend: HTML, CSS, JavaScript
- Backend: Flask (Python)
- Quantum Layer: Qiskit

## Quick Start
1. Create and activate a virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   python run.py
   ```
4. Open:
   ```
   http://127.0.0.1:5000
   ```

## Project Structure
- `frontend/` UI templates and static assets.
- `backend/` Flask app, routes, and business services.
- `quantum/` Qiskit-based optimization logic.
- `data/` sample crop/resource data.
- `tests/` starter tests.

## Notes
- The optimizer currently uses a QAOA-like scoring strategy over candidate allocations and evaluates them through Qiskit simulation.
- You can tune objective weights in `config.py`.

## IBM Cloud Deployment
- Deployment-ready files are included: `manifest.yml`, `Procfile`, `wsgi.py`.
- Full deployment guide: `DEPLOY_IBM_CLOUD.md`.
- Set `IBM_QUANTUM_API_TOKEN` on IBM Cloud so cloud quantum endpoints can execute.

## Expo Innovation Features
1. Explainability Insights Panel
- Shows factor-level fit (`soil_fit`, `rainfall_fit`, `water_fit`, `land_fit`) for the winning crop.
- Adds `resilience_index`, `sustainability_score`, and an actionable advisory checklist.

2. Demo Mode for Judges
- One-click `Run Demo Mode` uses pre-filled real-world farm scenarios.
- Also supports quick launch from landing page: `/optimizer?demo=1`.

3. Scenario Lab (Climate Stress Test)
- Runs three parallel scenarios: `Current Season`, `Dry Spell`, `Good Monsoon`.
- Compares best crop, recommendation score, resilience, and sustainability side by side.

## API Endpoints

### Data Model Status API
`GET /api/data-model-summary`

Returns whether the dataset-trained crop suitability model is active, how many rows were used, and supported crops.

### 1) Crop Recommendation API
`POST /api/recommend-crop`

Supports optional `temperature_c` for weather-aware scoring.

### Weather API
`GET /api/weather?latitude=<lat>&longitude=<lon>`

Response includes:
- `temperature_c`
- `rainfall_mm`
- provider metadata

### Dynamic Weather Recommendation API
`POST /api/recommend-crop-live-weather`

Request:
```json
{
  "soil_type": "Loamy",
  "water_availability": "medium",
  "land_size_acres": 12,
  "latitude": 12.9716,
  "longitude": 77.5946,
  "shots": 512
}
```

Behavior:
1. Fetches live rainfall and temperature by location.
2. Sends weather values into the quantum recommendation module.
3. Returns updated crop recommendation dynamically.

Request:
```json
{
   "soil_type": "Loamy",
   "rainfall_mm": 780,
   "water_availability": "medium",
   "land_size_acres": 12,
   "shots": 512
}
```

Response:
```json
{
   "ok": true,
   "result": {
      "recommended_crop": "Wheat",
      "best_score": 0.8123,
      "ranking": [
         {
            "crop": "Wheat",
            "classical_score": 0.79,
            "quantum_score": 0.85,
            "final_score": 0.8123
         }
      ],
      "input": {
         "soil_type": "Loamy",
         "rainfall_mm": 780,
         "water_availability": "medium",
         "land_size_acres": 12
      }
   }
}
```

## Real Agricultural Data Integration

The backend now supports training crop suitability scoring from a historical dataset:

- Dataset file: `data/agri_historical_data.csv`
- Required columns: `soil_type`, `rainfall_mm`, `water_availability`, `land_size_acres`, `crop`
- Training module: `backend/services/agri_data_service.py`

How it works:

1. Load and validate the agricultural dataset.
2. Train per-crop statistics (categorical frequencies + numeric distributions).
3. Compute a data-driven suitability score for each crop.
4. Blend with heuristic agronomy score.
5. Pass blended score to Qiskit quantum scoring circuit.

If dataset loading fails, the app automatically falls back to heuristic-only scoring.

### 2) Resource Allocation API (legacy)
`POST /api/optimize`

Request:
```json
{
   "land_acres": 20,
   "water_units": 30000,
   "budget": 100000,
   "risk_tolerance": 0.5
}
```

Response:
```json
{
   "ok": true,
   "results": [
      {
         "crop_a": "Millet",
         "crop_b": "Pulses",
         "final_score": 0.77
      }
   ]
}
```

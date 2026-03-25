# Deploy Flask Backend to IBM Cloud

This guide deploys the Quantum Rural Resource Optimizer backend to IBM Cloud and exposes REST APIs for frontend usage.

## 1) Prerequisites

- IBM Cloud account
- IBM Cloud CLI installed
- Python 3.7+ local environment

Install IBM Cloud CLI:

```powershell
winget install IBM.CloudCLI
```

Login:

```powershell
ibmcloud login -a https://cloud.ibm.com
```

Target a region/resource group:

```powershell
ibmcloud target -r us-south -g Default
```

## 2) Install Python Dependencies

From project root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 3) Deploy to IBM Cloud Foundry

Deploy using the included manifest:

```powershell
ibmcloud cf push
```

Get route URL:

```powershell
ibmcloud cf apps
```

## 4) Configure Environment Variables

Set IBM Quantum API token on deployed app:

```powershell
ibmcloud cf set-env quantum-rural-resource-optimizer IBM_QUANTUM_API_TOKEN "YOUR_IBM_QUANTUM_TOKEN"
```

Optional frontend CORS origin (replace with your frontend domain):

```powershell
ibmcloud cf set-env quantum-rural-resource-optimizer FRONTEND_ORIGIN "https://your-frontend-domain"
```

Restage app to apply env vars:

```powershell
ibmcloud cf restage quantum-rural-resource-optimizer
```

## 5) REST APIs Available After Deployment

- `GET /` health/front page
- `POST /api/recommend-crop` quantum-inspired recommendation
- `POST /api/recommend-crop-ibm-simulator` runs IBM cloud simulator and returns highest-probability crop
- `POST /api/ibm-quantum-run` runs Bell circuit on real IBM backend (requires account access)
- `POST /api/optimize` crop-mix optimizer

## 6) Test Deployed API

Replace `<APP_URL>` with your deployed route.

```powershell
$payload = @{
  soil_type = "Loamy"
  rainfall_mm = 780
  water_availability = "medium"
  land_size_acres = 12
  shots = 512
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri "<APP_URL>/api/recommend-crop-ibm-simulator" -ContentType "application/json" -Body $payload | ConvertTo-Json -Depth 8
```

Expected behavior:

- API accepts farmer inputs from frontend.
- Backend runs Qiskit circuit on IBM simulator.
- Response includes `recommended_crop`, `crop_probabilities`, and `counts`.

## 7) Frontend Integration

Send JSON from frontend to deployed backend URL, for example:

```javascript
fetch("<APP_URL>/api/recommend-crop-ibm-simulator", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    soil_type: "Loamy",
    rainfall_mm: 780,
    water_availability: "medium",
    land_size_acres: 12,
    shots: 512
  })
}).then(r => r.json()).then(console.log);
```

## 8) Notes

- Current project uses Qiskit packages compatible with Python 3.7.
- For long-term support, move to Python 3.10+ and latest Qiskit runtime flow.

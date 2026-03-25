const dashboardForm = document.getElementById("dashboard-form");
const statusBox = document.getElementById("dashboard-status");
const recommendationCard = document.getElementById("recommendation-card");
const quantumResultCard = document.getElementById("quantum-result-card");
const tokenRow = document.getElementById("ibm-token-row");
const useLiveWeather = document.getElementById("use-live-weather");
const fetchWeatherBtn = document.getElementById("fetch-weather-btn");
const weatherPreview = document.getElementById("weather-preview");

let probabilityChart;
let radarChart;

function activeMode() {
  const checked = document.querySelector('input[name="mode"]:checked');
  return checked ? checked.value : "local";
}

function toggleTokenVisibility() {
  const isIbm = activeMode() === "ibm";
  tokenRow.hidden = !isIbm;
}

function setStatus(message, isError = false) {
  statusBox.textContent = message;
  statusBox.style.color = isError ? "#8a2f1d" : "#2a5f3f";
}

function normalizeProbabilitiesFromRanking(ranking) {
  const values = ranking.map((row) => Number(row.quantum_score || 0));
  const total = values.reduce((acc, v) => acc + v, 0);
  if (!total) {
    return ranking.map(() => 0.25);
  }
  return values.map((v) => v / total);
}

function renderWeatherPreview(weather) {
  if (!weatherPreview) return;
  if (!weather) {
    weatherPreview.textContent = "Weather not fetched yet.";
    return;
  }
  weatherPreview.textContent = `Live weather: ${weather.temperature_c} C, rainfall ${weather.rainfall_mm} mm at (${weather.latitude}, ${weather.longitude})`;
}

function renderRecommendation(result, mode) {
  const recommended = result.recommended_crop || "N/A";
  const confidence = mode === "ibm"
    ? (result.crop_probabilities?.[recommended] ?? 0)
    : (result.best_score ?? 0);

  recommendationCard.classList.remove("empty-card");
  recommendationCard.innerHTML = `
    <div class="metric-row">
      <div><strong>Recommended Crop</strong><p>${recommended}</p></div>
      <div><strong>Confidence</strong><p>${(Number(confidence) * 100).toFixed(2)}%</p></div>
    </div>
    <div class="metric-row compact">
      <div><strong>Soil</strong><p>${result.input?.soil_type ?? "-"}</p></div>
      <div><strong>Rainfall</strong><p>${result.input?.rainfall_mm ?? "-"} mm</p></div>
      <div><strong>Water</strong><p>${result.input?.water_availability ?? "-"}</p></div>
      <div><strong>Land</strong><p>${result.input?.land_size_acres ?? "-"} acres</p></div>
      <div><strong>Temperature</strong><p>${result.input?.temperature_c ?? "-"} C</p></div>
    </div>
  `;
}

function renderQuantumResults(result, mode) {
  quantumResultCard.classList.remove("empty-card");

  if (mode === "ibm") {
    quantumResultCard.innerHTML = `
      <div class="metric-row compact">
        <div><strong>Backend</strong><p>${result.backend || "ibmq_qasm_simulator"}</p></div>
        <div><strong>Job ID</strong><p class="mono">${result.job_id || "-"}</p></div>
        <div><strong>Shots</strong><p>${result.shots || "-"}</p></div>
      </div>
      <div class="count-box"><strong>Counts</strong><pre>${JSON.stringify(result.counts || {}, null, 2)}</pre></div>
    `;
    return;
  }

  const ranking = result.ranking || [];
  const top4 = ranking.slice(0, 4).map((row) => `${row.crop}: q=${row.quantum_score}, final=${row.final_score}`);
  quantumResultCard.innerHTML = `
    <div class="metric-row compact">
      <div><strong>Backend</strong><p>Qiskit Aer Simulator</p></div>
      <div><strong>Shots</strong><p>${result.input?.shots || 512}</p></div>
      <div><strong>Model</strong><p>Quantum-Inspired Crop Scoring</p></div>
    </div>
    <div class="count-box"><strong>Top Quantum Scores</strong><pre>${top4.join("\n")}</pre></div>
  `;
}

function renderCharts(result, mode) {
  const labels = ["Rice", "Wheat", "Millet", "Pulses"];
  let probabilities = [0, 0, 0, 0];
  let classical = [0, 0, 0, 0];

  if (mode === "ibm") {
    probabilities = labels.map((crop) => Number(result.crop_probabilities?.[crop] || 0));
    classical = labels.map((crop) => Number(result.classical_scores?.[crop] || 0));
  } else {
    const ranking = result.ranking || [];
    const map = new Map(ranking.map((row) => [row.crop, row]));
    const inferred = normalizeProbabilitiesFromRanking(labels.map((crop) => map.get(crop) || { quantum_score: 0 }));
    probabilities = inferred;
    classical = labels.map((crop) => Number(map.get(crop)?.classical_score || 0));
  }

  if (probabilityChart) probabilityChart.destroy();
  if (radarChart) radarChart.destroy();

  const probCtx = document.getElementById("probabilityChart").getContext("2d");
  const radarCtx = document.getElementById("radarChart").getContext("2d");

  probabilityChart = new Chart(probCtx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: "Quantum Probability",
          data: probabilities,
          borderRadius: 12,
          borderWidth: 1,
          borderColor: "rgba(34,84,56,0.9)",
          backgroundColor: [
            "rgba(47,109,79,0.9)",
            "rgba(74,135,95,0.88)",
            "rgba(109,163,112,0.86)",
            "rgba(148,187,126,0.84)",
          ],
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: {
        duration: 1100,
        easing: "easeOutQuart",
      },
      plugins: {
        legend: {
          labels: { color: "#2f4f3a", font: { weight: "700" } },
        },
      },
      scales: {
        x: {
          ticks: { color: "#3a5f47" },
          grid: { color: "rgba(67,108,77,0.12)" },
        },
        y: {
          min: 0,
          max: 1,
          ticks: { color: "#3a5f47" },
          grid: { color: "rgba(67,108,77,0.12)" },
        },
      },
    },
  });

  radarChart = new Chart(radarCtx, {
    type: "radar",
    data: {
      labels,
      datasets: [
        {
          label: "Classical Suitability",
          data: classical,
          borderColor: "rgba(42,106,67,0.9)",
          backgroundColor: "rgba(42,106,67,0.25)",
          pointBackgroundColor: "rgba(34,84,56,1)",
          borderWidth: 2,
        },
        {
          label: "Quantum Probability",
          data: probabilities,
          borderColor: "rgba(171,122,60,0.9)",
          backgroundColor: "rgba(171,122,60,0.16)",
          pointBackgroundColor: "rgba(171,122,60,1)",
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: {
        duration: 1300,
        easing: "easeOutQuart",
      },
      plugins: {
        legend: {
          labels: { color: "#3f4c39", font: { weight: "700" } },
        },
      },
      scales: {
        r: {
          min: 0,
          max: 1,
          angleLines: { color: "rgba(75,110,79,0.2)" },
          grid: { color: "rgba(75,110,79,0.2)" },
          pointLabels: { color: "#425a46", font: { size: 12 } },
          ticks: { backdropColor: "transparent", color: "#4f6351" },
        },
      },
    },
  });
}

async function fetchWeatherByLocation(latitude, longitude) {
  const query = new URLSearchParams({ latitude: String(latitude), longitude: String(longitude) });
  const response = await fetch(`/api/weather?${query.toString()}`);
  return response.json();
}

async function runDashboardOptimization(payload, mode, weatherDriven = false) {
  let endpoint = "/api/recommend-crop";
  if (mode === "ibm") {
    endpoint = "/api/recommend-crop-ibm-simulator";
  }
  if (weatherDriven && mode === "local") {
    endpoint = "/api/recommend-crop-live-weather";
  }

  const response = await fetch(endpoint, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return response.json();
}

if (dashboardForm) {
  document.querySelectorAll('input[name="mode"]').forEach((node) => {
    node.addEventListener("change", toggleTokenVisibility);
  });
  toggleTokenVisibility();

  if (fetchWeatherBtn) {
    fetchWeatherBtn.addEventListener("click", async () => {
      const raw = Object.fromEntries(new FormData(dashboardForm).entries());
      try {
        const weatherData = await fetchWeatherByLocation(Number(raw.latitude), Number(raw.longitude));
        if (!weatherData.ok) {
          setStatus(weatherData.error || "Unable to fetch weather.", true);
          return;
        }
        const weather = weatherData.weather;
        dashboardForm.elements.rainfall_mm.value = weather.rainfall_mm;
        dashboardForm.elements.temperature_c.value = weather.temperature_c;
        renderWeatherPreview(weather);
        setStatus("Live weather fetched and form updated.");
      } catch (error) {
        setStatus("Weather API request failed.", true);
      }
    });
  }

  dashboardForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const raw = Object.fromEntries(new FormData(dashboardForm).entries());
    const mode = raw.mode || "local";
    const weatherDriven = Boolean(useLiveWeather?.checked);

    const payload = {
      soil_type: raw.soil_type,
      rainfall_mm: Number(raw.rainfall_mm),
      water_availability: String(raw.water_availability || "").toLowerCase(),
      land_size_acres: Number(raw.land_size_acres),
      shots: Number(raw.shots || 512),
      temperature_c: raw.temperature_c ? Number(raw.temperature_c) : null,
      latitude: raw.latitude ? Number(raw.latitude) : null,
      longitude: raw.longitude ? Number(raw.longitude) : null,
    };

    if (mode === "ibm" && raw.token) {
      payload.token = String(raw.token).trim();
    }

    const runningMessage = weatherDriven && mode === "local"
      ? "Fetching live weather and running quantum optimization..."
      : (mode === "ibm" ? "Running IBM Quantum simulator job..." : "Running local quantum-inspired optimization...");
    setStatus(runningMessage);

    try {
      const data = await runDashboardOptimization(payload, mode, weatherDriven);
      if (!data.ok) {
        setStatus(data.error || "Unable to run optimization.", true);
        return;
      }

      if (data.weather) {
        renderWeatherPreview(data.weather);
      }

      const result = data.result || {};
      result.input = result.input || payload;
      result.input.shots = payload.shots;
      if (result.input.temperature_c == null && payload.temperature_c != null) {
        result.input.temperature_c = payload.temperature_c;
      }

      renderRecommendation(result, mode);
      renderQuantumResults(result, mode);
      renderCharts(result, mode);

      setStatus("Optimization complete. Dashboard updated with quantum results.");
    } catch (error) {
      setStatus("Server error while running optimization.", true);
    }
  });
}

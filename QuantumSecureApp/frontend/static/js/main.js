const form = document.getElementById("optimizer-form");
const statusBox = document.getElementById("status");
const resultsBox = document.getElementById("results");
const demoModeButton = document.getElementById("demo-mode-btn");
const demoPresetSelect = document.getElementById("demo-preset");
const explainabilityPanel = document.getElementById("explainability-panel");
const runScenarioLabBtn = document.getElementById("run-scenario-lab");
const scenarioResults = document.getElementById("scenario-results");

const DEMO_PRESETS = {
  balanced: {
    soil_type: "Loamy",
    land_size: 18,
    rainfall_mm: 760,
    water_availability: "medium",
    budget: 120000,
  },
  dryland: {
    soil_type: "Sandy",
    land_size: 14,
    rainfall_mm: 420,
    water_availability: "low",
    budget: 75000,
  },
  highwater: {
    soil_type: "Clayey",
    land_size: 22,
    rainfall_mm: 1150,
    water_availability: "high",
    budget: 160000,
  },
};

function money(num) {
  return Number(num).toLocaleString("en-IN", { maximumFractionDigits: 0 });
}

function validateForm(payload) {
  if (!payload.soil_type) return "Please select soil type.";
  if (!payload.water_availability) return "Please select water availability.";
  const land = Number(payload.land_size);
  const rainfall = Number(payload.rainfall_mm);
  const budget = Number(payload.budget);
  if (!Number.isFinite(land) || land <= 0) return "Land size must be greater than 0.";
  if (!Number.isFinite(rainfall) || rainfall < 0) return "Rainfall must be 0 or above.";
  if (!Number.isFinite(budget) || budget <= 0) return "Budget must be greater than 0.";
  return "";
}

function renderResults(recommendation) {
  const results = recommendation?.ranking || [];
  const bestCrop = recommendation?.recommended_crop || "N/A";
  resultsBox.innerHTML = "";

  const summary = document.createElement("article");
  summary.className = "result-card";
  summary.style.animationDelay = "40ms";
  summary.innerHTML = `
    <h3>Best Crop Recommendation: ${bestCrop}</h3>
    <div class="result-grid">
      <div class="metric-tag"><strong>Soil:</strong> ${recommendation?.input?.soil_type || "-"}</div>
      <div class="metric-tag"><strong>Rainfall:</strong> ${recommendation?.input?.rainfall_mm ?? "-"} mm</div>
      <div class="metric-tag"><strong>Water:</strong> ${recommendation?.input?.water_availability || "-"}</div>
      <div class="metric-tag"><strong>Land Size:</strong> ${recommendation?.input?.land_size_acres ?? "-"} acres</div>
      <div class="metric-tag"><strong>Best Score:</strong> ${recommendation?.best_score ?? "-"}</div>
    </div>
  `;
  resultsBox.appendChild(summary);

  results.forEach((item, idx) => {
    const card = document.createElement("article");
    card.className = "result-card";
    card.style.animationDelay = `${90 + idx * 70}ms`;
    card.innerHTML = `
      <h3>#${idx + 1} ${item.crop}</h3>
      <div class="result-grid">
        <div class="metric-tag"><strong>Classical Score:</strong> ${item.classical_score}</div>
        <div class="metric-tag"><strong>Quantum Score:</strong> ${item.quantum_score}</div>
        <div class="metric-tag"><strong>Final Score:</strong> ${item.final_score}</div>
      </div>
    `;
    resultsBox.appendChild(card);
  });

  renderExplainability(recommendation);
}

function renderExplainability(recommendation) {
  if (!explainabilityPanel) return;

  const exp = recommendation?.explainability;
  if (!exp) {
    explainabilityPanel.innerHTML = '<div class="chart-placeholder">Run optimization to see factor insights.</div>';
    return;
  }

  const factors = exp.top_factors || {};
  const advisory = (exp.advisory || []).slice(0, 3);
  explainabilityPanel.innerHTML = `
    <div class="insight-card"><h4>Soil Fit</h4><p>${factors.soil_fit ?? "-"}</p></div>
    <div class="insight-card"><h4>Rainfall Fit</h4><p>${factors.rainfall_fit ?? "-"}</p></div>
    <div class="insight-card"><h4>Water Fit</h4><p>${factors.water_fit ?? "-"}</p></div>
    <div class="insight-card"><h4>Land Fit</h4><p>${factors.land_fit ?? "-"}</p></div>
    <div class="insight-card"><h4>Resilience Index</h4><p>${exp.resilience_index ?? "-"}</p></div>
    <div class="insight-card"><h4>Sustainability Score</h4><p>${exp.sustainability_score ?? "-"}</p></div>
    <div class="insight-card" style="grid-column:1/-1"><h4>Advisory</h4><p>${advisory.join(" | ")}</p></div>
  `;
}

function renderScenarioLab(data) {
  if (!scenarioResults) return;
  const rows = data?.scenarios || [];
  if (!rows.length) {
    scenarioResults.innerHTML = '<div class="chart-placeholder">No scenario data available.</div>';
    return;
  }

  scenarioResults.innerHTML = "";
  rows.forEach((row) => {
    const card = document.createElement("article");
    card.className = "scenario-card";
    card.innerHTML = `
      <h4>${row.scenario}</h4>
      <div class="mini"><strong>Recommended:</strong> ${row.recommended_crop}</div>
      <div class="mini"><strong>Best Score:</strong> ${row.best_score}</div>
      <div class="mini"><strong>Resilience:</strong> ${row.resilience_index}</div>
      <div class="mini"><strong>Sustainability:</strong> ${row.sustainability_score}</div>
    `;
    scenarioResults.appendChild(card);
  });
}

function toApiPayload(payload) {
  return {
    soil_type: payload.soil_type,
    rainfall_mm: Number(payload.rainfall_mm),
    water_availability: String(payload.water_availability).toLowerCase(),
    land_size_acres: Number(payload.land_size),
    budget: Number(payload.budget),
  };
}

async function runOptimization(apiPayload, isDemoMode = false) {
  statusBox.textContent = isDemoMode
    ? "Running Demo Mode: pre-filled scenario..."
    : "Running optimization for your farm profile...";
  resultsBox.innerHTML = "";

  try {
    const res = await fetch("/api/recommend-crop", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(apiPayload),
    });

    const data = await res.json();
    if (!data.ok) {
      statusBox.textContent = data.error || "Unable to optimize.";
      return;
    }

    statusBox.textContent = isDemoMode
      ? "Demo complete. Judges can now explore recommendation details and charts."
      : "Optimization complete. Crop recommendation is ready.";
    renderResults(data.result || {});
    if (typeof window.renderSimpleChart === "function") {
      window.renderSimpleChart(data.result || {});
    }
  } catch (err) {
    statusBox.textContent = "Server error. Please try again.";
  }
}

function applyDemoPreset(presetKey) {
  const preset = DEMO_PRESETS[presetKey] || DEMO_PRESETS.balanced;
  if (!form || !preset) return;

  form.elements.soil_type.value = preset.soil_type;
  form.elements.land_size.value = preset.land_size;
  form.elements.rainfall_mm.value = preset.rainfall_mm;
  form.elements.water_availability.value = preset.water_availability;
  form.elements.budget.value = preset.budget;
}

if (form) {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const payload = Object.fromEntries(new FormData(form).entries());
    const error = validateForm(payload);
    if (error) {
      statusBox.textContent = error;
      return;
    }

    await runOptimization(toApiPayload(payload), false);
  });
}

if (demoModeButton) {
  demoModeButton.addEventListener("click", async () => {
    const selected = demoPresetSelect ? demoPresetSelect.value : "balanced";
    applyDemoPreset(selected);

    const payload = Object.fromEntries(new FormData(form).entries());
    await runOptimization(toApiPayload(payload), true);
  });
}

if (runScenarioLabBtn && form) {
  runScenarioLabBtn.addEventListener("click", async () => {
    const payload = Object.fromEntries(new FormData(form).entries());
    const error = validateForm(payload);
    if (error) {
      statusBox.textContent = error;
      return;
    }

    scenarioResults.innerHTML = '<div class="chart-placeholder">Running scenario lab...</div>';
    try {
      const res = await fetch("/api/scenario-lab", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(toApiPayload(payload)),
      });
      const data = await res.json();
      if (!data.ok) {
        scenarioResults.innerHTML = `<div class="chart-placeholder">${data.error || "Unable to run scenarios."}</div>`;
        return;
      }
      renderScenarioLab(data);
    } catch (err) {
      scenarioResults.innerHTML = '<div class="chart-placeholder">Server error while running scenarios.</div>';
    }
  });
}

// Auto-start demo for judge link: /optimizer?demo=1
const params = new URLSearchParams(window.location.search);
if (params.get("demo") === "1" && form) {
  applyDemoPreset("balanced");
  const payload = Object.fromEntries(new FormData(form).entries());
  runOptimization(toApiPayload(payload), true);
}

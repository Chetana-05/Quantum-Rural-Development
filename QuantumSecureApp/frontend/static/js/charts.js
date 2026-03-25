let suitabilityChart;
let waterChart;
let yieldChart;

const CROP_MODEL = {
  Rice: { waterPerAcre: 1800, yieldPerAcre: 2.4 },
  Wheat: { waterPerAcre: 1200, yieldPerAcre: 1.8 },
  Millet: { waterPerAcre: 700, yieldPerAcre: 1.2 },
  Pulses: { waterPerAcre: 900, yieldPerAcre: 1.0 },
};

function destroyOldCharts() {
  if (suitabilityChart) suitabilityChart.destroy();
  if (waterChart) waterChart.destroy();
  if (yieldChart) yieldChart.destroy();
}

function buildCanvasCard(title, id) {
  const card = document.createElement("div");
  card.className = "chart-card";

  const heading = document.createElement("h4");
  heading.textContent = title;

  const canvas = document.createElement("canvas");
  canvas.id = id;

  card.appendChild(heading);
  card.appendChild(canvas);
  return card;
}

function estimateWaterUsage(cropName, landSize, score) {
  const profile = CROP_MODEL[cropName] || { waterPerAcre: 1000 };
  return Math.round(profile.waterPerAcre * landSize * (0.75 + score * 0.4));
}

function estimateYield(cropName, landSize, score) {
  const profile = CROP_MODEL[cropName] || { yieldPerAcre: 1.2 };
  return Number((profile.yieldPerAcre * landSize * (0.7 + score * 0.5)).toFixed(2));
}

function gradientFill(ctx, from, to) {
  const gradient = ctx.createLinearGradient(0, 0, 0, 260);
  gradient.addColorStop(0, from);
  gradient.addColorStop(1, to);
  return gradient;
}

window.renderSimpleChart = function (recommendation) {
  const area = document.getElementById("chart-area");
  if (!area || typeof Chart === "undefined") return;

  destroyOldCharts();
  area.innerHTML = "";

  const ranking = (recommendation && recommendation.ranking ? recommendation.ranking : []).slice(0, 4);
  if (!ranking.length) {
    area.innerHTML = '<div class="chart-placeholder">Run optimization to view charts.</div>';
    return;
  }

  const landSize = Number(recommendation?.input?.land_size_acres || 1);
  const labels = ranking.map((row) => row.crop);
  const suitability = ranking.map((row) => Number(row.final_score || 0));
  const waterUsage = ranking.map((row) => estimateWaterUsage(row.crop, landSize, Number(row.final_score || 0)));
  const yieldPrediction = ranking.map((row) => estimateYield(row.crop, landSize, Number(row.final_score || 0)));

  const grid = document.createElement("div");
  grid.className = "chart-grid";
  grid.appendChild(buildCanvasCard("Crop Suitability Score", "suitabilityChart"));
  grid.appendChild(buildCanvasCard("Water Usage Estimation (units)", "waterChart"));
  grid.appendChild(buildCanvasCard("Yield Prediction (tons)", "yieldChart"));
  area.appendChild(grid);

  const baseOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: {
      duration: 1200,
      easing: "easeOutQuart",
      delay(context) {
        return context.dataIndex * 110;
      },
    },
    plugins: {
      legend: {
        labels: {
          color: "#344b3b",
          font: { weight: "700" },
        },
      },
    },
    scales: {
      x: {
        ticks: { color: "#3b5742" },
        grid: { color: "rgba(72, 110, 81, 0.12)" },
      },
      y: {
        ticks: { color: "#3b5742" },
        grid: { color: "rgba(72, 110, 81, 0.12)" },
      },
    },
  };

  const suitabilityCanvas = document.getElementById("suitabilityChart");
  const waterCanvas = document.getElementById("waterChart");
  const yieldCanvas = document.getElementById("yieldChart");

  suitabilityChart = new Chart(suitabilityCanvas, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: "Final Suitability",
          data: suitability,
          borderRadius: 10,
          backgroundColor: [
            gradientFill(suitabilityCanvas.getContext("2d"), "rgba(47,109,79,0.95)", "rgba(47,109,79,0.35)"),
            gradientFill(suitabilityCanvas.getContext("2d"), "rgba(74,134,95,0.95)", "rgba(74,134,95,0.35)"),
            gradientFill(suitabilityCanvas.getContext("2d"), "rgba(112,161,109,0.95)", "rgba(112,161,109,0.35)"),
            gradientFill(suitabilityCanvas.getContext("2d"), "rgba(140,182,120,0.95)", "rgba(140,182,120,0.35)"),
          ],
        },
      ],
    },
    options: {
      ...baseOptions,
      scales: {
        ...baseOptions.scales,
        y: {
          ...baseOptions.scales.y,
          min: 0,
          max: 1,
          title: { display: true, text: "Score (0-1)", color: "#355043" },
        },
      },
    },
  });

  waterChart = new Chart(waterCanvas, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "Estimated Water Use",
          data: waterUsage,
          tension: 0.35,
          fill: true,
          borderWidth: 3,
          borderColor: "#2a7a6b",
          backgroundColor: gradientFill(waterCanvas.getContext("2d"), "rgba(59, 160, 146, 0.34)", "rgba(59, 160, 146, 0.02)"),
          pointRadius: 4,
          pointHoverRadius: 6,
          pointBackgroundColor: "#2a7a6b",
        },
      ],
    },
    options: {
      ...baseOptions,
      plugins: {
        ...baseOptions.plugins,
        legend: { display: true },
      },
    },
  });

  yieldChart = new Chart(yieldCanvas, {
    type: "radar",
    data: {
      labels,
      datasets: [
        {
          label: "Yield Prediction",
          data: yieldPrediction,
          borderWidth: 2,
          borderColor: "#b8793a",
          pointBackgroundColor: "#9f642a",
          backgroundColor: "rgba(184, 121, 58, 0.26)",
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: {
        duration: 1200,
        easing: "easeOutQuart",
        delay(context) {
          return context.dataIndex * 110;
        },
      },
      plugins: {
        legend: {
          labels: {
            color: "#4a3b2c",
            font: { weight: "700" },
          },
        },
        tooltip: {
          backgroundColor: "rgba(28, 45, 35, 0.92)",
          titleColor: "#f4ffe8",
          bodyColor: "#f4ffe8",
          borderColor: "rgba(174, 214, 160, 0.45)",
          borderWidth: 1,
          cornerRadius: 10,
        },
      },
      scales: {
        r: {
          grid: { color: "rgba(109, 86, 55, 0.2)" },
          angleLines: { color: "rgba(109, 86, 55, 0.2)" },
          pointLabels: { color: "#4c3d2f", font: { size: 12 } },
          ticks: {
            backdropColor: "transparent",
            color: "#5c4a35",
          },
        },
      },
    },
  });
};

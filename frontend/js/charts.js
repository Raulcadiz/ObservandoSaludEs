/* ============================================================
   CHARTS.JS — Funciones reutilizables Chart.js 4
   ============================================================ */

Chart.defaults.font.family = "'Inter', 'Segoe UI', system-ui, sans-serif";
Chart.defaults.font.size = 12;
Chart.defaults.color = "#64748b";

const COLORES = {
  danger:  "#dc2626",
  warning: "#d97706",
  blue:    "#2563eb",
  ok:      "#16a34a",
  muted:   "#94a3b8",
  PP:    "#1d4ed8",
  PSOE:  "#dc2626",
  PNV:   "#15803d",
  CC:    "#7c3aed",
  PSC:   "#b91c1c",
  JxC:   "#a16207",
  PSPV:  "#dc2626",
  otros: "#64748b",
};

const PALETA = [
  "#2563eb","#dc2626","#16a34a","#d97706","#7c3aed",
  "#0891b2","#db2777","#059669","#ea580c","#6366f1",
  "#0284c7","#b91c1c","#15803d","#b45309","#6d28d9",
  "#0e7490","#be185d","#047857","#c2410c","#4338ca",
];

const chartInstances = {};

function destroyChart(id) {
  if (chartInstances[id]) {
    chartInstances[id].destroy();
    delete chartInstances[id];
  }
}

/* ---- Línea ---- */
function createLineChart(id, label, labels, data, opts = {}) {
  destroyChart(id);
  const ctx = document.getElementById(id);
  if (!ctx) return;
  chartInstances[id] = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [{
        label,
        data,
        borderColor: opts.color || COLORES.blue,
        backgroundColor: (opts.color || COLORES.blue) + "22",
        borderWidth: 2.5,
        tension: 0.35,
        fill: opts.fill !== false,
        pointRadius: 4,
        pointHoverRadius: 6,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: opts.legend !== false },
        tooltip: {
          callbacks: {
            label: ctx => `${ctx.dataset.label}: ${formatNum(ctx.parsed.y, opts.format)}`,
          },
        },
      },
      scales: {
        x: { grid: { color: "#f1f5f9" } },
        y: {
          beginAtZero: opts.beginAtZero || false,
          grid: { color: "#f1f5f9" },
          ticks: { callback: v => formatNum(v, opts.format) },
        },
      },
    },
  });
  return chartInstances[id];
}

/* ---- Multilinea (varias CCAA a la vez) ---- */
function createMultiLineChart(id, datasets, labels, opts = {}) {
  destroyChart(id);
  const ctx = document.getElementById(id);
  if (!ctx) return;
  chartInstances[id] = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: datasets.map((d, i) => ({
        label: d.label,
        data: d.data,
        borderColor: d.color || PALETA[i % PALETA.length],
        backgroundColor: "transparent",
        borderWidth: 2,
        tension: 0.3,
        pointRadius: 3,
      })),
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: {
        legend: { position: "right", labels: { boxWidth: 12, font: { size: 11 } } },
        tooltip: {
          callbacks: {
            label: ctx => `${ctx.dataset.label}: ${formatNum(ctx.parsed.y, opts.format)}`,
          },
        },
      },
      scales: {
        x: { grid: { color: "#f1f5f9" } },
        y: {
          grid: { color: "#f1f5f9" },
          ticks: { callback: v => formatNum(v, opts.format) },
        },
      },
    },
  });
  return chartInstances[id];
}

/* ---- Barras horizontales (ranking) ---- */
function createBarRanking(id, labels, data, opts = {}) {
  destroyChart(id);
  const ctx = document.getElementById(id);
  if (!ctx) return;
  const colors = labels.map((_, i) =>
    i === 0 ? COLORES.danger : i < 3 ? COLORES.warning : COLORES.blue + "99"
  );
  chartInstances[id] = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label: opts.label || "Valor",
        data,
        backgroundColor: colors,
        borderRadius: 4,
      }],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => formatNum(ctx.parsed.x, opts.format),
          },
        },
      },
      scales: {
        x: {
          grid: { color: "#f1f5f9" },
          ticks: { callback: v => formatNum(v, opts.format) },
        },
        y: { grid: { display: false } },
      },
    },
  });
  return chartInstances[id];
}

/* ---- Barras agrupadas (antes/después o por partido) ---- */
function createGroupedBarChart(id, labels, datasets, opts = {}) {
  destroyChart(id);
  const ctx = document.getElementById(id);
  if (!ctx) return;
  chartInstances[id] = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: datasets.map((d, i) => ({
        label: d.label,
        data: d.data,
        backgroundColor: d.color || PALETA[i],
        borderRadius: 4,
      })),
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: "top" },
        tooltip: {
          callbacks: {
            label: ctx => `${ctx.dataset.label}: ${formatNum(ctx.parsed.y, opts.format)}`,
          },
        },
      },
      scales: {
        x: { grid: { display: false } },
        y: {
          grid: { color: "#f1f5f9" },
          ticks: { callback: v => formatNum(v, opts.format) },
        },
      },
    },
  });
  return chartInstances[id];
}

/* ---- Radar (comparativa CCAA) ---- */
function createRadarChart(id, labels, datasets) {
  destroyChart(id);
  const ctx = document.getElementById(id);
  if (!ctx) return;
  chartInstances[id] = new Chart(ctx, {
    type: "radar",
    data: {
      labels,
      datasets: datasets.map((d, i) => ({
        label: d.label,
        data: d.data,
        borderColor: PALETA[i % PALETA.length],
        backgroundColor: PALETA[i % PALETA.length] + "33",
        borderWidth: 2,
        pointRadius: 3,
      })),
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "right" } },
      scales: { r: { ticks: { display: false } } },
    },
  });
  return chartInstances[id];
}

/* ---- Dona (distribución por partido) ---- */
function createDoughnutChart(id, labels, data, colors) {
  destroyChart(id);
  const ctx = document.getElementById(id);
  if (!ctx) return;
  chartInstances[id] = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels,
      datasets: [{ data, backgroundColor: colors || PALETA, borderWidth: 2 }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "right" } },
    },
  });
  return chartInstances[id];
}

/* ---- Helpers de formato ---- */
function formatNum(v, format) {
  if (v === null || v === undefined) return "–";
  if (format === "millones") return `${(v / 1e6).toFixed(1)}M€`;
  if (format === "euros") return `${Number(v).toLocaleString("es-ES")} €`;
  if (format === "pct") return `${Number(v).toFixed(1)}%`;
  if (format === "dias") return `${Math.round(v)} días`;
  return Number(v).toLocaleString("es-ES");
}

function formatEuros(v) {
  if (v >= 1e9) return `${(v / 1e9).toFixed(2)} mil M€`;
  if (v >= 1e6) return `${(v / 1e6).toFixed(1)} M€`;
  if (v >= 1e3) return `${(v / 1e3).toFixed(0)} K€`;
  return `${v} €`;
}

/**
 * charts.js — ResumeLens Dashboard
 * Dynamic Chart.js rendering with filter support and chart-type switching.
 */

"use strict";

// ── Colour palettes ──────────────────────────────────────────────────────────
const PALETTE = {
  salary:   ["#4f8ef7","#6ea8ff","#92bbff","#b5cefd","#d0e3ff","#e5eeff","#f0f4ff",
             "#a78bfa","#c4b5fd","#ddd6fe","#ede9fe","#818cf8","#93c5fd","#7dd3fc","#67e8f9"],
  count:    ["#34d399","#6ee7b7","#a7f3d0","#d1fae5","#10b981","#059669","#047857",
             "#fbbf24","#f59e0b","#d97706","#b45309","#78350f","#84cc16","#65a30d","#4d7c0f"],
  age:      ["#f472b6","#ec4899","#db2777","#be185d","#9d174d","#831843","#500724",
             "#fb7185","#f43f5e","#e11d48","#be123c","#9f1239","#881337","#fda4af","#fecdd3"],
  skills:   ["#818cf8","#6366f1","#4f46e5","#4338ca","#3730a3","#312e81","#2e1065",
             "#a78bfa","#7c3aed","#6d28d9","#5b21b6","#4c1d95","#c4b5fd","#ddd6fe","#ede9fe"],
  company:  ["#2dd4bf","#14b8a6","#0d9488","#0f766e","#115e59","#134e4a"],
  experience:["#fb923c","#f97316","#ea580c","#dc2626","#c2410c","#9a3412",
              "#78350f","#fbbf24","#f59e0b","#d97706","#b45309","#92400e"],
  pie: [
    "#4f8ef7","#34d399","#a78bfa","#fb923c","#2dd4bf",
    "#f472b6","#818cf8","#fbbf24","#6ee7b7","#c4b5fd",
  ],
  multiline: ["#4f8ef7","#34d399","#a78bfa","#fb923c","#f472b6"],
};

const CHART_DEFAULTS = {
  responsive: true,
  maintainAspectRatio: true,
  animation: { duration: 600, easing: "easeInOutQuart" },
  plugins: {
    legend: {
      labels: {
        color: "#94a3b8",
        font: { family: "Inter", size: 11 },
        boxWidth: 12,
        padding: 16,
      },
    },
    tooltip: {
      backgroundColor: "rgba(15,22,40,0.95)",
      titleColor: "#e2e8f0",
      bodyColor: "#94a3b8",
      borderColor: "rgba(255,255,255,0.1)",
      borderWidth: 1,
      padding: 12,
      cornerRadius: 8,
    },
  },
  scales: {},
};

function darkScales() {
  return {
    x: {
      ticks: { color: "#64748b", font: { size: 11 } },
      grid:  { color: "rgba(255,255,255,0.05)" },
    },
    y: {
      ticks: { color: "#64748b", font: { size: 11 } },
      grid:  { color: "rgba(255,255,255,0.05)" },
    },
  };
}

// ── Chart registry ───────────────────────────────────────────────────────────
const chartInstances = {};

function destroyChart(id) {
  if (chartInstances[id]) {
    chartInstances[id].destroy();
    delete chartInstances[id];
  }
}

// ── Build a Chart.js config ──────────────────────────────────────────────────
function buildConfig(type, labels, datasets, extraOpts = {}) {
  const cfg = {
    type: type === "horizontalBar" ? "bar" : type,
    data: { labels, datasets },
    options: {
      ...JSON.parse(JSON.stringify(CHART_DEFAULTS)),
      ...extraOpts,
    },
  };

  const needsScales = !["pie", "doughnut", "polarArea"].includes(type);
  if (needsScales) {
    cfg.options.scales = darkScales();
    if (type === "horizontalBar") {
      cfg.options.indexAxis = "y";
    }
  }
  return cfg;
}

// ── Render individual charts ─────────────────────────────────────────────────

function renderBar(canvasId, data, paletteKey = "salary", currentType = "bar") {
  destroyChart(canvasId);
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  const colors = PALETTE[paletteKey] || PALETTE.salary;
  const isHoriz = currentType === "horizontalBar";

  const cfg = buildConfig(currentType, data.labels, [{
    label: data.title,
    data: data.values,
    backgroundColor: colors.map(c => c + "cc"),
    borderColor: colors,
    borderWidth: 1.5,
    borderRadius: 6,
  }]);

  if (isHoriz) {
    cfg.options.scales.y.ticks.maxTicksLimit = 15;
  } else {
    cfg.options.scales.x.ticks.maxRotation = 35;
    cfg.options.scales.x.ticks.minRotation = 0;
  }

  chartInstances[canvasId] = new Chart(ctx, cfg);
}

function renderPie(canvasId, data, type = "pie") {
  destroyChart(canvasId);
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  const cfg = buildConfig(type, data.labels, [{
    data: data.values,
    backgroundColor: PALETTE.pie.map(c => c + "cc"),
    borderColor: PALETTE.pie,
    borderWidth: 1.5,
    hoverOffset: 8,
  }]);

  chartInstances[canvasId] = new Chart(ctx, cfg);
}

function renderLine(canvasId, data, currentType = "line") {
  destroyChart(canvasId);
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  const isBar = currentType === "bar";
  const col = PALETTE.experience[0];

  const cfg = buildConfig(currentType, data.labels, [{
    label: "Avg Salary ($)",
    data: data.values,
    backgroundColor: isBar ? col + "99" : col + "22",
    borderColor: col,
    borderWidth: 2.5,
    fill: !isBar,
    tension: 0.4,
    pointBackgroundColor: col,
    pointRadius: 4,
    pointHoverRadius: 7,
  }]);

  chartInstances[canvasId] = new Chart(ctx, cfg);
}

function renderMultiLine(canvasId, data) {
  destroyChart(canvasId);
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  const datasets = (data.datasets || []).map((ds, i) => ({
    label: ds.label,
    data: ds.values,
    borderColor: PALETTE.multiline[i % PALETTE.multiline.length],
    backgroundColor: PALETTE.multiline[i % PALETTE.multiline.length] + "20",
    borderWidth: 2.5,
    fill: false,
    tension: 0.4,
    pointRadius: 3,
    pointHoverRadius: 6,
    spanGaps: true,
  }));

  const cfg = buildConfig("line", data.labels, datasets);
  chartInstances[canvasId] = new Chart(ctx, cfg);
}

function renderHorizontalBar(canvasId, data, paletteKey = "skills") {
  destroyChart(canvasId);
  const ctx = document.getElementById(canvasId);
  if (!ctx) return;

  const colors = PALETTE[paletteKey] || PALETTE.skills;
  const cfg = buildConfig("horizontalBar", data.labels, [{
    label: "Count",
    data: data.values,
    backgroundColor: colors.map(c => c + "cc"),
    borderColor: colors,
    borderWidth: 1.5,
    borderRadius: 4,
  }]);

  cfg.options.scales.y.ticks.maxTicksLimit = 20;
  chartInstances[canvasId] = new Chart(ctx, cfg);
}

// ── Render all charts from payload ──────────────────────────────────────────
const chartTypeState = {};   // tracks user-selected type per chart

function renderAllCharts(payload) {
  const s = chartTypeState;

  renderBar("salaryByCatChart",  payload.salary_by_category,       "salary",  s.salaryByCat  || "bar");
  renderPie("educationChart",    payload.education_distribution,              s.education    || "pie");
  renderLine("expSalaryChart",   payload.experience_vs_salary,                s.expSalary    || "line");
  renderBar("catCountChart",     payload.category_count,            "count",  s.catCount     || "bar");
  renderPie("genderChart",       payload.gender_distribution,    "doughnut");
  renderPie("employmentChart",   payload.employment_type,         s.employment || "polarArea");
  renderBar("ageChart",          payload.age_distribution,          "age");
  renderMultiLine("salaryTrendChart", payload.salary_trend_by_education);
  renderHorizontalBar("skillsChart", payload.top_skills, "skills");
  renderBar("companySizeChart",  payload.company_size_salary, "company");
}

// ── KPI updater ──────────────────────────────────────────────────────────────
function updateKPIs(kpis) {
  const fmt = n => new Intl.NumberFormat("en-US").format(n);
  const set = (id, val) => {
    const el = document.getElementById(id);
    if (el) el.textContent = val;
  };
  set("kpi_total",    fmt(kpis.total_resumes));
  set("kpi_salary",   "$" + fmt(kpis.avg_salary));
  set("kpi_exp",      kpis.avg_experience + " yrs");
  set("kpi_rating",   kpis.avg_rating);
  set("kpi_category", kpis.top_category);
  set("kpi_location", kpis.top_location);
  set("kpi_skills",   kpis.unique_skills);

  const countEl = document.getElementById("filterCount");
  if (countEl) countEl.textContent = `Showing ${fmt(kpis.total_resumes)} resumes`;
}

// ── Fetch data & refresh charts ──────────────────────────────────────────────
let fetchController = null;

function fetchAndRender(apiUrl, filters) {
  if (fetchController) fetchController.abort();
  fetchController = new AbortController();

  const overlay = document.getElementById("loadingOverlay");
  if (overlay) overlay.classList.remove("hidden");

  const params = new URLSearchParams(filters);
  const url    = `${apiUrl}?${params.toString()}`;

  fetch(url, { signal: fetchController.signal })
    .then(r => r.json())
    .then(data => {
      renderAllCharts(data);
      if (data.kpis) updateKPIs(data.kpis);
      if (overlay) overlay.classList.add("hidden");
    })
    .catch(err => {
      if (err.name !== "AbortError") {
        console.error("Chart fetch error:", err);
        if (overlay) overlay.classList.add("hidden");
      }
    });
}

// ── Read current filter values ────────────────────────────────────────────────
function readFilters() {
  return {
    category:   document.getElementById("f_category")?.value   || "All",
    education:  document.getElementById("f_education")?.value  || "All",
    location:   document.getElementById("f_location")?.value   || "All",
    gender:     document.getElementById("f_gender")?.value     || "All",
    employment: document.getElementById("f_employment")?.value || "All",
    exp_min:    document.getElementById("f_exp_min")?.value    || "",
    exp_max:    document.getElementById("f_exp_max")?.value    || "",
  };
}

// ── Chart type-switch buttons ─────────────────────────────────────────────────
function initChartTypeButtons(apiUrl) {
  document.querySelectorAll(".chart-type-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const chartKey = btn.dataset.chart;
      const newType  = btn.dataset.type;

      // mark active
      btn.closest(".chart-actions").querySelectorAll(".chart-type-btn").forEach(b => {
        b.classList.remove("active");
      });
      btn.classList.add("active");

      // save user's preference
      chartTypeState[chartKey] = newType;

      // re-fetch
      fetchAndRender(apiUrl, readFilters());
    });
  });
}

// ── Debounce helper ───────────────────────────────────────────────────────────
function debounce(fn, ms) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), ms);
  };
}

// ── Reset filters ─────────────────────────────────────────────────────────────
function resetAllFilters(apiUrl) {
  ["f_category","f_education","f_location","f_gender","f_employment"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = "All";
  });
  ["f_exp_min","f_exp_max"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = "";
  });
  fetchAndRender(apiUrl, readFilters());
}

// ── Main init (called from dashboard.html) ───────────────────────────────────
function initDashboard(apiUrl, initialFilters) {
  // Initial load
  fetchAndRender(apiUrl, initialFilters);

  // Wire up filter change handlers
  const debouncedFetch = debounce(() => fetchAndRender(apiUrl, readFilters()), 350);

  ["f_category","f_education","f_location","f_gender","f_employment"].forEach(id => {
    document.getElementById(id)?.addEventListener("change", debouncedFetch);
  });
  ["f_exp_min","f_exp_max"].forEach(id => {
    document.getElementById(id)?.addEventListener("input", debouncedFetch);
  });

  // Reset button
  document.getElementById("resetFilters")?.addEventListener("click", () => {
    resetAllFilters(apiUrl);
  });

  // Chart type-switch buttons
  initChartTypeButtons(apiUrl);
}

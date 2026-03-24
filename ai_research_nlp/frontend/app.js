const HISTORY_KEY = "omniscience_history_v1";

const queryInput = document.getElementById("queryInput");
const runBtn = document.getElementById("runBtn");
const topK = document.getElementById("topK");
const topKVal = document.getElementById("topKVal");

const statusEl = document.getElementById("status");
const statusText = document.getElementById("statusText");
const errorBox = document.getElementById("errorBox");

const resultsEl = document.getElementById("results");
const faithValEl = document.getElementById("faithVal");
const relevanceValEl = document.getElementById("relevanceVal");
const auditReasoningEl = document.getElementById("auditReasoning");
const mapEl = document.getElementById("map");
const summaryTextEl = document.getElementById("summaryText");
const gapsTextEl = document.getElementById("gapsText");
const sourcesEl = document.getElementById("sources");
const historyListEl = document.getElementById("historyList");

let state = {
  history: [],
  current: null,
  topK: Number(topK.value || 5),
};

const PLOT_FONT = '"Inter", system-ui, sans-serif';
const PLOT_PAPER = "#f1f5f9";
const PLOT_GRID = "rgba(79, 70, 229, 0.12)";

function showError(msg) {
  errorBox.textContent = msg;
  errorBox.classList.remove("hidden");
}

function clearError() {
  errorBox.textContent = "";
  errorBox.classList.add("hidden");
}

function setStatus(text, visible) {
  statusText.textContent = text;
  if (visible) statusEl.classList.remove("hidden");
  else statusEl.classList.add("hidden");
}

function loadHistory() {
  try {
    const raw = sessionStorage.getItem(HISTORY_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function saveHistory() {
  sessionStorage.setItem(HISTORY_KEY, JSON.stringify(state.history));
}

function setHistoryActive(entry) {
  historyListEl.querySelectorAll(".history-item").forEach((btn) => {
    btn.classList.toggle("history-item--active", btn.dataset.query === (entry && entry.query));
  });
}

function renderHistory() {
  historyListEl.innerHTML = "";
  if (state.history.length === 0) {
    const empty = document.createElement("p");
    empty.className = "empty-hint";
    empty.textContent = "No recent topics yet.";
    historyListEl.appendChild(empty);
    return;
  }

  const reversed = [...state.history].reverse();
  reversed.forEach((item) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "history-item";
    const q = item && item.query ? String(item.query) : "";
    btn.dataset.query = q;
    btn.textContent = q.length > 40 ? `${q.slice(0, 40)}…` : q || "(empty)";
    btn.onclick = () => {
      state.current = item;
      setHistoryActive(item);
      renderResults();
    };
    historyListEl.appendChild(btn);
  });

  if (state.current) setHistoryActive(state.current);
}

function renderResults() {
  if (!state.current) return;
  const entry = state.current;

  resultsEl.classList.remove("hidden");
  setHistoryActive(entry);

  const acc = entry.accuracy || {};
  const faith = Math.round((acc.faithfulness || 0) * 100);
  const rel = Math.round((acc.relevance || 0) * 100);

  faithValEl.textContent = `${faith}%`;
  relevanceValEl.textContent = `${rel}%`;
  auditReasoningEl.textContent = acc.reasoning || "—";

  summaryTextEl.textContent = entry.summary || "";
  gapsTextEl.textContent = entry.gaps || "";

  renderSemanticMap(entry.plot);
  renderSources(entry.findings || []);

  resultsEl.scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderSemanticMap(plot) {
  if (!plot || !Array.isArray(plot.points) || plot.points.length === 0) {
    mapEl.innerHTML = `<div class="chart-placeholder">Map needs more items. Increase how many you retrieve.</div>`;
    return;
  }

  const points = plot.points;
  const queryPoint = points.find((p) => p.type === "Query");
  const paperPoints = points.filter((p) => p.type === "Paper");

  const traces = [];
  if (queryPoint) {
    traces.push({
      x: [queryPoint.x],
      y: [queryPoint.y],
      mode: "markers+text",
      name: "Query",
      marker: { color: "#f43f5e", size: 12, line: { width: 2, color: "#fff" } },
      text: ["QUERY"],
      textposition: "top center",
      textfont: { family: PLOT_FONT, size: 11, color: "#171717" },
      hovertext: [queryPoint.label],
      hoverinfo: "text",
    });
  }

  traces.push({
    x: paperPoints.map((p) => p.x),
    y: paperPoints.map((p) => p.y),
    mode: "markers+text",
    name: "Papers",
    marker: { color: "#6366f1", size: 9, line: { width: 1, color: "#fff" } },
    text: paperPoints.map((p) => p.id),
    textposition: "top center",
    textfont: { family: PLOT_FONT, size: 10, color: "#171717" },
    hovertext: paperPoints.map((p) => p.label),
    hoverinfo: "text",
  });

  const layout = {
    title: {
      text: "Semantic map",
      font: { family: PLOT_FONT, size: 13, color: "#312e81" },
    },
    showlegend: true,
    height: 400,
    margin: { l: 12, r: 12, t: 48, b: 12 },
    paper_bgcolor: PLOT_PAPER,
    plot_bgcolor: PLOT_PAPER,
    font: { family: PLOT_FONT, color: "#737373" },
    xaxis: {
      visible: true,
      showgrid: true,
      gridcolor: PLOT_GRID,
      zeroline: false,
      tickfont: { size: 10 },
    },
    yaxis: {
      visible: true,
      showgrid: true,
      gridcolor: PLOT_GRID,
      zeroline: false,
      tickfont: { size: 10 },
    },
    legend: {
      orientation: "h",
      yanchor: "bottom",
      y: 1.02,
      xanchor: "right",
      x: 1,
      font: { size: 11 },
    },
  };

  const config = { displayModeBar: true, responsive: true, displaylogo: false, modeBarButtonsToRemove: ["lasso2d", "select2d"] };

  Plotly.newPlot(mapEl, traces, layout, config);
}

function renderSources(findings) {
  sourcesEl.innerHTML = "";
  if (!findings || findings.length === 0) {
    const p = document.createElement("p");
    p.className = "empty-hint";
    p.textContent = "No sources.";
    sourcesEl.appendChild(p);
    return;
  }

  findings.forEach((p) => {
    const details = document.createElement("details");
    details.className = "source-item";

    const title = `${p.id ? `[${p.id}] ` : ""}${p.title || "Untitled"}`;
    const sum = document.createElement("summary");
    sum.textContent = title;
    details.appendChild(sum);

    const body = document.createElement("div");
    body.className = "source-body";

    const dist = document.createElement("div");
    dist.className = "source-distance";
    dist.textContent = `Score: ${typeof p.distance === "number" ? p.distance.toFixed(4) : p.distance ?? "—"}`;
    body.appendChild(dist);

    const absWrap = document.createElement("p");
    absWrap.className = "source-abstract";
    const strong = document.createElement("strong");
    strong.textContent = "Abstract ";
    absWrap.appendChild(strong);
    absWrap.appendChild(document.createTextNode(p.abstract || "N/A"));
    body.appendChild(absWrap);

    details.appendChild(body);
    sourcesEl.appendChild(details);
  });
}

async function runResearch() {
  clearError();
  const q = queryInput.value.trim();
  if (!q) {
    showError("Please enter a topic.");
    queryInput.focus();
    return;
  }

  runBtn.disabled = true;
  setStatus("Processing…", true);

  try {
    const res = await fetch("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query: q, top_k: state.topK }),
    });
    const data = await res.json();
    if (!res.ok || !data.ok) {
      throw new Error(data.error || "Request failed.");
    }

    state.current = data.entry;
    state.history.push(data.entry);
    saveHistory();

    renderHistory();
    renderResults();
  } catch (err) {
    showError(String(err.message || err));
  } finally {
    setStatus("", false);
    runBtn.disabled = false;
  }
}

function init() {
  state.history = loadHistory();
  if (state.history.length > 0) {
    state.current = state.history[state.history.length - 1];
  }
  renderHistory();
  if (state.current) {
    renderResults();
  }

  topKVal.textContent = String(state.topK);
  topK.addEventListener("input", () => {
    state.topK = Number(topK.value);
    topKVal.textContent = String(state.topK);
  });

  runBtn.addEventListener("click", runResearch);
  queryInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") runResearch();
  });
}

init();

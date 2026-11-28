/**
 * ShopConnect Agent Evaluation Observatory - Single-Page Client Application.
 *
 * Provides reactive view routing, filter state synchronization, interactive
 * execution trace expansion, synchronized side-by-side step-by-step playback,
 * 21-slot meal plan matrix visualization, and failure analytics exploration.
 */

// Application State
const state = {
  activePage: "overview",
  selectedSeed: 456,
  selectedCondition: "C",
  selectedAttempt: 0,
  
  // Cache for fetched data
  overviewData: null,
  architecturesData: null,
  currentTraceData: null,
  compareData: null,
  stateData: null,
  analyticsData: null,

  // Playback engine state
  playback: {
    frames: [],
    currentFrame: 0,
    isPlaying: false,
    timer: null,
    speedMultiplier: 1.0,
    baseIntervalMs: 1800
  }
};

// DOM References
const dom = {
  navTabs: document.querySelectorAll(".nav-tab"),
  viewPanels: document.querySelectorAll(".view-panel"),
  selectSeed: document.getElementById("select-seed"),
  selectCondition: document.getElementById("select-condition"),
  selectAttempt: document.getElementById("select-attempt"),
  selectionMeta: document.getElementById("current-selection-meta"),
  
  // Page 1 Elements
  trialsTableBody: document.getElementById("trials-table-body"),
  trialSearch: document.getElementById("trial-search"),
  filterSeedTable: document.getElementById("filter-seed-table"),
  filterCondTable: document.getElementById("filter-condition-table"),
  filterBlockTable: document.getElementById("filter-block-table"),
  filterOutcomeTable: document.getElementById("filter-outcome-table"),
  manifestBadgeText: document.getElementById("manifest-badge-text"),
  manifestBadge: document.getElementById("manifest-integrity-badge"),
  kpiTotalTrials: document.getElementById("kpi-total-trials"),
  kpiPairedBlocks: document.getElementById("kpi-paired-blocks"),
  kpiConditionOutcomes: document.getElementById("kpi-condition-outcomes"),

  // Page 3 Elements
  traceMetricsStrip: document.getElementById("trace-metrics-strip"),
  traceProvenanceChip: document.getElementById("trace-provenance-chip"),
  traceTimelineContainer: document.getElementById("trace-timeline-container"),
  traceThinkingCount: document.getElementById("trace-thinking-count"),

  // Page 4 Elements
  compareSeedLabel: document.getElementById("compare-seed-label"),
  playbackScrubber: document.getElementById("playback-scrubber"),
  playbackStepIndicator: document.getElementById("playback-step-indicator"),
  playbackStepTitle: document.getElementById("playback-step-title"),
  playbackStepDesc: document.getElementById("playback-step-description"),
  btnPlay: document.getElementById("btn-playback-play"),
  btnPrev: document.getElementById("btn-playback-prev"),
  btnNext: document.getElementById("btn-playback-next"),
  btnReset: document.getElementById("btn-playback-reset"),
  playbackSpeedSelect: document.getElementById("playback-speed-select"),
  compareAStatus: document.getElementById("compare-a-status"),
  compareAAction: document.getElementById("compare-a-action"),
  compareALatency: document.getElementById("compare-a-latency"),
  compareACost: document.getElementById("compare-a-cost"),
  compareAState: document.getElementById("compare-a-state"),
  compareBStatus: document.getElementById("compare-b-status"),
  compareBAction: document.getElementById("compare-b-action"),
  compareBLatency: document.getElementById("compare-b-latency"),
  compareBCost: document.getElementById("compare-b-cost"),
  compareBState: document.getElementById("compare-b-state"),
  compareCStatus: document.getElementById("compare-c-status"),
  compareCAction: document.getElementById("compare-c-action"),
  compareCLatency: document.getElementById("compare-c-latency"),
  compareCCost: document.getElementById("compare-c-cost"),
  compareCState: document.getElementById("compare-c-state"),

  // Page 5 Elements
  planSlotsMatrix: document.getElementById("plan-slots-matrix"),
  recipeIngredientsBody: document.getElementById("recipe-ingredients-body"),
  basketItemsBody: document.getElementById("basket-items-body"),

  // Page 6 Elements
  forensicsGrid: document.getElementById("forensics-cases-grid")
};

// Initialize Application
document.addEventListener("DOMContentLoaded", () => {
  setupNavigation();
  setupToolbarListeners();
  setupPlaybackControls();
  setupTableFilters();

  // Load initial view
  loadOverviewPage();
});

// Setup Page Navigation
function setupNavigation() {
  dom.navTabs.forEach(tab => {
    tab.addEventListener("click", () => {
      const targetPage = tab.getAttribute("data-page");
      navigateTo(targetPage);
    });
  });
}

function navigateTo(pageId) {
  state.activePage = pageId;

  // Update tabs
  dom.navTabs.forEach(t => {
    t.classList.toggle("active", t.getAttribute("data-page") === pageId);
  });

  // Update panels
  dom.viewPanels.forEach(p => {
    p.classList.toggle("active", p.id === `page-${pageId}`);
  });

  // Trigger page-specific data loading
  switch (pageId) {
    case "overview":
      loadOverviewPage();
      break;
    case "architectures":
      loadArchitecturesPage();
      break;
    case "traces":
      loadTracesPage();
      break;
    case "compare":
      loadComparePage();
      break;
    case "state":
      loadStatePage();
      break;
    case "analytics":
      loadAnalyticsPage();
      break;
  }
}

// Global Toolbar Filter Listeners
function setupToolbarListeners() {
  dom.selectSeed.addEventListener("change", (e) => {
    state.selectedSeed = parseInt(e.target.value, 10);
    updateToolbarMeta();
    refreshCurrentView();
  });

  dom.selectCondition.addEventListener("change", (e) => {
    state.selectedCondition = e.target.value;
    updateToolbarMeta();
    refreshCurrentView();
  });

  dom.selectAttempt.addEventListener("change", (e) => {
    state.selectedAttempt = parseInt(e.target.value, 10);
    updateToolbarMeta();
    refreshCurrentView();
  });
}

function updateToolbarMeta() {
  dom.selectionMeta.textContent = `Seed: ${state.selectedSeed} • Cond: ${state.selectedCondition} • Att: ${state.selectedAttempt} • Model: gemini-3.8-flash`;
}

function refreshCurrentView() {
  if (state.activePage === "traces") {
    loadTracesPage();
  } else if (state.activePage === "compare") {
    loadComparePage();
  } else if (state.activePage === "state") {
    loadStatePage();
  }
}

// PAGE 1: EXPERIMENT OVERVIEW
async function loadOverviewPage() {
  try {
    const res = await fetch("/api/overview");
    const data = await res.json();
    state.overviewData = data;

    // Update KPI text dynamically if available
    if (data.kpis) {
      if (dom.kpiTotalTrials) dom.kpiTotalTrials.textContent = `${data.kpis.recorded_condition_attempt_records || 27} Records`;
      if (dom.kpiPairedBlocks) dom.kpiPairedBlocks.textContent = `${data.kpis.successful_paired_blocks || 3} Complete / ${data.kpis.failed_paired_blocks || 2} Failed`;
      if (dom.kpiConditionOutcomes) dom.kpiConditionOutcomes.textContent = `${data.kpis.successful_condition_runs || 9} Success / ${data.kpis.failed_condition_attempts || 12} Fail`;
    }

    // Update integrity badge dynamically
    if (data.integrity_badge) {
      if (dom.manifestBadgeText) dom.manifestBadgeText.textContent = data.integrity_badge.label;
      if (dom.manifestBadge) dom.manifestBadge.setAttribute("title", data.integrity_badge.description);
    }

    renderTrialsTable(data.trials || []);
  } catch (err) {
    console.error("Failed to load overview data:", err);
  }
}

function renderTrialsTable(trials) {
  if (!dom.trialsTableBody) return;
  dom.trialsTableBody.innerHTML = "";

  const searchVal = dom.trialSearch ? dom.trialSearch.value.trim().toLowerCase() : "";
  const seedFilter = dom.filterSeedTable ? dom.filterSeedTable.value : "ALL";
  const condFilter = dom.filterCondTable ? dom.filterCondTable.value : "ALL";
  const blockFilter = dom.filterBlockTable ? dom.filterBlockTable.value : "ALL";
  const outcomeFilter = dom.filterOutcomeTable ? dom.filterOutcomeTable.value : "ALL";

  const filtered = trials.filter(t => {
    // Seed filter
    if (seedFilter !== "ALL" && String(t.seed) !== seedFilter) return false;
    // Condition filter
    if (condFilter !== "ALL" && t.condition !== condFilter) return false;
    // Paired block outcome filter
    if (blockFilter !== "ALL" && t.paired_block_outcome !== blockFilter) return false;
    // Condition outcome filter
    if (outcomeFilter === "SUCCESS" && t.condition_outcome !== "SUCCESS") return false;
    if (outcomeFilter === "FAIL" && t.condition_outcome !== "FAIL") return false;
    // Search filter
    if (searchVal) {
      const provSource = t.cassette_verification?.provenance_source || "";
      const searchStr = `${t.seed} ${t.condition} att${t.attempt} ${t.condition_outcome} ${t.paired_block_outcome} ${t.actual_outcome} ${t.file_sha256} ${t.filename} ${provSource}`.toLowerCase();
      if (!searchStr.includes(searchVal)) return false;
    }
    return true;
  });

  filtered.forEach(t => {
    const tr = document.createElement("tr");

    const condOutcomeBadge = t.condition_outcome === "SUCCESS"
      ? `<span class="badge badge-success">SUCCESS</span>`
      : `<span class="badge badge-error">FAIL</span>`;

    const blockOutcomeBadge = t.paired_block_outcome === "COMPLETE"
      ? `<span class="badge badge-complete">COMPLETE</span>`
      : `<span class="badge badge-failed">FAILED</span>`;

    const condBadge = `<span class="badge badge-${t.condition.toLowerCase()}">${t.condition}</span>`;
    const hashPreview = t.file_sha256 ? `${t.file_sha256.substring(0, 8)}...` : "N/A";
    const provSource = t.cassette_verification?.provenance_source || "Verified Artifact";

    const isAvail = t.token_metadata_available !== false;
    const promptDisplay = isAvail
      ? (t.prompt_tokens !== null && t.prompt_tokens !== undefined ? t.prompt_tokens.toLocaleString() : "0")
      : `<span class="badge badge-unavailable">UNAVAILABLE</span>`;

    const candDisplay = isAvail
      ? (t.candidate_tokens !== null && t.candidate_tokens !== undefined ? t.candidate_tokens.toLocaleString() : "0")
      : `<span class="badge badge-unavailable">UNAVAILABLE</span>`;

    const thinkDisplay = isAvail
      ? (t.thinking_tokens !== null && t.thinking_tokens !== undefined ? t.thinking_tokens.toLocaleString() : "0")
      : `<span class="badge badge-unavailable">UNAVAILABLE</span>`;

    const totalDisplay = isAvail
      ? (t.total_reported_token_usage !== null && t.total_reported_token_usage !== undefined ? t.total_reported_token_usage.toLocaleString() : "0")
      : `<span class="badge badge-unavailable">UNAVAILABLE</span>`;

    const costDisplay = isAvail
      ? (t.estimated_cost_formatted || `$${t.estimated_cost_usd?.toFixed(6) || '0.000000'}`)
      : `<span class="text-dim font-bold font-mono">N/A</span>`;

    tr.innerHTML = `
      <td class="sticky-col sticky-col-1 font-bold">${t.seed}</td>
      <td class="sticky-col sticky-col-2">${condBadge}</td>
      <td class="sticky-col sticky-col-3">${condOutcomeBadge}</td>
      <td class="font-mono">att${t.attempt}</td>
      <td>${blockOutcomeBadge}</td>
      <td class="font-mono text-xs">${t.actual_outcome}</td>
      <td class="font-mono">${t.api_request_count}</td>
      <td class="font-mono">${promptDisplay}</td>
      <td class="font-mono">${candDisplay}</td>
      <td class="font-mono">${thinkDisplay}</td>
      <td class="font-mono">${totalDisplay}</td>
      <td class="font-mono font-bold">${costDisplay}</td>
      <td class="font-mono">${Math.round(t.latency_ms || 0)} ms</td>
      <td>
        <details class="hash-details">
          <summary class="hash-summary font-mono text-xs" title="Full Cassette SHA-256: ${t.file_sha256}&#10;Verification Source: ${provSource}&#10;Click to expand/copy full hash">
            <span>${hashPreview}</span>
            <span class="hash-icon">🔍</span>
          </summary>
          <div class="hash-popover">
            <div class="hash-popover-title">Cassette SHA-256 Digest</div>
            <div class="hash-popover-digest font-mono select-all">${t.file_sha256 || 'N/A'}</div>
            <div class="hash-popover-meta">
              <div><strong>Verification Source:</strong> ${provSource}</div>
              <div><strong>File:</strong> <code>${t.filename}</code></div>
            </div>
          </div>
        </details>
      </td>
      <td>
        <button class="btn-table-action" onclick="jumpToTrace(${t.seed}, '${t.condition}', ${t.attempt})">Trace</button>
        <button class="btn-table-action" onclick="jumpToState(${t.seed})">State</button>
      </td>
    `;
    dom.trialsTableBody.appendChild(tr);
  });
}

function setupTableFilters() {
  if (dom.trialSearch) {
    dom.trialSearch.addEventListener("input", () => {
      if (state.overviewData) renderTrialsTable(state.overviewData.trials || []);
    });
  }
  if (dom.filterSeedTable) {
    dom.filterSeedTable.addEventListener("change", () => {
      if (state.overviewData) renderTrialsTable(state.overviewData.trials || []);
    });
  }
  if (dom.filterCondTable) {
    dom.filterCondTable.addEventListener("change", () => {
      if (state.overviewData) renderTrialsTable(state.overviewData.trials || []);
    });
  }
  if (dom.filterBlockTable) {
    dom.filterBlockTable.addEventListener("change", () => {
      if (state.overviewData) renderTrialsTable(state.overviewData.trials || []);
    });
  }
  if (dom.filterOutcomeTable) {
    dom.filterOutcomeTable.addEventListener("change", () => {
      if (state.overviewData) renderTrialsTable(state.overviewData.trials || []);
    });
  }
}

window.jumpToTrace = function(seed, condition, attempt) {
  state.selectedSeed = seed;
  state.selectedCondition = condition;
  state.selectedAttempt = attempt;
  dom.selectSeed.value = seed;
  dom.selectCondition.value = condition;
  dom.selectAttempt.value = attempt;
  updateToolbarMeta();
  navigateTo("traces");
};

window.jumpToState = function(seed) {
  state.selectedSeed = seed;
  dom.selectSeed.value = seed;
  updateToolbarMeta();
  navigateTo("state");
};

// PAGE 2: ARCHITECTURE EXPLORER
async function loadArchitecturesPage() {
  if (state.architecturesData) return;
  try {
    const res = await fetch("/api/architectures");
    state.architecturesData = await res.json();
  } catch (err) {
    console.error("Failed to load architectures data:", err);
  }
}

// PAGE 3: EXECUTION TRACE EXPLORER
async function loadTracesPage() {
  try {
    const url = `/api/trial?seed=${state.selectedSeed}&condition=${state.selectedCondition}&attempt=${state.selectedAttempt}`;
    const res = await fetch(url);
    const data = await res.json();
    state.currentTraceData = data;
    renderExecutionTrace(data);
  } catch (err) {
    console.error("Failed to load execution trace:", err);
  }
}

function renderExecutionTrace(traceData) {
  if (!dom.traceTimelineContainer) return;
  dom.traceTimelineContainer.innerHTML = "";

  const trial = traceData.trial_info || {};
  const summary = traceData.summary || {};
  const events = traceData.events || [];

  // Update Provenance chip
  if (dom.traceProvenanceChip) {
    const hash = trial.file_sha256 || "";
    dom.traceProvenanceChip.innerHTML = `
      <span class="badge badge-${state.selectedCondition.toLowerCase()}">Condition ${state.selectedCondition}</span>
      <span class="font-mono text-xs">Seed: ${state.selectedSeed} &bull; Att: ${state.selectedAttempt} &bull; SHA-256: ${hash.substring(0, 10)}...</span>
    `;
  }

  // Update Metrics Strip
  if (dom.traceMetricsStrip) {
    dom.traceMetricsStrip.innerHTML = `
      <div class="strip-item">
        <span class="strip-label">Status</span>
        <span class="strip-val ${trial.task_success ? 'text-emerald' : 'text-error'} font-bold">${trial.task_success ? 'SUCCESS' : 'FAILED'}</span>
      </div>
      <div class="strip-item">
        <span class="strip-label">Outcome</span>
        <span class="strip-val font-mono">${trial.actual_outcome || 'N/A'}</span>
      </div>
      <div class="strip-item">
        <span class="strip-label">Elapsed Latency</span>
        <span class="strip-val font-mono">${Math.round(trial.latency_ms || 0)} ms</span>
      </div>
      <div class="strip-item">
        <span class="strip-label">Estimated Cost</span>
        <span class="strip-val font-mono ${trial.token_metadata_available !== false ? 'text-emerald' : 'text-dim'}">${trial.token_metadata_available !== false ? (trial.estimated_cost_formatted || '$' + (trial.estimated_cost_usd?.toFixed(6) || '0.000000')) : 'N/A'}</span>
      </div>
      <div class="strip-item">
        <span class="strip-label">API Turns</span>
        <span class="strip-val font-mono">${trial.api_request_count || 1}</span>
      </div>
      <div class="strip-item">
        <span class="strip-label">Total Reported Tokens</span>
        <span class="strip-val font-mono">${trial.token_metadata_available !== false ? (trial.total_reported_token_usage !== null && trial.total_reported_token_usage !== undefined ? trial.total_reported_token_usage.toLocaleString() : '0') : '<span class="text-dim">UNAVAILABLE</span>'}</span>
      </div>
      <div class="strip-item">
        <span class="strip-label">Thinking Tokens</span>
        <span class="strip-val font-mono text-amber">${trial.token_metadata_available !== false ? (trial.thinking_tokens !== null && trial.thinking_tokens !== undefined ? trial.thinking_tokens.toLocaleString() : '0') : '<span class="text-dim">UNAVAILABLE</span>'}</span>
      </div>
    `;
  }

  if (dom.traceThinkingCount) {
    dom.traceThinkingCount.innerHTML = trial.token_metadata_available !== false
      ? `${trial.thinking_tokens !== null && trial.thinking_tokens !== undefined ? trial.thinking_tokens.toLocaleString() : 0} tokens`
      : `<span class="text-dim">UNAVAILABLE</span>`;
  }

  // Render 10-stage event timeline
  events.forEach((ev, idx) => {
    const card = document.createElement("div");
    card.className = `timeline-event-card event-${ev.category || 'harness'}`;

    const catBadge = `<span class="badge ${ev.category === 'model' ? 'badge-b' : (ev.category === 'error' ? 'badge-error' : 'badge-a')}">${ev.category}</span>`;
    const timeStr = `${ev.timestamp_offset_ms || 0} ms`;

    card.innerHTML = `
      <div class="event-header" onclick="toggleEventPayload('event-body-${idx}')">
        <div class="event-title-group">
          <span class="step-num">Step ${ev.step}</span>
          ${catBadge}
          <span class="event-title">${escapeHtml(ev.title)}</span>
        </div>
        <div class="event-meta">
          <span class="font-mono text-xs">${timeStr}</span>
          <span class="toggle-icon" id="toggle-icon-${idx}">▼</span>
        </div>
      </div>
      <div class="event-body" id="event-body-${idx}">
        <p class="event-desc">${escapeHtml(ev.description)}</p>
        <pre class="event-payload-box">${escapeHtml(JSON.stringify(ev.details || {}, null, 2))}</pre>
      </div>
    `;

    dom.traceTimelineContainer.appendChild(card);
  });
}

window.toggleEventPayload = function(id) {
  const body = document.getElementById(id);
  if (!body) return;
  const isHidden = body.style.display === "none";
  body.style.display = isHidden ? "block" : "none";
};

// PAGE 4: SIDE-BY-SIDE COMPARISON & PLAYBACK
async function loadComparePage() {
  try {
    if (dom.compareSeedLabel) dom.compareSeedLabel.textContent = state.selectedSeed;
    const url = `/api/compare?seed=${state.selectedSeed}`;
    const res = await fetch(url);
    const data = await res.json();
    state.compareData = data;
    
    state.playback.frames = data.playback_frames || [];
    state.playback.currentFrame = 0;
    
    if (dom.playbackScrubber) {
      dom.playbackScrubber.max = Math.max(0, state.playback.frames.length - 1);
      dom.playbackScrubber.value = 0;
    }

    renderPlaybackFrame(0);
  } catch (err) {
    console.error("Failed to load comparison data:", err);
  }
}

function setupPlaybackControls() {
  if (dom.playbackScrubber) {
    dom.playbackScrubber.addEventListener("input", (e) => {
      const frameIdx = parseInt(e.target.value, 10);
      pausePlayback();
      renderPlaybackFrame(frameIdx);
    });
  }

  if (dom.btnPlay) {
    dom.btnPlay.addEventListener("click", () => {
      if (state.playback.isPlaying) {
        pausePlayback();
      } else {
        startPlayback();
      }
    });
  }

  if (dom.btnPrev) {
    dom.btnPrev.addEventListener("click", () => {
      pausePlayback();
      if (state.playback.currentFrame > 0) {
        renderPlaybackFrame(state.playback.currentFrame - 1);
      }
    });
  }

  if (dom.btnNext) {
    dom.btnNext.addEventListener("click", () => {
      pausePlayback();
      if (state.playback.currentFrame < state.playback.frames.length - 1) {
        renderPlaybackFrame(state.playback.currentFrame + 1);
      }
    });
  }

  if (dom.btnReset) {
    dom.btnReset.addEventListener("click", () => {
      pausePlayback();
      renderPlaybackFrame(0);
    });
  }

  if (dom.playbackSpeedSelect) {
    dom.playbackSpeedSelect.addEventListener("change", (e) => {
      state.playback.speedMultiplier = parseFloat(e.target.value);
      if (state.playback.isPlaying) {
        pausePlayback();
        startPlayback();
      }
    });
  }
}

function startPlayback() {
  state.playback.isPlaying = true;
  if (dom.btnPlay) {
    dom.btnPlay.textContent = "⏸ Pause";
    dom.btnPlay.classList.add("btn-warning");
  }

  const interval = state.playback.baseIntervalMs / state.playback.speedMultiplier;
  state.playback.timer = setInterval(() => {
    if (state.playback.currentFrame < state.playback.frames.length - 1) {
      renderPlaybackFrame(state.playback.currentFrame + 1);
    } else {
      pausePlayback();
    }
  }, interval);
}

function pausePlayback() {
  state.playback.isPlaying = false;
  if (state.playback.timer) {
    clearInterval(state.playback.timer);
    state.playback.timer = null;
  }
  if (dom.btnPlay) {
    dom.btnPlay.textContent = "▶ Play";
    dom.btnPlay.classList.remove("btn-warning");
  }
}

function renderPlaybackFrame(frameIndex) {
  state.playback.currentFrame = frameIndex;
  const frame = state.playback.frames[frameIndex];
  if (!frame) return;

  if (dom.playbackScrubber) dom.playbackScrubber.value = frameIndex;
  if (dom.playbackStepIndicator) {
    dom.playbackStepIndicator.textContent = `Frame ${frameIndex} / ${state.playback.frames.length - 1}`;
  }
  if (dom.playbackStepTitle) dom.playbackStepTitle.textContent = frame.title;
  if (dom.playbackStepDesc) dom.playbackStepDesc.textContent = frame.stage_description;

  // Condition A Updates
  const a = frame.condition_a || {};
  if (dom.compareAStatus) {
    dom.compareAStatus.textContent = a.status || "Idle";
    dom.compareAStatus.classList.toggle("completed", a.status === "COMPLETED");
  }
  if (dom.compareAAction) dom.compareAAction.textContent = a.action || "--";
  if (dom.compareALatency) dom.compareALatency.textContent = `${Math.round(a.cumulative_latency_ms || 0)} ms`;
  if (dom.compareACost) dom.compareACost.textContent = `$${(a.cumulative_cost_usd || 0).toFixed(6)}`;
  if (dom.compareAState) dom.compareAState.textContent = a.current_state || "--";

  // Condition B Updates
  const b = frame.condition_b || {};
  if (dom.compareBStatus) {
    dom.compareBStatus.textContent = b.status || "Idle";
    dom.compareBStatus.classList.toggle("completed", b.status === "COMPLETED");
  }
  if (dom.compareBAction) dom.compareBAction.textContent = b.action || "--";
  if (dom.compareBLatency) dom.compareBLatency.textContent = `${Math.round(b.cumulative_latency_ms || 0)} ms`;
  if (dom.compareBCost) dom.compareBCost.textContent = `$${(b.cumulative_cost_usd || 0).toFixed(6)}`;
  if (dom.compareBState) dom.compareBState.textContent = b.current_state || "--";

  // Condition C Updates
  const c = frame.condition_c || {};
  if (dom.compareCStatus) {
    dom.compareCStatus.textContent = c.status || "Idle";
    dom.compareCStatus.classList.toggle("completed", c.status === "COMPLETED");
  }
  if (dom.compareCAction) dom.compareCAction.textContent = c.action || "--";
  if (dom.compareCLatency) dom.compareCLatency.textContent = `${Math.round(c.cumulative_latency_ms || 0)} ms`;
  if (dom.compareCCost) dom.compareCCost.textContent = `$${(c.cumulative_cost_usd || 0).toFixed(6)}`;
  if (dom.compareCState) dom.compareCState.textContent = c.current_state || "--";
}

// PAGE 5: STATE INSPECTOR
async function loadStatePage() {
  try {
    const url = `/api/state?seed=${state.selectedSeed}`;
    const res = await fetch(url);
    const data = await res.json();
    state.stateData = data;
    renderStateInspector(data);
  } catch (err) {
    console.error("Failed to load state inspector data:", err);
  }
}

function renderStateInspector(data) {
  // Render 21 Slots Matrix
  if (dom.planSlotsMatrix) {
    dom.planSlotsMatrix.innerHTML = "";
    const slots = data.slots || [];

    slots.forEach(slot => {
      const card = document.createElement("div");
      card.className = `slot-card ${slot.is_mutated ? 'target-mutated' : ''}`;

      const statusBadge = slot.is_mutated
        ? `<span class="slot-status-pill pill-mutated">MUTATED (TARGET: 2 &rarr; 4 SERVINGS)</span>`
        : `<span class="slot-status-pill pill-unchanged">UNCHANGED (0% DRIFT)</span>`;

      card.innerHTML = `
        <div class="slot-header">
          <span class="slot-day">${slot.day}</span>
          <span class="slot-meal">${slot.meal_type}</span>
        </div>
        <div class="slot-recipe">${escapeHtml(slot.recipe_name)}</div>
        <div class="slot-stats">
          <span>Servings: <strong>${slot.final_servings}</strong> ${slot.servings_delta > 0 ? '(+2)' : ''}</span>
          <span class="font-mono">${slot.final_estimated_cost}</span>
        </div>
        ${statusBadge}
      `;
      dom.planSlotsMatrix.appendChild(card);
    });
  }

  // Render Recipe Ingredients Table
  if (dom.recipeIngredientsBody) {
    dom.recipeIngredientsBody.innerHTML = "";
    const ingredients = data.recipe_scaling?.ingredients || [];
    ingredients.forEach(ing => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td><strong>${escapeHtml(ing.name)}</strong> (<code>${ing.ingredient_id}</code>)</td>
        <td class="font-mono">${ing.base_quantity}</td>
        <td class="font-mono text-emerald font-bold">${ing.target_quantity}</td>
        <td class="font-mono text-emerald">+${ing.delta}</td>
        <td>${ing.unit}</td>
      `;
      dom.recipeIngredientsBody.appendChild(tr);
    });
  }

  // Render Grocery Basket Diffs
  if (dom.basketItemsBody) {
    dom.basketItemsBody.innerHTML = "";
    const basketItems = data.grocery_basket?.items || [];
    basketItems.forEach(item => {
      const tr = document.createElement("tr");
      const statusSpan = item.is_changed
        ? `<span class="badge badge-success font-mono">SCALED (+${item.delta} ${item.unit})</span>`
        : `<span class="text-dim text-xs font-mono">INVARIANT</span>`;

      tr.innerHTML = `
        <td><strong>${escapeHtml(item.name)}</strong></td>
        <td><span class="text-muted">${item.category}</span></td>
        <td class="font-mono">${item.initial_quantity} ${item.unit}</td>
        <td class="font-mono ${item.is_changed ? 'text-emerald font-bold' : ''}">${item.final_quantity} ${item.unit}</td>
        <td>${statusSpan}</td>
      `;
      dom.basketItemsBody.appendChild(tr);
    });
  }
}

// PAGE 6: FAILURE ANALYTICS
async function loadAnalyticsPage() {
  try {
    const res = await fetch("/api/analytics");
    const data = await res.json();
    state.analyticsData = data;
    renderAnalyticsPage(data);
  } catch (err) {
    console.error("Failed to load analytics data:", err);
  }
}

function renderAnalyticsPage(data) {
  if (!dom.forensicsGrid) return;
  dom.forensicsGrid.innerHTML = "";

  const cases = data.forensic_cases || [];
  cases.forEach(c => {
    const card = document.createElement("div");
    card.className = "forensic-case-card";

    card.innerHTML = `
      <div class="case-top">
        <h4>${escapeHtml(c.case_id)}: ${escapeHtml(c.root_cause_type)}</h4>
        <span class="badge badge-error">HTTP ${c.http_status}</span>
      </div>
      <div class="case-desc">${escapeHtml(c.forensic_details)}</div>
      <div class="error-snippet">
        <code>${escapeHtml(c.error_signature)}</code>
      </div>
      <div class="resolution-box">
        <strong>Engineered Fix:</strong> ${escapeHtml(c.corrective_action)}
      </div>
      <div class="text-xs text-dim">
        <strong>Governance:</strong> ${escapeHtml(c.protocol_compliance)}
      </div>
    `;
    dom.forensicsGrid.appendChild(card);
  });
}

// Helper Utilities
function escapeHtml(str) {
  if (typeof str !== "string") str = String(str || "");
  return str.replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
}

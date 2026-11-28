# ShopConnect Agent Evaluation Observatory

An interactive, evidence-driven research observability platform for evaluating three distinct AI-agent architectures under **Protocol V3**:

- **Condition A — Holistic Full-State Generation** (single-turn text planner)
- **Condition B — Reactive Flat Tool Calling** (conventional direct tool calls)
- **Condition C — Deliberative Object-Centric Interaction** (progressive disclosure with two-phase commit)

The observatory provides complete transparency into model executions, execution paths, costs, latency, state diffs, failure forensics, and benchmark construct validity across all five canonical benchmark seeds (`42`, `123`, `456`, `789`, `101112`).

---

## 1. Core Research & Architectural Principles

1. **Evidence-Driven & Neutral**: All three architectures are evaluated against identical deterministic task objectives. No artificial handicaps are placed on Condition A or B; Condition C is evaluated with equal rigor.
2. **Artifact-Grounded Metrics**: Every number, token count, cost calculation, and latency metric is ingested directly from immutable experiment artifacts (`docs/g4_7_task02_pilot_dataset.json`, `docs/g4_7_1_normalized_token_dataset.json`, `artifacts/cassettes/gemini_3.8_flash/`).
3. **Cryptographic Integrity**: 27/27 loaded Gemini cassettes are hash-verified against their authoritative cryptographic SHA-256 digests (21 frozen in the original G4.4.3.1 source-freeze manifest; 6 post-freeze cassettes tracked in G4.5 and G4.6 artifact registries).
4. **Privacy Guardrail**: Private model chain-of-thought content is withheld from UI displays in compliance with privacy guidelines, while exact token counters (`thinking_tokens`) are preserved with full precision.
5. **Separation of Measured Facts from Hypotheses**: Measured performance on Task 02 (localized servings edit) is clearly distinguished from theoretical hypotheses regarding large-scale 100+ meal schedules.

---

## 2. Six Observable Views

| # | View | Description & Capabilities |
|---|------|----------------------------|
| 1 | **Experiment Overview** | Consolidated KPIs, model configuration (`gemini-3.8-flash`, medium thinking, deterministic omit-temperature), $n=3$ paired baseline summary, sticky-column horizontally scrollable dataset table of all 27 recorded condition-attempt records across 15 canonical condition-seed identities. |
| 2 | **Architecture Explorer** | Deep comparative profiles for Conditions A, B, and C: operational mechanisms, measured advantages, measured limitations, code references, and comparative feature matrix. |
| 3 | **Execution Trace Explorer** | Interactive event tree modeling 10 structured execution stages: harness setup, prompt ingestion, model request dispatch, response receipt, tool call invocation, policy engine check, action broker execution, and cryptographic verification. |
| 4 | **Side-by-Side Comparison** | Synchronized 3-column live visualizer with an interactive step-by-step playback engine (Frames 0 to 6) with Play, Pause, Scrubber, and Speed controls (0.5x to 5.0x). |
| 5 | **Domain State Inspector** | Visual 21-slot weekly meal plan matrix (Mon–Sun &times; Breakfast/Lunch/Dinner) highlighting the Friday dinner mutation (2 &rarr; 4 servings, +$9.80), 20 unchanged slots (0% non-target drift), ingredient scaling, grocery basket recalculation, and invariant plan/basket SHA-256 hashes. |
| 6 | **Failure & Benchmark Analytics** | Forensic analysis of failed integration blocks (Seeds 42 and 123 HTTP 400 root causes: `additionalProperties` schema rejection and `role='tool'` function name mapping), Protocol V3 Section 6.5 retry governance, and the 24-task construct validity distribution (9 Condition B, 9 Condition C, 2 Condition A, 4 Neutral). |

---

## 3. Quickstart & Local Execution

### Requirements
- Python 3.10+ (tested with project `.venv` Python 3.14)
- **Zero npm / Node.js build dependencies**: runs purely on standard library `http.server` with vanilla HTML5/CSS3/ES6.
- Strictly offline: requires no Gemini API keys and makes zero network calls.

### Launching the Observatory Server
From the repository root, run:

```bash
# Using the virtual environment python:
.venv\Scripts\python.exe -m observatory.server --port 8080

# Or using system python:
python -m observatory.server --port 8080
```

Open your browser to:
**`http://127.0.0.1:8080`**

### Running the Test Suite
Run the 9-point unit and integration test suite via `pytest`:

```bash
.venv\Scripts\pytest.exe tests/test_observatory.py -v
```

---

## 4. REST API Reference

The server exposes clean REST endpoints returning JSON:

- `GET /api/overview`: Full experiment metadata, KPI summary, and all 27 trial records.
- `GET /api/architectures`: Comparative architectural profiles, code references, trade-offs, and parity notes.
- `GET /api/trial?seed=<seed>&condition=<condition>&attempt=<att>`: Full trial trace with 10-stage event timeline and sanitized payloads.
- `GET /api/compare?seed=<seed>`: Synchronized 3-condition comparison and 7-frame playback data for seeds `456`, `789`, or `101112`.
- `GET /api/state?seed=<seed>`: 21-slot meal schedule matrix, ingredient scaling, grocery basket diffs, and SHA-256 hashes.
- `GET /api/analytics`: Failed integration blocks forensics (Seeds 42 and 123) and 24-task construct validity classification.
- `GET /api/manifest`: Cryptographic cassette verification status and manifest summary.

---

## 5. Successful Paired Pilot Baseline Summary ($n=3$ Paired Seeds: 456, 789, 101112)

> **Role Classification:** Task 02 is maintained strictly as an **Integration and Pilot Baseline**. Confirmatory benchmark campaign consists of the 24 tasks (Tasks 01, 03–25).

### Trial Record & Block Classification Terminology (G4.9.2)
- **Recorded Condition-Attempt Records:** 27 total execution records.
- **Canonical Condition-Seed Identities:** 15 coordinates (5 seeds $\times$ 3 conditions).
- **Paired Blocks Outcome:** 3 Complete (Seeds 456, 789, 101112) / 2 Failed (Seeds 42, 123).
- **Condition Runs & Attempts:** 9 Successful Condition Runs (in the 3 complete blocks) vs 12 Failed Condition Attempts (Seeds 42 & 123, Conditions B & C across att0, att1, att2) + 6 isolated Condition A successes on failed blocks.
- **Attempt Independence:** Attempts (att0, att1, att2) represent automated retries under Protocol V3 Section 6.5 and are **not** independent experimental observations.
- **Outcome Separation:** Every record preserves its distinct **Condition Outcome** (`SUCCESS` / `FAIL`) and **Paired Block Outcome** (`COMPLETE` / `FAILED`).

All monetary cost estimates are calculated under Google GenAI Pay-as-you-go rates ($0.75 / 1M uncached input, $0.075 / 1M cached input, $3.75 / 1M output including thinking):

$$\text{Cost} = \frac{\text{uncached\_input} \times 0.75 + \text{cached\_input} \times 0.075 + (\text{candidate\_tokens} + \text{thinking\_tokens}) \times 3.75}{1,000,000}$$

| Condition | Architecture | Success Rate | Mean Cost (USD) | Cost vs Condition A | Mean Latency | Mean Turns | Output Tokens (Cand / Total Gen) | Mean Total Reported Tokens |
|---|---|---|---|---|---|---|---|---|
| **A** | Holistic Full-State | 100% (3/3) | **$0.011719** | Baseline | 12,408.4 ms | 1.00 | 1,123.0 / 1,393.3 | 13,769.3 |
| **B** | Reactive Flat Tool | 100% (3/3) | **$0.007777 (Cheapest)** | **-33.6%** | **9,407.0 ms (Fastest)** | 3.33 | 76.7 / 366.0 | **11,813.3 (Lowest)** |
| **C** | Deliberative Object-Centric | 100% (3/3) | **$0.010833** | **-7.6%** (+39.3% vs B) | 14,916.1 ms (Highest) | 5.00 | 101.0 / 412.7 | 17,864.3 |

### Deterministic State Convergence
All 9 successful trials across Seeds 456, 789, and 101112 converged to identical state hashes:
- **Initial Plan SHA-256**: `9730bea00ea84cb4c3de736e000cd358c3aae14a6370497c4cd87fbea429a9ad`
- **Final Plan SHA-256**: `1d38b85489245f3e50e6b943bd877bdb5bc46d1f500b885882690b80de661239`
- **Initial Basket SHA-256**: `d1d2c7be1058d1b195410676836f6e5f4493e836978efe9a331396d0ac004bae`
- **Final Basket SHA-256**: `cf9950f9dd6301c06edb2927c19001f455a2056368f17465a6134b3bbfb19981`
- **Non-Target Slot Drift**: Exactly 0% (20 of 20 non-target slots invariant).

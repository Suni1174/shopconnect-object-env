# ShopConnect: Object-Centric LLM Agent Research Environment

A controlled, deterministic Python research testbed designed to investigate whether **persistent domain objects with progressive signature disclosure** outperform conventional LLM interaction paradigms (monolithic full-state regeneration and flat tool calling) in stateful, multi-step meal-planning workflows.

[![Python 3.14+](https://img.shields.io/badge/python-3.14%2B-blue.svg)](https://www.python.org/)
[![Tests Passing](https://img.shields.io/badge/tests-727%20passed-brightgreen.svg)](tests/)
[![Protocol V3.1](https://img.shields.io/badge/protocol-V3.1%20Frozen-orange.svg)](docs/EXPERIMENTAL_PROTOCOL_V3_1.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

---

## 1. Research Overview

### The Problem
In stateful applications (such as weekly meal planning, configuration management, and calendar scheduling), LLM agents must read, reason over, and modify structured application state without corrupting unmentioned data or violating business rules. Typical interaction designs face severe limitations:
- **Full-State Regeneration (Condition A):** Serializes the entire application state into the prompt on every turn and requires the model to emit the complete updated state. This incurs high token costs, increases latency, and risks **unintended state drift** (mutations to unmentioned slots).
- **Reactive Flat Tool Calling (Condition B):** Exposes a flat list of functional tools alongside full-state or ad-hoc context, without structured domain encapsulation or progressive object inspection.

### The Object-Centric Hypothesis (Condition C)
ShopConnect evaluates a **deliberative object-centric runtime**:
1. Domain state is held in persistent, strongly typed Python objects (`MealPlan`, `Meal`, `Recipe`, `GroceryBasket`).
2. The agent is initially presented with a compact object summary, selectively inspecting fine-grained object attributes on demand via read-only accessors (`inspect_recipe`, `inspect_ingredient`).
3. State mutations operate through an **Action Broker** and **Policy Engine** that validate preconditions, stage changes on isolated candidate clones, enforce dietary/budget invariants, and commit transactions atomically.

```
+---------------------------------------------------------------------------------------+
|                                    TRUST BOUNDARY                                     |
|                                                                                       |
|   +-----------------------+              ActionProposal             +-------------+   |
|   |   LLM Agent / Model   | --------------------------------------> |  Pydantic   |   |
|   |  (Untrusted Proposer) | <-------------------------------------- |   Schema    |   |
|   +-----------------------+           ActionResult / Reject         +------+------+   |
|                                                                            |          |
| ===========================================================================|========= |
|                                                                            v          |
|   +-------------------------------------------------------------------------------+   |
|   |                       Deterministic Application Core                          |   |
|   |                                                                               |   |
|   |   +-------------------+    +---------------------+    +-------------------+   |   |
|   |   |   Policy Engine   | -> | Candidate Staging   | -> | Transaction Commit|   |   |
|   |   |  (Preconditions)  |    | & Derived Recalc    |    | & Postconditions  |   |   |
|   |   +-------------------+    +---------------------+    +-------------------+   |   |
|   |                                                                               |   |
|   |   +-----------------------------------------------------------------------+   |   |
|   |   |                Persistent State Store (Source of Truth)               |   |   |
|   |   |  [MealPlan v(N)]  <-->  [Meals / Recipes]  --->  [Derived Grocery]   |   |   |
|   |   +-----------------------------------------------------------------------+   |   |
|   +-------------------------------------------------------------------------------+   |
+---------------------------------------------------------------------------------------+
```

---

## 2. Experimental Conditions

The benchmark compares three distinct architectural conditions across identical tasks and seeds:

| Condition | Paradigm | Prompt & State Context | Available Tools |
| :--- | :--- | :--- | :--- |
| **Condition A** | **Holistic Full-State** | Full 7-day schedule (21 meals) + budget + preferences injected on every turn. | Single monolithic action (`apply_meal_plan_patch`). |
| **Condition B** | **Reactive Flat Tools** | Monolithic state summary injected on every turn; reactive tool use. | Flat tool catalog: `replace_meal`, `change_servings`, `clarify_intent`. |
| **Condition C** | **Deliberative Object-Centric** | Compact plan outline with progressive disclosure; on-demand attribute inspection. | Read tools (`inspect_recipe`, `inspect_ingredient`, etc.) + Write tools + `clarify_intent`. |

---

## 3. Key Experimental Findings

The Protocol V3.1 Confirmatory Campaign evaluated **24 benchmark tasks × 5 seeds = 120 paired blocks (360 trials)** using `gemini-3.8-flash`:

- **Primary Operational Success ($N=120$):**
  - **Condition A:** 108 / 120 (90.00%)
  - **Condition B:** 116 / 120 (96.67%)
  - **Condition C:** 109 / 120 (90.83%)
  - *Statistical Significance:* Under Holm-Bonferroni correction ($m=3$), **no operational pairwise difference is statistically significant at $\alpha = 0.05$** (B vs A: $p_{\text{adj}} = 0.0645$; C vs B: $p_{\text{adj}} = 0.0781$; C vs A: $p_{\text{adj}} = 1.0000$). Operational pairwise comparisons show no statistically significant difference.
- **Task Concentration:** 100% of non-infrastructure discordance is concentrated in **3 clarification tasks** (Tasks 22, 24, 25). Across the remaining 21 tasks (including 20 non-clarification tasks and Task 23), all three conditions achieved identical 100% success on clean blocks.
- **Safety & Invariant Enforcement:** The Policy Engine achieved **100% enforcement** (0 accepted hard policy violations across all 360 trials). However, Condition C exhibited 6 speculative mutations under ambiguous instructions and 2 unintended state drift failures on Task 22.
- **Latency & Tokens:** On clean blocks ($N=119$), Condition C exhibited 22.9% lower wall latency than B (6,098.6 ms vs 7,905.9 ms, exploratory block-level $p = 0.000956$), but consumed $+309.27$ more total tokens. This latency reduction is an **observed empirical association** tied to turn batching, not an isolated causal effect.
- **Zero-Network Replay Parity:** All **359 recorded model-executed trials** achieved 100.0% bit-for-bit replay parity against their recorded execution cassettes.

> For exhaustive statistical analyses and inferential bounds, see [docs/RESULTS_AND_LIMITATIONS.md](docs/RESULTS_AND_LIMITATIONS.md).

---

## 4. Repository Structure

```
shopconnect-object-env/
├── artifacts/                      # Interaction cassettes, traces, and execution registries
│   ├── cassettes/gemini_3.8_flash/ # Canonical V3.1 trial interaction cassettes (359 runs)
│   └── confirmatory_v3_1/          # Confirmatory run checkpoints and task outputs
├── data/                           # Curated seed data
│   └── catalog_seed.json           # 31 canonical ingredients, 18 validated recipes
├── docs/                           # Research specifications, protocols, and audit reports
│   ├── RESEARCH_OVERVIEW.md        # Scientific framing, motivation, and research questions
│   ├── SYSTEM_ARCHITECTURE.md      # Detailed system design with Mermaid diagrams
│   ├── EXPERIMENTAL_PROTOCOL.md    # Protocol V3 & V3.1 specification and methodology
│   ├── REPRODUCING_EXPERIMENTS.md  # Step-by-step reproduction instructions
│   ├── DATA_AND_ARTIFACT_GUIDE.md  # Data dictionary and artifact navigation guide
│   └── RESULTS_AND_LIMITATIONS.md  # Complete empirical findings and inferential limits
├── observatory/                    # Interactive web visualizer for execution traces
├── scratch/                        # Preserved research verification and diagnostic scripts
├── scripts/                        # Campaign execution and statistical analysis runners
│   └── analysis/                   # Statistical engine and deliverable generators
├── src/shopconnect_env/            # Frozen Protocol V3.1 runtime source code (43 source files from 92-entry manifest)
│   ├── domain/                     # Pure Python domain entities (MealPlan, Recipe, etc.)
│   ├── operations/                 # Deterministic state mutations and grocery basket math
│   ├── validation/                 # PolicyEngine, ActionBroker, and Pydantic schemas
│   ├── context/                    # Context builders for Conditions A, B, and C
│   ├── agents/                     # Condition A, B, and C agent implementations
│   ├── evaluation/                 # Benchmark task definitions, runners, and metrics
│   └── providers/                  # LLM providers, recording cassettes, and replay cache
└── tests/                          # 35 test files containing 727 offline tests (100% pass)
```

---

## 5. Quickstart & Verification

### Prerequisites
- Python 3.14 or later
- Git

### 1. Environment Setup
```bash
# Clone the repository
git clone https://github.com/Suni1174/shopconnect-object-env.git
cd shopconnect-object-env

# Create and activate virtual environment
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Offline Test Suite (727 Tests)
All tests run 100% offline with zero external network calls:
```bash
pytest -q
# Expected: 727 passed (runtime varies by environment)
```

### 3. Launch the Observatory Visualizer
Inspect trial timelines, state diffs, dialogue traces, and token progressions in your browser:
```bash
python -m observatory.server
# Open http://localhost:8000 in your browser
```

### 4. Replay Historical Interaction Cassettes
Verify bit-for-bit replay parity against the recorded campaign data:
```bash
pytest tests/test_cache_replay.py -q
```

---

## 6. Research Documentation Directory

| Document | Description |
| :--- | :--- |
| **[docs/RESEARCH_OVERVIEW.md](docs/RESEARCH_OVERVIEW.md)** | Scientific motivation, agent interaction paradigms, and core hypotheses. |
| **[docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md)** | Code-referenced architecture, domain models, broker, and sequence flows. |
| **[docs/EXPERIMENTAL_PROTOCOL.md](docs/EXPERIMENTAL_PROTOCOL.md)** | Protocol V3.1 methodology, task matrix, seeds, and statistical design. |
| **[docs/REPRODUCING_EXPERIMENTS.md](docs/REPRODUCING_EXPERIMENTS.md)** | Execution guide for offline tests, replay verification, and analysis. |
| **[docs/DATA_AND_ARTIFACT_GUIDE.md](docs/DATA_AND_ARTIFACT_GUIDE.md)** | Data dictionary for datasets, paired blocks, and classified scratch scripts. |
| **[docs/RESULTS_AND_LIMITATIONS.md](docs/RESULTS_AND_LIMITATIONS.md)** | Synthesis of empirical results, cluster bounds, and generalization boundaries. |

---

## 7. Project Status & Roadmap

- **Completed:**
  - Foundation: Domain models, deterministic mutations, Derived Basket Calculator.
  - Safety Core: Action Broker, Policy Engine, Pydantic schemas (100% invariant enforcement).
  - Protocol V3.1 Confirmatory Campaign: 360 trials across 24 tasks and 5 seeds.
  - Reproducibility Infrastructure: 727 offline tests, 359/359 cassette replay parity.
  - Web Observatory: Local browser-based trace visualization tool.
  - Statistical & Inferential Audits: G4.10.1.6 through G4.10.1.8.2.
- **Future Work (Out of Scope for Current Release):**
  - Academic manuscript preparation (Milestone G4.10.3).
  - Progressive disclosure optimizations for clarification ambiguities (Condition C2).
  - Hybrid hierarchical context caching (Condition H1).
  - Multi-agent collaborative meal planning.

---

## 8. License & Attribution

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

If you use this benchmark or codebase in your research, please cite:
```bibtex
@misc{shopconnect2026,
  author = {ShopConnect Research Team},
  title = {ShopConnect: Object-Centric Intelligence Environment for Stateful LLM Workflows},
  year = {2026},
  publisher = {GitHub},
  howpublished = {\url{https://github.com/Suni1174/shopconnect-object-env}}
}
```

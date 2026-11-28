# Reproducing Experiments: A Guide for Independent Researchers

> **Document Type:** Reproduction & Execution Guide  
> **Target Audience:** Independent researchers, software engineers, and peer reviewers  
> **Repository:** [ShopConnect Object-Centric Agent Environment](https://github.com/Suni1174/shopconnect-object-env)

---

## 1. Overview & Reproducibility Tiers

To reproduce the findings of this research project, it is essential to distinguish between the three operational modes available in the repository:

```
+----------------------------------------------------------------------------------------------------+
|                                      THREE REPRODUCTION MODES                                      |
+----------------------------------------------------------------------------------------------------+
| Mode 1: Deterministic Offline Software Verification (727 / 727 Tests)                             |
| - Runs 100% locally with zero external network calls.                                              |
| - Verifies domain models, schemas, policy engine, action broker, context builders, and runners.   |
| - Execution time: typically 15–30 seconds (varies by environment).                                 |
+----------------------------------------------------------------------------------------------------+
| Mode 2: Historical Cassette Replay Parity (359 / 359 Model Trials)                                 |
| - Replays recorded LLM response cassettes through the ShopConnect environment.                    |
| - Verifies that simulation state transitions and evaluation assertions match the recorded data.   |
| - Bit-for-bit deterministic replay without invoking live LLMs.                                    |
+----------------------------------------------------------------------------------------------------+
| Mode 3: New Live LLM Benchmark Generation (Carefully Guarded)                                      |
| - Requires active Google Gemini API key and explicit confirmation flags (--live --confirm-live).   |
| - WARNING: Generates NEW experimental trials; does not alter historical canonical datasets.        |
| - Inherently non-deterministic due to cloud LLM serving dynamics.                                 |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. Environment Setup

### 2.1 System Prerequisites
- **Operating System:** Windows, macOS, or Linux.
- **Python Version:** Python 3.14 or later (tested on Python 3.14.7 AMD64).
- **Package Manager:** `pip` (within a dedicated virtual environment).
- **Version Control:** `git`.

### 2.2 Virtual Environment Creation

Clone the repository and initialize the Python virtual environment:

```bash
# Clone repository
git clone https://github.com/Suni1174/shopconnect-object-env.git
cd shopconnect-object-env

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Windows (Command Prompt):
.venv\Scripts\activate.bat
# Linux / macOS:
source .venv/bin/activate
```

### 2.3 Dependency Installation

Install dependencies from `requirements.txt`:

```bash
pip install -r requirements.txt
```

> [!NOTE]
> The repository operates in-place without packaging distribution metadata (`pyproject.toml` or `setup.py`). Tests and modules resolve cleanly via `pytest.ini` (`pythonpath = src .`). When invoking standalone verification scripts outside pytest, ensure `PYTHONPATH=.` is exported or run via `python -m`.

Verify installed packages:
```bash
pip list
# Key packages: pydantic == 2.14.3, pytest == 9.2.0, google-genai == 3.1.0
```

### 2.4 Configuration (`.env.example`)

For offline test verification and historical replay (Modes 1 and 2), **no API keys are required**.

For live execution (Mode 3 only), copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Populate `.env` with your Google Gemini API key:
```ini
GEMINI_API_KEY=your_actual_api_key_here
```
> [!NOTE]
> `.env` is permanently ignored by `.gitignore` (line 12) and will never be tracked by Git.

---

## 3. Mode 1: Running the Complete Offline Test Suite

The test suite contains **727 tests across 35 test files**, running 100% offline with zero external network sockets.

### 3.1 Full Test Suite Execution
```bash
pytest -q
```
**Expected Output:**
```text
727 passed (runtime varies by environment)
```

### 3.2 Running Functional Test Subsets

| Functional Group | Target Scope | Command | Expected Tests |
| :--- | :--- | :--- | :---: |
| **Group 1: Core Domain & Broker** | Domain models, mutations, ActionBroker, PolicyEngine | `pytest tests/test_domain_models.py tests/test_validation_schemas.py tests/test_operations.py tests/test_action_broker.py tests/test_policy_engine.py tests/test_m1_contracts.py -q` | 83 Passed |
| **Group 2: Agents & Context** | Conditions A, B, C context builders & agents | `pytest tests/test_condition_agents.py tests/test_condition_b_agent.py tests/test_context_builders.py tests/test_interaction_budget.py tests/test_parallel_read_tools.py -q` | 118 Passed |
| **Group 3: Evaluation Framework**| Task evaluation harness, runner reproducibility | `pytest tests/test_evaluation_runner.py tests/test_evaluation_tasks.py tests/test_repetition_runner.py tests/test_pilot_runner.py tests/test_simulation_reproducibility.py -q` | 99 Passed |
| **Group 4: Telemetry & Tracing** | Cassette recorder, dialogue tracing, sanitization | `pytest tests/test_cache_replay.py tests/test_dialogue_tracing.py tests/test_telemetry_hardening.py tests/test_offline_pipeline.py tests/test_observatory.py -q` | 84 Passed |
| **Group 5: Protocols & Schemas** | Version matrices, rejection classifications | `pytest tests/test_protocol_v2.py tests/test_protocol_version_matrix.py tests/test_rate_limit_and_failure_classification.py -q` | 69 Passed |
| **Group 6: Provider Pilot Suites**| Mocked pilot safety gates (Gemini, Groq, Ollama, OpenRouter) | `pytest tests/test_llm_providers.py tests/test_gemini_guardrails.py tests/test_gemini_pilot_preparation.py tests/test_gemini_pilot.py tests/test_groq_provider.py tests/test_groq_pilot.py tests/test_ollama_provider.py tests/test_ollama_pilot.py tests/test_openrouter_provider.py tests/test_openrouter_pilot.py -q` | 274 Passed |

---

## 4. Mode 2: Replaying Historical Interaction Cassettes

Every model-executed trial in the V3.1 Confirmatory Campaign is archived as a serialized JSON cassette in `artifacts/cassettes/gemini_3.8_flash/`.

### 4.1 Automated Replay Parity Test
Execute the automated cache replay test suite:
```bash
pytest tests/test_cache_replay.py -q
# Expected: 23 passed in ~4.5s
```

### 4.2 Verifying All 359 Trials Bit-for-Bit
Run the comprehensive replay audit script to verify that all 359 recorded trials reproduce their exact state hashes:
```bash
python scratch/audit_replayability.py
```
**Expected Output:**
```text
Total model trials inspected: 359
Replay Parity Matches: 359 / 359 (100.0%)
Replay Discrepancies: 0
```

---

## 5. Inspecting Statistical Results & Diagnostic Scripts

The repository includes statistical analysis engines and verification scripts in `scripts/analysis/` and `scratch/`.

### 5.1 Recomputing Operational & Clean-Block Statistics
Run the statistical reconciliation script directly from canonical datasets:
```bash
python scripts/analysis/run_statistical_audit_and_reconciliation.py
```
This recomputes:
- Operational contingency tables ($N=120$) and Holm-adjusted p-values ($p_{\text{adj}} = 0.0645, 0.0781, 1.0000$).
- Clean-block sensitivity contingency tables ($N=119$) and p-values ($p_{\text{adj}} = 0.0117, 0.0156, 1.0000$).
- Task-cluster concentration statistics across $K=24$ tasks.

### 5.2 Checking Artifact & Manifest Integrity
Verify that all canonical datasets, cassettes, and frozen runtime files match their authoritative SHA-256 hashes:
```bash
python scratch/verify_artifact_integrity.py
```
**Expected Output:**
```text
Tasks: 24 | Seeds: 5 | Canonical Trials: 360 | Paired Blocks: 120
Replay Parity: 359/359 (100.0%)
ALL INVARIANTS AND CHECKSUMS VERIFIED.
```

---

## 6. Launching the Interactive Web Observatory

To inspect trial timelines, prompt token progressions, and side-by-side state diffs:

```bash
python -m observatory.server
```
Then navigate to:
```
http://localhost:8000
```
- **Overview Tab:** Summary metrics across Conditions A, B, and C.
- **Trial Inspector:** Filter by task ID, seed, and condition to view exact dialogue messages and tool calls.
- **State Diff Inspector:** View pre- and post-mutation JSON diffs of meal plan slots.

---

## 7. Mode 3: Running New Live Benchmark Trials (Guarded Execution)

> [!WARNING]
> **Live API Warning:** Running live benchmark trials invokes external Google Gemini API endpoints, consuming cloud quota and incurring financial costs. Furthermore, live generation will produce **new, independent trial records** rather than overwriting historical canonical datasets.

To prevent accidental live execution, the evaluation harness enforces **dual confirmation gates**:

```bash
# Example: Executing a dry run (safe, 0 network calls):
python scripts/run_gemini_pilot.py --dry-run

# Example: Executing a live pilot with dual confirmation:
python scripts/run_gemini_pilot.py --live --confirm-live
```
If either `--live` or `--confirm-live` is omitted, the runner immediately raises a `RefusalError` and exits.

---

## 8. Where Artifacts are Stored

| Artifact Category | File Path / Directory | Description |
| :--- | :--- | :--- |
| **Canonical Dataset** | `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` | 360 trial records with task success, drift, and tokens. |
| **Paired Blocks** | `docs/g4_10_1_5_1_unified_v31_paired_blocks.json` | 120 paired blocks mapping Conditions A, B, C. |
| **Interaction Cassettes** | `artifacts/cassettes/gemini_3.8_flash/` | 359 serialized model execution cassettes. |
| **Statistical Results** | `docs/g4_10_1_6_3_statistical_results.json` | Reconciled operational and clean-block statistics. |
| **Source Freeze Manifest**| `docs/g4_v31_experiment_manifest.json` | SHA-256 manifest of all 92 frozen runtime source files. |
| **Observatory App** | `observatory/` | Self-contained web visualizer server and UI assets. |

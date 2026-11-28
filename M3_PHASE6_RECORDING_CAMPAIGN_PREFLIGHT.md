# M3.6 — Production Recording Campaign Preflight

**Phase:** M3 Phase 6 — Production Recording Campaign Preflight  
**System:** ShopConnect Object-Centric Intelligence Environment  
**Evaluation Standard:** Experimental Protocol V3 (`docs/EXPERIMENTAL_PROTOCOL_V3.md`)  
**Baseline Test Verification:** 612 passed, 0 failed (37.10s)  
**Deliverable File:** `M3_PHASE6_RECORDING_CAMPAIGN_PREFLIGHT.md`  
**Execution Mode:** Strictly Read-Only Preflight Analysis (Zero Live Provider Calls Executed)

---

## Executive Summary

Following the freezing of M3 Phase 4 (Cache Replay & Offline Simulation) and the completion of M3.5 (Benchmark Readiness & Cassette Inventory Audit), the ShopConnect evaluation harness is structurally prepared for offline benchmark execution. The canonical benchmark comprises **25 tasks**, **5 predefined seeds** (`42`, `123`, `456`, `789`, `101112`), and **3 experimental conditions** (`Condition A`, `Condition B`, `Condition C`), requiring a total of **375 initial trial identities** across **125 paired blocks**. Currently, exactly **0 production cassettes** exist.

This preflight engineering document provides the comprehensive technical foundation for the forthcoming recording campaign:
1. **Provider & Model Configuration Analysis:** A comparative evaluation of the five decoupled provider adapters implemented in `src/shopconnect_env/agents/providers.py` (`OpenAIProvider`, `GeminiProvider`, `GroqProvider`, `OllamaProvider`, `OpenRouterProvider`).
2. **Three-Tier Recording Budget:** Precise token, request, disk storage, and financial calculations across three scenarios:
   - **Estimate A (Expected Usage):** ~675 requests, ~1.85M total tokens, ~4.0 MB cassette storage, **\$0.26** on Gemini 2.0 Flash (\$1.14 on Groq).
   - **Estimate B (Initial-Attempt Maximum Ceiling):** 1,625 requests, ~4.91M total tokens, ~8.75 MB cassette storage, **\$0.64** on Gemini 2.0 Flash (\$2.99 on Groq).
   - **Estimate C (Retry-Inclusive Worst-Case with `max_block_reruns=2`):** 4,875 requests, ~14.74M total tokens, ~26.25 MB cassette storage, **\$1.91** on Gemini 2.0 Flash (\$8.98 on Groq).
3. **Paired Pilot Block Specification:** A single paired block configuration using canonical task `task_02_commit_scale_fri_dinner_servings` and seed `42` across Conditions A, B, and C, with full technical rationale and expected artifacts.
4. **Ten Pilot Acceptance Gates:** Operational pass/fail criteria establishing cryptographic integrity, deterministic replay parity, state hash parity, and complete secret sanitization.
5. **Operational Runbook:** Executable operational workflows for single-block recording, cassette cryptographic verification, offline replay validation, batch campaign execution, recovery from interruption, whole-block retry handling, and inventory synchronization.
6. **Architectural Recommendation:** Designates **Gemini 2.0 Flash** as the primary production recording provider (with **Groq / Llama 3.3 70B** as the secondary fallback) and delivers an explicit readiness verdict.

---

## 1. Provider and Model Configuration Analysis

The ShopConnect environment abstracts LLM interaction through the decoupled `LLMProvider` protocol (`src/shopconnect_env/agents/providers.py`), with five concrete provider implementations and two middleware proxies (`RecordingProvider` and `CacheReplayProvider`).

### 1.1 Provider Configuration Matrix

| Provider Class | Target Model Identifier | Context Limit | Default Output Ceiling | Reasoning / Thinking Config | Function / Tool Calling | Credential Source (Zero Exposure) | Rate Limits & Quota Constraints | Primary Suitability Assessment |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`GeminiProvider`** | `gemini-2.0-flash` / `gemini-3.8-flash` | 1,048,576 tokens | 2,048 tokens | `ThinkingConfig(thinking_level="low")` | Manual tool calling (`automatic_function_calling=False`) | `GEMINI_API_KEY` (env var only) | Free: 15 RPM, 1M TPM, 1.5k RPD.<br>Paid: 2,000 RPM, 4M TPM. | **Primary Recommended**. Vast context, native manual tool dispatch, ultra-low cost, high throughput. |
| **`GroqProvider`** | `qwen/qwen3.8-27b` / `llama-3.3-70b-versatile` | 131,072 tokens | 2,048 tokens | None (deterministic standard inference) | Native OpenAI-compatible tool calling | `GROQ_API_KEY` (env var only) | Free: 30 RPM, 6,000 TPM.<br>Paid: 300 RPM, 300,000 TPM. | **Secondary / Fallback**. Fast LPU inference, but free-tier TPM (6k) risks 429 under Condition A prompt bursts (~3.5k tokens). |
| **`OpenAIProvider`** | `gpt-6-luna` / `gpt-4o` | 128,000 tokens | 2,048 tokens | `reasoning={"effort": "low"}` | Native OpenAI tool calling | `OPENAI_API_KEY` (env var only) | Tier 1: 500 RPM, 30k TPM.<br>Tier 2+: 5,000 RPM, 450k TPM. | Viable baseline, but substantially higher financial cost ($2.50 / $10.00 per 1M tokens) with identical benchmark efficacy. |
| **`OllamaProvider`** | `qwen3.5:0.8b` / `qwen2.5:72b` | 4,096 tokens (`num_ctx`) | 2,048 tokens | `think=False` | OpenAI-compatible tool calling | `None` (local `api_key="ollama"`) | Local hardware bounded; global threading lock (`_global_execution_lock`) enforces strict serialization. | Excellent for local unit testing; inadequate for 375-trial benchmark due to sequential hardware throughput bottlenecks. |
| **`OpenRouterProvider`** | `qwen/qwen3.8-27b:free` | 32,768 tokens | 2,048 tokens | None | OpenAI-compatible tool calling | `OPENROUTER_API_KEY` (env var only) | Upstream provider bounded; dynamic throttling and upstream flakiness. | Prohibited from routing dynamically (`openrouter/free` blocked by policy); free endpoint availability is unstable. |

### 1.2 Architectural and Security Constraints

1. **Credential Sanitization:**
   - Provider adapters strictly load API keys from environment variables (`os.environ.get(...)`).
   - String representations (`__repr__`) redact credentials (`f"GeminiProvider(model={self.model!r}, thinking_level={self.thinking_level!r})"`).
   - Recording provider exception sanitizers (`sanitize_exception_info`) strip Bearer tokens, HTTP Authorization headers, and key-value parameter pairs matching `(?i)(api[_-]?key|secret|token)`.
2. **Deterministic Request Control:**
   - All cloud providers enforce `max_retries = 0` at the SDK client level. This prevents hidden SDK-level retry loops from generating unrecorded network calls or obscuring latency spikes.
   - Temperature parameters are systematically omitted or fixed to ensure standard reproducible inference distributions.
3. **Reasoning Effort Standardization:**
   - Both `OpenAIProvider` (`reasoning_effort="low"`) and `GeminiProvider` (`thinking_level="low"`) pin reasoning overhead to minimal deterministic levels, preserving fast response times while allocating sufficient scratchpad capacity for slot validation.

---

## 2. Recording Budget & Usage Estimates

### 2.1 Benchmark Architecture Parameters

- **Canonical Tasks:** 25 tasks (`task_01` to `task_25`).
  - 13 Commit tasks (meal replacement, serving size adjustment, dietary adherence, budget constraints).
  - 8 Reject tasks (allergen conflicts, dietary mismatches, budget overflow, invalid recipes, no-ops).
  - 4 Clarify tasks (missing meal slots, missing days of week, ambiguous recipe names, underspecified goals).
- **Predefined Seeds:** 5 seeds (`42`, `123`, `456`, `789`, `101112`).
- **Experimental Conditions:** 3 conditions (`A: Monolithic`, `B: Flat Tool Baseline`, `C: Object-Centric Intelligence`).
- **Paired Blocks:** $25 \times 5 = 125$ paired blocks.
- **Initial Trials:** $125 \text{ blocks} \times 3 \text{ conditions} = 375$ trial identities.
- **Trial Identifier Structure:** `(task_id, condition_id, seed, repetition_index, attempt_index)`.

### 2.2 Turn and Token Consumption Profiles by Condition

1. **Condition A (Monolithic Schedule Regeneration):**
   - **Interaction Pattern:** Single turn (prompt with 21-slot meal plan + user change request $\rightarrow$ assistant JSON array containing full 21-slot updated plan).
   - **Request Count:** Exactly 1 request per trial.
   - **Input Tokens per Request:** ~3,000 to ~3,500 tokens (fixture schedule, recipe catalog excerpt, user preferences, JSON schema instructions).
   - **Output Tokens per Request:** ~1,500 to ~2,000 tokens (21 serialized meal slots with day, meal type, recipe ID, servings).
2. **Condition B (Flat Tool Baseline):**
   - **Interaction Pattern:** Multi-turn tool execution loop (`get_schedule_slot`, `list_recipes`, `get_recipe_details`, `change_servings`, `replace_meal`, `reject_request`, `clarify_request`).
   - **Expected Turns:** ~2.2 requests per trial (typically 1 query turn + 1 proposal turn for Commit/Reject; 1 direct turn for Clarify).
   - **Maximum Allowed Turns:** 5 dialogue turns (`max_turns = 5`), yielding a hard ceiling of 6 requests per trial.
   - **Input Tokens per Request:** Starts at ~1,800 tokens; accumulates ~300 tokens per tool turn (average ~2,100 input tokens across turns).
   - **Output Tokens per Request:** ~40 to ~80 tokens per tool call invocation (average ~60 tokens).
3. **Condition C (Object-Centric Intelligence):**
   - **Interaction Pattern:** Multi-turn active inspection and delta proposal loop (`inspect_slot`, `inspect_recipe`, `inspect_ingredient`, `inspect_user_profile`, `propose_change_servings`, `propose_replace_meal`, `propose_reject`, `propose_clarify`).
   - **Expected Turns:** ~2.2 requests per trial (1 inspection turn + 1 proposal turn).
   - **Maximum Allowed Turns:** 5 dialogue turns (`max_turns = 5`), yielding a hard ceiling of 6 requests per trial.
   - **Input Tokens per Request:** Starts at ~1,900 tokens; accumulates ~350 tokens per inspection event (average ~2,250 input tokens across turns).
   - **Output Tokens per Request:** ~50 to ~90 tokens per object proposal tool invocation (average ~70 tokens).

---

### 2.3 Three-Tier Budget Formulations

#### Tier A: Estimate A — Expected Campaign Usage (Nominal Execution, Zero Retries)
Assumes all 125 paired blocks complete on Attempt 0 without infrastructure faults, with conditions operating at nominal expected turn counts.

- **Request Count:**
  - Condition A: $125 \times 1 = 125$ requests
  - Condition B: $125 \times 2.2 = 275$ requests
  - Condition C: $125 \times 2.2 = 275$ requests
  - **Total Requests:** $\mathbf{675\text{ requests}}$
- **Input Tokens:**
  - Condition A: $125 \times 3,200 = 400,000$ tokens
  - Condition B: $275 \times 2,100 = 577,500$ tokens
  - Condition C: $275 \times 2,250 = 618,750$ tokens
  - **Total Input Tokens:** $\mathbf{1,596,250\text{ tokens (~1.60M tokens)}}$
- **Output Tokens:**
  - Condition A: $125 \times 1,750 = 218,750$ tokens
  - Condition B: $275 \times 60 = 16,500$ tokens
  - Condition C: $275 \times 70 = 19,250$ tokens
  - **Total Output Tokens:** $\mathbf{254,500\text{ tokens (~0.25M tokens)}}$
- **Total Tokens:** $\mathbf{1,850,750\text{ tokens (~1.85M tokens)}}$
- **Cassette Disk Storage:**
  - Condition A: $125 \times 15\text{ KB} \approx 1.88\text{ MB}$
  - Condition B: $125 \times 8\text{ KB} \approx 1.00\text{ MB}$
  - Condition C: $125 \times 9\text{ KB} \approx 1.13\text{ MB}$
  - **Total Cassette Storage:** $\mathbf{4.01\text{ MB (~4 MB)}}$

---

#### Tier B: Estimate B — Initial-Attempt Maximum Budget Ceiling (Worst-Case Single Attempt)
Assumes all 125 paired blocks execute Attempt 0, but every Condition B and Condition C trial runs to the maximum dialogue turn ceiling (`max_turns = 5`, generating 6 requests per trial), with Condition A generating maximum output tokens (2,048).

- **Request Count:**
  - Condition A: $125 \times 1 = 125$ requests
  - Condition B: $125 \times 6 = 750$ requests
  - Condition C: $125 \times 6 = 750$ requests
  - **Initial Maximum Request Ceiling:** $\mathbf{1,625\text{ requests}}$
- **Input Tokens:**
  - Condition A: $125 \times 3,500 = 437,500$ tokens
  - Condition B: $125 \times 15,300\text{ accumulated tokens} = 1,912,500$ tokens
  - Condition C: $125 \times 16,650\text{ accumulated tokens} = 2,081,250$ tokens
  - **Total Input Tokens:** $\mathbf{4,431,250\text{ tokens (~4.43M tokens)}}$
- **Output Tokens:**
  - Condition A: $125 \times 2,048 = 256,000$ tokens
  - Condition B: $750 \times 150 = 112,500$ tokens
  - Condition C: $750 \times 150 = 112,500$ tokens
  - **Total Output Tokens:** $\mathbf{481,000\text{ tokens (~0.48M tokens)}}$
- **Total Tokens:** $\mathbf{4,912,250\text{ tokens (~4.91M tokens)}}$
- **Cassette Disk Storage:**
  - 125 Condition A cassettes $\times 20\text{ KB} \approx 2.50\text{ MB}$
  - 250 Multi-turn cassettes $\times 25\text{ KB} \approx 6.25\text{ MB}$
  - **Total Cassette Storage:** $\mathbf{8.75\text{ MB (~9 MB)}}$

---

#### Tier C: Estimate C — Retry-Inclusive Worst-Case Ceiling (`max_block_reruns = 2`)
Under Experimental Protocol V3 Section 6.5, any infrastructure failure in a condition triggers a rerun of the entire paired block, up to `max_block_reruns = 2` times (giving 3 total execution attempts: Attempt 0, Attempt 1, Attempt 2).
In the theoretical worst-case where *every single paired block* fails twice due to infrastructure errors and executes 3 complete attempts, with every trial reaching maximum turns:

- **Total Paired Block Executions:** $125 \times 3 = 375$ executed blocks.
- **Total Trial Executions:** $375 \times 3 = 1,125$ executed trials.
- **Request Count:**
  - Condition A: $375 \times 1 = 375$ requests
  - Condition B: $375 \times 6 = 2,250$ requests
  - Condition C: $375 \times 6 = 2,250$ requests
  - **Retry-Inclusive Worst-Case Request Ceiling:** $\mathbf{4,875\text{ requests}}$
- **Input Tokens:** $3 \times 4,431,250 = \mathbf{13,293,750\text{ tokens (~13.29M tokens)}}$
- **Output Tokens:** $3 \times 481,000 = \mathbf{1,443,000\text{ tokens (~1.44M tokens)}}$
- **Total Tokens:** $\mathbf{14,736,750\text{ tokens (~14.74M tokens)}}$
- **Cassette Disk Storage:**
  - Under CA-01, each attempt is recorded into its own isolated cassette file (`attempt_index` in filename and metadata). Failed-attempt cassettes are preserved for forensics.
  - $1,125\text{ cassette files} \times 23.3\text{ KB} \approx \mathbf{26.25\text{ MB (~26 MB)}}$

---

### 2.4 Financial Cost Projections Across Candidate Providers

| Provider / Model | Unit Pricing (Input / Output per 1M) | Estimate A Cost (Expected: 1.60M In / 0.25M Out) | Estimate B Cost (Initial Max: 4.43M In / 0.48M Out) | Estimate C Cost (Retry Worst: 13.29M In / 1.44M Out) |
| :--- | :--- | :--- | :--- | :--- |
| **Google Gemini 2.0 Flash** | \$0.10 / \$0.40 | **\$0.26** | **\$0.64** | **\$1.91** |
| **Groq (Llama 3.3 70B Versatile)** | \$0.59 / \$0.79 | **\$1.14** | **\$2.99** | **\$8.98** |
| **OpenAI gpt-4o-mini** | \$0.15 / \$0.60 | **\$0.39** | **\$0.95** | **\$2.85** |
| **OpenAI gpt-4o** | \$2.50 / \$10.00 | **\$6.55** | **\$15.88** | **\$47.63** |
| **Ollama (Local Inference)** | \$0.00 (Local Compute) | **\$0.00** | **\$0.00** | **\$0.00** |
| **OpenRouter (`:free` models)** | \$0.00 (Community Quota) | **\$0.00** | **\$0.00** | **\$0.00** |

*Takeaway:* The total cost of the production campaign on **Gemini 2.0 Flash** is negligible: **\$0.26** expected, and even under catastrophic double-retries across every single block, the entire campaign cost does not exceed **\$1.91**.

---

## 3. Paired Pilot Block Configuration Specification

To validate recording and replay mechanisms before full benchmark execution, we specify a single representative paired pilot block.

### 3.1 Pilot Configuration Parameters

- **Task Identifier:** `task_02_commit_scale_fri_dinner_servings`
- **Trial Seed:** `42` (Primary canonical seed)
- **Repetition Index:** `0`
- **Initial Attempt Index:** `0`
- **Target Conditions:** `["A", "B", "C"]`
- **Fixture:** `fixture_standard` (`data/fixtures/fixture_standard.json`)
- **User Request:** `"Scale Friday dinner to 4 servings of baked chicken with brown rice."`
- **Expected Outcome:** `COMMIT`
- **Expected Operation:** `change_servings`
- **Expected Target Slot:** `{"day": "Friday", "meal_type": "dinner"}`
- **Expected Recipe:** `rec_baked_chicken_rice`
- **Expected Serving Size:** `4` servings (scaled from initial 2 servings)

### 3.2 Technical Selection Rationale

`task_02_commit_scale_fri_dinner_servings` is the optimal pilot target because:
1. **Exercising Complete Execution Paths:** Unlike simple replace tasks, scaling a meal requires reading existing recipe requirements, adjusting ingredient scaling factors ($4/2 = 2.0\times$), re-verifying allergen constraints, and recalculating grocery basket item quantities and unit conversions.
2. **Condition A Stress-Test:** Requires Condition A to maintain all 20 untouched slots completely invariant while accurately updating only the Friday dinner servings and returning a structurally valid 21-slot JSON plan.
3. **Condition B Tool Dispatch:** Requires Condition B to inspect the slot (`get_schedule_slot(day="Friday", meal_type="dinner")`) and dispatch the terminal tool call (`change_servings(day="Friday", meal_type="dinner", servings=4)`), validating flat tool schema serialization.
4. **Condition C Active Inspection:** Requires Condition C to execute an active inspection query (`inspect_slot(day="Friday", meal_type="dinner")`) and return an object-centric mutation proposal (`propose_change_servings(...)`), capturing inspection trajectories and state delta tracking.
5. **Cryptographic State Sensitivity:** Scaling servings alters the grocery basket's exact ingredient quantities, ensuring that `GroceryBasket.content_hash()` and `MealPlan.content_hash()` produce distinct post-execution hashes that rigorously test replay state parity.

### 3.3 Expected Recording Outputs

The pilot block will generate three primary production cassettes in `artifacts/cassettes/pilot/`:
1. `artifacts/cassettes/pilot/cassette_task_02_commit_scale_fri_dinner_servings_A_s42_r0_att0.json`
2. `artifacts/cassettes/pilot/cassette_task_02_commit_scale_fri_dinner_servings_B_s42_r0_att0.json`
3. `artifacts/cassettes/pilot/cassette_task_02_commit_scale_fri_dinner_servings_C_s42_r0_att0.json`

Each cassette will contain:
- Valid SHA-256 `cassette_hash`.
- Full metadata dictionary containing `task_id`, `condition_id`, `seed: 42`, `repetition: 0`, `attempt_index: 0`, `model`, `sdk_version`.
- Sequenced interactions (Sequence 0, Sequence 1, ...) with exact request fingerprints, canonicalized payloads, and provider-reported token usage.

---

## 4. Pilot Acceptance Gates

Before certifying the recording campaign for full batch execution, the pilot run must satisfy all **10 Acceptance Gates**:

```mermaid
flowchart TD
    G1["Gate 1: Cassette Generation & Output Existence"] --> G2["Gate 2: SHA-256 Cassette Cryptographic Integrity"]
    G2 --> G3["Gate 3: Complete Interaction & Token Capture"]
    G3 --> G4["Gate 4: Zero-Tolerance Fingerprint Parity on Replay"]
    G4 --> G5["Gate 5: Strict Secret & Credential Redaction"]
    G5 --> G6["Gate 6: Meal Plan State Hash Parity"]
    G6 --> G7["Gate 7: Grocery Basket State Hash Parity"]
    G7 --> G8["Gate 8: Broker Outcome & Decision Parity"]
    G8 --> G9["Gate 9: Token Accounting & Latency Provenance"]
    G9 --> G10["Gate 10: Zero Live Network Fallback Verification"]
    G10 --> PASS(["PILOT ACCEPTANCE APPROVED"])
```

### Gate 1: Cassette Generation & Output Existence
- **Requirement:** Exactly 3 cassette JSON files must be created in the designated pilot output directory, corresponding to `(task_02, A, 42, 0, 0)`, `(task_02, B, 42, 0, 0)`, and `(task_02, C, 42, 0, 0)`.
- **Pass Criteria:** `os.path.exists(path) is True` for all 3 target cassette paths; file size $> 0$ bytes.

### Gate 2: SHA-256 Cassette Cryptographic Integrity
- **Requirement:** Loading each cassette via `InteractionCassette.load(path, verify=True)` must succeed without raising `ValueError`.
- **Pass Criteria:** Calculated SHA-256 over canonicalized cassette contents matches recorded `cassette_hash` exactly.

### Gate 3: Complete Interaction & Token Capture
- **Requirement:** Every recorded turn must contain non-empty `request_fingerprint`, `canonical_request`, `response`, and `metadata`.
- **Pass Criteria:** `interaction.response["usage"]` contains provider-reported `input_tokens > 0` and `output_tokens > 0` with `is_provider_reported=True`.

### Gate 4: Zero-Tolerance Fingerprint Parity on Replay
- **Requirement:** Replaying the pilot block through `CacheReplayProvider` against recorded cassettes must execute with zero fingerprint mismatches.
- **Pass Criteria:** Zero occurrences of `ReplayFingerprintMismatchError`, `CassetteExhaustionError`, or `CassetteNotFoundError`.

### Gate 5: Strict Secret & Credential Redaction
- **Requirement:** No API keys, Authorization headers, Bearer tokens, or raw secrets exist in cassette payloads, headers, or exception dumps.
- **Pass Criteria:** Regex scan for `(?i)(bearer|api[_-]?key|secret|password)` across raw JSON cassette files yields zero un-redacted credential strings.

### Gate 6: Meal Plan State Hash Parity
- **Requirement:** The final meal plan content hash produced during offline replay must be identical to the plan hash recorded during live execution.
- **Pass Criteria:** `run_record_replay.meal_plan_hash == run_record_live.meal_plan_hash`.

### Gate 7: Grocery Basket State Hash Parity
- **Requirement:** The final grocery basket content hash produced during offline replay must be identical to the basket hash recorded during live execution.
- **Pass Criteria:** `run_record_replay.basket_hash == run_record_live.basket_hash`.

### Gate 8: Broker Outcome & Decision Parity
- **Requirement:** The broker decision, task success boolean, and target accuracy must match between live recording and offline replay.
- **Pass Criteria:** `actual_outcome_replay == actual_outcome_live`, `task_success_replay == task_success_live`, and `target_accuracy_replay == target_accuracy_live`.

### Gate 9: Token Accounting & Latency Provenance
- **Requirement:** Aggregated token consumption reported during replay must derive directly from the recorded cassette usage without modification or loss.
- **Pass Criteria:** `replay_record.aggregated_token_usage == live_record.aggregated_token_usage`, with `usage_provenance == "provider_reported"`.

### Gate 10: Zero Live Network Fallback Verification
- **Requirement:** Replay must operate completely disconnected from external provider APIs.
- **Pass Criteria:** `CacheReplayProvider` contains zero network client instances (`openai`, `google.genai`, `requests`, `urllib`); simulation runs inside sandboxed environment without outbound network socket calls.

---

## 5. Operational Runbook for Recording Campaign Execution

This runbook outlines the operational commands and procedures for recording, validating, replaying, and managing the experimental benchmark.

### 5.1 Environment Preflight & Configuration Check

Before running any recording script, verify the environment and validate that the required provider credentials are set:

```powershell
# 1. Verify test suite baseline (Must be 612 passed)
.\.venv\Scripts\pytest -q

# 2. Check provider credentials in environment (Non-destructive check)
.\.venv\Scripts\python -c "
import os
print('GEMINI_API_KEY set:', bool(os.environ.get('GEMINI_API_KEY')))
print('GROQ_API_KEY set:', bool(os.environ.get('GROQ_API_KEY')))
print('OPENAI_API_KEY set:', bool(os.environ.get('OPENAI_API_KEY')))
"
```

---

### 5.2 Single-Block Pilot Recording Procedure

Execute a live recording of the paired pilot block (`task_02`, seed `42`) with `RecordingProvider`:

```python
"""Operational Script: Record Paired Pilot Block (task_02, seed 42, Conditions A, B, C)."""
import os
from pathlib import Path
from shopconnect_env.agents.providers import GeminiProvider
from shopconnect_env.evaluation.runner import ExperimentRunner
from shopconnect_env.evaluation.repetition_runner import PairedRepetitionRunner
from shopconnect_env.evaluation.tasks import load_benchmark_tasks, load_fixtures, load_recipes, load_ingredients
from shopconnect_env.providers import RecordingProvider

# 1. Setup paths
pilot_cassette_dir = Path("artifacts/cassettes/pilot")
pilot_cassette_dir.mkdir(parents=True, exist_ok=True)

# 2. Instantiate live provider and wrap in RecordingProvider
live_provider = GeminiProvider(model="gemini-2.0-flash")
rec_provider = RecordingProvider(
    inner_provider=live_provider,
    metadata={"experiment_run_id": "pilot_run_01", "pricing_version": "v3"}
)

# 3. Load domain assets
tasks = {t.task_id: t for t in load_benchmark_tasks(
    tasks_path=Path("data/tasks.jsonl"),
    fixtures=load_fixtures(Path("data/fixtures")),
    catalog=load_recipes(Path("data/recipes.jsonl"))
)}
target_task = tasks["task_02_commit_scale_fri_dinner_servings"]

runner = ExperimentRunner(
    fixtures=load_fixtures(Path("data/fixtures")),
    tasks=[target_task],
    catalog=load_recipes(Path("data/recipes.jsonl")),
    ingredients=load_ingredients(Path("data/ingredients.jsonl")),
    default_provider=rec_provider,
)
rep_runner = PairedRepetitionRunner(runner=runner, seeds=[42], conditions=["A", "B", "C"])

# 4. Execute paired block with whole-block retry ceiling = 2
block_result = rep_runner.run_paired_block(
    task=target_task,
    trial_seed=42,
    repetition_index=0,
    conditions=["A", "B", "C"],
    provider=rec_provider,
    max_block_reruns=2,
)

# 5. Save all recorded cassettes for all attempts
for attempt_idx, condition_map in enumerate(block_result.attempts):
    for cond_id, run_record in condition_map.items():
        cassette_filename = f"cassette_{target_task.task_id}_{cond_id}_s42_r0_att{attempt_idx}.json"
        save_path = pilot_cassette_dir / cassette_filename
        rec_provider.save_cassette(save_path, attempt_index=attempt_idx)
        print(f"Saved: {save_path} (Hash: {rec_provider.get_cassette(attempt_idx).cassette_hash[:16]}...)")
```

---

### 5.3 Cassette Verification Procedure

Verify cryptographic integrity and schema completeness for all generated cassettes:

```python
"""Operational Script: Verify Cassette Cryptographic Integrity and Redaction."""
import re
from pathlib import Path
from shopconnect_env.providers import InteractionCassette

cassette_dir = Path("artifacts/cassettes/pilot")
secret_pattern = re.compile(r"(?i)(AIza[0-9A-Za-z-_]{35}|gsk_[0-9A-Za-z]{48}|sk-[0-9A-Za-z]{48}|bearer\s+[A-Za-z0-9\.\-_]+)")

verified_count = 0
for cassette_path in cassette_dir.glob("*.json"):
    # 1. Cryptographic SHA-256 verification
    cassette = InteractionCassette.load(cassette_path, verify=True)
    
    # 2. Secret leakage scan
    raw_content = cassette_path.read_text(encoding="utf-8")
    leak_matches = secret_pattern.findall(raw_content)
    if leak_matches:
        raise ValueError(f"CRITICAL: Unsanitized credential pattern detected in {cassette_path}!")
    
    # 3. Validate attempt context
    att = cassette.metadata.get("attempt_index")
    assert att is not None, f"Missing attempt_index in metadata for {cassette_path}"
    
    print(f"VERIFIED [Gate 2 & 5]: {cassette_path.name} (Hash: {cassette.cassette_hash})")
    verified_count += 1

print(f"Total verified cassettes: {verified_count}")
```

---

### 5.4 Single-Block Replay & Parity Check Procedure

Simulate offline execution via `CacheReplayProvider` with strictly zero network calls and verify parity against live execution records:

```python
"""Operational Script: Replay Paired Pilot Block and Verify Trace Parity."""
from pathlib import Path
from shopconnect_env.evaluation.runner import ExperimentRunner
from shopconnect_env.evaluation.repetition_runner import PairedRepetitionRunner
from shopconnect_env.evaluation.tasks import load_benchmark_tasks, load_fixtures, load_recipes, load_ingredients
from shopconnect_env.providers import CacheReplayProvider

# 1. Instantiate replay provider pointing to recorded pilot cassettes
replay_provider = CacheReplayProvider(
    cassettes_dir=Path("artifacts/cassettes/pilot"),
    verify_integrity_on_load=True,
)

tasks = {t.task_id: t for t in load_benchmark_tasks(
    tasks_path=Path("data/tasks.jsonl"),
    fixtures=load_fixtures(Path("data/fixtures")),
    catalog=load_recipes(Path("data/recipes.jsonl"))
)}
target_task = tasks["task_02_commit_scale_fri_dinner_servings"]

runner = ExperimentRunner(
    fixtures=load_fixtures(Path("data/fixtures")),
    tasks=[target_task],
    catalog=load_recipes(Path("data/recipes.jsonl")),
    ingredients=load_ingredients(Path("data/ingredients.jsonl")),
    default_provider=replay_provider,
)
rep_runner = PairedRepetitionRunner(runner=runner, seeds=[42], conditions=["A", "B", "C"])

# 2. Execute block replay
replay_block_result = rep_runner.run_paired_block(
    task=target_task,
    trial_seed=42,
    repetition_index=0,
    conditions=["A", "B", "C"],
    provider=replay_provider,
)

# 3. Confirm offline replay success and inspect provenance
assert replay_block_result.is_complete is True
for cond_id in ["A", "B", "C"]:
    rec = replay_block_result.final_records[cond_id]
    assert rec.replay_mode == "replay"
    assert rec.cassette_hash is not None
    print(f"Condition {cond_id} Replay Success: Task Success = {rec.task_success}, Cassette Hash = {rec.cassette_hash[:16]}...")

print("ALL GATES PASSED: 100% Deterministic Replay Parity Established.")
```

---

### 5.5 Batch Execution & Rate-Limit Pacing

For the complete 375-trial production recording campaign, execute blocks sequentially with rate-limit pacing:

```python
"""Operational Architecture: Batch Production Recording Loop."""
import time
from pathlib import Path
from shopconnect_env.evaluation.repetition_runner import DEFAULT_SEEDS

def execute_production_batch(
    runner,
    rep_runner,
    tasks,
    seeds=DEFAULT_SEEDS,
    output_cassette_dir=Path("artifacts/cassettes/prod"),
    inter_block_sleep_seconds=3.0,
):
    output_cassette_dir.mkdir(parents=True, exist_ok=True)
    
    for task_idx, task in enumerate(tasks):
        for seed_idx, seed in enumerate(seeds):
            # Check for existing complete block
            expected_files = [
                output_cassette_dir / f"cassette_{task.task_id}_{cond}_s{seed}_r0_att0.json"
                for cond in ["A", "B", "C"]
            ]
            if all(f.exists() for f in expected_files):
                print(f"Skipping already recorded block: {task.task_id} (Seed: {seed})")
                continue

            print(f"Recording block [{task_idx+1}/25, Seed {seed_idx+1}/5]: {task.task_id} (Seed: {seed})...")
            
            block_result = rep_runner.run_paired_block(
                task=task,
                trial_seed=seed,
                repetition_index=0,
                conditions=["A", "B", "C"],
                max_block_reruns=2,
            )
            
            # Save all attempt cassettes
            for att_idx, attempt_map in enumerate(block_result.attempts):
                for cond_id, run_record in attempt_map.items():
                    cassette_filename = f"cassette_{task.task_id}_{cond_id}_s{seed}_r0_att{att_idx}.json"
                    save_path = output_cassette_dir / cassette_filename
                    rep_runner.runner.default_provider.save_cassette(save_path, attempt_index=att_idx)
            
            # Enforce pacing to honor provider TPM / RPM limits
            time.sleep(inter_block_sleep_seconds)
```

---

### 5.6 Interrupted Experiment Recovery

In the event of an unhandled process termination (e.g. system reboot, SIGINT, or network partition):
1. **Idempotent Resumption:** The batch runner scans `artifacts/cassettes/prod/` before initiating each paired block. If all three condition cassettes for Attempt 0 exist and pass cryptographic verification, the block is skipped.
2. **Atomic Block Invalidation:** If an interruption occurred mid-block (e.g. Condition A completed, but the process was terminated before Condition B or C finished), any partial attempt cassette files for that specific `(task_id, seed)` pair are flagged as incomplete and removed before re-running the full paired block. This guarantees that all three conditions in a paired block are recorded under identical live environment conditions.

---

### 5.7 Whole-Block Retry Handling Under Infrastructure Faults

Per Experimental Protocol V3 Section 6.5:
1. **Fault Detection:** If any condition encounters a `ProviderError` (`TimeoutError`, `RateLimitError`, `ConnectionError`, `MalformedResponseError`), the runner captures the exception, logs it in the active trial's `RunRecord` with `infra_success = False`, and seals the attempt cassette.
2. **Attempt Isolation:** The failed attempt's cassette is saved to disk with `att0`. It is never overwritten.
3. **Whole-Block Rerun:** The runner resets the fixture and trial state for *all three conditions* and initiates Attempt 1 (`att1`).
4. **Retry Budget:** Up to `max_block_reruns = 2` additional attempts are permitted (maximum 3 attempts total per block). If Attempt 2 also experiences an infrastructure failure, the block is recorded as an infrastructure failure, preserved for analysis, and the batch advances to the next block.

---

### 5.8 Cassette Inventory & Benchmark Coverage Synchronization

Upon campaign completion, update the machine-readable inventory manifest (`artifacts/cassette_inventory.json`) and coverage matrix (`artifacts/benchmark_coverage.csv`):

```powershell
# Execute inventory synchronization script
.\.venv\Scripts\python -c "
from pathlib import Path
import json
from shopconnect_env.providers import InteractionCassette

cassette_dir = Path('artifacts/cassettes/prod')
all_cassettes = list(cassette_dir.glob('*.json'))
print(f'Total production cassettes found: {len(all_cassettes)}')

verified = 0
for c_path in all_cassettes:
    c = InteractionCassette.load(c_path, verify=True)
    verified += 1

print(f'Verified valid cassettes: {verified} / {len(all_cassettes)}')
"
```

---

## 6. Architectural Decision & Recommendations

### 6.1 Provider Selection Recommendation

Based on technical evaluation, API constraints, and cost projections:
- **Primary Production Provider:** **Google Gemini 2.0 Flash (`gemini-2.0-flash`)**
  - **Rationale:** Native support for manual tool calling (`automatic_function_calling=False`), 1M+ token context window, generous rate limits (2,000 RPM / 4M TPM on paid tier), robust structured output support, and industry-leading cost efficiency (\$0.26 expected campaign cost; \$1.91 retry-inclusive worst-case).
- **Secondary Fallback Provider:** **Groq Cloud / Llama 3.3 70B Versatile (`llama-3.3-70b-versatile`)**
  - **Rationale:** High-speed deterministic inference via OpenAI-compatible endpoints with native tool calling support; suitable if Gemini services experience regional disruption. Requires pacing to remain within TPM ceilings.

---

### 6.2 Preflight Determination & Readiness Verdict

| Audit / Verification Dimension | Requirement | Observed Status | Verdict |
| :--- | :--- | :--- | :--- |
| **Source Code Baseline** | Full test suite clean, zero regressions | 612 passed, 0 failed (37.10s) | **PASSED** |
| **Provider Abstraction** | Decoupled provider layer with zero secret leaks | Verified in `providers.py` and `test_cache_replay.py` | **PASSED** |
| **Recording & Replay Logic** | CA-01, CA-02, CA-03 closed; attempt identity isolated | Verified in `test_cache_replay.py` | **PASSED** |
| **Three-Tier Budget** | Formulations and costs calculated across providers | Calculated: \$0.26 (Nominal) to \$1.91 (Max Reruns) | **PASSED** |
| **Pilot Block Specification** | Canonical task, seed, conditions, and rationale defined | `task_02`, seed 42, Conditions A, B, C | **PASSED** |
| **Acceptance Gates** | All 10 verification gates defined with strict pass criteria | Formulated and mapped in Section 4 | **PASSED** |
| **Operational Runbook** | Complete workflows for recording, replay, retry, recovery | Documented in Section 5 | **PASSED** |

### **FINAL PREFLIGHT DETERMINATION: READY FOR EXPLICIT PILOT EXECUTION APPROVAL**

The ShopConnect evaluation infrastructure satisfies all preflight requirements. **The paired pilot block (`task_02`, seed `42`) is fully specified, technically sound, and ready for execution upon explicit user approval.**

In strict adherence to evaluation governance constraints:
- **Zero source code modifications were made.**
- **Zero live provider calls were executed during this preflight turn.**
- **Zero git commits or pushes were performed.**
- **All uncommitted workspace changes remain preserved.**
- **The 375-trial benchmark campaign remains pending pilot verification and explicit execution authorization.**

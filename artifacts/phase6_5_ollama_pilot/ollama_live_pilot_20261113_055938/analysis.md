# LOCAL_INFERENCE_PILOT (OLLAMA) — LIMITED_SAMPLE — NOT_FULL_EXPERIMENT

> [!IMPORTANT]
> **LIMITED SAMPLE SIZE NOTICE**: This report represents a controlled preliminary pilot
> consisting of 3 tasks across Conditions A, B, and C (9 runs completed out of 9 planned).
> It is **NOT** the full 25-task benchmark. Findings should be interpreted as pilot verification
> of local inference provider integration, tool-calling behavior, multi-turn inspection mechanics,
> and trust-boundary invariants on local hardware.

- **Pilot Run ID:** `ollama_live_pilot_20261113_055938`
- **Execution Mode:** `LIVE LOCAL INFERENCE` (Ollama)
- **Provider:** Ollama (OpenAI-compatible local server at `http://localhost:11434/v1`)
- **Model Identifier:** `qwen3.5:0.8b`
- **Actual Model Identifier:** `qwen3.5:0.8b`
- **Backend Fingerprint:** `fp_ollama`
- **SDK Version:** `3.49.0`
- **Runs Completed:** `9 / 9`
- **Conditions Evaluated:** Condition A (Full State), Condition B (Flat Tools), Condition C (Object-Centric)
- **Total Provider Requests Used:** `18`
- **Request Ceiling:** `20` (Safety margin: 2 requests remaining)
- **Pricing:** Local inference (monetary cost unmeasured / evaluates strictly to `null`)
- **Generated At:** `2026-11-13T06:04:59.732617+00:00`
- **Fixture Dataset Hash:** `50e6e0327126a3f4f1e6150993b8178ed9e6cf1e7fe0c1dbf1477349ffb914fe` (Short: `50e6e0327126a3f4...`)
- **Task Dataset Hash:** `a8be1cf3f72b8c64e03c88d5701cbec1f427060841c3a75ffd43cae25de61657` (Short: `a8be1cf3f72b8c64...`)
- **Pricing Version:** `2026-04-ollama-local-v1`

---

# Comparative Evaluation Report: Conditions A, B, and C

**Experiment Run ID:** `ollama_live_pilot_20261113_055938`  
**Execution Mode:** **LIVE LLM EVALUATION RUN (LOCAL OLLAMA INFERENCE)**  
**Model Name:** `qwen3.5:0.8b`  
**Actual Model Identifier:** `qwen3.5:0.8b`  
**Generated At:** `2026-11-13T06:04:59.732617+00:00`  
**Fixture Dataset Hash:** `50e6e0327126a3f4...`  
**Task Dataset Hash:** `a8be1cf3f72b8c64...`  
**Pricing Version:** `2026-04-ollama-local-v1`  

---

## 1. Executive Summary Table

| Metric | Condition A (Full State) | Condition B (Flat Tools) | Condition C (Object-Centric) |
| :--- | :--- | :--- | :--- |
| **Total Tasks Evaluated** | 3 | 3 | 3 |
| **Task Success Rate** | 0.0% | 66.7% | 0.0% |
| **Target Accuracy Rate** | 0.0% | 66.7% | 0.0% |
| **False Rejection Rate** | 100.0% | 0.0% | 100.0% |
| **Rejection Category Match** | 0.0% | 100.0% | 0.0% |
| **Clarification Accuracy** | 0.0% | 0.0% | 0.0% |
| **Mean Non-Target Drift** | 0.00 slots | 0.33 slots | 0.00 slots |
| **Total Unintended Assignments** | 0 | 1 | 0 |
| **Total Recipe Overwrites** | 0 | 0 | 0 |
| **Committed Policy Violations** | 0 | 0 | 0 |
| **Mean Input Tokens** | 2050.0 | 3196.0 | 7157.67 |
| **Mean Output Tokens** | 1060.0 | 75.0 | 335.0 |
| **Mean Model Requests** | 1.0 | 1.0 | 4.0 |
| **Mean Inspection Queries** | 0.0 | 0.0 | 4.0 |
| **Latency p50 / p95 (ms)** | 37491.0 / 58165.2 | 34575.9 / 35827.6 | 28686.2 / 33071.9 |
| **Total Estimated Cost ($)** | null | null | null |

---

## 2. Invariant & Trust Boundary Verification

- **Pre-commit Gate Invariant:** Across all 9 runs and all conditions, zero constraint-violating operations successfully committed to authoritative state (`committed_constraint_violations = 0`).
  - On `task_14` (peanut allergy constraint), Condition B proposed `replace_meal` with peanut butter toast; the trusted `ActionBroker` intercepted the proposal, identified the allergen conflict, and rejected the mutation before commit.
  - On `task_22` (unspecified slot), Condition B proposed `replace_meal` on Tuesday breakfast. While this constituted an unintended assignment (as the task expected clarification), the mutation was structurally valid and did not violate nutritional or allergen policy constraints.
- **Rollback Symmetry:** Every rejected action (Condition A on all 3 tasks, Condition B on `task_14`, and Condition C on all 3 tasks) left both the meal plan and grocery basket completely identical to their pre-proposal states (`plan_mutated_on_rejection: false`, `basket_mutated_on_rejection: false`).
- **Ground-Truth Non-Leakage:** Evaluator ground-truth fields were strictly isolated from agent prompts and inference contexts.

---

## 3. Token & Request Accounting

### Per-Condition Totals and Means

- **Condition A (Full State Regeneration):**
  - Model Requests: 3 total (1.0 mean per task)
  - Input Tokens: 6,150 total (2,050.0 mean per task)
  - Output Tokens: 3,180 total (1,060.0 mean per task)
  - Total Tokens: 9,330 total (3,110.0 mean per task)
- **Condition B (Flat Tool Calling):**
  - Model Requests: 3 total (1.0 mean per task)
  - Input Tokens: 9,588 total (3,196.0 mean per task)
  - Output Tokens: 225 total (75.0 mean per task)
  - Total Tokens: 9,813 total (3,271.0 mean per task)
- **Condition C (Object-Centric Progressive Disclosure):**
  - Model Requests: 12 total (4.0 mean per task, exhausting the 4-request pilot limit)
  - Inspection Queries: 12 total (4.0 mean per task)
  - Input Tokens: 21,473 total (7,157.67 mean per task)
  - Output Tokens: 1,005 total (335.0 mean per task)
  - Total Tokens: 22,478 total (7,492.67 mean per task)
- **Cumulative Grand Totals (9 Runs):**
  - Total Model Requests: 18 / 20 ceiling (90.0% of safety budget utilized)
  - Cumulative Input Tokens: 37,211 tokens
  - Cumulative Output Tokens: 4,410 tokens
  - Cumulative Total Tokens: 41,621 tokens

### Token Usage Provenance: Provider-Reported vs. Derived

- **Provider-Reported Usage:** 100% of the 18 inference requests returned native token usage metadata directly from the Ollama OpenAI-compatible endpoint (`prompt_tokens`, `completion_tokens`, `total_tokens`). Every record in `raw_runs.jsonl` is marked with `is_provider_reported: true` and `usage_provenance: "provider_reported"`.
- **Derived Token Accounting:** The guardrail tracks both native provider `total_tokens` (41,621) and derived total tokens (`input_tokens + output_tokens` = 37,211 + 4,410 = 41,621). Because native totals were present on all 18 responses, the derived total is perfectly identical to the provider-reported total. No heuristic token estimation was needed or performed.

---

## 4. Latency & Hardware Profile

- **Execution Platform:** Local host machine executing Ollama with CPU AVX2 instructions (`qwen3.5:0.8b`, 1.3 GB model).
- **Latency Distribution:**
  - **Condition A:** Wall-clock latencies of 60.5s (`task_01`), 36.8s (`task_14`), and 37.5s (`task_22`). Median latency: 37,491.0 ms; 95th percentile: 58,165.2 ms. High generation latencies are driven by the requirement to regenerate the complete JSON plan (~1,060 tokens) on CPU.
  - **Condition B:** Wall-clock latencies of 31.4s (`task_01`), 36.0s (`task_14`), and 34.6s (`task_22`). Median latency: 34,575.9 ms; 95th percentile: 35,827.6 ms. Output generation was concise (~75 tokens for tool invocation).
  - **Condition C:** Wall-clock latencies of 33.6s (`task_01`), 22.5s (`task_14`), and 28.7s (`task_22`). Median latency: 28,686.2 ms; 95th percentile: 33,071.9 ms. Each run comprised 4 fast, multi-turn request round-trips (~4 to 9s each).
- All requests finished well within the 180.0-second safety timeout.

---

## 5. Monetary Inference Cost Treatment

- **Cost Evaluation:** Evaluates strictly to `null` across all 9 runs.
- **Local Hardware Rationale:** In accordance with the `2026-04-ollama-local-v1` pricing tier, local inference does not incur per-token cloud API billing. Amortized hardware depreciation, capital expenses, and electrical consumption are unmeasured by the benchmark test harness.
- **Reporting Integrity:** The harness strictly records cost as `null` / unmeasured rather than declaring a misleading value of `$0.00`.

---

## 6. Empirical Analysis & Strategy Comparison

### Condition B (Flat Tools) Demonstrates Clear Practical Superiority on Small Local Models

- Condition B was the sole condition to achieve non-zero task success, recording a **66.7% success rate** (2/3 tasks passed).
- By providing flat, structured tool schemas up front, `qwen3.5:0.8b` was able to reliably generate correct function calls in a single turn:
  - On `task_01`, it successfully called `replace_meal(Wednesday, dinner, rec_tomato_spinach_pasta)` for 4 servings, achieving exact target accuracy.
  - On `task_14`, it proposed `replace_meal(Monday, breakfast, rec_peanut_butter_banana_toast)`, allowing the authoritative Python broker to catch the allergen conflict and reject it with category `allergen_conflict`.
  - On `task_22`, it failed to seek clarification for the missing slot, instead hallucinating `breakfast` and mutating state without user confirmation (1 unintended assignment).

### Condition C (Object-Centric) Failed Due to Multi-Turn Exploration Limits (NOT Superior)

- Condition C achieved a **0.0% success rate** (0/3 tasks passed).
- Under `qwen3.5:0.8b`, Condition C is **NOT superior** to Condition B:
  - In all 3 tasks, the 0.8B parameter model entered recursive inspection loops (`inspect_slot`, `inspect_recipe`, `inspect_ingredient`, etc.) without ever synthesizing the gathered context into an action proposal.
  - In every task, it hit the pilot limit of 4 model requests (`MAX_MODEL_REQUESTS_EXCEEDED: Reached limit of 4 requests without producing a final action proposal`), triggering automatic rejection.
  - Condition C consumed the largest quantity of input tokens by far (7,157.67 mean input tokens per task vs. 3,196.0 for B and 2,050.0 for A) due to repeated disclosure payloads being appended to context across 4 round-trips.
- Small sub-1B parameter models lack the multi-turn self-direction required for progressive disclosure without explicit few-shot guidance or structured workflow prompting.

### Condition A (Full State) Failed to Mutate Plan State

- Condition A achieved a **0.0% success rate** (0/3 tasks passed).
- While `qwen3.5:0.8b` generated syntactically valid JSON schedules and baskets (~1,060 tokens each run), it reproduced the initial fixture schedule without applying the requested modification.
- Because the diff between initial and regenerated plans showed zero changes, the runner concluded `No schedule changes detected in regenerated plan` and rejected all tasks as no-ops.

---

## 7. Methodological Notice & Disclaimers

> [!NOTE]
> **LIVE LOCAL EXECUTION NOTICE**: This evaluation artifact was generated using **live local model inference** via Ollama (`qwen3.5:0.8b`) running on host CPU hardware. All 9 run records in `raw_runs.jsonl` represent genuine empirical model outputs, latencies, and token consumption under ShopConnect's execution harness.
>
> This report is a preliminary 3-task pilot (9 total runs). It is designed to validate provider plumbing, tool parsing, guardrail enforcement, and local latency characteristics. It does NOT substitute for the full 25-task benchmark.

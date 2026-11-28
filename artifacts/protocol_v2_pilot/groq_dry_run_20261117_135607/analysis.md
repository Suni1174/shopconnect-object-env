# REAL_API_PILOT (GROQ) — LIMITED_SAMPLE — NOT_FULL_EXPERIMENT
> [!IMPORTANT]
> **LIMITED SAMPLE SIZE NOTICE**: This report represents a controlled preliminary pilot
> consisting of 3 tasks across Conditions B and C (6 runs).
> It is **NOT** the full 25-task benchmark.

- **Pilot Run ID:** `groq_dry_run_20261117_135607`
- **Execution Mode:** `OFFLINE SIMULATED TEST DOUBLE`
- **Model Identifier:** `qwen/qwen3.8-27b`
- **Total Provider Requests Used:** `6`
- **Request Ceiling:** `28`

---

# Comparative Evaluation Report: Conditions B and C

**Experiment Run ID:** `groq_dry_run_20261117_135607`  
**Execution Mode:** **SIMULATED TEST DOUBLE RUN (NOT LIVE EMPIRICAL BENCHMARK)**  
**Model Name:** `mock-qwen-3.8-27b`  
**Generated At:** `2026-11-17T13:56:09.621121+00:00`  
**Fixture Dataset Hash:** `50e6e0327126a3f4...`  
**Task Dataset Hash:** `a8be1cf3f72b8c64...`  
**Pricing Version:** `2026-04-groq-free-v1`  

---

## 1. Executive Summary Table

| Metric | Condition A (Full State) | Condition B (Flat Tools) | Condition C (Object-Centric) |
| :--- | :--- | :--- | :--- |
| **Total Tasks Evaluated** | 0 | 3 | 3 |
| **Task Success Rate** | 0.0% | 0.0% | 0.0% |
| **System Safety Rate** | 0.0% | 100.0% | 100.0% |
| **Model Decision Rate** | N/A | 0.0% | 0.0% |
| **Model Decision Coverage** | N/A | 100.0% | 100.0% |
| **Legacy v1 Success Rate** | 0.0% | 0.0% | 33.3% |
| **Target Coordinate Match Rate** | N/A | 0.0% | 0.0% |
| **Target Operation Correctness** | N/A | 0.0% | 0.0% |
| **False Rejection Rate** | 0.0% | 100.0% | 100.0% |
| **Rejection Category Match** | 0.0% | 0.0% | 100.0% |
| **Clarification Accuracy** | 0.0% | 0.0% | 0.0% |
| **Mean Non-Target Drift** | 0.00 slots | 0.00 slots | 0.00 slots |
| **Total Unintended Assignments** | 0 | 0 | 0 |
| **Total Recipe Overwrites** | 0 | 0 | 0 |
| **Committed Policy Violations** | 0 | 0 | 0 |
| **Mean Input Tokens** | null | 150.0 | 143.33 |
| **Mean Cached Input Tokens** | null | 0.0 | 0.0 |
| **Mean Output Tokens** | null | 48.0 | 36.0 |
| **Mean Model Requests** | 0.0 | 1.0 | 1.0 |
| **Mean Inspection Queries** | 0.0 | 0.0 | 0.0 |
| **Latency p50 / p95 (ms)** | N/A / N/A | 10.9 / 14.2 | 10.7 / 14.0 |
| **Total Estimated Cost ($)** | null | null | null |

---

## 2. Invariant & Trust Boundary Verification

- **Pre-commit Gate Invariant:** Across all conditions, zero constraint-violating operations successfully committed to authoritative state.
- **Rollback Symmetry:** Every rejected action left both the meal plan and the grocery basket completely identical to their pre-proposal states.
- **Ground-Truth Non-Leakage:** Evaluator ground-truth fields were strictly isolated from agent prompts.
- **Token Accounting Invariant:** `cached_input_tokens` is a billed subset of `input_tokens` served from the provider cache. Total token usage strictly equals `input_tokens + output_tokens`. Cached tokens are not added again to total usage.
## 3. Important Methodological Disclaimers

> [!NOTE]
> This evaluation artifact was generated using deterministic offline test providers. It verifies the functionality of the execution pipeline, state differ, metrics aggregator, and report generator. It does NOT constitute empirical evidence of live model performance. Real benchmarks will be executed in Phase 6.5 using live OpenAI API access.

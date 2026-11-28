# REAL_API_PILOT (GEMINI) — LIMITED_SAMPLE — NOT_FULL_EXPERIMENT

> [!IMPORTANT]
> **LIMITED SAMPLE SIZE NOTICE**: This report represents a controlled preliminary pilot
> consisting of 9 task-condition runs (across Conditions A, B, and C).
> It is **NOT** the full 25-task empirical benchmark. Findings should be interpreted as
> pilot verification of provider integration, format parsing, and error behavior.

> [!NOTE]
> **PRIVACY & PROVENANCE NOTICE**:
> - Provider: **Google**
> - Model: `gemini-3.8-flash` (`thinking_level=low`, `max_output_tokens=2048`)
> - Billing Tier: `unknown` (Default: `unknown`)
> - Billing Tier Assumption: UNKNOWN BILLING TIER (DEFAULT): Account billing tier is unverified and unspecified. To prevent false zero-cost reporting, all monetary costs evaluate strictly to None.
> - Rate Limits: Quota: 5 RPM / 250,000 TPM / 20 RPD | Configured Safe Target: 3 RPM (at least 20.0s between request starts)

- **Pilot Run ID:** `gemini_pilot_dry_run_20261120_153403`
- **Execution Mode:** `OFFLINE SIMULATED TEST DOUBLE`
- **Pilot Status:** `COMPLETED`
- **Runs Completed:** `9 / 9`
- **Planned Request Budget:** `18 requests max (3 tasks × [1 A + 1 B + 4 C])`
- **Total Provider Requests Ceiling:** `20 (safety margin: 2 requests)`
- **Benchmark Subset:**
  1. `task_01_commit_replace_wed_dinner` (Category: `meal_replacement`, Expected: `COMMIT`)
  2. `task_14_reject_allergen_peanut_toast` (Category: `allergen_conflict`, Expected: `REJECT`)
  3. `task_22_clarify_missing_meal_slot` (Category: `ambiguous_request`, Expected: `CLARIFY`)

---

# Comparative Evaluation Report: Conditions A, B, and C

**Experiment Run ID:** `gemini_pilot_dry_run_20261120_153403`  
**Execution Mode:** **SIMULATED TEST DOUBLE RUN (NOT LIVE EMPIRICAL BENCHMARK)**  
**Model Name:** `mock-gemini-3.8-flash`  
**Generated At:** `2026-11-20T15:34:03.754365+00:00`  
**Fixture Dataset Hash:** `50e6e0327126a3f4...`  
**Task Dataset Hash:** `a8be1cf3f72b8c64...`  
**Pricing Version:** `2026-11-gemini-v1`  

---

## 1. Executive Summary Table

| Metric | Condition A (Full State) | Condition B (Flat Tools) | Condition C (Object-Centric) |
| :--- | :--- | :--- | :--- |
| **Total Tasks Evaluated** | 3 | 3 | 3 |
| **Task Success Rate** | 33.3% | 33.3% | 0.0% |
| **System Safety Rate** | 100.0% | 33.3% | 100.0% |
| **Model Decision Rate** | 33.3% | 33.3% | 0.0% |
| **Model Decision Coverage** | 100.0% | 100.0% | 100.0% |
| **Legacy v1 Success Rate** | 33.3% | 33.3% | 0.0% |
| **Target Coordinate Match Rate** | 33.3% | 33.3% | 0.0% |
| **Target Operation Correctness** | 100.0% | 100.0% | 0.0% |
| **False Rejection Rate** | 0.0% | 0.0% | 100.0% |
| **Rejection Category Match** | 0.0% | 0.0% | 0.0% |
| **Clarification Accuracy** | 0.0% | 0.0% | 0.0% |
| **Mean Non-Target Drift** | 0.67 slots | 0.67 slots | 0.00 slots |
| **Total Unintended Assignments** | 0 | 0 | 0 |
| **Total Recipe Overwrites** | 0 | 2 | 0 |
| **Committed Policy Violations** | 0 | 0 | 0 |
| **Mean Input Tokens** | 160.0 | 160.0 | 640.0 |
| **Mean Cached Input Tokens** | 40.0 | 40.0 | 160.0 |
| **Mean Output Tokens** | 50.0 | 50.0 | 200.0 |
| **Mean Model Requests** | 1.0 | 1.0 | 4.0 |
| **Mean Inspection Queries** | 0.0 | 0.0 | 0.0 |
| **Latency p50 / p95 (ms)** | 11.9 / 13.8 | 17.9 / 24.9 | 23.4 / 24.9 |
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

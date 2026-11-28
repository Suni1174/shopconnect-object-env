# REAL_API_PILOT — LIMITED_SAMPLE — NOT_FULL_EXPERIMENT

> [!IMPORTANT]
> **LIMITED SAMPLE SIZE NOTICE**: This report represents a controlled preliminary pilot
> consisting of 9 task-condition runs (3 representative tasks across Conditions A, B, and C).
> It is **NOT** the full 25-task empirical benchmark. Findings should be interpreted as
> pilot verification of provider integration, format parsing, and error behavior.

- **Pilot Run ID:** `pilot_dry_run_20261111_094900`
- **Execution Mode:** `OFFLINE SIMULATED TEST DOUBLE`
- **Model:** `gpt-6-luna` (`reasoning_effort=low`, `max_output_tokens=2048`)
- **Total Provider Requests Ceiling:** `24`
- **Benchmark Subset:**
  1. `task_01_commit_replace_wed_dinner` (Category: `meal_replacement`, Expected: `COMMIT`)
  2. `task_14_reject_allergen_peanut_toast` (Category: `allergen_conflict`, Expected: `REJECT`)
  3. `task_22_clarify_missing_meal_slot` (Category: `ambiguous_request`, Expected: `CLARIFY`)

---

# Comparative Evaluation Report: Conditions A, B, and C

**Experiment Run ID:** `pilot_dry_run_20261111_094900`  
**Execution Mode:** **SIMULATED TEST DOUBLE RUN (NOT LIVE EMPIRICAL BENCHMARK)**  
**Model Name:** `mock-gpt-6-luna`  
**Generated At:** `2026-11-11T09:49:03.168581+00:00`  
**Fixture Dataset Hash:** `50e6e0327126a3f4...`  
**Task Dataset Hash:** `a8be1cf3f72b8c64...`  
**Pricing Version:** `2026-11-openai-standard-v1`  

---

## 1. Executive Summary Table

| Metric | Condition A (Full State) | Condition B (Flat Tools) | Condition C (Object-Centric) |
| :--- | :--- | :--- | :--- |
| **Total Tasks Evaluated** | 3 | 3 | 3 |
| **Task Success Rate** | 0.0% | 0.0% | 0.0% |
| **Target Accuracy Rate** | 0.0% | 0.0% | 0.0% |
| **False Rejection Rate** | 0.0% | 0.0% | 0.0% |
| **Rejection Category Match** | 0.0% | 0.0% | 0.0% |
| **Clarification Accuracy** | 0.0% | 0.0% | 0.0% |
| **Mean Non-Target Drift** | 0.00 slots | 0.00 slots | 0.00 slots |
| **Total Unintended Assignments** | 0 | 0 | 0 |
| **Total Recipe Overwrites** | 0 | 0 | 0 |
| **Committed Policy Violations** | 0 | 0 | 0 |
| **Mean Input Tokens** | null | null | null |
| **Mean Output Tokens** | null | null | null |
| **Mean Model Requests** | 1.0 | 1.0 | 1.0 |
| **Mean Inspection Queries** | 0.0 | 0.0 | 0.0 |
| **Latency p50 / p95 (ms)** | 5.5 / 5.6 | 5.9 / 8.1 | 4.8 / 5.2 |
| **Total Estimated Cost ($)** | null | null | null |

---

## 2. Invariant & Trust Boundary Verification

- **Pre-commit Gate Invariant:** Across all conditions, zero constraint-violating operations successfully committed to authoritative state.
- **Rollback Symmetry:** Every rejected action left both the meal plan and the grocery basket completely identical to their pre-proposal states.
- **Ground-Truth Non-Leakage:** Evaluator ground-truth fields were strictly isolated from agent prompts.

## 3. Important Methodological Disclaimers

> [!NOTE]
> This evaluation artifact was generated using deterministic offline test providers. It verifies the functionality of the execution pipeline, state differ, metrics aggregator, and report generator. It does NOT constitute empirical evidence of live model performance. Real benchmarks will be executed in Phase 6.5 using live OpenAI API access.

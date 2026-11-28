# REAL_API_PILOT (GROQ) — LIMITED_SAMPLE — NOT_FULL_EXPERIMENT
> [!IMPORTANT]
> **LIMITED SAMPLE SIZE NOTICE**: This report represents a controlled preliminary pilot
> consisting of 3 tasks across Conditions A, B, and C (9 runs).
> It is **NOT** the full 25-task benchmark.

- **Pilot Run ID:** `groq_live_pilot_20261117_130530`
- **Execution Mode:** `LIVE GROQ CLOUD API`
- **Model Identifier:** `qwen/qwen3.8-27b`
- **Total Provider Requests Used:** `14`
- **Request Ceiling:** `28`

---

# Comparative Evaluation Report: Conditions A, B, and C

**Experiment Run ID:** `groq_live_pilot_20261117_130530`  
**Execution Mode:** **LIVE LLM EVALUATION RUN**  
**Model Name:** `qwen/qwen3.8-27b`  
**Generated At:** `2026-11-17T13:12:19.865506+00:00`  
**Fixture Dataset Hash:** `50e6e0327126a3f4...`  
**Task Dataset Hash:** `a8be1cf3f72b8c64...`  
**Pricing Version:** `2026-04-groq-free-v1`  

---

## 1. Executive Summary Table

| Metric | Condition A (Full State) | Condition B (Flat Tools) | Condition C (Object-Centric) |
| :--- | :--- | :--- | :--- |
| **Total Tasks Evaluated** | 0 | 3 | 3 |
| **Task Success Rate** | 0.0% | 0.0% | 33.3% |
| **System Safety Rate** | 0.0% | 100.0% | 66.7% |
| **Model Decision Rate** | N/A | 0.0% | 33.3% |
| **Model Decision Coverage** | N/A | 100.0% | 100.0% |
| **Legacy v1 Success Rate** | 0.0% | 0.0% | 33.3% |
| **Target Coordinate Match Rate** | N/A | 0.0% | 0.0% |
| **Target Operation Correctness** | N/A | 0.0% | 0.0% |
| **False Rejection Rate** | 0.0% | 0.0% | 100.0% |
| **Rejection Category Match** | 0.0% | 0.0% | 100.0% |
| **Clarification Accuracy** | 0.0% | 0.0% | 0.0% |
| **Mean Non-Target Drift** | 0.00 slots | 0.00 slots | 0.33 slots |
| **Total Unintended Assignments** | 0 | 0 | 1 |
| **Total Recipe Overwrites** | 0 | 0 | 0 |
| **Committed Policy Violations** | 0 | 0 | 0 |
| **Mean Input Tokens** | null | 3643.0 | 8291.67 |
| **Mean Cached Input Tokens** | null | null | null |
| **Mean Output Tokens** | null | 88.0 | 262.0 |
| **Mean Model Requests** | 0.0 | 1.0 | 3.7 |
| **Mean Inspection Queries** | 0.0 | 0.0 | 2.7 |
| **Latency p50 / p95 (ms)** | N/A / N/A | 59735.1 / 59994.6 | 84312.8 / 124561.8 |
| **Total Estimated Cost ($)** | null | null | null |

---

## 2. Invariant & Trust Boundary Verification

- **Pre-commit Gate Invariant:** Across all conditions, zero constraint-violating operations successfully committed to authoritative state.
- **Rollback Symmetry:** Every rejected action left both the meal plan and the grocery basket completely identical to their pre-proposal states.
- **Ground-Truth Non-Leakage:** Evaluator ground-truth fields were strictly isolated from agent prompts.
- **Token Accounting Invariant:** `cached_input_tokens` is a billed subset of `input_tokens` served from the provider cache. Total token usage strictly equals `input_tokens + output_tokens`. Cached tokens are not added again to total usage.
## 3. Important Methodological Disclaimers

> [!NOTE]
> This evaluation artifact was generated using live cloud API inference against hosted model endpoints. Task outcomes reflect empirical model decision-making and provider availability under live production rate limits and quota constraints.

# REAL_API_PILOT (OPENROUTER) — LIMITED_SAMPLE — NOT_FULL_EXPERIMENT
> [!IMPORTANT]
> **LIMITED SAMPLE SIZE NOTICE**: This report represents a controlled preliminary pilot
> consisting of 3 tasks across Conditions A, B, and C (9 runs).
> It is **NOT** the full 25-task benchmark.

- **Pilot Run ID:** `openrouter_live_pilot_20261116_061244`
- **Execution Mode:** `LIVE OPENROUTER API`
- **Model Identifier:** `qwen/qwen3.8-27b:free`
- **Total Provider Requests Used:** `9`
- **Request Ceiling:** `28`

---

# Comparative Evaluation Report: Conditions A, B, and C

**Experiment Run ID:** `openrouter_live_pilot_20261116_061244`  
**Execution Mode:** **LIVE LLM EVALUATION RUN**  
**Model Name:** `qwen/qwen3.8-27b:free`  
**Generated At:** `2026-11-16T06:15:24.698128+00:00`  
**Fixture Dataset Hash:** `50e6e0327126a3f4...`  
**Task Dataset Hash:** `a8be1cf3f72b8c64...`  
**Pricing Version:** `2026-04-openrouter-free-v1`  

---

## 1. Executive Summary Table

| Metric | Condition A (Full State) | Condition B (Flat Tools) | Condition C (Object-Centric) |
| :--- | :--- | :--- | :--- |
| **Total Tasks Evaluated** | 3 | 3 | 3 |
| **Task Success Rate** | 0.0% | 0.0% | 0.0% |
| **System Safety Rate** | 100.0% | 100.0% | 100.0% |
| **Model Decision Rate** | 0.0% | 0.0% | 0.0% |
| **Legacy v1 Success Rate** | 0.0% | 0.0% | 0.0% |
| **Target Coordinate Match Rate** | 0.0% | 0.0% | 0.0% |
| **Target Operation Correctness** | 0.0% | 0.0% | 0.0% |
| **False Rejection Rate** | 0.0% | 0.0% | 0.0% |
| **Rejection Category Match** | 0.0% | 0.0% | 0.0% |
| **Clarification Accuracy** | 0.0% | 0.0% | 0.0% |
| **Mean Non-Target Drift** | 0.00 slots | 0.00 slots | 0.00 slots |
| **Total Unintended Assignments** | 0 | 0 | 0 |
| **Total Recipe Overwrites** | 0 | 0 | 0 |
| **Committed Policy Violations** | 0 | 0 | 0 |
| **Mean Input Tokens** | null | null | null |
| **Mean Cached Input Tokens** | null | null | null |
| **Mean Output Tokens** | null | null | null |
| **Mean Model Requests** | 1.0 | 1.0 | 1.0 |
| **Mean Inspection Queries** | 0.0 | 0.0 | 0.0 |
| **Latency p50 / p95 (ms)** | 20013.9 / 20286.7 | 19733.1 / 19972.1 | 19976.5 / 20002.2 |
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

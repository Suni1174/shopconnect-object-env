# TASK G4.7 — Consolidated Task 02 Pilot Analysis and Benchmark Scope

**Milestone:** G4.7 / G4.7.2  
**Target Pilot Task:** `task_02_commit_scale_fri_dinner_servings` (Integration & Characterization Baseline)  
**Target Model:** `gemini-3.8-flash` (thinking_level=`medium`, max_output_tokens=2048, temperature omitted)  
**Dataset:** [docs/g4_7_task02_pilot_dataset.json](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_7_task02_pilot_dataset.json)  
**Audited Token Dataset:** [docs/g4_7_1_normalized_token_dataset.json](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_7_1_normalized_token_dataset.json)  
**Scope Decision Record:** [docs/G4_7_2_BENCHMARK_SCOPE_DECISION.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/G4_7_2_BENCHMARK_SCOPE_DECISION.md)  
**Source Freeze Baseline:** [docs/G4_EXPERIMENT_SOURCE_FREEZE.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/G4_EXPERIMENT_SOURCE_FREEZE.md) (`f4c30e2f9ca95e032f0e9ebbd38b90ff1c60e59e`)  
**Status:** COMPLETE — INTEGRATION PILOT CONCLUDED; CAMPAIGN SCOPE FORMALIZED  

---

## 1. Executive Summary & Purpose

This document provides the consolidated forensic analysis of all five canonical benchmark seeds evaluated for `task_02_commit_scale_fri_dinner_servings` under Protocol V3.

### Integration / Pilot Role of Task 02
Task 02 is explicitly designated as the **integration and pilot task**, distinct from the upcoming confirmatory benchmark campaign:
- **Failed Integration Blocks (Seeds 42, 123):** 2 failed integration blocks comprising 18 attempted cassette executions (`att0`, `att1`, `att2`). These trials exposed and verified the root causes of early Gemini tool-schema rejection (`additionalProperties: false`) and function-response serialization mismatches (`tool_call_id` mapping). All failed attempts remain fully documented and preserved in the dataset; they are not erased or replaced.
- **Successful Paired Blocks (Seeds 456, 789, 101112):** 3 successful paired blocks comprising 9 flawless executions across Conditions A, B, and C with 100% block completion on attempt 0 (`att0`), zero infrastructure retries, zero unhandled errors, and 100% terminal plan/basket hash convergence.
- **Sample Size for Descriptive Characterization ($n=3$):** Quantitative comparative statistics are evaluated strictly over the 3 successful paired blocks ($n=3$).

> [!IMPORTANT]
> **Confirmatory Benchmark Scope Boundary**  
> Task 02 serves strictly as the integration characterization baseline and is **not** part of the primary confirmatory campaign. The remaining confirmatory campaign consists of **Tasks 01 and 03–25 (24 tasks total)**. Across 5 canonical seeds and 3 conditions, the confirmatory campaign comprises **360 trial identities** ($24 \times 5 \times 3 = 360$) before permitted retries. It must **never** be silently described as a "25-task campaign."

---

## 2. Comprehensive Trial Data Reconstruction (All 5 Canonical Seeds)

Across all 5 canonical seeds, a total of **27 Gemini cassettes** (54 API interactions) exist on disk in `artifacts/cassettes/gemini_3.8_flash/`. Every trial record below has been directly extracted from disk cassettes and verified through zero-network offline replay.

### Token Accounting & Terminology Rules
- **Total Reported Token Usage** replaces "Total Billed Tokens" to reflect exact provider reporting without implying invoice reconciliation.
- **Raw API Counter Identity:** Across all 54 interactions, Google GenAI API counters satisfy:
  $$\text{Total Reported Tokens} \equiv \text{Prompt Tokens} + \text{Candidate Tokens} + \text{Thinking Tokens}$$
- **Verification of `tool_use_prompt_token_count`:** Explicitly audited across all 54 interactions in all 27 cassettes: **ABSENT** (0 occurrences). Google Gemini 3.8 Flash does not emit a separate `tool_use_prompt_token_count`; tool definitions and schemas are accounted directly within `prompt_tokens`.
- **Monetary Cost Separation:** Monetary cost is **never equated** with raw token usage. Separately labelled simulated reference costs (`estimated_cost_usd`) are calculated using Google Gemini 3.8 Flash Standard Tier published rates (\$0.75 uncached input, \$0.075 cached input, \$3.75 output including thinking per 1M tokens).

| Seed | Att | Cond | Status | Outcome | Req | Prompt Tok | Cand Tok | Think Tok | Total Rep Tok | Est Cost ($) | Latency (ms) | Final Plan Hash | Final Basket Hash |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 101112 | att0 | **A** | **PASS** | `COMMIT` | 1 | 12,376 | 1,123 | 261 | 13,760 | $0.007502 | 11,697.0 | `1d38b854...` | `cf9950f9...` |
| 123 | att0 | **A** | **PASS** | `COMMIT` | 1 | 12,376 | 1,123 | 449 | 13,948 | $0.015176 | 13,573.1 | `1d38b854...` | `cf9950f9...` |
| 123 | att1 | **A** | **PASS** | `COMMIT` | 1 | 12,376 | 1,123 | 306 | 13,805 | $0.007671 | 10,681.8 | `1d38b854...` | `cf9950f9...` |
| 123 | att2 | **A** | **PASS** | `COMMIT` | 1 | 12,376 | 1,123 | 0 | 13,499 | $0.006523 | 8,539.6 | `1d38b854...` | `cf9950f9...` |
| 42 | att0 | **A** | **PASS** | `COMMIT` | 1 | 12,376 | 1,123 | 225 | 13,724 | $0.014337 | 11,803.5 | `1d38b854...` | `cf9950f9...` |
| 42 | att1 | **A** | **PASS** | `COMMIT` | 1 | 12,376 | 1,123 | 0 | 13,499 | $0.006523 | 8,835.4 | `1d38b854...` | `cf9950f9...` |
| 42 | att2 | **A** | **PASS** | `COMMIT` | 1 | 12,376 | 1,123 | 276 | 13,775 | $0.007558 | 10,819.0 | `1d38b854...` | `cf9950f9...` |
| 456 | att0 | **A** | **PASS** | `COMMIT` | 1 | 12,376 | 1,123 | 224 | 13,723 | $0.014333 | 12,637.7 | `1d38b854...` | `cf9950f9...` |
| 789 | att0 | **A** | **PASS** | `COMMIT` | 1 | 12,376 | 1,123 | 326 | 13,825 | $0.013322 | 12,890.5 | `1d38b854...` | `cf9950f9...` |
| 101112 | att0 | **B** | **PASS** | `COMMIT` | 3 | 10,370 | 68 | 442 | 10,880 | $0.007690 | 8,548.9 | `1d38b854...` | `cf9950f9...` |
| 123 | att0 | **B** | FAIL (HTTP 400) | `ERROR` | 2 | 3,225 | 26 | 100 | 3,351 | $0.002891 | 3,111.3 | N/A (Failed) | N/A (Failed) |
| 123 | att1 | **B** | FAIL (HTTP 400) | `ERROR` | 2 | 3,225 | 26 | 71 | 3,322 | $0.002005 | 3,112.0 | N/A (Failed) | N/A (Failed) |
| 123 | att2 | **B** | FAIL (HTTP 400) | `ERROR` | 2 | 3,225 | 26 | 83 | 3,334 | $0.002827 | 4,316.0 | N/A (Failed) | N/A (Failed) |
| 42 | att0 | **B** | FAIL (HTTP 400) | `ERROR` | 1 | 0 | 0 | 0 | 0 | $0.000000 | 89.3 | N/A (Failed) | N/A (Failed) |
| 42 | att1 | **B** | FAIL (HTTP 400) | `ERROR` | 1 | 0 | 0 | 0 | 0 | $0.000000 | 72.4 | N/A (Failed) | N/A (Failed) |
| 42 | att2 | **B** | FAIL (HTTP 400) | `ERROR` | 1 | 0 | 0 | 0 | 0 | $0.000000 | 79.9 | N/A (Failed) | N/A (Failed) |
| 456 | att0 | **B** | **PASS** | `COMMIT` | 3 | 9,972 | 68 | 0 | 10,040 | $0.006011 | 9,022.2 | `1d38b854...` | `cf9950f9...` |
| 789 | att0 | **B** | **PASS** | `COMMIT` | 4 | 14,000 | 94 | 426 | 14,520 | $0.009630 | 10,649.8 | `1d38b854...` | `cf9950f9...` |
| 101112 | att0 | **C** | **PASS** | `COMMIT` | 5 | 17,466 | 101 | 297 | 17,864 | $0.010243 | 13,275.2 | `1d38b854...` | `cf9950f9...` |
| 123 | att0 | **C** | FAIL (HTTP 400) | `ERROR` | 2 | 3,216 | 24 | 30 | 3,270 | $0.002615 | 2,628.1 | N/A (Failed) | N/A (Failed) |
| 123 | att1 | **C** | FAIL (HTTP 400) | `ERROR` | 2 | 3,216 | 24 | 0 | 3,240 | $0.002502 | 2,882.4 | N/A (Failed) | N/A (Failed) |
| 123 | att2 | **C** | FAIL (HTTP 400) | `ERROR` | 2 | 3,216 | 24 | 73 | 3,313 | $0.002776 | 2,897.5 | N/A (Failed) | N/A (Failed) |
| 42 | att0 | **C** | FAIL (HTTP 400) | `ERROR` | 2 | 3,216 | 24 | 29 | 3,269 | $0.002611 | 2,972.9 | N/A (Failed) | N/A (Failed) |
| 42 | att1 | **C** | FAIL (HTTP 400) | `ERROR` | 2 | 3,216 | 24 | 71 | 3,311 | $0.002769 | 2,933.4 | N/A (Failed) | N/A (Failed) |
| 42 | att2 | **C** | FAIL (HTTP 400) | `PROTOCOL_ERROR` | 1 | 3,216 | 48 | 74 | 3,338 | $0.002870 | 3,896.5 | `9730bea0...` | `d1d2c7be...` |
| 456 | att0 | **C** | **PASS** | `COMMIT` | 5 | 17,524 | 101 | 319 | 17,944 | $0.011187 | 17,772.9 | `1d38b854...` | `cf9950f9...` |
| 789 | att0 | **C** | **PASS** | `COMMIT` | 5 | 17,365 | 101 | 319 | 17,785 | $0.011069 | 13,700.3 | `1d38b854...` | `cf9950f9...` |

---

## 3. Failed Integration Pilot Forensic Analysis

### 3.1 Seed 42 Failure Analysis (G4.2)
- **Observations:**
  - Condition A succeeded across all 3 attempts (`att0`, `att1`, `att2`).
  - Condition B failed on Turn 1 across all 3 attempts with HTTP 400 `INVALID_ARGUMENT`: `Unknown name "additional_properties" at 'tools[0].function_declarations[6].parameters'`.
  - Condition C failed on Turn 2 across attempts 0 and 1 with HTTP 400 `INVALID_ARGUMENT`: `Role 'tool' is not supported. Please use a valid role: user, model.`.
- **Root Cause:** Pydantic tool schemas contained `additionalProperties: false`, rejected by the Gemini API. Role serialization attempted OpenAI-style `role='tool'`.
- **Preservation:** Maintained as documented integration failures. Retries att1 and att2 occurred under initial runner classifications before G4.3.1.

### 3.2 Seed 123 Failure Analysis (G4.3)
- **Observations:**
  - Condition A succeeded across all 3 attempts.
  - Conditions B and C completed Turn 1 but failed Turn 2 with HTTP 400 `INVALID_ARGUMENT`.
- **Root Cause:** Provider defaulted missing function names on tool responses to `name='tool_response'`, violating Gemini's requirement that response names match preceding active declarations.
- **Corrective Actions Implemented in G4.3.1:** Function name lookup table by `tool_call_id`, fail-fast non-retryable structural failure classification (`is_structural_failure=True`).

---

## 4. Successful Canonical Paired Comparison (n=3)

Seeds **456** (G4.4), **789** (G4.5), and **101112** (G4.6) executed with all repairs active. All three blocks achieved terminal `COMMIT` on attempt 0 (`att0`).

### 4.1 Condition Aggregate Metrics Summary ($n=3$)

| Metric Category | Condition A (Text Planner) | Condition B (Reactive Tool) | Condition C (Deliberative Tool) |
| :--- | :---: | :---: | :---: |
| **Sample Size ($n$)** | 3 | 3 | 3 |
| **Task Success Rate** | 100% (3/3) | 100% (3/3) | 100% (3/3) |
| **Mean API Calls (Turns)** | 1.0 (1, 1, 1) | 3.33 (3, 4, 3) | 5.0 (5, 5, 5) |
| **Prompt Tokens (Mean / Median)** | 12,376.0 / 12,376.0 | 11,447.3 / 10,370.0 | 17,451.7 / 17,466.0 |
| **Cached Input Tokens (Mean / Median)** | 4,130.3 / 2,065.0 | 3,231.3 / 2,963.0 | 5,634.3 / 5,231.0 |
| **Uncached Input Tokens (Mean / Median)** | 8,245.7 / 10,311.0 | 8,216.0 / 7,419.0 | 11,817.3 / 12,136.0 |
| **Candidate Tokens (Mean / Median)** | 1,123.0 / 1,123.0 | 76.7 / 68.0 | 101.0 / 101.0 |
| *Visible Text Tokens* | 1,123.0 / 1,123.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| *Tool Call Tokens* | 0.0 / 0.0 | 76.7 / 68.0 | 101.0 / 101.0 |
| **Thinking Tokens (Mean / Median)** | 270.3 / 261.0 | 289.3 / 426.0 | 311.7 / 319.0 |
| **Total Reported Token Usage (Mean / Median)** | **13,769.3 / 13,760.0** | **11,813.3 / 10,880.0** | **17,864.3 / 17,864.0** |
| **Estimated API Cost (USD) (Mean / Median)** | **$0.011719 / $0.013322** | **$0.007777 / $0.007690** | **$0.010833 / $0.011069** |
| **Total Latency (ms) (Mean / Median)** | **12,408.4 / 12,637.7** | **9,407.0 / 9,022.2** | **14,916.1 / 13,700.3** |

---

### 4.2 Paired Differences per Seed (Within-Block Deltas)

| Seed | Comparison | Delta Prompt Tokens | Delta Candidate Tokens | Delta Thinking Tokens | Delta Total Reported Tokens | Delta Est. Cost ($) | Delta Latency (ms) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **456** | **A vs B** | +2,404 | +1,055 | +224 | +3,683 | +$0.008322 | +3,615.5 ms |
| **456** | **A vs C** | -5,148 | +1,022 | -95 | -4,221 | +$0.003146 | -5,135.2 ms |
| **456** | **B vs C** | -7,552 | -33 | -319 | -7,904 | -$0.005176 | -8,750.7 ms |
| **789** | **A vs B** | -1,624 | +1,029 | -100 | -695 | +$0.003692 | +2,240.7 ms |
| **789** | **A vs C** | -4,989 | +1,022 | +7 | -3,960 | +$0.002253 | -809.8 ms |
| **789** | **B vs C** | -3,365 | -7 | +107 | -3,265 | -$0.001439 | -3,050.5 ms |
| **101112** | **A vs B** | +2,006 | +1,055 | -181 | +2,880 | -$0.000188 | +3,148.1 ms |
| **101112** | **A vs C** | -5,090 | +1,022 | -36 | -4,104 | -$0.002741 | -1,578.2 ms |
| **101112** | **B vs C** | -7,096 | -33 | +145 | -6,984 | -$0.002553 | -4,726.3 ms |

---

### 4.3 Rigorous Rewording of Research Claims

Based on the audited metrics, the four pilot research hypotheses are reworded to reflect precise empirical observations without overgeneralization:

1. **Condition B Fastest:**  
   **Status:** **SUPPORTED (PROVISIONAL)**.  
   *Empirical Observation:* In the 3 successful paired seeds for Task 02, Condition B achieved the lowest wall-clock latency in every block (mean 9,407.0 ms vs 12,408.4 ms for A and 14,916.1 ms for C).  
   *Provisional Scope:* This advantage was observed exclusively on single-slot target mutations. Broader generalization across complex multi-slot planning, recipes with constraint violations, or multi-step substitutions remains provisional until measured across the confirmatory campaign.

2. **Condition B Token Efficiency:**  
   **Status:** **SUPPORTED (PROVISIONAL)**.  
   *Empirical Observation:* Condition B consumed the lowest mean total reported tokens (11,813.3 vs 13,769.3 for A and 17,864.3 for C).  
   *Provisional Scope:* On Seed 101112, Condition B required 4 turns to converge, consuming 14,520 total reported tokens, which exceeded Condition A (13,760 tokens). Token efficiency is highly dependent on turn count and remains provisional.

3. **Condition C Overhead:**  
   **Status:** **SUPPORTED (CONTEXT ACCUMULATION)**.  
   *Empirical Observation:* Condition C required the highest total reported token volume (mean 17,864.3) and highest latency (mean 14,916.1 ms).  
   *Attribution Correction:* The overhead in Condition C is driven by **multi-turn interaction and context accumulation** (accumulating 17,451.7 prompt tokens across 5 roundtrips), **not** by excessive internal thinking tokens. Thinking tokens for Condition C (mean 311.7) were comparable to Condition B (289.3) and Condition A (270.3).

4. **Condition A One-Request Behavior:**  
   **Status:** **CONFIRMED FOR TASK 02**.  
   *Empirical Observation:* Condition A executed in exactly 1 model request ($N=1$) across 100% of trials (9 out of 9 attempts across all seeds).  
   *Trade-off:* While eliminating roundtrip network overhead, Condition A generates a full JSON plan (1,123 tokens), incurring high single-turn generation latency (mean 12.4s) and the highest monetary cost per trial.

---

## 5. Monetary Cost Estimation vs. Token Usage Separation

Token volume must **never be conflated with commercial expenditure**.

### Reference Pricing Parameters
- **Pricing Schedule:** Google Official Gemini API Pricing Schedule (effective 2026-11-01; verified for `gemini-3.8-flash`).
- **Standard Tier Rates (USD per 1M tokens):**
  - Uncached Input: **$0.75**
  - Cached Input: **$0.075** (90% discount)
  - Output (Candidate + Thinking): **$3.75**
- **Formula:**
  $$\text{Estimated Cost} = \frac{(T_{\text{uncached}} \times 0.75) + (T_{\text{cached}} \times 0.075) + ((T_{\text{candidate}} + T_{\text{thinking}}) \times 3.75)}{1,000,000}$$
- **Billing Disclaimer:** These values represent separately labelled simulated reference costs. They do not claim to match actual Google Cloud invoice amounts, account credits, or promotional discounts.

### Key Cost Discrepancy Insight
Although Condition C has the highest total reported tokens (17,864 vs 13,769 for A), **Condition A is the most expensive condition in monetary cost**:
- **Condition A Mean Cost:** **$0.011719** (due to 1,123 candidate output tokens billed at \$3.75/1M).
- **Condition C Mean Cost:** **$0.010833** (due to high input token proportion billed at \$0.75/1M and prefix cache discounts at \$0.075/1M).
- **Condition B Mean Cost:** **$0.007777** (optimal balance of low output tokens and moderate prompt size).

### Percentage Cost Comparisons
- **Condition B vs. Condition A:** Condition B is **33.6% cheaper** than Condition A ($$ \frac{0.011719 - 0.007777}{0.011719} \approx 33.6\% $$).
- **Condition C vs. Condition A:** Condition C is **7.6% cheaper** than Condition A ($$ \frac{0.011719 - 0.010833}{0.011719} \approx 7.6\% $$).
- **Condition B vs. Condition C:** Condition B is **28.2% cheaper** than Condition C ($$ \frac{0.010833 - 0.007777}{0.010833} \approx 28.2\% $$).

Equating raw token counts with monetary cost produces false conclusions about architecture economics.

---

## 6. State Equivalence & Determinism

All 9 successful trials across Seeds 456, 789, and 101112 achieved deterministic state equivalence:
- **Target Mutation:** Friday dinner recipe (`rec_baked_chicken_rice`) scaled from 2 to 4 servings.
- **Terminal Status:** 100% `COMMIT`.
- **Plan Hash Invariance:** Identical across all 9 successful trials (`1d38b85489245f3e50e6b943bd877bdb5bc46d1f500b885882690b80de661239`).
- **Basket Hash Invariance:** Identical across all 9 successful trials (`cf9950f9dd6301c06edb2927c19001f455a2056368f17465a6134b3bbfb19981`).
- **Unintended State Mutations:** Exactly 0.
- **Offline Cache Replay Parity:** 100% verified with zero cache misses.

---

## 7. Confirmatory Benchmark Scope & Readiness

### 7.1 Separation of Integration Pilot and Confirmatory Campaign
- **Task 02:** Fully characterized integration pilot baseline (2 failed integration blocks, 3 successful paired blocks, $n=3$).
- **Primary Confirmatory Campaign:** **Tasks 01 and 03–25 (24 tasks total)**.
- **Trial Population:**
  $$\text{Total Confirmatory Trials} = 24 \text{ tasks} \times 5 \text{ canonical seeds} \times 3 \text{ conditions} = \mathbf{360 \text{ trial identities}}$$
  (Excluding permitted Protocol V3 retries `att1` and `att2` for transient infrastructure failures).
- **Prohibition:** Under no circumstances will this campaign be described as a "25-task campaign." Task 02 results will be referenced as the pilot baseline, not pooled into confirmatory hypothesis testing.

### 7.2 Benchmark Readiness Decision: **READY FOR CAMPAIGN LAUNCH**
The experimental harness, provider integrations, failure classifications, and token accounting frameworks are certified ready for execution.

---
**EXECUTION HALTED.** In strict compliance with instructions, the main confirmatory campaign has **not** been launched.

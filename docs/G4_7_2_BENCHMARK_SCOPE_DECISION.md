# G4.7.2 Benchmark Scope Decision & Pilot Reporting Corrections

**Milestone:** G4.7.2  
**Document Type:** Formal Scope Decision & Policy Correction Record  
**Target Model:** `gemini-3.8-flash` (thinking_level=`medium`, max_output_tokens=2048, temperature omitted)  
**Pilot Task Baseline:** `task_02_commit_scale_fri_dinner_servings`  
**Associated Datasets:**  
- [`docs/g4_7_task02_pilot_dataset.json`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_7_task02_pilot_dataset.json)  
- [`docs/g4_7_1_normalized_token_dataset.json`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_7_1_normalized_token_dataset.json)  
**Associated Pilot Analysis:** [`docs/G4_7_TASK02_PILOT_ANALYSIS.md`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/G4_7_TASK02_PILOT_ANALYSIS.md)  
**Source Freeze Reference:** [`docs/G4_EXPERIMENT_SOURCE_FREEZE.md`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/G4_EXPERIMENT_SOURCE_FREEZE.md) (`f4c30e2f9ca95e032f0e9ebbd38b90ff1c60e59e`)  
**Date:** November 2026  
**Status:** APPROVED & LOCKED — CAMPAIGN SCOPE FORMALIZED; MAIN CAMPAIGN HALTED  

---

## 1. Executive Summary & Purpose

This decision document establishes the formal corrections to pilot reporting and locks the structural scope for the upcoming confirmatory benchmark campaign under Protocol V3.

Four primary objectives are achieved in this milestone:
1. **Token Accounting Standardization:** Formally replaces "Total Billed Tokens" with "Total Reported Token Usage", defines distinct token categories, and explicitly verifies that `tool_use_prompt_token_count` is absent across all 54 recorded API interactions.
2. **Separation of Monetary Cost from Token Volume:** Establishes a reference pricing framework that prices uncached input, cached input, candidate output, and thinking tokens separately, resolving significant divergences where token counts fail to reflect commercial expense.
3. **Rewording of Pilot Research Claims:** Refines the four core research claims from Task 02 to reflect provisional single-task observations without unwarranted generalization.
4. **Confirmatory Benchmark Scope Architecture:** Formally separates Task 02 as an integration/pilot baseline and defines the primary confirmatory campaign as **24 tasks (Tasks 01 and 03–25)** across 5 seeds and 3 conditions, yielding **360 trial identities** before permitted retries.

---

## 2. Token Terminology & Accounting Standardization

### 2.1 Formal Renaming: Total Reported Token Usage
To ensure absolute provenance fidelity, the metric previously described as "Total Billed Tokens" is formally renamed:
$$\mathbf{Total\ Reported\ Token\ Usage}$$
This renaming clarifies that the metric represents the sum of provider-reported telemetry counters rather than an audited financial invoice line item.

### 2.2 Preservation of Distinct Token Categories
All reporting and downstream analysis pipelines must keep the following six categories distinct:
1. **Prompt Tokens ($T_{\text{prompt}}$):** Total tokens in the context window submitted to the model (developer system prompt, tool declarations/schemas, prior multi-turn dialogue history, and prefix cached tokens).
2. **Cached Input Tokens ($T_{\text{cached}}$):** The subset of prompt tokens served from Google prefix cache.
3. **Uncached Input Tokens ($T_{\text{uncached}}$):** Distinctly computed as $T_{\text{prompt}} - T_{\text{cached}}$.
4. **Candidate Tokens ($T_{\text{candidate}}$):** Output tokens emitted in the candidate response payload.
   - For text turns (Condition A): 100% visible text.
   - For tool-call turns (Conditions B and C): 100% serialized tool name and argument JSON.
5. **Thinking Tokens ($T_{\text{thinking}}$):** Internal reasoning tokens emitted during the model's thinking phase (`thoughts_token_count`).
6. **Total Reported Tokens ($T_{\text{total}}$):** The exact additive sum:
   $$T_{\text{total}} \equiv T_{\text{prompt}} + T_{\text{candidate}} + T_{\text{thinking}}$$

Across all 54 API interactions in the 27 Task 02 cassettes, this identity holds with zero exceptions (100% exact match).

### 2.3 Verification of `tool_use_prompt_token_count`
A comprehensive forensic audit was conducted across all 54 interactions in all 27 cassettes on disk:
- **Result:** **ABSENT (0 occurrences / 54 interactions, 0.0%)**.
- **Explanation:** Google GenAI API (`gemini-3.8-flash`) does not emit a distinct `tool_use_prompt_token_count` field. All tool declarations, parameter schemas, and function definitions are directly included within `prompt_token_count`. No provider-reported tool prompt counter exists to report or populate.

---

## 3. Monetary Cost Estimation Policy

Raw token consumption must **never be equated with monetary cost**. Because model providers price output tokens, thinking tokens, uncached input tokens, and cached input tokens at substantially different rates, evaluating architectures solely by token volume introduces severe distortion.

### 3.1 Standard Pricing Configuration
Where monetary comparisons are supported, they must be labelled as **Estimated API Reference Cost** and calculated using the published Google Official Gemini API Pricing Schedule:

- **Model:** `gemini-3.8-flash`
- **Pricing Tier:** Standard / Paid Reference Tier
- **Effective Date:** 2026-11-01 (Verified 2026-11-11; [https://ai.google.dev/gemini-api/docs/pricing](https://ai.google.dev/gemini-api/docs/pricing))
- **Published Rates (USD per 1,000,000 tokens):**
  - Uncached Input Rate ($R_{\text{uncached}}$): **$0.75**
  - Cached Input Rate ($R_{\text{cached}}$): **$0.075** (90% discount)
  - Output Rate including Thinking ($R_{\text{output}}$): **$3.75**

### 3.2 Reference Cost Formula
$$\text{Estimated Cost (USD)} = \frac{T_{\text{uncached}} \times 0.75 + T_{\text{cached}} \times 0.075 + (T_{\text{candidate}} + T_{\text{thinking}}) \times 3.75}{1,000,000}$$

> [!NOTE]
> **Invoice Disclaimer**  
> All monetary figures calculated under this policy are separately labelled simulated reference costs. They do not claim to represent actual Google Cloud invoice charges, account credits, promotional tiers, or enterprise custom discounts.

### 3.3 The Token-Cost Inversion Phenomenon
The empirical data from Task 02 demonstrates why raw token counts are misleading:
- **Condition C vs. Condition A in Tokens:** Condition C consumed **17,864.3** total reported tokens vs. **13,769.3** for Condition A (Condition C appeared +29.7% larger in raw tokens).
- **Condition C vs. Condition A in Cost:** Condition C incurred a mean estimated cost of **$0.010833** vs. **$0.011719** for Condition A (**Condition C is 7.6% cheaper in monetary cost**).
- **Condition B Cost Advantage:** Condition B achieved a mean estimated cost of **$0.007777**, which is **33.6% cheaper** than Condition A and **28.2% cheaper** than Condition C.
- **Driver:** Condition A generates 1,123 candidate output tokens at the premium $3.75/1M rate, whereas Condition C generates only 101 candidate tokens and benefits from a 90% cache discount on 5,634 cached input tokens.

---

## 4. Empirical Summary of Task 02 Pilot Baseline

Task 02 evaluated single-slot Friday dinner meal plan scaling (`rec_baked_chicken_rice` from 2 to 4 servings).

### 4.1 Block-Level Provenance & Outcome
- **Failed Integration Blocks (Seeds 42, 123):** 2 failed integration blocks comprising 18 attempted executions. Exposed Pydantic schema rejection (`additionalProperties: false`) and function response name mismatches (`tool_call_id`). Both blocks failed closed under Protocol V3 and remain fully documented.
- **Successful Paired Blocks (Seeds 456, 789, 101112):** 3 successful paired blocks comprising 9 terminal `COMMIT` executions on attempt 0 (`att0`), with zero retries, zero unhandled errors, and 100% plan/basket hash equality.
- **Audited Sample Size ($n=3$):** Comparative metrics are derived strictly from the 3 successful paired blocks.

### 4.2 Descriptive Metrics Summary ($n=3$)

| Metric Category | Condition A (Text Planner) | Condition B (Reactive Tool) | Condition C (Deliberative Tool) |
| :--- | :---: | :---: | :---: |
| **Turns (Requests)** | 1.0 (1, 1, 1) | 3.33 (3, 4, 3) | 5.0 (5, 5, 5) |
| **Prompt Tokens (Mean / Median)** | 12,376.0 / 12,376.0 | 11,447.3 / 10,370.0 | 17,451.7 / 17,466.0 |
| **Cached Tokens (Mean / Median)** | 4,130.3 / 2,065.0 | 3,231.3 / 2,963.0 | 5,634.3 / 5,231.0 |
| **Uncached Tokens (Mean / Median)** | 8,245.7 / 10,311.0 | 8,216.0 / 7,419.0 | 11,817.3 / 12,136.0 |
| **Candidate Tokens (Mean / Median)** | 1,123.0 / 1,123.0 | 76.7 / 68.0 | 101.0 / 101.0 |
| **Thinking Tokens (Mean / Median)** | 270.3 / 261.0 | 289.3 / 426.0 | 311.7 / 319.0 |
| **Total Reported Token Usage** | **13,769.3 / 13,760.0** | **11,813.3 / 10,880.0** | **17,864.3 / 17,864.0** |
| **Estimated Reference Cost (USD)** | **$0.011719 / $0.013322** | **$0.007777 / $0.007690** | **$0.010833 / $0.011069** |
| **Total Latency (ms)** | **12,408.4 / 12,637.7** | **9,407.0 / 9,022.2** | **14,916.1 / 13,700.3** |

---

## 5. Formal Rewording of Research Hypotheses

The four core pilot research claims are reworded to prevent inferential overreach prior to campaign execution:

### 1. Condition B Latency Advantage
- **Claim:** "Condition B is fastest."
- **Revised Formulation:**  
  *In the 3 successful paired seeds for Task 02, Condition B achieved the lowest wall-clock latency (mean 9,407.0 ms vs 12,408.4 ms for A and 14,916.1 ms for C). Broader generalization across multi-slot workflows, constraint resolutions, and recipe substitutions remains strictly provisional.*
- **Classification:** **SUPPORTED (PROVISIONAL)**

### 2. Condition B Token Efficiency
- **Claim:** "Condition B is most token-efficient."
- **Revised Formulation:**  
  *Condition B exhibited the lowest mean total reported token usage on Task 02 (11,813.3 tokens). However, this efficiency is provisional to single-slot mutations: when Condition B required 4 turns on Seed 101112, its total token consumption (14,520) exceeded Condition A (13,760).*
- **Classification:** **SUPPORTED (PROVISIONAL)**

### 3. Condition C Overhead Attribution
- **Claim:** "Condition C has the largest reasoning overhead."
- **Revised Formulation:**  
  *Condition C exhibited the highest total token consumption (mean 17,864.3 tokens) and latency (mean 14,916.1 ms). This overhead is driven by multi-turn interaction and context accumulation across 5 sequential roundtrips (accumulating 17,451.7 prompt tokens), not by elevated per-turn internal thinking tokens (311.7 tokens for C vs 289.3 for B and 270.3 for A).*
- **Classification:** **SUPPORTED (CONTEXT ACCUMULATION)**

### 4. Condition A Single-Turn Execution
- **Claim:** "Condition A uses one model request."
- **Revised Formulation:**  
  *Condition A executed in exactly 1 model request ($N=1$) across 100% of trials on Task 02. However, emitting the complete serialized plan in visible text requires 1,123 candidate tokens, resulting in high single-turn latency (mean 12.4s) and the highest monetary cost per trial.*
- **Classification:** **CONFIRMED FOR TASK 02**

---

## 6. Confirmatory Benchmark Campaign Scope

### 6.1 Architectural Role of Task 02
Task 02 is formally designated as the **Integration and Pilot Characterization Task**. It established provider compatibility, validated failure classification boundaries, verified cache replay mechanics, and characterized baseline metrics. It will **not** be pooled into the primary confirmatory dataset.

### 6.2 Confirmatory Campaign Scope
The primary confirmatory campaign is strictly structured as follows:

```
Tasks:          Tasks 01 and 03–25 (24 tasks total)
Seeds:          5 canonical seeds [42, 123, 456, 789, 101112]
Conditions:     3 experimental conditions [Condition A, Condition B, Condition C]
```

$$\mathbf{Total\ Confirmatory\ Trial\ Population} = 24 \text{ tasks} \times 5 \text{ seeds} \times 3 \text{ conditions} = \mathbf{360\ trial\ identities}$$

*(Excluding permitted Protocol V3 transient infrastructure retries `att1` and `att2`).*

> [!CAUTION]
> **Strict Reporting Prohibition**  
> Under no circumstances may this benchmark campaign be described or summarized as a "25-task campaign." Task 02 is an integration pilot; the confirmatory test campaign consists strictly of **24 tasks and 360 trial identities**.

---

## 7. Execution Guardrails & Governance

Prior to launching the confirmatory campaign, the following invariants are locked:
1. **Source Freeze Invariance:** The campaign must execute against the locked G4.4.3.1 source freeze (`docs/G4_EXPERIMENT_SOURCE_FREEZE.md`, HEAD `f4c30e2f9ca95e032f0e9ebbd38b90ff1c60e59e`).
2. **Protocol V3 Section 6.5 Compliance:** Each block must execute A, B, and C strictly in sequence under identical task seeds.
3. **Failure Classification:** Structural HTTP 400 errors must fail fast closed (`is_structural_failure=True`) without whole-block retries.
4. **Offline Parity Verification:** Every completed cassette must undergo offline zero-network cache replay verification.

---

## 8. Final Directive

**EXECUTION HALTED.** In strict adherence to Task G4.7.2 instructions, the confirmatory campaign has **not** been launched. All documentation and dataset corrections are complete, internally validated, and locked on disk.

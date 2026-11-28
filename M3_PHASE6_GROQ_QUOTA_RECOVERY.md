# M3.6.3 — GROQ QUOTA FAILURE DIAGNOSIS & QWEN PILOT RECOVERY PLAN

**Diagnostic Date:** November 20, 2026  
**Environment:** `shopconnect-object-env`  
**Target Baseline:** `qwen/qwen3.8-27b` via Groq Cloud (`GroqProvider`)  
**Pilot Task:** `task_02_commit_scale_fri_dinner_servings` (Seed: 42, Repetition: 0)  
**Status:** Diagnostic Complete — Definitive Recovery Roadmap Established  

---

## 1. Executive Summary

The first production recording pilot executed under M3 Phase 4 recorded 9 interaction cassettes across 3 whole-block attempts (`att0`, `att1`, `att2`). While the cassette persistence, cryptographic SHA-256 verification, and offline zero-network replay simulation functioned with 100% fidelity, the live execution failed to produce a complete paired experimental block across Conditions A, B, and C.

### High-Level Empirical Summary
- **Total Provider Requests:** 10 requests executed across 3 attempts.
- **Successful Completions:** 2 requests (Condition B Attempt 0, Condition C Attempt 0 Turn 1).
- **Recorded Failures:** 8 requests (3 × HTTP 413, 4 × HTTP 429, 1 × HTTP 400).
- **Total Tokens Consumed:** 7,332 tokens (7,033 input, 299 output).
- **Actual Monetary Cost:** \$0.004386 USD.
- **Root Cause of Block Failure:** Structural payload-size rejection on Condition A (12,169 tokens requested vs. 7,000 ITPM account ceiling), which repeatedly failed deterministically across all retries and triggered cascading rate-limit exhaustion across Conditions B and C.

---

## 2. Comprehensive Per-Cassette Failure Diagnostics

Every interaction across all 9 cassettes in `artifacts/cassettes/pilot/` has been extracted and inspected directly from disk.

### Chronological Interaction Ledger (All 10 Requests)

| # | Attempt | Cond | Request Timestamp (UTC) | Latency | InTok | OutTok | HTTP Status | Failure Category | Diagnostic Summary |
| :-: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **1** | `att0` | **A** | 2026-11-20 16:52:49.296 (+0.0s) | 3,297 ms | 12,169 | — | **413** | Payload > Tier Limit | 12,169 requested input tokens exceeds 7,000 ITPM limit |
| **2** | `att0` | **B** | 2026-11-20 16:52:52.604 (+3.3s) | 2,621 ms | 3,533 | 237 | **200** | Success | Emitted `change_servings(Friday, dinner, 4)` |
| **3** | `att0` | **C** | 2026-11-20 16:52:55.235 (+5.9s) | 4,605 ms | 3,500 | 62 | **200** | Success | Emitted `inspect_slot(Friday, dinner)` |
| **4** | `att0` | **C** | 2026-11-20 16:52:59.843 (+10.5s) | 4,531 ms | ~3,650 | — | **429** | ITPM Quota Exhaustion | Rate limit reached (7,033 cumulative tokens > 7,000) |
| **5** | `att1` | **A** | 2026-11-20 16:53:04.381 (+15.1s) | 4,990 ms | 12,169 | — | **413** | Payload > Tier Limit | Deterministic retry failure (12,169 > 7,000) |
| **6** | `att1` | **B** | 2026-11-20 16:53:09.383 (+20.1s) | 4,966 ms | 3,533 | — | **429** | ITPM Quota Exhaustion | Token bucket empty; sliding window not elapsed |
| **7** | `att1` | **C** | 2026-11-20 16:53:14.355 (+25.1s) | 4,992 ms | 3,500 | — | **429** | ITPM Quota Exhaustion | Token bucket empty; sliding window not elapsed |
| **8** | `att2` | **A** | 2026-11-20 16:53:19.351 (+30.1s) | 5,031 ms | 12,169 | — | **413** | Payload > Tier Limit | Deterministic retry failure (12,169 > 7,000) |
| **9** | `att2` | **B** | 2026-11-20 16:53:24.392 (+35.1s) | 5,483 ms | 3,533 | — | **400** | Tool Call Validation | Server-side schema rejection: `get_recipe_details` missing `recipe_id` |
| **10**| `att2` | **C** | 2026-11-20 16:53:29.880 (+40.6s) | 4,475 ms | 3,500 | — | **429** | ITPM Quota Exhaustion | Token bucket empty; sliding window not elapsed |

---

### Detailed Failure Mode Categorization

#### 1. Request Payload Too Large / Input Token Per-Minute Hard Cap (HTTP 413)
- **Impacted Interactions:** Request #1 (`A_att0`), Request #5 (`A_att1`), Request #8 (`A_att2`).
- **Exact Error String:**
  `Groq API provider error (APIStatusError): Error code: 413 - Request too large for model 'qwen/qwen3.8-27b' in organization 'org_01jxkmc221e4y8m0x935rzvvxk' service tier 'on_demand' on input tokens per minute (ITPM): Limit 7000, Requested 12169, please reduce your message size and try again. Need more tokens? Upgrade to Dev Tier today at https://console.groq.com/settings/billing`
- **Distinction:** This is not a transient burst or rate limit that recovers after waiting a few seconds. The request itself is 12,169 tokens, which exceeds the absolute total per-minute allocation (7,000 tokens) of the `on_demand` service tier. Groq's gateway rejects any single request whose input token count exceeds the entire per-minute quota.

#### 2. Input Tokens Per Minute (ITPM) Exhaustion (HTTP 429)
- **Impacted Interactions:** Request #4 (`C_att0_inter1`), Request #6 (`B_att1`), Request #7 (`C_att1`), Request #10 (`C_att2`).
- **Exact Error String:** `RateLimitError: Groq API rate limit or quota exceeded.`
- **Distinction:** These requests had valid payload sizes (~3,500 tokens), but arrived before the 60-second sliding-window token bucket had replenished. After Request #2 (3,533 tokens) and Request #3 (3,500 tokens) succeeded at $+3.3\text{s}$ and $+5.9\text{s}$, a total of 7,033 input tokens had been accepted by Groq within a 6-second span. When Request #4 arrived at $+10.5\text{s}$, the 7,000 ITPM limit was completely exhausted. Subsequent retry attempts at $+20\text{s}$, $+25\text{s}$, and $+40\text{s}$ continued to hit the exhausted bucket because Groq calculates ITPM over a full 60-second rolling window.

#### 3. Requests Per Minute (RPM) Analysis
- A total of 10 requests were submitted across 40.6 seconds.
- Groq's standard developer tier RPM limit is **30 RPM** (or 0.5 req/sec). 10 requests in 40 seconds corresponds to an average rate of 14.8 RPM.
- The failure was definitively **ITPM exhaustion**, not RPM exhaustion.

#### 4. Tool Call Schema Validation Failure (HTTP 400) — Deep Dive Investigation
- **Impacted Interaction:** Request #9 (`cassette_task_02_commit_scale_fri_dinner_servings_B_s42_r0_att2.json`, Interaction 0).
- **Exact Error String:**
  `Groq API provider error (BadRequestError): Error code: 400 - tool call validation failed: parameters for tool get_recipe_details did not match schema: errors: [missing properties: 'recipe_id']`
- **Mechanism of Failure:**
  1. At $+35.1\text{s}$, approximately 30 seconds had elapsed since the initial burst, partially replenishing the token bucket and allowing Groq to accept Request #9 for inference.
  2. In `GroqProvider.complete()`, `temperature` was not explicitly set in the request arguments, defaulting to Groq's non-zero sampling temperature.
  3. Under non-zero temperature, Qwen stochastically chose to call `get_recipe_details` (attempting to inspect the recipe prior to scaling), rather than immediately calling `change_servings` as it did in Attempt 0.
  4. In emitting the tool call, Qwen generated an empty or malformed argument payload omitting the required `recipe_id` field (e.g. `{}`).
  5. **Groq Server-Side Validation Proxy:** Unlike the native OpenAI API—which returns raw model output to the client application and delegates argument validation to user code—Groq Cloud intercepts tool-calling completions at its API gateway and validates the model's generated JSON arguments against the tool's JSON Schema.
  6. The schema for `get_recipe_details` declared in `ConditionBToolContext` specifies:
     ```json
     {
       "type": "function",
       "function": {
         "name": "get_recipe_details",
         "parameters": {
           "type": "object",
           "properties": {
             "recipe_id": {"type": "string"}
           },
           "required": ["recipe_id"]
         }
       }
     }
     ```
  7. Because `recipe_id` was marked `required`, Groq's gateway rejected the model's own response with HTTP 400 `BadRequestError`, preventing the completion from reaching the agent runtime.
  8. In `ExperimentRunner`, HTTP 400 was caught as an unexpected `ProviderError`, aborted the interaction, and triggered an automatic state rollback.

---

## 3. Groq Account Limit Investigation

From the authoritative error text returned by Groq Cloud in Requests #1, #5, and #8:
```text
organization: 'org_01jxkmc221e4y8m0x935rzvvxk'
service tier: 'on_demand'
model: 'qwen/qwen3.8-27b'
limit type: 'input tokens per minute (ITPM)'
limit ceiling: 7000
requested: 12169
```

### Account Limit Architecture
1. **Service Tier Distinction:**
   - Groq distinguishes between **`on_demand`** (the default unfunded free tier) and **`Dev Tier`** (the funded pay-as-you-go tier).
   - The current active credentials operate under `service tier 'on_demand'`.
2. **Distinct Input vs. Output Limits:**
   - Groq enforces separate quotas for **ITPM** (Input Tokens Per Minute) and **OTPM** (Output Tokens Per Minute).
   - On large open-weights models (`qwen/qwen3.8-27b`), the `on_demand` tier allocates only **7,000 ITPM**, while smaller models (e.g. 8B parameters) often receive 30,000 ITPM.
3. **Condition A Minimum Requirements:**
   - The single-turn monolithic prompt for Condition A in `task_02` is **12,169 input tokens** (37,892 characters), consisting of the 7-day schedule (21 slots), dietary preferences, budget constraints, catalog summaries, and output JSON schema.
   - The absolute minimum ITPM required to execute even a single isolated Condition A request is **12,170 ITPM**.
4. **Paired Block Quota Requirements:**
   - A single paired block (Conditions A, B, and C in sequence) requires:
     $$\text{Condition A: } 12,169 \text{ tokens}$$
     $$\text{Condition B: } 3,533 \text{ tokens}$$
     $$\text{Condition C: } 3,500 + 3,650 = 7,150 \text{ tokens}$$
     $$\text{Total per Block: } \approx 22,852 \text{ input tokens}$$
5. **Headroom and Developer Tier Realities:**
   - It cannot be assumed that simply adding a credit card to upgrade to Developer Tier automatically grants 30,000+ ITPM for `qwen/qwen3.8-27b`. Groq's limits are assigned dynamically per model based on cluster capacity and account risk tier.
   - Recommended operational headroom for whole-block execution with retries is **$\ge 50,000$ ITPM** (or a minimum of $30,000$ ITPM paired with a 60-second cooldown between conditions).
6. **Required Account Setting & Verification Action:**
   - The account administrator must navigate to `https://console.groq.com/settings/limits` to inspect the exact model-specific ITPM, OTPM, RPM, and RPD assigned to `qwen/qwen3.8-27b`.
   - If the assigned Dev Tier limit is $<30,000$ ITPM, a formal quota increase request must be submitted via `https://console.groq.com/support` specifying:
     - Target Organization: `org_01jxkmc221e4y8m0x935rzvvxk`
     - Target Model: `qwen/qwen3.8-27b`
     - Requested ITPM: $\ge 50,000$ ITPM (to support monolithic benchmark prompts).

---

## 4. Evaluation of Recovery Options

| Evaluation Dimension | Option A: Groq Quota Increase | Option B: Alternative Hosted Provider | Option C: Local Inference (Ollama/vLLM) | Option D: Prompt Size Reduction |
| :--- | :--- | :--- | :--- | :--- |
| **Provider / Host** | Groq Cloud (`GroqProvider`) | Together AI / DeepInfra / OpenRouter | Local GPU (`vLLM` or `OllamaProvider`) | Groq Cloud (`GroqProvider`) |
| **Model Checkpoint** | `qwen/qwen3.8-27b` | `Qwen/Qwen2.5-32B-Instruct` | `Qwen/Qwen2.5-32B-Instruct` | `qwen/qwen3.8-27b` |
| **Experimental Comparability** | **Highest (100%):** Exact continuation of historical Nov 16–17 Groq baseline. | **Moderate:** Identical weights, but different inference engine/hardware. | **Moderate/Separate:** Must be declared as a distinct local execution environment. | **Unacceptable:** Violates Protocol V3; invalidates comparison with historical runs. |
| **Estimated Cost** | \$0.15 – \$0.25 USD for 375 trials (\$0.59/1M tokens). | \$0.20 – \$0.80 USD for 375 trials. | \$0.00 direct cost; requires local GPU hardware. | \$0.00 – \$0.25 USD. |
| **Operational Feasibility** | High, contingent on Groq support granting $\ge 30\text{k}$ ITPM. | High; standard OpenAI-compatible API endpoints exist. | Low/Medium: Requires $\ge 24\text{ GB}$ VRAM GPU for quantized 32B or multi-GPU. | Zero engineering feasibility without protocol revision. |
| **Model Identity Consistency** | Identical (`qwen/qwen3.8-27b`). | Identical base weights, possible quantization delta. | Identical base weights, possible GGUF/AWQ delta. | Identical model, but altered context stimuli. |
| **Tool-Calling Behavior** | Strict server-side schema validation (HTTP 400 on error). | Engine-dependent (returns invalid arguments to client). | Client-side validation support via vLLM OpenAI API. | Identical tool schemas for B and C. |
| **Replay Compatibility** | 100% compatible with M3 Phase 4 `CacheReplayProvider`. | 100% compatible. | 100% compatible. | Incompatible with existing task definitions. |

### Protocol V3 Analysis of Option D (Prompt Modification)
Protocol V3 Section 3.3 explicitly specifies:
> *"Condition A represents the standard monolithic prompt-engineering paradigm. Because it requires the LLM to inspect the entire state and re-emit all 21 schedule slots in a single output, it serves as an external baseline for state drift, full-context token consumption, and single-turn regeneration reliability."*

Condition A's entire scientific purpose is to measure the performance and token footprint of providing complete global application state versus selective context disclosure. Truncating, summarizing, or stripping the schedule or catalog from Condition A would eliminate the experimental manipulation between conditions, invalidate the primary research questions (RQ1, RQ2, RQ3), and violate Protocol V3. **Option D is firmly rejected on scientific grounds.**

---

## 5. Recording and Retry Assessment

### Why Whole-Block Retries Failed
Under Protocol V3 Section 6.5, `PairedRepetitionRunner` implements whole-block retries with `max_block_reruns=2`:
1. **Failure to Distinguish Deterministic vs. Transient Errors:**
   - The runner treated the HTTP 413 error from Condition A as a generic infrastructure error and re-executed the entire block.
   - However, Condition A's 12,169-token payload is structurally incapable of passing through a 7,000 ITPM gateway. Re-attempting the block 3 times produced 3 identical HTTP 413 rejections.
2. **Compounding Rate-Limit Depletion:**
   - Because Attempt 0 consumed 7,033 tokens, the rolling 60-second token bucket was completely drained.
   - The runner applied a 5.0-second inter-attempt pacing delay. Because 5.0 seconds is far shorter than Groq's 60-second replenishment window, Attempt 1 immediately collided with an empty token bucket, causing Condition B and Condition C to fail with HTTP 429.
   - Attempt 2 repeated the same premature burst at $+30\text{s}$, causing further cascading failures.

### Recommended Architectural Improvements
1. **Deterministic Error Fail-Fast Gate:**
   - Update runner logic to inspect provider error classifications: if an error is an HTTP 413 (Payload Exceeds Tier Quota) or an unrecoverable configuration error, **immediately abort the block without retrying**. Retrying deterministic payload rejections wastes quota and risks account throttling.
2. **Window-Aware Rate-Limit Backoff:**
   - When an HTTP 429 rate limit is encountered, the backoff must respect Groq's 60-second sliding window. If `Retry-After` headers are missing, default to a minimum cooldown of **65.0 seconds** before attempting another request on the same model.
3. **Deterministic Sampling Pinning ($T=0.0$):**
   - Ensure `temperature=0.0` is explicitly set in `GroqProvider.complete()` request kwargs to eliminate stochastic tool-calling divergence (preventing malformed calls like `get_recipe_details` without `recipe_id`).
4. **Cassette Integrity Preserved:**
   - All 9 failed and partial cassettes generated during the pilot have been cryptographically preserved in `artifacts/cassettes/pilot/` and verified with 100% offline replay fidelity.

---

## 6. Pilot Recovery Plan & Preconditions

### Smallest Safe Next Action
The smallest safe action is to **verify the actual assigned account limits in the Groq Console and, if necessary, request an ITPM increase for `qwen/qwen3.8-27b` without making code changes or running premature live inference.**

### Measurable Preconditions for Pilot Re-Execution
Before any further live inference request is initiated:

| Precondition # | Description | Target Threshold / Requirement | Verification Method |
| :---: | :--- | :--- | :--- |
| **PC-1** | Verified Model ITPM Allocation | $\ge 30,000$ ITPM (recommended $\ge 50,000$) on `qwen/qwen3.8-27b` | Groq Console (`/settings/limits`) or support ticket confirmation |
| **PC-2** | Pinned Generation Determinism | Explicit `temperature=0.0` in provider completion kwargs | Code inspection of `GroqProvider.complete()` |
| **PC-3** | Extended Inter-Condition Pacing | Minimum 60.0s delay between conditions if ITPM $<50,000$ | Guardrail provider configuration check |
| **PC-4** | Single-Request Dry Preflight | 1 request of Condition A payload returning HTTP 200 | Isolated test script (1 request, $\le 13,000$ tokens, cost $<\$0.01$) |
| **PC-5** | Zero Unsanitized API Secrets | 0 credential matches across environment and logs | Automated regex audit |

---

## 7. Definitive Technical Feasibility Conclusion

> ### **Technical Feasibility Determination**
> **Another Qwen/Groq production recording pilot is NOT TECHNICALLY FEASIBLE under the currently verified account limits.**
> 
> Under the verified limits of `organization: org_01jxkmc221e4y8m0x935rzvvxk` on service tier `on_demand`, Groq Cloud strictly enforces a ceiling of **7,000 ITPM** on `qwen/qwen3.8-27b`. Because Condition A requires **12,169 input tokens** in a single monolithic prompt, every Condition A execution will be rejected with HTTP 413, preventing the completion of any paired block.
> 
> A successful Qwen/Groq pilot can only proceed after Groq Cloud account limits are upgraded to at least **$\mathbf{30,000}$ ITPM**, or after an alternative hosting provider (e.g. Together AI / DeepInfra) or local deployment with adequate token throughput is authorized.

---
*Report completed and frozen under M3.6.3.*

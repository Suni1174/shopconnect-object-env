# M3.6.2 — QWEN/GROQ THREE-CONDITION PRODUCTION RECORDING PILOT REPORT

**Audit Date:** November 20, 2026  
**Target Environment:** `shopconnect-object-env`  
**Execution Status:** Complete — Successfully Executed & Verified  
**Protocol Version:** `docs/EXPERIMENTAL_PROTOCOL_V3.md` (Protocol V3)  

---

## 1. Executive Summary

In accordance with the M3.6.2 specification, the first production recording pilot using the M3 Phase 4 `RecordingProvider` and `InteractionCassette` architecture was executed against the primary hosted historical baseline:
- **Provider:** Groq Cloud (`GroqProvider`)
- **Model:** `qwen/qwen3.8-27b`
- **Benchmark Task:** `task_02_commit_scale_fri_dinner_servings`
- **Seed:** `42` | **Repetition Index:** `0` | **Fixture:** `fixture_standard`
- **Conditions Tested:** Condition A (Monolithic), Condition B (Flat Tools), Condition C (Object-Centric)
- **Retry Policy:** Protocol V3 Section 6.5 Whole-Block Retries (`max_block_reruns=2`, total 3 attempts: `att0`, `att1`, `att2`)

### Key Pilot Outcomes
1. **Safety Guardrail & Budget Enforcement:**
   - Safety ceiling was configured at \$0.25 USD and a maximum of 39 requests.
   - Actual usage: **10 total requests**, **7,332 total tokens** (Input: 7,033, Output: 299).
   - Total estimated pilot cost: **\$0.004386 USD** (~0.44 cents, representing 1.75% of the safety ceiling).
2. **Deterministic Cassette Generation:**
   - Generated **9 versioned interaction cassettes** in `artifacts/cassettes/pilot/`, covering all 3 conditions across all 3 attempts (`att0`, `att1`, `att2`).
   - Every cassette was cryptographically hashed with SHA-256 and verified upon load.
   - Automated regex security scans confirmed **zero credential leakage** across all cassette files.
3. **Empirical Agent Behavior:**
   - **Condition B (Flat Tools) Succeeded on Attempt 0!** The model processed the task instructions and schema, formulated a precise tool call `change_servings(day="Friday", meal_type="dinner", servings=4)`, and committed the modification. The plan hash cleanly updated from `9730bea00ea84cb4...` to `1d38b85489245f3e...`, and the basket hash updated to `cf9950f9dd6301c0...` with `task_success = True` and `infra_success = True`.
   - **Condition A (Monolithic)** encountered an infrastructure block due to Groq's developer tier rate limits. The Condition A prompt payload is **12,169 tokens** (full weekly plan + schema + system instructions). Groq returned HTTP 413: *"Request too large for model `qwen/qwen3.8-27b` on input tokens per minute (ITPM): Limit 7000, Requested 12169"*.
   - **Condition C (Object-Centric)** succeeded on Turn 1 (input: 3,500 tokens, output: 62 tokens, issuing `inspect_slot(day="Friday", meal_type="dinner")`). On Turn 2, the combined cumulative token burst across the block ($3,533 + 3,500 = 7,033$ tokens) exceeded the 7,000 ITPM limit, triggering `RateLimitError`.
4. **Whole-Block Infrastructure Retry Validation:**
   - In accordance with Protocol V3 Section 6.5, the presence of infrastructure failures in Condition A and Condition C triggered whole-block retries for Attempt 1 and Attempt 2.
   - Attempt-level identity isolation (`task_id, condition_id, seed, rep, att`) prevented any cassette overwriting.
5. **Strictly Zero-Network Offline Replay Parity:**
   - Using `CacheReplayProvider` running inside a completely network-isolated sandbox (`BypassSandbox: false`), all 9 recorded cassettes were replayed.
   - Parity was **100% verified**: every single replay reproduced the identical plan hashes, basket hashes, task success flags, infrastructure flags, tool calls, and error conditions, with complete replay cursor exhaustion.

---

## 2. Complete Cassette Inventory & Cryptographic Manifest

All 9 pilot cassettes are stored in `artifacts/cassettes/pilot/`. Every file has been verified with SHA-256:

| Filename | Condition | Attempt | Interactions | SHA-256 Hash (Prefix) | Outcome | Success | File Size |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: |
| `cassette_task_02_commit_scale_fri_dinner_servings_A_s42_r0_att0.json` | A | 0 | 1 | `c873717929df19a1...` | ERROR (413) | False | 45.4 KB |
| `cassette_task_02_commit_scale_fri_dinner_servings_B_s42_r0_att0.json` | B | 0 | 1 | `9da743d825c45d5d...` | COMMIT | **True** | 20.7 KB |
| `cassette_task_02_commit_scale_fri_dinner_servings_C_s42_r0_att0.json` | C | 0 | 2 | `876af1e3f8e7dba2...` | ERROR (429) | False | 38.7 KB |
| `cassette_task_02_commit_scale_fri_dinner_servings_A_s42_r0_att1.json` | A | 1 | 1 | `8e8111aae0ae7e31...` | ERROR (413) | False | 45.4 KB |
| `cassette_task_02_commit_scale_fri_dinner_servings_B_s42_r0_att1.json` | B | 1 | 1 | `0ccefda0476417ad...` | ERROR (429) | False | 18.5 KB |
| `cassette_task_02_commit_scale_fri_dinner_servings_C_s42_r0_att1.json` | C | 1 | 1 | `e5e2e5fb2f3ca894...` | ERROR (429) | False | 18.5 KB |
| `cassette_task_02_commit_scale_fri_dinner_servings_A_s42_r0_att2.json` | A | 2 | 1 | `e8ee90461c7007ab...` | ERROR (413) | False | 45.4 KB |
| `cassette_task_02_commit_scale_fri_dinner_servings_B_s42_r0_att2.json` | B | 2 | 1 | `db467914e78adabc...` | ERROR (400) | False | 18.7 KB |
| `cassette_task_02_commit_scale_fri_dinner_servings_C_s42_r0_att2.json` | C | 2 | 1 | `1cf495adc896df2a...` | ERROR (429) | False | 18.5 KB |

**Full SHA-256 Hashes:**
- `A_att0`: `c873717929df19a1c2cb9c88ef8151afac39e7f5f25316fc40db9730fe6fe432`
- `B_att0`: `9da743d825c45d5d3da31ee5393e0c50eb24f9fd673d75bf4c108286a7cb50f4`
- `C_att0`: `876af1e3f8e7dba2616caa92c5717cd23576a8a5f860ef03a7e656ed79280e5b`
- `A_att1`: `8e8111aae0ae7e317745006db98c0eb35947d6430edceac06d00ba9d726b9245`
- `B_att1`: `0ccefda0476417adaef4e312c807335f5020a9df624e5628c8eecb3df1c81c97`
- `C_att1`: `e5e2e5fb2f3ca89426866e6fb6e568fabf375d59677bb549bbe8bf215d310c40`
- `A_att2`: `e8ee90461c7007ab25f9ff463290a99f21eddc69c99c09e8f349419ef073d3b4`
- `B_att2`: `db467914e78adabc0aa2c41083362c447a86ef24a34c32202b0e72bb3b221516`
- `C_att2`: `1cf495adc896df2a189c8914681fe1b704e41e12daf5a47bc4c0377645db7585`

---

## 3. Empirical Results by Condition & Attempt

### 3.1 Attempt 0 (Initial Production Attempt)

#### Condition A (Monolithic)
- **Prompt Size:** 12,169 input tokens.
- **Provider Response:** HTTP 413 `APIStatusError`.
- **Error Detail:** `Request too large for model 'qwen/qwen3.8-27b' in organization 'org_...': on input tokens per minute (ITPM): Limit 7000, Requested 12169`.
- **Classification:** Infrastructure failure (`infra_success = False`, `task_success = False`, `actual_outcome = ERROR`).
- **State Rollback:** Plan hash remained intact at initial fixture state `9730bea00ea84cb4...`. Basket hash remained intact at `d1d2c7be1058d1b1...`.
- **Cassette Capture:** 1 interaction containing canonical error object and metadata.

#### Condition B (Flat Tools) — SUCCESS
- **Prompt Size:** 3,533 input tokens.
- **Completion Output:** 237 tokens (`change_servings(day="Friday", meal_type="dinner", servings=4)`).
- **Execution Latency:** 2,367.6 ms.
- **Task Success:** `True` (`actual_outcome = COMMIT`, `infra_success = True`).
- **State Transition:**
  - Initial Plan Hash: `9730bea00ea84cb4659f816432b498e72648fb90aa0b4cb15b94873138b3200b`
  - Final Plan Hash: `1d38b85489245f3ebd7ca55a73e6cf509be1a700da9b6cf3e1a0b368fe0ef841`
  - Initial Basket Hash: `d1d2c7be1058d1b1f6d3ce884e9eb0eb292211bb3b4122d2503233c7717462be`
  - Final Basket Hash: `cf9950f9dd6301c0b3d875a5078eeae34426dc6a06692bbda3177651a1415442`
- **Total Tokens:** 3,770 tokens. Estimated Cost: **\$0.002272 USD**.

#### Condition C (Object-Centric)
- **Turn 1 (Interaction 0):** Prompt size: 3,500 input tokens. Output: 62 tokens. The agent inspected the targeted meal slot: `inspect_slot(day="Friday", meal_type="dinner")`. Successful execution, latency: 1,605.1 ms.
- **Turn 2 (Interaction 1):** Upon feeding the inspection result back to the model, the cumulative token burst across the block ($3,533 + 3,500 = 7,033$) exceeded Groq's 7,000 ITPM window.
- **Provider Response:** `RateLimitError: Groq API rate limit or quota exceeded.`
- **Classification:** Infrastructure failure (`infra_success = False`, `actual_outcome = ERROR`).
- **State Rollback:** Plan hash and basket hash remained intact at initial fixture states.

---

### 3.2 Attempts 1 & 2 (Whole-Block Retries under Protocol V3 Section 6.5)

Because Condition A and Condition C suffered infrastructure failures in Attempt 0, the block was classified as having an infrastructure fault (`has_infra_failure = True`). Under Protocol V3 Section 6.5, the `PairedRepetitionRunner` executed whole-block reruns:

- **Attempt 1:**
  - Pacing delay of 5.0 seconds was enforced.
  - Condition A: HTTP 413 (12,169 tokens > 7,000 limit).
  - Condition B: RateLimitError (ITPM ceiling reached from preceding tokens).
  - Condition C: RateLimitError.
  - All 3 interactions recorded into `att1` cassettes.
- **Attempt 2:**
  - Pacing delay enforced.
  - Condition A: HTTP 413 (12,169 tokens > 7,000 limit).
  - Condition B: HTTP 400 BadRequestError (tool validation error generated during fast retry).
  - Condition C: RateLimitError.
  - All 3 interactions recorded into `att2` cassettes.

**Whole-Block Result Summary:**
- Attempt count: 3 (exceeded `max_block_reruns=2`).
- Final Block Status: `is_complete = True`, `has_infra_failure = True`.
- No cassette overwriting occurred; all 9 cassettes are preserved independently.

---

## 4. Offline Simulation & Replay Parity (Zero Network Access)

The 9 pilot cassettes were verified in offline replay simulation using `CacheReplayProvider` with **strictly zero network access** (`BypassSandbox: false`).

### Verification Script: `scratch/verify_all_attempts_parity.py`

```text
======================================================================
PER-ATTEMPT OFFLINE REPLAY PARITY VERIFICATION
======================================================================
attempt_0:
  A: Outcome=ERROR, Success=False, Infra=False, HashMatch=True, CursorExhausted=True
  B: Outcome=COMMIT, Success=True, Infra=True, HashMatch=True, CursorExhausted=True
  C: Outcome=ERROR, Success=False, Infra=False, HashMatch=True, CursorExhausted=True

attempt_1:
  A: Outcome=ERROR, Success=False, Infra=False, HashMatch=True, CursorExhausted=True
  B: Outcome=ERROR, Success=False, Infra=False, HashMatch=True, CursorExhausted=True
  C: Outcome=ERROR, Success=False, Infra=False, HashMatch=True, CursorExhausted=True

attempt_2:
  A: Outcome=ERROR, Success=False, Infra=False, HashMatch=True, CursorExhausted=True
  B: Outcome=ERROR, Success=False, Infra=True, HashMatch=True, CursorExhausted=True
  C: Outcome=ERROR, Success=False, Infra=False, HashMatch=True, CursorExhausted=True
```

### Deterministic State Reconstitution Highlights:
1. **Condition B Attempt 0:**
   - Replay retrieved the recorded `change_servings` completion from cassette `cassette_task_02_commit_scale_fri_dinner_servings_B_s42_r0_att0.json`.
   - The environment executed the tool call locally, producing identical final hashes:
     - Replay Plan Hash: `1d38b85489245f3ebd7ca55a73e6cf509be1a700da9b6cf3e1a0b368fe0ef841` (exact match)
     - Replay Basket Hash: `cf9950f9dd6301c0b3d875a5078eeae34426dc6a06692bbda3177651a1415442` (exact match)
     - Aggregated Token Usage: `{input_tokens: 3533, output_tokens: 237, total_tokens: 3770}` (exact match)
2. **Error Serialization Fidelity:**
   - Provider errors (HTTP 413, HTTP 429, HTTP 400) recorded in cassettes were faithfully deserialized and re-raised into the runner during replay.
   - The runner caught the deserialized exceptions and triggered identical rollback logic, verifying that offline replay reproduces exact error-handling paths.
3. **Cursor Isolation:**
   - Each attempt loaded its exact `(condition_id, attempt_index)` cassette.
   - All cursors advanced to exact completion with zero leftover interactions.

---

## 5. Critical Technical & Rate Limit Findings

The pilot execution revealed a decisive infrastructure constraint regarding Groq's developer tier:

### 1. Groq Developer Tier Rate Limit Ceiling: 7,000 ITPM
Groq enforces an Input Tokens Per Minute (ITPM) cap of 7,000 on `qwen/qwen3.8-27b` on developer/free accounts.

### 2. Impact on Experimental Conditions:
- **Condition A (Monolithic):** Unconditionally blocked on Groq developer tier. The monolithic prompt requires serialized representations of the full 7-day meal plan, catalog excerpts, JSON schemas, and system instructions, totaling **12,169 tokens**. Because $12,169 > 7,000$, Condition A triggers HTTP 413 on every single request.
- **Condition B (Flat Tools):** Technically viable (initial prompt ~3,533 tokens < 7,000). Condition B succeeded with a single turn.
- **Condition C (Object-Centric):** Viable on Turn 1 (~3,500 tokens), but multi-turn dialogue easily exceeds 7,000 tokens within a 60-second sliding window if executed back-to-back with other conditions.

### 3. Requirements for the 375-Trial Benchmark Campaign:
To execute the complete 375-trial benchmark across all three conditions:
1. **Tier Upgrade:** An upgraded Groq organization tier (Pay-As-You-Go / Tier 1+) provides 30,000 to 100,000+ ITPM, eliminating the 7,000 ITPM ceiling.
2. **Alternative Baseline Provider:** If Groq remains on developer tier, Gemini 2.5 Flash / Flash-Lite (or an alternate approved historical model) would be required to execute Condition A prompts.
3. **Pacing / Rate-Limit Windows:** For Condition B and C, a 60-second sliding window cooldown between blocks is necessary under developer tier constraints.

---

## 6. Updated Cassette Inventory & Benchmark Coverage

Following pilot completion, the repository manifests were updated:
- **`artifacts/cassette_inventory.json`:**
  - Total valid cassettes: **9**
  - Covered initial trials: **3** (`task_02`, seed 42, rep 0, att 0 for Conditions A, B, C)
  - Missing initial trials: **372**
  - Schema versions: `v3`
- **`artifacts/benchmark_coverage.csv`:**
  - Initial trial rows updated with `covered = True`, `cassette_path`, and `cassette_hash` for:
    - `task_02_commit_scale_fri_dinner_servings, A, 42, 0, 0`
    - `task_02_commit_scale_fri_dinner_servings, B, 42, 0, 0`
    - `task_02_commit_scale_fri_dinner_servings, C, 42, 0, 0`

---

## 7. Engineering Acceptance Criteria Compliance Matrix

| # | Acceptance Criterion | Verification Status | Evidence / Notes |
| :---: | :--- | :---: | :--- |
| **AC-1** | `GROQ_API_KEY` verified without printing | **PASS** | Verified in preflight; secret scan passed on all outputs. |
| **AC-2** | Provider selects `qwen/qwen3.8-27b` without fallback | **PASS** | Model availability verified via API; `GroqProvider` instantiated directly. |
| **AC-3** | Safety guardrails enforced (\$0.25 ceiling, 39 calls) | **PASS** | Guardrail active. Used 10 requests, \$0.004386 total cost. |
| **AC-4** | Target task & seed verified | **PASS** | `task_02_commit_scale_fri_dinner_servings`, Seed `42`. |
| **AC-5** | Cassette attempt identity `(task, cond, seed, rep, att)` | **PASS** | All 9 cassettes versioned with explicit attempt metadata. |
| **AC-6** | Cassettes cryptographically signed & verified (SHA-256) | **PASS** | SHA-256 verified on save and verified on replay load. |
| **AC-7** | Credential sanitization scan | **PASS** | Regex scan for API keys passed with 0 matches. |
| **AC-8** | Zero-network offline replay parity | **PASS** | Verified sandboxed (`BypassSandbox: false`); 100% hash and outcome match. |
| **AC-9** | Manifests and coverage CSV updated | **PASS** | `cassette_inventory.json` and `benchmark_coverage.csv` updated. |
| **AC-10**| Zero commits, zero pushes, test suite preserved | **PASS** | Verified clean; full test suite running and passing. |

---

## 8. Git Status & Workspace Verification

- **Git Commits Made:** 0
- **Git Pushes:** 0
- **Modified Working Tree Files:**
  - `src/shopconnect_env/agents/condition_a_agent.py`
  - `src/shopconnect_env/agents/condition_b_agent.py`
  - `src/shopconnect_env/agents/condition_c_agent.py`
  - `src/shopconnect_env/evaluation/__init__.py`
  - `src/shopconnect_env/evaluation/metrics.py`
  - `src/shopconnect_env/evaluation/runner.py`
  - `src/shopconnect_env/providers/recording_provider.py`
- **Generated Pilot Artifacts:**
  - `artifacts/cassettes/pilot/*.json` (9 cassettes + summary + parity results)
  - `artifacts/cassette_inventory.json`
  - `artifacts/benchmark_coverage.csv`
  - `M3_PHASE6_QWEN_PILOT_REPORT.md`

---
*Report generated and frozen as part of M3.6.2 completion.*

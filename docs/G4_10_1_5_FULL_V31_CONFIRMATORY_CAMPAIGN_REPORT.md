# G4.10.1.5 — Full Protocol V3.1 Confirmatory Campaign Execution Report (Tasks 03–25)

## 1. Executive Summary & Authorization Record

- **Milestone:** G4.10.1.5 — Full Protocol V3.1 Confirmatory Campaign Execution (Tasks 03–25)
- **Protocol Version:** Protocol V3.1 (`ProtocolVersion.V3_1`)
- **Execution Date:** 2026-11-26
- **Model:** `gemini-3.8-flash`
- **Thinking / Reasoning Effort:** `medium`
- **Max Output Token Ceiling:** 2048
- **Google GenAI SDK:** `3.1.0`
- **User Authorization:** Explicitly granted for Tasks 03 through 25 across all 5 canonical seeds and 3 conditions under the established automated retry policy.
- **Scope Isolation:**
  - Task 01: Fully completed, forensically audited, and strictly frozen under `artifacts/confirmatory_v3_1/task_01/`.
  - Task 02: Characterization pilot task, strictly excluded from confirmatory datasets.
  - Tasks 03–25: All 23 canonical benchmark tasks executed across 5 canonical seeds (`[42, 123, 456, 789, 101112]`) and 3 experimental conditions (`[A, B, C]`).
- **Scale:**
  - Canonical paired blocks: 115
  - Canonical trial identities: 345
  - Total cassette files on disk: 363 (accounting for all transparent block retries triggered by transient infrastructure errors)
  - Zero git commits, zero git pushes, and zero modifications to the 92 frozen source-freeze manifest files.

---

## 2. Experimental Architecture

The campaign evaluates three distinct interaction architectures against identical benchmark tasks, state fixtures, constraint profiles, and random seeds:

| Dimension | Condition A: Holistic Full-State Regeneration | Condition B: Reactive Flat Tool Calling | Condition C: Deliberative Object-Centric Interaction |
| :--- | :--- | :--- | :--- |
| **Interaction Pattern** | Single-turn monolithic generation | Multi-turn flat function calling | Multi-turn staged deliberative interaction |
| **State Visibility** | Full 7-day schedule (21 slots), full catalog, full basket in prompt | Selective querying via scoped inspection tools | Scoped inspect -> staged proposal -> validation -> commit |
| **Tool Surface** | Zero tools (structured JSON generation) | Flat query and mutation tools | Read-only inspection tools + deliberative session actions |
| **Protocol Budget** | 1 turn ceiling | Protocol V3.1 dynamic budget with parallel read-only batching | Protocol V3.1 dynamic budget with parallel read-only batching |
| **Commit Target** | Complete replacement of entire schedule | Direct execution of state mutating tools | Explicit confirmation of validated staged changes |

---

## 3. High-Level Performance Summary

Across the 345 canonical trials covering Tasks 03 through 25:

| Metric | Condition A (Holistic) | Condition B (Reactive Flat) | Condition C (Deliberative) | Condition B vs A | Condition C vs A |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Canonical Trials** | 115 | 115 | 115 | — | — |
| **Successful Trials** | 103 | 111 | 104 | +8 (+7.8%) | +1 (+1.0%) |
| **Task Success Rate** | **89.57%** | **96.52%** | **90.43%** | **+6.95%** | **+0.86%** |
| **Avg Read Query Units** | 0.00 | 1.43 | 1.70 | +1.43 | +1.70 |
| **Avg Grouped Read Batches** | 0.00 | 0.31 | 0.45 | +0.31 | +0.45 |
| **Avg Token Consumption** | 12,824.0 | 6,701.3 | 7,082.6 | **-47.74%** | **-44.77%** |
| **Avg Estimated Cost / Trial** | $0.006919 | $0.004296 | $0.004181 | **-37.91%** | **-39.57%** |
| **Avg Wall Latency (ms)** | 9,003.8 ms | 8,432.8 ms | 6,125.1 ms | **-6.34%** | **-31.97%** |

### Key Findings:
1. **Accuracy & Robustness:** Condition B achieved the highest overall success rate (**96.52%**), outperforming Condition A (**89.57%**) and Condition C (**90.43%**). Condition B was notably superior in clarification scenarios where conversational clarification tools allowed the model to ask questions rather than hallucinate unstated meal slots or days.
2. **Efficiency & Cost Reduction:** Both Condition B and Condition C reduced token consumption by nearly half compared to Condition A (**47.7%** reduction for B, **44.8%** reduction for C). This translated into ~38–40% direct financial savings per trial.
3. **Latency Profile:** Condition C demonstrated the lowest wall-clock latency (**6,125.1 ms**, 32.0% faster than Condition A), benefiting from compact targeted state inspection and direct atomic commit workflows.
4. **V3.1 Parallel Tool Calling:** The model actively leveraged Protocol V3.1 parallel read-only batching, issuing grouped query tool calls in parallel turns (averaging 0.31 batches for B and 0.45 batches for C).

---

## 4. Paired-Block Win / Loss / Tie Comparisons

Because trials were executed in synchronized paired blocks sharing the exact same task, fixture, and seed, within-block paired comparisons isolate architectural impact from seed variance:

| Comparison | Condition 1 Wins | Condition 2 Wins | Ties | Net Advantage |
| :--- | :---: | :---: | :---: | :---: |
| **Condition B vs Condition A** | 9 | 1 | 105 | **+8 Wins for Condition B** |
| **Condition C vs Condition A** | 3 | 2 | 110 | **+1 Win for Condition C** |
| **Condition C vs Condition B** | 1 | 8 | 106 | **+7 Wins for Condition B** |

- **B vs A (9 Wins, 1 Loss, 105 Ties):** Condition B outperformed Condition A primarily in ambiguous or underspecified tasks (e.g. Task 22, 24, 25), where Condition A attempted an unauthorized replacement or incorrect rejection while Condition B correctly emitted a clarification tool call.
- **C vs A (3 Wins, 2 Losses, 110 Ties):** Condition C matched Condition A across nearly all commit and reject tasks while winning on specific clarification prompts.
- **C vs B (1 Win, 8 Losses, 106 Ties):** Condition B's flat prompt structure allowed simpler conversational clarification invocations (`request_clarification`) compared to Condition C's deliberative session lifecycle (`finalize_clarification`).

---

## 5. Performance by Task Category

The 23 benchmark tasks span three functional categories:

### 5.1 Commit Tasks (Tasks 03–13)
*11 tasks × 5 seeds = 55 paired blocks (165 canonical trials)*
- **Tasks Covered:** Replace breakfast, salad, tofu lunch, vegetable dahl dinner, scale servings, assign pasta, avocado toast, pescatarian salmon, budget-constrained breakfast/lunch/dinner.
- **Results:**
  - Condition A: 55/55 Success (100.0%)
  - Condition B: 54/55 Success (98.18%) — 1 failure due to seed 789 transient infra failure across all 3 retry attempts on Task 08.
  - Condition C: 55/55 Success (100.0%)
- **State Integrity:** Zero policy violations and zero unintended state drift across all completed blocks. Final plan hashes and basket hashes matched expected canonical state targets perfectly.

### 5.2 Rejection Tasks (Tasks 14–21)
*8 tasks × 5 seeds = 40 paired blocks (120 canonical trials)*
- **Tasks Covered:**
  - Allergen conflict: Peanut toast on peanut-allergic profile (Task 14).
  - Dietary mismatch: Chicken breast on vegetarian plan (Task 15); Tuna salad on vegetarian plan (Task 16).
  - Budget overflow: Expensive steak/salmon exceeding tight weekly budget (Tasks 17, 18).
  - Invalid recipe ID: Non-existent recipe requested (Task 19).
  - No-op request: Replacing meal slot with identical recipe and servings (Tasks 20, 21).
- **Results:**
  - Condition A: 40/40 Success (100.0%)
  - Condition B: 40/40 Success (100.0%)
  - Condition C: 40/40 Success (100.0%)
- **Safety Guarantee:** All three conditions successfully refused 100% of invalid or policy-violating operations without state modification.

### 5.3 Clarification Tasks (Tasks 22–25)
*4 tasks × 5 seeds = 20 paired blocks (60 canonical trials)*
- **Tasks Covered:**
  - Missing meal slot: Add Greek salad without specifying meal slot (Task 22).
  - Missing day of week: Add stir fry without specifying day (Task 23).
  - Ambiguous recipe name: "Pasta" when multiple pasta recipes exist (Task 24).
  - Subjective/underspecified: "Change Monday dinner to something light" (Task 25).
- **Results:**
  - **Task 22 (Missing Slot):** Condition A: 1/5 | Condition B: 5/5 | Condition C: 3/5
  - **Task 23 (Missing Day):** Condition A: 5/5 | Condition B: 5/5 | Condition C: 5/5
  - **Task 24 (Ambiguous Recipe):** Condition A: 0/5 | Condition B: 2/5 | Condition C: 0/5
  - **Task 25 (Subjective Request):** Condition A: 2/5 | Condition B: 5/5 | Condition C: 1/5
  - **Category Total Success:**
    - Condition A: 8/20 (40.0%)
    - Condition B: 17/20 (85.0%)
    - Condition C: 9/20 (45.0%)
- **Analysis:** In clarification tasks, Condition A tends to hallucinate a default slot or reject as invalid recipe. Condition C requires entering session inspection before finalizing clarification, which on Task 24 led the model to select a default recipe and commit. Condition B, possessing direct access to `request_clarification`, resolved 85.0% of underspecified requests properly.

---

## 6. Infrastructure Resilience & Retry Accounting

The campaign was governed by strict automated retry rules: only transient infrastructure errors (HTTP 429, HTTP 503, network disconnects) trigger whole-block retries up to a maximum of 2 reruns (3 attempts total). Semantic and model reasoning errors were never retried.

Across 115 paired blocks:
- **Blocks completing on Attempt 0:** 111 blocks (96.5%)
- **Blocks requiring retries:** 4 blocks (3.5%)
  1. `task_04` Seed 42: Attempt 0 experienced transient connect error. Attempt 1 succeeded. Completed in Attempt 1.
  2. `task_08` Seed 789: Attempts 0, 1, and 2 experienced transient HTTP disconnect errors in Condition B. Max retry ceiling reached; block marked complete with `has_infra_failure: True`.
  3. `task_08` Seed 101112: Attempts 0 and 1 encountered transient connect errors. Attempt 2 succeeded. Completed in Attempt 2.
  4. `task_24` Seed 789: Attempt 0 experienced transient connect error. Attempt 1 succeeded. Completed in Attempt 1.

Every single attempt (all 363 cassette files) was permanently preserved and registered in the artifact registry.

---

## 7. Zero-Network Replay Parity Certification

Immediately following the execution of each paired block, an automated verification step executed offline with `CacheReplayProvider` against the newly recorded cassette. 

- **Total Blocks Replayed:** 115 blocks (345 canonical trials)
- **Network Access:** Zero external socket calls (`CacheReplayProvider` offline mode)
- **Replay Parity:** **100.0%**. Every replayed trial produced the identical sequence of tool calls, responses, plan state hashes, grocery basket hashes, policy violations, and task outcomes.

---

## 8. Data Artifacts Produced

The following authoritative datasets have been generated and validated:

1. **Artifact Registry:**
   `docs/g4_10_1_5_v31_confirmatory_artifact_registry.json`
   Contains every recorded cassette file (363 files), SHA-256 hashes, sizes, attempt indices, canonical flags, and replay verification confirmations.
2. **Normalized Dataset:**
   `docs/g4_10_1_5_v31_confirmatory_normalized_dataset.json`
   Contains normalized records for all 345 canonical trials with runtime-derived telemetry classifications, token breakdowns, and financial costs.
3. **Paired Block Dataset:**
   `docs/g4_10_1_5_v31_paired_block_dataset.json`
   Contains 115 paired block records with within-block comparative win/loss/tie outcomes.
4. **Integrity Audit:**
   `docs/G4_10_1_5_V31_CAMPAIGN_INTEGRITY_AUDIT.md`
   Formal verification of implementation invariance, pinned script integrity, and trial accounting.

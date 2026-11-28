# TASK G4.5 — Live Gemini Paired Pilot Execution Report
**Experiment Coordinate:** `task_02_commit_scale_fri_dinner_servings` | Canonical Seed 789 | Repetition 0  
**Date (UTC):** 2026-11-25 05:51:07Z  
**Status:** COMPLETE (Attempt 0: 100% Success, Full A/B/C Parity)  

---

## 1. Executive Summary

TASK G4.5 successfully executed the canonical paired experimental block for `task_02_commit_scale_fri_dinner_servings` at canonical **Seed 789** (Repetition 0) against the live Google Gemini API (`gemini-3.8-flash`).

All three experimental conditions achieved terminal `COMMIT` status on their initial attempt (`att0`):
- **Condition A (Text-only conversational planner):** Completed in 1 interaction, successfully scaling Friday dinner servings to 4 and committing the updated meal plan.
- **Condition B (Reactive tool-calling agent):** Completed in 4 interactions via sequential tool execution (`get_schedule_slot` -> `get_full_plan` -> `get_recipe_details` -> `change_servings`), committing the meal plan.
- **Condition C (Deliberative tool-calling agent with scratchpad/summary):** Completed in 5 interactions (`inspect_slot` -> `inspect_recipe` -> `inspect_plan` -> `inspect_preferences` -> `propose_change_servings`), confirming preferences and committing the updated meal plan.

> [!IMPORTANT]
> **100% Deterministic State Parity Across Conditions**  
> All three conditions converged to identical cryptographic final plan and basket hashes:  
> - **Final Plan Hash:** `1d38b85489245f3e50e6b943bd877bdb5bc46d1f500b885882690b80de661239`  
> - **Final Basket Hash:** `cf9950f9dd6301c06edb2927c19001f455a2056368f17465a6134b3bbfb19981`  
> Zero whole-block reruns were triggered (`attempt_count = 1`).

---

## 2. Preflight Verification Baseline

- **Git HEAD:** `f4c30e2f9ca95e032f0e9ebbd38b90ff1c60e59e` (verified match with G4.4.3.1 baseline).
- **Git Branch:** `main` (1 clean worktree).
- **Source Integrity:** All 116 manifest entries in `docs/g4_experiment_manifest.json` recomputed and verified matching prior to live execution.
- **Canonical Seed Sequence:** Seed 789 verified canonical under Protocol V3 Section 3.2 (index 3).
- **Coordinate Uniqueness:** Zero pre-existing cassettes matching `_s789_r0_` existed on disk.
- **Previous Cassette Preservation:** All 21 cassettes in `artifacts/cassettes/gemini_3.8_flash/` and 11 files in `artifacts/cassettes/pilot/` remained completely untouched and verified.
- **Quota Verification:** AI Studio project quota limits confirmed (1000 RPM, 2,000,000 TPM, 10,000 RPD). Quota preflight authorized strict live execution.

---

## 3. Experimental Outcomes & Metrics Summary

| Metric | Condition A | Condition B | Condition C | Block Total |
| :--- | :---: | :---: | :---: | :---: |
| **Task Success** | `True` | `True` | `True` | **100% Pass** |
| **Terminal Outcome** | `COMMIT` | `COMMIT` | `COMMIT` | **Parity** |
| **Interactions (Turns)** | 1 | 4 | 5 | **10** |
| **Prompt Tokens** | 12,376 | 14,000 | 17,365 | **43,741** |
| **Completion Tokens** | 1,123 | 94 | 101 | **1,318** |
| **Thinking Tokens** | 326 | 426 | 319 | **1,071** |
| **Visible Output Tokens** | 797 | 70 | 92 | **959** |
| **Total Latency (ms)** | 12,890.5 | 10,649.8 | 13,700.3 | **37,240.6** |
| **Initial Plan Hash** | `9730bea00ea84cb4...` | `9730bea00ea84cb4...` | `9730bea00ea84cb4...` | Identical |
| **Final Plan Hash** | `1d38b85489245f3e...` | `1d38b85489245f3e...` | `1d38b85489245f3e...` | **Identical** |
| **Initial Basket Hash** | `d1d2c7be1058d1b1...` | `d1d2c7be1058d1b1...` | `d1d2c7be1058d1b1...` | Identical |
| **Final Basket Hash** | `cf9950f9dd6301c0...` | `cf9950f9dd6301c0...` | `cf9950f9dd6301c0...` | **Identical** |
| **Offline Replay Parity** | Verified | Verified | Verified | **100% Deterministic** |

---

## 4. Chronological Interaction & Tool Call Analysis

### 4.1 Condition A Conversation Flow

**Turn 1:**
- Latency: `12890.5ms` | Tokens: Prompt=`12376`, Completion=`1123` (Thinking=`326`, Visible=`797`)
- Finish Reason: `stop`

### 4.2 Condition B Conversation Flow

**Turn 1:**
- Latency: `3260.3ms` | Tokens: Prompt=`3225`, Completion=`26` (Thinking=`91`, Visible=`26`)
- Finish Reason: `stop`
  - **Tool Call Dispatched:** `get_schedule_slot` (ID: `call_5124064257111531431`)
    - Arguments: `{"meal_type": "dinner", "day": "Friday"}`

**Turn 2:**
- Latency: `2570.0ms` | Tokens: Prompt=`3427`, Completion=`12` (Thinking=`95`, Visible=`12`)
- Finish Reason: `stop`
  - **Tool Call Dispatched:** `get_full_plan` (ID: `call_13187110310302530721`)
    - Arguments: `{}`
  - **Tool Response Ingested:** ID: `call_5124064257111531431` (Role: `tool`, Name: `None`, Payload Size: `233 chars`)

**Turn 3:**
- Latency: `1813.4ms` | Tokens: Prompt=`3597`, Completion=`26` (Thinking=`24`, Visible=`2`)
- Finish Reason: `stop`
  - **Tool Call Dispatched:** `get_recipe_details` (ID: `call_8319393144671005911`)
    - Arguments: `{"recipe_id": "rec_baked_chicken_rice"}`
  - **Tool Response Ingested:** ID: `call_5124064257111531431` (Role: `tool`, Name: `None`, Payload Size: `233 chars`)
  - **Tool Response Ingested:** ID: `call_13187110310302530721` (Role: `tool`, Name: `None`, Payload Size: `163 chars`)

**Turn 4:**
- Latency: `3006.1ms` | Tokens: Prompt=`3751`, Completion=`30` (Thinking=`216`, Visible=`30`)
- Finish Reason: `stop`
  - **Tool Call Dispatched:** `change_servings` (ID: `call_4755372130833405872`)
    - Arguments: `{"meal_type": "dinner", "day": "Friday", "servings": 4}`
  - **Tool Response Ingested:** ID: `call_5124064257111531431` (Role: `tool`, Name: `None`, Payload Size: `233 chars`)
  - **Tool Response Ingested:** ID: `call_13187110310302530721` (Role: `tool`, Name: `None`, Payload Size: `163 chars`)
  - **Tool Response Ingested:** ID: `call_8319393144671005911` (Role: `tool`, Name: `None`, Payload Size: `278 chars`)

### 4.3 Condition C Conversation Flow

**Turn 1:**
- Latency: `2078.6ms` | Tokens: Prompt=`3216`, Completion=`24` (Thinking=`31`, Visible=`24`)
- Finish Reason: `stop`
  - **Tool Call Dispatched:** `inspect_slot` (ID: `call_10038632131896495832`)
    - Arguments: `{"meal_type": "dinner", "day": "Friday"}`

**Turn 2:**
- Latency: `2407.4ms` | Tokens: Prompt=`3354`, Completion=`24` (Thinking=`52`, Visible=`24`)
- Finish Reason: `stop`
  - **Tool Call Dispatched:** `inspect_recipe` (ID: `call_17535963105474754567`)
    - Arguments: `{"recipe_id": "rec_baked_chicken_rice"}`
  - **Tool Response Ingested:** ID: `call_10038632131896495832` (Role: `tool`, Name: `None`, Payload Size: `233 chars`)

**Turn 3:**
- Latency: `3034.6ms` | Tokens: Prompt=`3532`, Completion=`10` (Thinking=`17`, Visible=`10`)
- Finish Reason: `stop`
  - **Tool Call Dispatched:** `inspect_plan` (ID: `call_17693800184224037124`)
    - Arguments: `{}`
  - **Tool Response Ingested:** ID: `call_10038632131896495832` (Role: `tool`, Name: `None`, Payload Size: `233 chars`)
  - **Tool Response Ingested:** ID: `call_17535963105474754567` (Role: `tool`, Name: `None`, Payload Size: `278 chars`)

**Turn 4:**
- Latency: `2073.3ms` | Tokens: Prompt=`3599`, Completion=`10` (Thinking=`9`, Visible=`1`)
- Finish Reason: `stop`
  - **Tool Call Dispatched:** `inspect_preferences` (ID: `call_16788734854592346896`)
    - Arguments: `{}`
  - **Tool Response Ingested:** ID: `call_10038632131896495832` (Role: `tool`, Name: `None`, Payload Size: `233 chars`)
  - **Tool Response Ingested:** ID: `call_17535963105474754567` (Role: `tool`, Name: `None`, Payload Size: `278 chars`)
  - **Tool Response Ingested:** ID: `call_17693800184224037124` (Role: `tool`, Name: `None`, Payload Size: `101 chars`)

**Turn 5:**
- Latency: `4106.4ms` | Tokens: Prompt=`3664`, Completion=`33` (Thinking=`210`, Visible=`33`)
- Finish Reason: `stop`
  - **Tool Call Dispatched:** `propose_change_servings` (ID: `call_1318889846645579581`)
    - Arguments: `{"meal_type": "dinner", "servings": 4, "day": "Friday"}`
  - **Tool Response Ingested:** ID: `call_10038632131896495832` (Role: `tool`, Name: `None`, Payload Size: `233 chars`)
  - **Tool Response Ingested:** ID: `call_17535963105474754567` (Role: `tool`, Name: `None`, Payload Size: `278 chars`)
  - **Tool Response Ingested:** ID: `call_17693800184224037124` (Role: `tool`, Name: `None`, Payload Size: `101 chars`)
  - **Tool Response Ingested:** ID: `call_16788734854592346896` (Role: `tool`, Name: `None`, Payload Size: `110 chars`)

---

## 5. Cassette Cryptographic Provenance

The 3 cassettes produced by G4.5 have been verified for internal payload integrity and SHA-256 hash anchoring.

| Condition | Cassette Filename | Size (Bytes) | File SHA-256 | Internal Cassette Hash | Integrity |
| :--- | :--- | :---: | :--- | :--- | :---: |
| **A** | `cassette_task_02_commit_scale_fri_dinner_servings_A_s789_r0_att0.json` | 51,023 | `75e1442961f15f4ac3d8cd459a15393994644dc88398a9659c90d88e70f0fef6` | `ecbc1839f12496f7715bb9e37ba72e6c6fcfbd0376be80410c65550282e2890d` | **PASS** |
| **B** | `cassette_task_02_commit_scale_fri_dinner_servings_B_s789_r0_att0.json` | 97,910 | `375028a9dbb866700afaa73e068f22fe84ff73195d1bbe05972dc024f034c347` | `ea07c4886adf92b509ef02d5a03f1fab38b15aee0996cb001f27f5890f3fdc67` | **PASS** |
| **C** | `cassette_task_02_commit_scale_fri_dinner_servings_C_s789_r0_att0.json` | 123,197 | `8e48fbee6400b509a475fda37b181e1dd21dee5ac27cca867d0899594cf0049a` | `803cac404fabbbd0897c222efb6bf47bc8292b655bb65582b6a182b756dbeb5a` | **PASS** |

---

## 6. Offline Replay Parity Verification

Every cassette was subjected to automated zero-network replay using `CacheReplayProvider` and `ExperimentRunner`:
- **Condition A:** Cache hit count 1, replay outcome `COMMIT`, final plan hash matches `1d38b854...`
- **Condition B:** Cache hit count 4, replay outcome `COMMIT`, final plan hash matches `1d38b854...`
- **Condition C:** Cache hit count 5, replay outcome `COMMIT`, final plan hash matches `1d38b854...`
- **Replay Integrity:** Zero cache misses, zero network requests, 100% deterministic reproducibility.

---

## 7. Artifact Separation & Governance

- The governing G4.4.3.1 source freeze files (`docs/G4_EXPERIMENT_SOURCE_FREEZE.md` and `docs/g4_experiment_manifest.json`) were **not modified** during this task.
- All run-specific data for Seed 789 is recorded separately in [docs/g4_5_artifact_registry.json](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_5_artifact_registry.json).
- The working tree remains clean of unverified changes.
- **Execution is halted.** No subsequent seeds (e.g. Seed 101112) have been run.


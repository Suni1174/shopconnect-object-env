# M3.5 — Experimental Benchmark Readiness & Cassette Inventory Audit Report

**Project:** ShopConnect Object-Centric Intelligence Environment  
**Evaluation Phase:** M3 Phase 5 — Benchmark Readiness & Cassette Inventory Audit  
**Date:** 2026-11-20  
**Verification Baseline:** **612 passed, 0 failed** (Full Test Suite, 29.32s)  
**Status:** **PARTIALLY READY — RECORDING CAMPAIGN REQUIRED**

---

## Executive Summary

Following the formal freeze of M3 Phase 4 with the complete closure of Corrective Actions CA-01, CA-02, and CA-03 (612 tests passing, 0 regressions), this audit evaluates repository readiness for conducting the first full offline experimental benchmark under Experimental Protocol V3.

The evaluation inspected the entire workspace, artifact repository, task definitions, seed configurations, and provider recording/replay interfaces.

### Core Audit Findings
1. **Infrastructure Readiness:** The offline simulation and cache replay framework is completely implemented, verified, and frozen. Representative Condition A, B, and C agents execute and replay deterministically with zero live network calls, exact broker decision reproduction, state hash equality, and cursor isolation.
2. **Cassette Inventory:** The repository contains **0 production benchmark cassettes**. No recorded provider interactions exist on disk for the canonical 25-task benchmark.
3. **Coverage Deficit:** For the full experimental benchmark of 25 canonical tasks across 5 predefined seeds and 3 experimental conditions ($25 \times 5 \times 3 = 375$ trial identities), **0 of 375 combinations (0.0%) are covered**.
4. **Policy Enforcement:** In strict compliance with Experimental Protocol V3, synthetic test fixtures and unit-test cassettes cannot and must not be substituted for live LLM recordings. Furthermore, cross-task, cross-seed, or cross-condition cassette reuse is explicitly prohibited.

**Final Verdict:** **PARTIALLY READY — RECORDING CAMPAIGN REQUIRED**

---

## 1. Cassette Inventory Audit

A comprehensive recursive scan of all repository directories (`artifacts/`, `data/`, `src/`, `tests/`) was performed to identify serialized `InteractionCassette` files matching the versioned cassette schema.

### 1.1 Inventory Summary Metrics

| Inventory Metric | Audit Finding | Status / Evaluation |
| :--- | :---: | :--- |
| **Total Valid Cassettes** | **0** | No production cassettes persisted in repository |
| **Unique Tasks Represented** | **0 / 25** | 0.0% task coverage |
| **Represented Conditions** | **0 / 3** | Neither A, B, nor C has stored benchmark recordings |
| **Represented Seeds** | **0 / 5** | None of seeds `[42, 123, 456, 789, 101112]` covered |
| **Repetitions Represented** | **0** | No repetition runs recorded |
| **Retry Attempts Represented** | **0** | No attempt recordings |
| **Cassette Schema Versions** | **N/A** | Schema `v1` defined in code; 0 instances on disk |
| **Integrity Verification Results** | **N/A** | 0 cassettes available to verify |
| **Corrupted or Incomplete Cassettes** | **0** | No corrupt files found |

### 1.2 Trial Identification Canonical Schema
Under M3.4.1 (CA-01), every cassette is strictly identified by the canonical 5-tuple:
$$\text{CassetteKey} = (\text{task\_id}, \text{condition\_id}, \text{seed}, \text{repetition\_index}, \text{attempt\_index})$$

Zero cassettes exist in the workspace under this identity structure. Synthetic test doubles generated in unit tests (e.g. `test_cache_replay.py`) reside exclusively in temporary test directories (`tmp_path`) and are deliberately destroyed upon test teardown.

---

## 2. Benchmark Coverage Matrix

The canonical benchmark matrix defined in Experimental Protocol V3 requires evaluating 25 validated benchmark tasks across 5 predefined seeds for all 3 experimental conditions.

### 2.1 Benchmark Specification Parameters
- **Canonical Tasks ($N = 25$):**
  - *Commit Tasks (13):* `task_01_commit_replace_wed_dinner` through `task_13_commit_budget_assign_cheap_breakfast`
  - *Reject Tasks (8):* `task_14_reject_allergen_peanut_toast` through `task_21_reject_no_op_identical_servings`
  - *Clarify Tasks (4):* `task_22_clarify_missing_meal_slot` through `task_25_clarify_underspecified_meal_change`
- **Experimental Seeds ($K = 5$):** `[42, 123, 456, 789, 101112]`
- **Experimental Conditions ($C = 3$):**
  - Condition A: Monolithic Full-State Single-Turn Prompt
  - Condition B: Conventional Flat Tool-Calling Agent (10 tools)
  - Condition C: Object-Centric Progressive Disclosure Agent (6 queries + 4 terminal actions)
- **Expected Trial Population:**
  $$N_{\text{trials}} = 25 \text{ tasks} \times 5 \text{ seeds} \times 3 \text{ conditions} = 375 \text{ trial identities}$$

### 2.2 Coverage Audit Summary Table

| Category | Canonical Tasks | Seeds | Total Trials Required | Trials Covered | Trials Missing | Coverage % |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Commit Tasks** | 13 | 5 | 195 | 0 | 195 | 0.0% |
| **Reject Tasks** | 8 | 5 | 120 | 0 | 120 | 0.0% |
| **Clarify Tasks** | 4 | 5 | 60 | 0 | 60 | 0.0% |
| **Total Benchmark Matrix** | **25** | **5** | **375** | **0** | **375** | **0.0%** |

The machine-readable coverage matrix has been compiled and saved to [artifacts/benchmark_coverage.csv](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/artifacts/benchmark_coverage.csv).  
The comprehensive inventory manifest is saved to [artifacts/cassette_inventory.json](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/artifacts/cassette_inventory.json).

### 2.3 Strict Anti-Substitution Policy
In accordance with Experimental Protocol V3 Sections 6.5 and 13.2:
- No synthetic test double may be substituted for an actual model recording.
- No cassette recorded under Condition A or B may be substituted for Condition C.
- No cassette recorded under seed $S_i$ may be substituted for seed $S_j$.
- No cassette recorded for task $T_m$ may be substituted for task $T_n$.
- All 375 trial identities must be independently recorded with genuine provider responses.

---

## 3. Cassette Quality & Cryptographic Integrity Verification

Although zero production cassettes exist, the cassette storage and verification engine was audited for cryptographic rigor and compliance with M3.4.1 requirements.

### 3.1 SHA-256 Hash Formulation
The cassette integrity hash covers the canonical JSON serialization of all semantic and operational fields:
- `cassette_id`
- `schema_version`
- `metadata` (sanitized with `sanitize_trace_data`)
- `interactions` (ordered strictly by `sequence_index`, including `sequence_index`, `request_fingerprint`, `canonical_request`, `response`, `error`)

**Explicit Hash Exclusions:**
1. `cassette_hash` (the target field itself, preventing circularity).
2. Volatile wall-clock runtime metadata: `created_at_utc` in cassette, and `timestamp_utc` and `latency_ms` in interactions.

### 3.2 Resolution of `e3b0c442...` Digest
- The digest `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` is the SHA-256 hash of an empty byte string (`hashlib.sha256(b"")`).
- In early documentation drafts, this string was used as illustrative placeholder text.
- The actual implementation calculates the hash over canonical serialized JSON, ensuring that even an empty cassette produces a distinct, structured hash.
- **Empirical verification of computed digests:**
  - Empty Cassette (`cassette_id="empty_test"`):
    $$\text{Hash}_{\text{empty}} = \texttt{45adb44ef715520e5e1f09f4be9b9fd6598d3c8c1aa43c65e6d96219a445e97d}$$
  - Nonempty Synthetic Cassette (`cassette_id="trial_task01_B_s42_att0"`):
    $$\text{Hash}_{\text{nonempty}} = \texttt{01e46745e3224c3a3c78e349629153290379bcd98e32ea99ef34f7f2fbe1eef7}$$

### 3.3 Quality Gates & Integrity Checks
1. **Tamper Detection:** Tested via `test_cassette_tamper_detection`. Any byte mutation to request messages, tool arguments, completion payloads, or error records alters the SHA-256 hash, causing `InteractionCassette.load(path, verify=True)` to raise `ValueError("Cassette integrity verification failed")`.
2. **Credential Sanitization:** Tested via `test_recording_provider_exception_sanitization_*`. Active environment keys (`OPENAI_API_KEY`, etc.), Authorization `Bearer` tokens, and dictionary credentials (`password`, `api_key`) are scrubbed before persistence.
3. **Sequence Continuity:** Sequence indices are strictly 0-indexed and monotonic ($0, 1, \dots$).
4. **Attempt Identity:** Cassette and interaction metadata explicitly record `attempt_index`.

---

## 4. Replay Readiness Audit

To establish that the execution engine is ready to replay recorded cassettes once the recording campaign is conducted, representative offline replays were executed across Conditions A, B, and C using test doubles.

### 4.1 Empirical Replay Verification Results

| Condition | Agent Architecture | Turns | Recorded Outcome | Replay Outcome | State Hash Equality | Network Calls | Status |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | `ConditionAAgent` (Monolithic JSON) | 1 | `COMMIT` | `COMMIT` | `True` (Bit-for-bit) | 0 | **VERIFIED** |
| **B** | `ConditionBAgent` (Flat Tool Calling) | 2 | `COMMIT` | `COMMIT` | `True` (Bit-for-bit) | 0 | **VERIFIED** |
| **C** | `ConditionCAgent` (Object Inspection) | 2 | `REJECT` | `REJECT` | `True` (Bit-for-bit) | 0 | **VERIFIED** |

### 4.2 Zero-Network Boundary Verification
- `CacheReplayProvider` contains **zero network libraries or socket imports**. It operates purely on in-memory and disk-based serialized cassettes.
- **Strict Error Handling:**
  - Missing context / cassette $\rightarrow$ Raises `CassetteNotFoundError`.
  - Request fingerprint mismatch (e.g. prompt or tool change) $\rightarrow$ Raises `ReplayFingerprintMismatchError` with unified diff.
  - Unexpected extra agent turns $\rightarrow$ Raises `CassetteExhaustionError`.
  - Re-raises recorded provider errors (e.g., `TimeoutError`, `RateLimitError`) with original exception types and status codes.
- **Cursor Isolation:** Tested via `test_cache_replay_attempt_level_identity_and_cursor_isolation`. Replaying Attempt 0 does not mutate or advance Attempt 1's cursor.

---

## 5. Experimental Recording Campaign Plan

Because all 375 trial identities are missing recorded interactions, a live recording campaign must be executed prior to running the offline benchmark.

### 5.1 Campaign Matrix & Request Budget Projections

#### Total Trials: 375
- Condition A: 125 trials
- Condition B: 125 trials
- Condition C: 125 trials

#### Expected LLM Provider Request Volume
1. **Condition A (1-Turn Monolithic):**
   - 1 request per trial $\times 125$ trials = **125 requests**.
2. **Condition B (Multi-Turn Flat Tools):**
   - Tasks 1–13 (Commit): ~2–3 turns (1–2 queries + 1 terminal action).
   - Tasks 14–21 (Reject): ~1–2 turns (0–1 query + 1 rejection).
   - Tasks 22–25 (Clarify): ~1 turn (clarification request).
   - Expected average: ~2.2 requests/trial $\times 125$ trials $\approx$ **275 requests** (Hard ceiling budget: 750 requests).
3. **Condition C (Multi-Turn Object Inspection):**
   - Tasks 1–13 (Commit): ~2–3 turns (1–2 inspections + 1 proposal).
   - Tasks 14–21 (Reject): ~1–2 turns (0–1 inspection + 1 rejection).
   - Tasks 22–25 (Clarify): ~1 turn (clarification request).
   - Expected average: ~2.2 requests/trial $\times 125$ trials $\approx$ **275 requests** (Hard ceiling budget: 750 requests).
4. **Campaign Total:**
   - **Expected Base Requests:** $\approx \mathbf{675\text{ requests}}$
   - **Maximum Budgeted Ceiling (Turn 6 Max):** $125 + 750 + 750 = \mathbf{1,625\text{ requests}}$
   - **Retry Buffer (10% under whole-block retry):** $\sim 70$ additional requests.

### 5.2 Token Usage Estimates

| Condition | Avg Input Tokens / Req | Total Input Tokens (Est.) | Avg Output Tokens / Req | Total Output Tokens (Est.) |
| :---: | :---: | :---: | :---: | :---: |
| **A** | 3,200 | ~400,000 | 450 | ~56,000 |
| **B** | 2,000 | ~550,000 | 50 | ~14,000 |
| **C** | 1,200 | ~330,000 | 50 | ~14,000 |
| **Total** | — | **$\sim \mathbf{1,280,000}$ tokens** | — | **$\sim \mathbf{84,000}$ tokens** |

### 5.3 Provider and Model Configuration
- **Recommended Primary Model:** Groq `llama-3.3-70b-versatile` (or OpenAI `gpt-4o-2024-08-06` / Gemini 2.0 Flash) with fixed `temperature = 0.0`.
- **Reasoning Effort:** Set to `low` or `none` depending on provider capabilities.
- **Pacing & Rate-Limit Management:** Enforce an inter-request delay (e.g. 500ms – 1,000ms) to respect provider RPM/TPM limits.

### 5.4 Cassette Storage & File Organization
Cassettes will be recorded and stored under:
```
artifacts/cassettes/protocol_v3/
  ├── task_01_commit_replace_wed_dinner/
  │     ├── cassette_task_01_commit_replace_wed_dinner_A_s42_r0_att0.json
  │     ├── cassette_task_01_commit_replace_wed_dinner_B_s42_r0_att0.json
  │     └── cassette_task_01_commit_replace_wed_dinner_C_s42_r0_att0.json
  └── ...
```
- Total disk storage footprint for 375 cassettes: $\sim 3.75\text{ MB}$ (average ~10 KB per cassette JSON).

### 5.5 Infrastructure Failure & Retry Handling
In compliance with Protocol V3 Section 6.5:
1. If any trial in a block $(A_i, B_i, C_i)$ encounters a transient infrastructure failure (HTTP 429, 500, 503, connection drop, timeout):
   - The failure is captured in `RecordedInteraction(error=...)` with attempt index `att0`.
   - The cassette is saved as Attempt 0.
   - The entire block $(A, B, C)$ is rerun as Attempt 1 (`att1`) up to `max_block_reruns = 2`.
2. Blocks with persistent failures after 3 total attempts are marked `is_complete = False`, preserving all attempt cassettes for post-hoc audit.

---

## 6. Audit Deliverables Created

1. **`M3_PHASE5_BENCHMARK_READINESS.md`:** This authoritative audit and readiness report.
2. **`artifacts/cassette_inventory.json`:** Machine-readable inventory containing metadata, summary counts, and the exhaustive list of all 375 missing trial identities.
3. **`artifacts/benchmark_coverage.csv`:** Flattened 375-row CSV tracking coverage status, file path, and cassette hash for every task-condition-seed combination.

---

## 7. Exact Git Status

```
On branch main
Your branch is ahead of 'origin/main' by 5 commits.
  (use "git push" to publish your local commits)

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   src/shopconnect_env/agents/condition_a_agent.py
	modified:   src/shopconnect_env/agents/condition_b_agent.py
	modified:   src/shopconnect_env/agents/condition_c_agent.py
	modified:   src/shopconnect_env/evaluation/__init__.py
	modified:   src/shopconnect_env/evaluation/metrics.py
	modified:   src/shopconnect_env/evaluation/runner.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	M3_PHASE3_FINAL_ACCEPTANCE.md
	M3_PHASE3_INTEGRITY_AUDIT.md
	M3_PHASE4_CORRECTIVE_ACTION_CLOSURE.md
	M3_PHASE4_FINAL_ACCEPTANCE.md
	M3_PHASE5_BENCHMARK_READINESS.md
	artifacts/
	src/shopconnect_env/evaluation/dialogue_trace.py
	src/shopconnect_env/evaluation/repetition_runner.py
	src/shopconnect_env/providers/
	tests/test_cache_replay.py
	tests/test_dialogue_tracing.py
	tests/test_repetition_runner.py

no changes added to commit (use "git add" and/or "git commit -a")
```

Strict read-only policy maintained: zero source-code modifications, zero live-provider calls, zero commits, and zero pushes.

---

## 8. Final Engineering Verdict

$$\mathbf{FINAL\;VERDICT:}\quad \text{\textbf{PARTIALLY READY — RECORDING CAMPAIGN REQUIRED}}$$

**Summary of Determination:**
- **Execution Engine:** **READY.** All simulation, recording, replay, differing, broker, and statistical analysis code is 100% verified across 612 passing tests.
- **Cassette Inventory:** **INCOMPLETE (0 / 375).** Live recording of the 375 benchmark trials is required before the offline benchmark can be executed.

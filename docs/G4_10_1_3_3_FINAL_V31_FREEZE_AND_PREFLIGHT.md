# G4.10.1.3.3 — Final V3.1 Source Freeze and Campaign Preflight Report

**Status:** PREFLIGHT COMPLETE — ALL GATES PASSED (RECOMMENDATION: GO FOR LIVE AUTHORIZATION)  
**Date:** 2026-11-26  
**Governing Documents:**
- [EXPERIMENTAL_PROTOCOL_V3.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/EXPERIMENTAL_PROTOCOL_V3.md) (Original Frozen Baseline)
- [EXPERIMENTAL_PROTOCOL_V3_1.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/EXPERIMENTAL_PROTOCOL_V3_1.md) (Parallel Read-Only Tool Batching Amendment)
- [G4_10_1_3_2_VERSION_SCOPING_REPORT.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/G4_10_1_3_2_VERSION_SCOPING_REPORT.md) (Resolution of DEF-V31-01)
- [g4_v31_experiment_manifest.json](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_v31_experiment_manifest.json) (Authoritative V3.1 Implementation Manifest)
- [g4_experiment_manifest.json](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_experiment_manifest.json) (Frozen Original V3 Manifest)

---

## 1. Executive Summary

This milestone establishes the final reproducible implementation snapshot for **Protocol V3.1** and completes the offline preflight verification for the upcoming **Task 01 Confirmatory Benchmark Campaign**.

All preflight gates have passed:
1. **Protocol Compatibility:** Audited all historical V1 and V2 call sites across the codebase. Confirmed that legacy callers explicitly select V1/V2 or default safely to V3 without silent conversion. All 172 compatibility tests passed.
2. **Final V3.1 Source Freeze:** Built authoritative manifest `docs/g4_v31_experiment_manifest.json` registering **92 implementation and verification files** with a fresh root manifest SHA-256 hash of `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`.
3. **V3 Baseline Invariance:** Verified that `EXPERIMENTAL_PROTOCOL_V3.md`, `g4_experiment_manifest.json`, `G4_EXPERIMENT_SOURCE_FREEZE.md`, and all 15 Task 01 V3 confirmatory cassettes remain 100% untouched and cryptographically valid.
4. **Task 01 Offline Preflight:** Configured all 15 planned trial identities across 5 canonical seeds and 3 experimental conditions targeting isolated namespace `artifacts/confirmatory_v3_1/task_01/`. Confirmed strict separation between V3 and V3.1 artifact trees with zero overwrite risk.
5. **Comprehensive Test Suite:** Executed the entire test suite: **720 passed out of 720 tests (100% pass rate)** with zero failures, zero errors, and zero skips.

In accordance with governance restrictions, **live execution is stopped**. No live Gemini API calls have been made, no benchmark trials were run, and zero git commits or pushes were generated.

---

## 2. Final V3.1 Source Freeze Manifest

The final Protocol V3.1 implementation freeze is registered in [docs/g4_v31_experiment_manifest.json](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_v31_experiment_manifest.json).

### 2.1 Manifest Metadata
- **Manifest File Path:** `docs/g4_v31_experiment_manifest.json`
- **Manifest File SHA-256:** `d901aa3e5e5e71fea70d0cc514e85eae9a2750bdc73728346c5a1e5abcd1dd21`
- **Manifest Version:** `3.1.0`
- **Milestone:** `G4.10.1.3.3`
- **Created UTC:** `2026-11-26T05:52:00Z`
- **Explicit Campaign Protocol:** `v3.1` (`ProtocolVersion.V3_1`)
- **Root Manifest SHA-256:** `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`
- **Total Registered Entries:** **92 files**

> [!NOTE]
> The root manifest SHA-256 (`b0966da8...`) is newly computed over canonical sorted relative paths and SHA-256 hashes of all 92 frozen implementation files. The provisional hash from G4.10.1.3.1 (`27a3c71d...`) was discarded.

### 2.2 Category Breakdown
| Category | File Count | Description |
| :--- | :---: | :--- |
| `source` | **43** | All runtime modules (`agents`, `context`, `domain`, `operations`, `validation`, `providers`, `evaluation`, and `protocol.py`). |
| `test` | **34** | All unit, contract, regression, matrix, and parallel-read test suites. |
| `benchmark_data` | **3** | `catalog_seed.json`, `plan_fixtures.json`, `tasks.jsonl`. |
| `configuration` | **3** | `.env.example`, `pytest.ini`, `requirements.txt`. |
| `execution_script` | **2** | `run_gemini_function_calling_smoke_test.py`, `run_gemini_pilot.py`. |
| `documentation` | **7** | V3/V3.1 specifications, rationale, isolation audit, scoping report, and specs. |
| **Total** | **92** | **100% frozen implementation snapshot.** |

### 2.3 Repository & Environment State
- **Git Branch:** `main`
- **Git HEAD:** `f4c30e2f9ca95e032f0e9ebbd38b90ff1c60e59e`
- **Working Tree State:** Clean with respect to frozen V3 artifacts; modified files strictly limited to V3.1 implementation and scoping.
- **Python Version:** `3.14.7` (64-bit AMD64)
- **Google GenAI SDK Version:** `3.1.0`
- **Platform:** `win32`
- **Target Model Identifier:** `gemini-3.8-flash`
- **Model Generation Parameters:**
  - `thinking_level`: `"medium"`
  - `max_output_tokens`: `2048`
  - `temperature`: `None` (omitted per provider specification)

---

## 3. Protocol Compatibility Check (V1 & V2 Audit)

An exhaustive audit of all legacy protocol call sites was conducted to ensure historical experiments and runners cannot be silently converted to V3 or V3.1.

### 3.1 Call Site Audit Findings
1. **Explicit Versioning in Legacy Callers:**
   - `src/shopconnect_env/evaluation/groq_pilot.py`: Explicitly defaults to `protocol_version: str = "v2"`.
   - `src/shopconnect_env/evaluation/ollama_pilot.py`: Explicitly parameterizes `protocol_version: str = "v1"` with support for `"v2"`.
   - `src/shopconnect_env/evaluation/openrouter_pilot.py`: Explicitly parameterizes `protocol_version: str = "v1"` with support for `"v2"`.
   - `tests/test_evaluation_runner.py`: Runner fixture explicitly configured with `protocol_version=ProtocolVersion.V1` for legacy V1 evaluator tests.
   - `tests/test_protocol_v2.py`: Explicitly configures `protocol_version="v2"` across all decoupled metrics tests.
2. **Strict Invariant Guarantees:**
   - **No Silent Conversions:** Passing `"v1"` or `"v2"` to `ProtocolVersion.coerce()` resolves strictly to `ProtocolVersion.V1` or `ProtocolVersion.V2`.
   - **V3 Default for Unversioned Callers:** Any caller omitting `protocol_version` receives `ProtocolVersion.V3` as designed.
   - **V3.1 Opt-in Isolation:** Parallel read batching is enabled **only** when `ProtocolVersion.V3_1` is explicitly selected.
   - **Immediate Fail-Closed Validation:** Passing any invalid version string (e.g. `"v4"`, `"v3.2"`) immediately raises `ValueError`. Any cross-component version mismatch raises `InconsistentProtocolVersionError`.

### 3.2 Compatibility Test Results
All 5 legacy test suites were executed:
- `pytest tests/test_protocol_v2.py tests/test_evaluation_runner.py tests/test_groq_pilot.py tests/test_ollama_pilot.py tests/test_openrouter_pilot.py -q`
- **Result:** **172 passed out of 172 tests (100% pass rate)** in 11.13s. Zero failures, zero regressions.

---

## 4. Original V3 Invariance Verification

Strict verification confirmed that the baseline Protocol V3 artifacts and registries remain untouched:

| Invariance Target | Registered Frozen SHA-256 | Current Workspace SHA-256 | Status |
| :--- | :--- | :--- | :---: |
| `docs/EXPERIMENTAL_PROTOCOL_V3.md` | `21940bc2a2bd29343e7d6a9173692f2a9690eadec9072ec8b473a7947c1b3d06` | `21940bc2a2bd29343e7d6a9173692f2a9690eadec9072ec8b473a7947c1b3d06` | **IDENTICAL** |
| `docs/g4_experiment_manifest.json` | `08282fbde78813fc8dba64e89eaaf590d038f9981bf8749f1b4c1e71c61db24e` | `08282fbde78813fc8dba64e89eaaf590d038f9981bf8749f1b4c1e71c61db24e` | **IDENTICAL** |
| `docs/G4_EXPERIMENT_SOURCE_FREEZE.md` | `1d090846c7e14d09612209d912bf59d4122b01eba5f16e5d5942065449aca309` | `1d090846c7e14d09612209d912bf59d4122b01eba5f16e5d5942065449aca309` | **IDENTICAL** |
| `docs/g4_10_1_task01_artifact_registry.json` | `09eb62e7aa2c7bfba8fbfcbba3440e698eaef3b7596ad73ecb15f9ecb631d8c1` | `09eb62e7aa2c7bfba8fbfcbba3440e698eaef3b7596ad73ecb15f9ecb631d8c1` | **IDENTICAL** |
| **All 15 Task 01 V3 Cassettes** | Hashed individually against registry | 15 of 15 exact hash matches | **IDENTICAL** |

No files under `artifacts/confirmatory/task_01/` have been modified, overwritten, or pooled.

---

## 5. Task 01 Campaign Preflight Plan (Protocol V3.1)

### 5.1 Campaign Configuration
- **Task ID:** `task_01_commit_replace_wed_dinner` (Task 01)
- **Task Category:** `meal_replacement`
- **Starting Fixture:** `fixture_standard` (`Normal Baseline Meal Plan`)
- **Target Slot:** `Wednesday` `dinner`
- **Target Recipe:** `rec_tomato_spinach_pasta`
- **Target Servings:** `4`
- **Expected Outcome:** `ExpectedOutcome.COMMIT`
- **Protocol Version:** `ProtocolVersion.V3_1` (`v3.1`)
- **Artifact Namespace:** `artifacts/confirmatory_v3_1/task_01/`
- **Repetition Index:** `0`
- **Max Block Reruns:** `2` (attempts 0, 1, 2)

### 5.2 Complete Table of 15 Planned Trial Identities
Each trial belongs to a deterministic paired block ($K=5$ blocks, 3 conditions per block):

| Block ID | Seed | Cond | Trial Identity | Execution Target | Output Cassette Path |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `task_01_s42_r0` | 42 | A | `task_01_A_s42_r0` | Monolithic Full Plan | `artifacts/confirmatory_v3_1/task_01/seed_42/cassette_task_01_A_s42_r0_att0.json` |
| `task_01_s42_r0` | 42 | B | `task_01_B_s42_r0` | Tool Agent (V3.1 Batch) | `artifacts/confirmatory_v3_1/task_01/seed_42/cassette_task_01_B_s42_r0_att0.json` |
| `task_01_s42_r0` | 42 | C | `task_01_C_s42_r0` | Object Agent (V3.1 Batch) | `artifacts/confirmatory_v3_1/task_01/seed_42/cassette_task_01_C_s42_r0_att0.json` |
| `task_01_s123_r0` | 123 | A | `task_01_A_s123_r0` | Monolithic Full Plan | `artifacts/confirmatory_v3_1/task_01/seed_123/cassette_task_01_A_s123_r0_att0.json` |
| `task_01_s123_r0` | 123 | B | `task_01_B_s123_r0` | Tool Agent (V3.1 Batch) | `artifacts/confirmatory_v3_1/task_01/seed_123/cassette_task_01_B_s123_r0_att0.json` |
| `task_01_s123_r0` | 123 | C | `task_01_C_s123_r0` | Object Agent (V3.1 Batch) | `artifacts/confirmatory_v3_1/task_01/seed_123/cassette_task_01_C_s123_r0_att0.json` |
| `task_01_s456_r0` | 456 | A | `task_01_A_s456_r0` | Monolithic Full Plan | `artifacts/confirmatory_v3_1/task_01/seed_456/cassette_task_01_A_s456_r0_att0.json` |
| `task_01_s456_r0` | 456 | B | `task_01_B_s456_r0` | Tool Agent (V3.1 Batch) | `artifacts/confirmatory_v3_1/task_01/seed_456/cassette_task_01_B_s456_r0_att0.json` |
| `task_01_s456_r0` | 456 | C | `task_01_C_s456_r0` | Object Agent (V3.1 Batch) | `artifacts/confirmatory_v3_1/task_01/seed_456/cassette_task_01_C_s456_r0_att0.json` |
| `task_01_s789_r0` | 789 | A | `task_01_A_s789_r0` | Monolithic Full Plan | `artifacts/confirmatory_v3_1/task_01/seed_789/cassette_task_01_A_s789_r0_att0.json` |
| `task_01_s789_r0` | 789 | B | `task_01_B_s789_r0` | Tool Agent (V3.1 Batch) | `artifacts/confirmatory_v3_1/task_01/seed_789/cassette_task_01_B_s789_r0_att0.json` |
| `task_01_s789_r0` | 789 | C | `task_01_C_s789_r0` | Object Agent (V3.1 Batch) | `artifacts/confirmatory_v3_1/task_01/seed_789/cassette_task_01_C_s789_r0_att0.json` |
| `task_01_s101112_r0` | 101112 | A | `task_01_A_s101112_r0` | Monolithic Full Plan | `artifacts/confirmatory_v3_1/task_01/seed_101112/cassette_task_01_A_s101112_r0_att0.json` |
| `task_01_s101112_r0` | 101112 | B | `task_01_B_s101112_r0` | Tool Agent (V3.1 Batch) | `artifacts/confirmatory_v3_1/task_01/seed_101112/cassette_task_01_B_s101112_r0_att0.json` |
| `task_01_s101112_r0` | 101112 | C | `task_01_C_s101112_r0` | Object Agent (V3.1 Batch) | `artifacts/confirmatory_v3_1/task_01/seed_101112/cassette_task_01_C_s101112_r0_att0.json` |

### 5.3 Namespace Isolation and Non-Pooling Guarantees
1. **Namespace Separation:** All V3.1 outputs write strictly to `artifacts/confirmatory_v3_1/task_01/`. The original V3 directory `artifacts/confirmatory/task_01/` is read-only during V3.1 execution.
2. **Deterministic Cassette Paths:** Cassettes are generated with explicit paths containing `confirmatory_v3_1`, preventing collisions even if rerun multiple times.
3. **Paired-Block Success Invariant:** A paired block is marked `COMPLETE` if and only if Condition A, Condition B, and Condition C all succeed. If any condition fails, the block outcome is `FAILED`.
4. **Data Pooling Prohibition:** V3 and V3.1 datasets are segregated in registry documents, directory paths, and metadata tags (`protocol_version: "v3"` vs `"v3.1"`). They will never be pooled in statistical calculations.

---

## 6. Comprehensive Verification Test Suite Results

The complete offline test suite was executed across all components:

| Test Suite File | Focus Area | Command | Passed | Failed | Skipped | Time |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| `tests/test_protocol_version_matrix.py` | Side-by-side V3 vs V3.1 12 scenarios | `pytest tests/test_protocol_version_matrix.py -v` | **18** | 0 | 0 | 0.66s |
| `tests/test_protocol_v2.py` & `test_evaluation_runner.py` | V1/V2 legacy compatibility | `pytest tests/test_protocol_v2.py tests/test_evaluation_runner.py -q` | **71** | 0 | 0 | 3.50s |
| `tests/test_condition_agents.py`, `test_condition_b_agent.py`, `test_interaction_budget.py` | V3 single-call legacy tests | `pytest tests/test_condition_agents.py tests/test_condition_b_agent.py tests/test_interaction_budget.py -q` | **70** | 0 | 0 | 2.98s |
| `tests/test_parallel_read_tools.py` | V3.1 parallel read batch invariants | `pytest tests/test_parallel_read_tools.py -q` | **21** | 0 | 0 | 1.50s |
| `tests/test_cache_replay.py` & `test_gemini_provider.py` | Cassette integrity & replay | `pytest tests/test_cache_replay.py tests/test_gemini_provider.py -q` | **50** | 0 | 0 | 4.81s |
| `tests/test_repetition_runner.py` & `test_simulation_reproducibility.py` | Runner & artifact isolation | `pytest tests/test_repetition_runner.py tests/test_simulation_reproducibility.py -q` | **38** | 0 | 0 | 2.91s |
| **Complete Workspace Suite** | Full regression and contract suite | `.venv\Scripts\pytest -q` | **720** | **0** | **0** | **18.62s** |

### Summary:
- **Total Tests Executed:** 720
- **Total Tests Passed:** 720
- **Total Failures:** 0
- **Total Skips / Deselections:** 0
- **Pass Rate:** **100.0%**

---

## 7. Recommendation and Live Execution Gate

### Operational Recommendation: **GO FOR LIVE CAMPAIGN AUTHORIZATION**
All technical and procedural requirements for Protocol V3.1 preflight have been satisfied:
1. `DEF-V31-01` is resolved and version scoping is validated.
2. The final V3.1 source-freeze manifest is generated with root hash `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`.
3. V1 and V2 backwards compatibility is verified across 172 tests.
4. Original V3 specifications and confirmatory cassettes are verified untouched.
5. All 15 Task 01 trial identities are mapped to an isolated namespace.
6. The offline test suite passes 100% (720/720).

### Stop Condition Enforced
In accordance with G4.10.1.3.3 instructions:
**EXECUTION IS STOPPED HERE.**
No live Gemini API calls have been dispatched. Awaiting explicit user approval before launching the live Task 01 campaign under milestone **G4.10.1.4**.

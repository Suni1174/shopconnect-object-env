import json
from pathlib import Path

# Read task definitions section
task_section_md = Path("scratch/task_definitions_section.md").read_text(encoding="utf-8")

report_md = f"""# G4.10.1.4 — V3.1 Remaining Confirmatory Benchmark Scope Audit and Campaign Preflight

**Document Type:** Formal Scientific Preflight & Operational Execution Audit  
**Milestone:** G4.10.1.4  
**Date:** November 2026  
**Protocol Version:** `v3.1` (`ProtocolVersion.V3_1`)  
**Scope:** Remaining Confirmatory Benchmark Tasks (Tasks 03–25 inclusive; 23 tasks)  
**Target Architectures:**  
- **Condition A:** Holistic full-state generation (single-turn text planner)  
- **Condition B:** Reactive flat tool calling (multi-turn direct actions with read-only batching)  
- **Condition C:** Deliberative progressive-disclosure agent (multi-turn inspection and proposals)  
**Target Model:** `gemini-3.8-flash` (thinking level: `medium`, max output tokens: `2048`)  
**Canonical Seeds:** `[42, 123, 456, 789, 101112]` (5 seeds)  
**Total Canonical Trial Identities:** **345 trials** (23 tasks × 5 seeds × 3 conditions)  
**Total Paired Blocks:** **115 blocks** (23 tasks × 5 seeds)  
**Status:** COMPLETE — STRICTLY OFFLINE PREFLIGHT AUDIT PASSED; CAMPAIGN MANIFEST PINNED  

---

## 1. Executive Summary & Authorization Scope

This preflight report audits and prepares the execution of the remaining confirmatory benchmark campaign under **Protocol V3.1** across **Tasks 03 through 25 inclusive**.

### 1.1 Strict Governance & Scope Guardrails
1. **Scope Boundaries:**
   - **Task 01:** Completed under milestone G4.10.1.3.4, forensically audited in G4.10.1.3.5, reconciled in G4.10.1.3.6. Remains 100% frozen, invariant, and unmodified under `artifacts/confirmatory_v3_1/task_01/`.
   - **Task 02:** Integration and pilot characterization baseline only. Strictly excluded from the confirmatory benchmark dataset.
   - **Tasks 03–25:** Canonical remaining confirmatory benchmark (23 tasks). No tasks added, removed, reordered, rewritten, or substituted.
2. **Offline Preflight Mandate:**
   - Zero live Gemini API calls were made during this milestone.
   - Zero benchmark trials were executed.
   - Zero modifications were made to frozen runtime code or historical cassettes.
   - Zero git commits or pushes were generated.
3. **Execution Readiness:**
   - Authoritative campaign manifest generated and validated: [`docs/g4_10_1_4_confirmatory_campaign_manifest.json`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_10_1_4_confirmatory_campaign_manifest.json) (**345 canonical trials**, **115 paired blocks**).
   - Telemetry reporting defect `DEF-AUDIT-01` resolved; authoritative runtime tool classification pinned via [`scripts/telemetry_classification.py`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/scripts/telemetry_classification.py).
   - Entire offline test suite passing: **727 / 727 tests passed (100%)** in 21.69s.
   - 92-file implementation freeze verified: root SHA-256 invariant at `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`.

---

## 2. Canonical Benchmark Definitions (Tasks 03–25)

The authoritative task definitions are preserved without modification from [`data/tasks.jsonl`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/data/tasks.jsonl). Each task represents a realistic, non-synthetic user interaction evaluated against deterministic domain invariants via `OutcomeEvaluator`.

{task_section_md}

---

## 3. Preserved Construct-Validity Classification

In accordance with the established **G4.8 Benchmark Construct Validity and Architectural Neutrality Audit** ([`docs/G4_8_BENCHMARK_CONSTRUCT_VALIDITY_AUDIT.md`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/G4_8_BENCHMARK_CONSTRUCT_VALIDITY_AUDIT.md)), the primary-fit classifications for the 24 confirmatory tasks are preserved invariant.

> [!IMPORTANT]
> Primary-fit classifications express the theoretical alignment between task structure and agent architectural characteristics under the research hypothesis. They are **not empirical predictions of victory** and must not be altered based on empirical results from Task 01 or any pilot trials.

### 3.1 Distribution Across Confirmatory Suite
| Classification | Task IDs (All 24 Confirmatory Tasks) | Remaining Tasks (03–25) | Count | Architectural Rationale |
| :--- | :--- | :--- | :---: | :--- |
| **B-Primary** | Tasks 01, 03, 04, 05, 07, 08, 09, 10, 11 | Tasks 03, 04, 05, 07, 08, 09, 10, 11 | **8** | Single-slot mutations and localized updates where direct tool execution avoids multi-turn query overhead and slot drift risk. |
| **C-Primary** | Tasks 12, 13, 14, 15, 16, 17, 18, 20, 21 | Tasks 12, 13, 14, 15, 16, 17, 18, 20, 21 | **9** | Multi-object constraint checks (allergens, dietary regimes, financial ceilings, state invariance) where deliberative progressive inspection prevents policy rejections. |
| **A-Primary** | Tasks 06, 19 | Tasks 06, 19 | **2** | Single-turn holistic generation where full prompt context provides global visibility without tool lookup latencies (e.g., catalog validation). |
| **Neutral** | Tasks 22, 23, 24, 25 | Tasks 22, 23, 24, 25 | **4** | Pure linguistic ambiguity, missing coordinates, or subjective requests requiring clarification; balanced across all architectures. |
| **Total** | **24 tasks** (including Task 01) | **Tasks 03–25** | **23** | Complete balanced benchmark construct. |

---

## 4. Version, Manifest, and Source Integrity

### 4.1 Explicit Protocol Selection
Protocol V3.1 is explicitly specified and enforced across all runner configurations:
- Runtime parameter: `ProtocolVersion.V3_1` (`"v3.1"`).
- Interaction budget: Maximum 5 query units per execution; parallel read-only batch acceptance up to remaining query budget.
- Prompt parity: Both Condition B and Condition C receive identical operational guidance allowing independent read batches.

### 4.2 Frozen Source Code Invariance
The 92-file source-freeze manifest ([`docs/g4_v31_experiment_manifest.json`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_v31_experiment_manifest.json)) was audited on-disk. All 92 files match their recorded SHA-256 hashes:
- **Expected Root SHA-256:** `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`
- **Computed On-Disk Root SHA-256:** `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`
- **Manifest File Count:** 92
- **Missing Files:** 0
- **Mismatched Files:** 0
- **Integrity Status:** **100% VERIFIED & INVARIANT**

### 4.3 Pinned Campaign Script Hashes
Campaign execution scripts and telemetry extraction modules are pinned separately:

| Script Name | Path | SHA-256 Hash | Size (Bytes) | Role |
| :--- | :--- | :--- | :---: | :--- |
| **Telemetry Module** | `scripts/telemetry_classification.py` | `ee3a9ebcc11607d1c7ed6440c8f7058a554f70c6c5170d44e6dedacdf56df32f` | 15,157 | Authoritative capability registry mapping; metric balance extraction. |
| **Campaign Runner** | `scripts/run_confirmatory_v31_campaign.py` | `d1f112ca6417743c3f0921a257a6762a43f526c37ff0a778367447d0bc5d37be` | 18,192 | General multi-task campaign runner with block-level replay and checkpointing. |
| **Task 01 Harness** | `scripts/run_task01_v31_confirmatory.py` | `56a7870fb40c7ba1a9fc91ef2c2d97056780d44952aaa9aebf94bacf523393c2` | 48,414 | Original Task 01 execution harness (reconciled in G4.10.1.3.6). |

### 4.4 Protocol Version Isolation
- **Protocol V3 Baseline:** Frozen spec document [`docs/EXPERIMENTAL_PROTOCOL_V3.md`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/EXPERIMENTAL_PROTOCOL_V3.md) verified intact (`21940bc2a2bd29343e7d6a9173692f2a9690eadec9072ec8b473a7947c1b3d06`).
- **Historical Registries:** G4.5 (`docs/g4_5_artifact_registry.json`), G4.6 (`docs/g4_6_artifact_registry.json`), and G4.10.1 V3 (`docs/g4_10_1_task01_artifact_registry.json`) verified 100% intact with all cassette SHA-256 hashes matching on-disk files.
- **Protocol V1/V2 Callers:** 172 compatibility tests passing; legacy callers default safely to V3 without silent conversion to V3.1.

---

## 5. Telemetry & Evaluation Compatibility

### 5.1 Elimination of Hardcoded Tool Lists
Reporting defect `DEF-AUDIT-01` is permanently eliminated. As verified in `scripts/telemetry_classification.py`, tool classifications are derived directly from the authoritative runtime capability sets in `shopconnect_env.agents.interaction_budget`:
- `CONDITION_B_QUERY_TOOLS` / `CONDITION_B_TERMINAL_TOOLS`
- `CONDITION_C_QUERY_TOOLS` / `CONDITION_C_TERMINAL_TOOLS`

### 5.2 Canonical Metric Invariants
For all future trial telemetry across Conditions B and C, the canonical accounting invariant holds:
$$\\text{{total\\_tool\\_calls}} = \\text{{read\\_query\\_units}} + \\text{{terminal\\_actions}}$$
$$\\text{{terminal\\_actions}} = \\text{{mutation\\_actions}} + \\text{{rejection\\_proposals}} + \\text{{clarification\\_requests}}$$

For Condition A (single-turn holistic text planner):
$$\\text{{total\\_tool\\_calls}} = 0, \\quad \\text{{read\\_query\\_units}} = 0, \\quad \\text{{terminal\\_actions}} = 0$$

### 5.3 Preservation of Absent Metrics
Fields not reported by the Gemini API (e.g. system CPU latency, fine-grained sub-prompt cache breakdown when uncached) remain `null` / `None` rather than being converted to artificial zeroes.

---

## 6. Complete Campaign Manifest Inventory

The complete manifest has been generated at [`docs/g4_10_1_4_confirmatory_campaign_manifest.json`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_10_1_4_confirmatory_campaign_manifest.json).

### 6.1 Dimension Summary
- **Tasks:** 23 canonical tasks (`task_03` through `task_25`).
- **Seeds:** 5 canonical seeds (`42`, `123`, `456`, `789`, `101112`).
- **Conditions:** 3 experimental architectures (`A`, `B`, `C`).
- **Total Paired Blocks:** $23 \\times 5 = 115$ blocks.
- **Total Canonical Trials:** $23 \\times 5 \\times 3 = 345$ trials.

### 6.2 Deterministic Identifiers & Cassette Destinations
- **Paired Block Identity:** `{{short_task_id}}_s{{seed}}` (e.g. `task_03_s42`)
- **Canonical Trial Identity:** `{{short_task_id}}_{{condition}}_s{{seed}}` (e.g. `task_03_A_s42`)
- **Cassette Storage Destination:** `artifacts/confirmatory_v3_1/{{short_task_id}}/seed_{{seed}}/cassette_{{short_task_id}}_{{condition}}_s{{seed}}_r0_att0.json`
- **Task Checkpoint Destination:** `artifacts/confirmatory_v3_1/{{short_task_id}}/checkpoint.json`

### 6.3 Strict Task Isolation
Each task operates in an isolated filesystem namespace:
- `artifacts/confirmatory_v3_1/task_03/`
- `artifacts/confirmatory_v3_1/task_04/`
- ...
- `artifacts/confirmatory_v3_1/task_25/`

Task 01 artifacts under `artifacts/confirmatory_v3_1/task_01/` are completely isolated and cannot be overwritten. Task 02 pilot records remain exclusively under `artifacts/pilot_v3/` and are excluded from the confirmatory campaign.

---

## 7. Paired-Block and Retry Governance

### 7.1 Paired-Block Completeness Rule
In accordance with Protocol V3 Section 6.5:
- A paired block is defined as the three experimental conditions $(A, B, C)$ evaluated on the **exact same task, initial state fixture, and random seed**.
- A paired block is **complete** if and only if all three conditions run to terminal outcomes (whether successful or failed) without encountering unrecovered infrastructure failures.
- If any condition suffers an unrecovered infrastructure failure (HTTP 429 after backoff, HTTP 503, connection dropped), the paired block is flagged as **incomplete**.

### 7.2 Strict Retry Eligibility Policy
Retries are whole-block reruns governed strictly by failure cause:
1. **Model Decision / Reasoning Failures (TERMINAL, NO RETRY):**
   - Unintended non-target drift (`drift > 0`)
   - Committed policy violations (`violations > 0`)
   - ActionBroker domain rejection (`broker_intercepted_rejection == True`)
   - Model tool schema validation error (`is_model_tool_call_error == True`)
   - Protocol error (budget exceeded, unsupported tool, invalid syntax)
   - Category mismatch on rejection or clarification
   - *Action:* Recorded as canonical attempt outcome; **NO RETRY PERMITTED**.
2. **Transient Infrastructure Failures (ELIGIBLE FOR RERUN):**
   - HTTP 429 (rate limit exceeded / quota burst)
   - HTTP 500, 502, 503, 504 (server errors)
   - Network socket timeouts / connection reset
   - *Action:* Adaptive exponential backoff respecting API retry-after headers; whole-block rerun up to `max_block_reruns = 2` using identical starting fixtures and seeds.
3. **Structural / Configuration Failures (FAIL-FAST, NO RETRY):**
   - HTTP 413 (Payload Too Large / hard TPM quota)
   - Invalid API key or model identifier
   - Malformed prompt template
   - *Action:* Immediate hard fail. Reruns prohibited.

### 7.3 Attempt Accounting Invariant
- Retries generate additional attempt records (`att1`, `att2`), but do **NOT** inflate the canonical trial count.
- The canonical trial record always maps to the final completed attempt. All earlier attempts remain preserved in the raw cassette registry for transparency and forensic audit.

---

## 8. Execution and Resource Planning

### 8.1 Recommended Execution Strategy: Task-by-Task Batched Execution
Running 345 trials in a single monolithic script invocation presents unnecessary risk of mid-run interruption (network drop, local reboot, quota exhaustion). 

**Recommended Architecture:**
- **Controlled Task-by-Task Batches:** Execute the campaign task by task (15 trials per task across 5 seeds).
- **Sequential Seed Processing:** Process Seeds `42 -> 123 -> 456 -> 789 -> 101112` sequentially within each task.
- **Pacing Interval:** Enforce a 5.0-second delay between paired blocks to avoid triggering Gemini rate limit buckets (TPM/RPM).
- **Atomic Checkpointing:** After each seed block completes (including offline replay verification), update `checkpoint.json` atomically. If interrupted, execution resumes from the next uncompleted seed without repeating finished trials.

### 8.2 Estimated Model Interactions & Token Budgets
| Metric | Condition A | Condition B | Condition C | Total Per Block | Total Campaign (115 Blocks) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Max Model Turns (Theoretical)** | 1 | 6 | 6 | 13 turns | **1,495 turns** |
| **Expected Model Turns (Empirical)** | 1.0 | 2.2 | 2.8 | 6.0 turns | **~690 turns** |
| **Expected Input Tokens / Turn** | ~12,400 | ~4,200 | ~3,500 | — | — |
| **Expected Output Tokens / Turn** | ~1,100 | ~80 | ~95 | — | — |
| **Projected Total Input Tokens** | ~1.43M | ~1.06M | ~1.13M | — | **~3.62M tokens** |
| **Projected Total Output Tokens** | ~127K | ~20K | ~31K | — | **~178K tokens** |

### 8.3 Cost Projection (Gemini 3.8 Flash / 2.5 Flash Pricing)
- Uncached Input: $0.15 per 1M tokens ($0.00000015/tok)
- Cached Input: $0.0375 per 1M tokens ($0.0000000375/tok)
- Output: $0.60 per 1M tokens ($0.00000060/tok)
- **Estimated Campaign Cost:** **~$1.20 to $1.80 USD** for the entire 345-trial campaign.

---

## 9. Offline Testing Results

The offline test harness was executed across all test modules to verify runtime stability, version isolation, evaluation correctness, and replay capabilities.

### 9.1 Targeted Preflight Test Suites
| Test Suite | Command | Tests Run | Result | Duration |
| :--- | :--- | :---: | :---: | :---: |
| **Evaluation Tasks Catalog** | `pytest tests/test_evaluation_tasks.py` | 16 | **16 passed** | 0.56s |
| **Protocol Version Matrix** | `pytest tests/test_protocol_version_matrix.py` | 18 | **18 passed** | 0.56s |
| **Interaction Budget & Parallel Reads** | `pytest tests/test_interaction_budget.py` | 23 | **23 passed** | 3.55s |
| **Telemetry Hardening** | `pytest tests/test_telemetry_hardening.py` | 7 | **7 passed** | 0.53s |
| **Evaluation Runner** | `pytest tests/test_evaluation_runner.py` | 30 | **30 passed** | 2.94s |
| **Repetition Runner & Paired Blocks** | `pytest tests/test_repetition_runner.py` | 12 | **12 passed** | 2.62s |
| **Cache Replay Provider** | `pytest tests/test_cache_replay.py` | 24 | **24 passed** | 2.24s |
| **Parallel Read Validation** | `pytest tests/test_parallel_read_tools.py` | 21 | **21 passed** | 2.21s |

### 9.2 Comprehensive Repository Offline Test Suite
- **Execution Command:** `pytest tests/`
- **Total Tests Collected:** **727 items**
- **Test Results:** **727 passed, 0 failed, 0 errors, 0 skipped**
- **Pass Rate:** **100.0%**
- **Execution Wall Time:** **21.69 seconds**

---

## 10. Remaining Risks & Mitigations

| Risk | Likelihood | Impact | Built-in Mitigation |
| :--- | :---: | :---: | :--- |
| **Rate Limit Spikes (HTTP 429)** | Low | Low | 5-second inter-block pacing delay + adaptive backoff in provider. Whole-block retry up to 2 times. |
| **Context Length Accumulation** | Low | Medium | Condition C prompt compaction and minimal thinking configuration prevent exceeding 2048-token output ceiling. |
| **Accidental Overwrite of Task 01** | Negligible | Critical | Destination paths enforce task-specific directory prefixes (`artifacts/confirmatory_v3_1/task_xx/`). Task 01 directory is protected by assertions. |
| **Replay Non-Determinism** | Negligible | High | Every block undergoes mandatory zero-network replay verification before checkpoint acceptance. Cassette hashes are cryptographic SHA-256. |

---

## 11. Explicit GO/NO-GO Recommendation

### Recommendation: **GO FOR LIVE EXECUTION AUTHORIZATION**

**Justification:**
1. **Scope Precision:** All 23 tasks (Tasks 03–25), 5 canonical seeds, and 3 conditions are completely mapped into a 345-trial campaign manifest.
2. **Defect Closure:** Reporting defect `DEF-AUDIT-01` is closed and verified across multiple test suites.
3. **Artifact Isolation:** The destination tree is isolated under `artifacts/confirmatory_v3_1/task_xx/`, strictly preserving Task 01 and excluding Task 02 pilot data.
4. **Offline Parity:** Full offline test suite passed with 100% success (727/727 tests).
5. **Runtime Integrity:** The 92-file source-freeze hash `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` is verified invariant.

In accordance with experiment governance, **live API execution remains halted**. Awaiting explicit user authorization to begin executing Tasks 03–25.
"""

out_report = Path("docs/G4_10_1_4_REMAINING_BENCHMARK_PREFLIGHT_REPORT.md")
out_report.write_text(report_md, encoding="utf-8")
print(f"Generated preflight report at {out_report} ({out_report.stat().st_size} bytes)")

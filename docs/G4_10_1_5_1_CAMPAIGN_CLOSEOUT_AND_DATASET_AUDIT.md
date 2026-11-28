# G4.10.1.5.1 — V3.1 Campaign Closeout, Retry Reconciliation and Unified Dataset Audit

## 1. Executive Summary & Audit Certification

This report provides the definitive closeout audit for the complete Protocol V3.1 Confirmatory Benchmark Campaign. It unifies the independently audited Task 01 experiment (G4.10.1.3.4–G4.10.1.3.6) with the newly completed Tasks 03–25 campaign (G4.10.1.5) into a single, cohesive, reproducible confirmatory dataset covering all 24 canonical tasks.

### Core Audit Findings:
1. **Unified Scope:** Exactly 24 canonical benchmark tasks, 5 seeds (`[42, 123, 456, 789, 101112]`), 3 conditions (`[A, B, C]`), 120 paired blocks, and 360 canonical trial identities.
2. **Exclusion Invariants:** Task 02 (exploratory pilot) and historical Protocol V3 trials are strictly excluded. Zero pooling between Protocol V3 and Protocol V3.1 occurred.
3. **Retry Arithmetic Reconciled:** The 18 additional retry cassettes across Tasks 03–25 have been forensically audited down to individual network sockets. They stem from exactly 6 whole-block reruns across 4 affected paired blocks ($6 \text{ reruns} \times 3 \text{ conditions} = 18 \text{ cassettes}$). No block exceeded the maximum ceiling of 2 reruns (3 attempts total).
4. **Replay Integrity Verified:**
   - 100.0% of all 360 canonical trials achieved bit-for-bit offline replay parity via `CacheReplayProvider` with zero network access.
   - All 18 retry cassettes were forensically classified: 12 are fully replayable; 6 are recorded infrastructure-failure records (504 DEADLINE_EXCEEDED, ConnectError, ReadTimeout).
5. **Architectural Conclusions Certified:**
   - **Condition B (Reactive Flat Tool Calling)** achieved the highest overall accuracy: **96.67%** (116/120), excelling in conversational clarification tasks.
   - **Condition C (Deliberative Object-Centric Interaction)** achieved **90.83%** (109/120) with the lowest wall-clock latency (6,075.7 ms, 33.1% faster than Condition A).
   - **Condition A (Holistic Full-State Regeneration)** achieved **90.00%** (108/120), but suffered severe degradation in clarification tasks (40.0%) and consumed 88.9% more tokens than Condition B.
6. **Codebase Invariance:** The 92-file source-freeze implementation manifest (`b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`) and all pinned automation scripts remain 100% invariant with zero git commits or pushes.

**Audit Status:** **OFFICIALLY CERTIFIED AND CLOSED WITH ZERO DEFECTS**

---

## 2. Campaign Scope & Dataset Boundaries

The confirmatory campaign boundary is strictly defined and verified:

| Dataset Dimension | Authoritative Count | Verification Status |
| :--- | :---: | :--- |
| **Canonical Benchmark Tasks** | 24 | Tasks 01, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25 |
| **Excluded Benchmark Tasks** | 1 | Task 02 (`task_02_pilot_substitute_mon_lunch_tuna`) — strictly pilot characterization |
| **Canonical Seeds** | 5 | `[42, 123, 456, 789, 101112]` |
| **Experimental Conditions** | 3 | Condition A (Holistic), Condition B (Reactive Flat), Condition C (Deliberative) |
| **Canonical Paired Blocks** | 120 | 5 blocks (Task 01) + 115 blocks (Tasks 03–25) |
| **Canonical Trial Identities** | 360 | $120 \text{ blocks} \times 3 \text{ conditions} = 360 \text{ trials}$ |
| **Total Recorded Cassettes** | 378 | 360 canonical cassettes + 18 retry cassettes |

### Isolation and Anti-Pooling Guarantees:
- **Historical Protocol V3 Isolation:** All Protocol V3 records remain under `artifacts/confirmatory_v3/` and are completely absent from the unified V3.1 datasets.
- **Task 02 Pilot Isolation:** Task 02 files reside strictly under `artifacts/pilot_v3_1/task_02/` and have zero presence in `artifacts/confirmatory_v3_1/`, the artifact registry, or the normalized dataset.
- **Task 01 Integration:** Task 01 was integrated directly from the reconciled dataset `docs/g4_10_1_3_6_task01_v31_reconciled_dataset.json`, verified against the original 15 cassettes under `artifacts/confirmatory_v3_1/task_01/`.

---

## 3. Critical Retry Reconciliation & Provenance Audit

### 3.1 Provenance of the 18 Additional Cassettes

The paired block runner enforces a strict atomic block synchronization rule: **within a block, all three conditions must be evaluated under the same attempt index**. If any condition experiences a retryable infrastructure error, the entire block is rerun for attempt index $i+1$. Consequently, each whole-block rerun generates exactly 3 cassette files (one per condition).

Across the campaign, exactly 4 paired blocks experienced transient infrastructure errors, resulting in exactly 6 whole-block reruns:

$$6 \text{ whole-block reruns} \times 3 \text{ conditions} = 18 \text{ additional retry cassettes}$$

$$\text{Total Cassettes on Disk (Tasks 03–25)} = 345 \text{ (Canonical)} + 18 \text{ (Retries)} = 363$$

$$\text{Total Cassettes on Disk (Full Campaign)} = 15 \text{ (Task 01)} + 363 = 378$$

### 3.2 Exhaustive Retry Audit Table

The table below reconstructs every attempt in the 4 affected paired blocks from raw cassette headers and execution logs:

| Task | Seed | Paired Block ID | Attempt | Condition | Raw Outcome | Infra Error Encountered | Retry Eligibility | Whole-Block Rerun? | Canonical Status |
| :--- | :---: | :--- | :---: | :---: | :---: | :--- | :---: | :---: | :--- |
| **task_04** | 42 | `task_04_s42_r0` | 0 | A | ERROR | ConnectError: `[Errno 11001] getaddrinfo failed` | Eligible | Yes (Triggered rerun 1) | Replaced |
| **task_04** | 42 | `task_04_s42_r0` | 0 | B | COMMIT | None (Tool execution complete) | — | Included in rerun | Replaced |
| **task_04** | 42 | `task_04_s42_r0` | 0 | C | COMMIT | None (Staged commit complete) | — | Included in rerun | Replaced |
| **task_04** | 42 | `task_04_s42_r0` | 1 | A | COMMIT | None (Success) | — | Block Complete | **Canonical** |
| **task_04** | 42 | `task_04_s42_r0` | 1 | B | COMMIT | None (Success) | — | Block Complete | **Canonical** |
| **task_04** | 42 | `task_04_s42_r0` | 1 | C | COMMIT | None (Success) | — | Block Complete | **Canonical** |
| **task_08** | 789 | `task_08_s789_r0` | 0 | A | COMMIT | None (Success) | — | Included in rerun | Replaced |
| **task_08** | 789 | `task_08_s789_r0` | 0 | B | ERROR | ServerError: `504 DEADLINE_EXCEEDED` | Eligible | Yes (Triggered rerun 1) | Replaced |
| **task_08** | 789 | `task_08_s789_r0` | 0 | C | COMMIT | None (Success) | — | Included in rerun | Replaced |
| **task_08** | 789 | `task_08_s789_r0` | 1 | A | COMMIT | None (Success) | — | Included in rerun | Replaced |
| **task_08** | 789 | `task_08_s789_r0` | 1 | B | ERROR | ServerError: `504 DEADLINE_EXCEEDED` | Eligible | Yes (Triggered rerun 2) | Replaced |
| **task_08** | 789 | `task_08_s789_r0` | 1 | C | COMMIT | None (Success) | — | Included in rerun | Replaced |
| **task_08** | 789 | `task_08_s789_r0` | 2 | A | COMMIT | None (Success) | — | Max Retries Reached | **Canonical** |
| **task_08** | 789 | `task_08_s789_r0` | 2 | B | ERROR | ServerError: `504 DEADLINE_EXCEEDED` | Ceiling (2) | Max Retries Reached | **Canonical (Infra Fail)** |
| **task_08** | 789 | `task_08_s789_r0` | 2 | C | COMMIT | None (Success) | — | Max Retries Reached | **Canonical** |
| **task_08** | 101112 | `task_08_s101112_r0` | 0 | A | COMMIT | None (Success) | — | Included in rerun | Replaced |
| **task_08** | 101112 | `task_08_s101112_r0` | 0 | B | ERROR | ServerError: `504 DEADLINE_EXCEEDED` | Eligible | Yes (Triggered rerun 1) | Replaced |
| **task_08** | 101112 | `task_08_s101112_r0` | 0 | C | COMMIT | None (Success) | — | Included in rerun | Replaced |
| **task_08** | 101112 | `task_08_s101112_r0` | 1 | A | COMMIT | None (Success) | — | Included in rerun | Replaced |
| **task_08** | 101112 | `task_08_s101112_r0` | 1 | B | ERROR | ServerError: `504 DEADLINE_EXCEEDED` | Eligible | Yes (Triggered rerun 2) | Replaced |
| **task_08** | 101112 | `task_08_s101112_r0` | 1 | C | COMMIT | None (Success) | — | Included in rerun | Replaced |
| **task_08** | 101112 | `task_08_s101112_r0` | 2 | A | COMMIT | None (Success) | — | Block Complete | **Canonical** |
| **task_08** | 101112 | `task_08_s101112_r0` | 2 | B | COMMIT | None (Success) | — | Block Complete | **Canonical** |
| **task_08** | 101112 | `task_08_s101112_r0` | 2 | C | COMMIT | None (Success) | — | Block Complete | **Canonical** |
| **task_24** | 789 | `task_24_s789_r0` | 0 | A | ERROR | ReadTimeout: `The read operation timed out` | Eligible | Yes (Triggered rerun 1) | Replaced |
| **task_24** | 789 | `task_24_s789_r0` | 0 | B | CLARIFY | None (Model interaction complete) | — | Included in rerun | Replaced |
| **task_24** | 789 | `task_24_s789_r0` | 0 | C | CLARIFY | None (Model interaction complete) | — | Included in rerun | Replaced |
| **task_24** | 789 | `task_24_s789_r0` | 1 | A | CLARIFY | None (Reasoning outcome, task_success=False) | — | Block Complete | **Canonical** |
| **task_24** | 789 | `task_24_s789_r0` | 1 | B | CLARIFY | None (Reasoning outcome, task_success=True) | — | Block Complete | **Canonical** |
| **task_24** | 789 | `task_24_s789_r0` | 1 | C | CLARIFY | None (Reasoning outcome, task_success=False) | — | Block Complete | **Canonical** |

### 3.3 Forensic Examination of Task 08 Seed 789 Disconnects
The three infrastructure failures in Task 08 Seed 789 were verified against raw response headers recorded in `cassette_task_08_B_s789_r0_att0.json`, `cassette_task_08_B_s789_r0_att1.json`, and `cassette_task_08_B_s789_r0_att2.json`:
- Each attempt issued a request to `models/gemini-3.8-flash:generateContent`.
- In all three attempts, Google's upstream load balancer returned an HTTP 504 server status:
  `{'error': {'code': 504, 'message': 'Deadline expired before operation could complete.', 'status': 'DEADLINE_EXCEEDED'}}`
- The runner correctly recognized `ServerError 504` as a transient infrastructure failure, retried twice (reaching the configured ceiling of `max_block_reruns = 2`), and terminated.
- **Integrity Guarantee:** The final terminal attempt (`att2`) was retained as canonical with `infra_success: False`, `actual_outcome: "ERROR"`, and `task_success: False`. This transient infrastructure failure was **never** converted into a model reasoning failure.

### 3.4 Forensic Inspection of Task 03 Launch Attempts
An audit of `artifacts/confirmatory_v3_1/task_03/` confirmed that exactly 16 files exist (1 `checkpoint.json` and 15 cassette files: 5 seeds × 3 conditions).
- Initial preflight attempts in G4.10.1.5 aborted on missing environment variables before any API request was made or file written.
- Zero stray cassettes, partial trials, or dangling temporary files exist in Task 03 or any other task directory.

---

## 4. Replay Integrity & Classification Audit

### 4.1 Canonical Trial Replay Audit
Every one of the 360 canonical trials (15 from Task 01 and 345 from Tasks 03–25) was independently replayed offline using `shopconnect_env.providers.CacheReplayProvider` with external network sockets disabled:
- Replayed 360/360 trials.
- Plan hash match: **100.0%**
- Basket hash match: **100.0%**
- Policy violations match: **100.0%**
- Actual outcome match: **100.0%**
- Task success match: **100.0%**
- **Conclusion:** **360 / 360 canonical trials achieved 100% bit-for-bit replay parity.**

### 4.2 Forensic Classification of the 18 Retry Cassettes
Because 6 whole-block reruns occurred, 18 non-canonical retry cassettes exist. They are classified as follows:

| Classification | Count | Description & Cassette IDs |
| :--- | :---: | :--- |
| **Fully Replayable** | **12** | Conditions that executed to completion within a block that was subsequently rerun due to a sibling condition's network failure.<br>• `task_04` s42 att0 (B, C)<br>• `task_08` s789 att0 (A, C)<br>• `task_08` s789 att1 (A, C)<br>• `task_08` s101112 att0 (A, C)<br>• `task_08` s101112 att1 (A, C)<br>• `task_24` s789 att0 (B, C) |
| **Infrastructure-Failure Record** | **6** | Cassettes capturing the raw network exception payload without a complete model response.<br>• `task_04_A_s42_att0`: ConnectError `[Errno 11001]`<br>• `task_08_B_s789_att0`: ServerError `504 DEADLINE_EXCEEDED`<br>• `task_08_B_s789_att1`: ServerError `504 DEADLINE_EXCEEDED`<br>• `task_08_B_s101112_att0`: ServerError `504 DEADLINE_EXCEEDED`<br>• `task_08_B_s101112_att1`: ServerError `504 DEADLINE_EXCEEDED`<br>• `task_24_A_s789_att0`: ReadTimeout `read timed out` |
| **Partially Replayable** | **0** | None |
| **Not Replayable / Corrupt** | **0** | None |

No claim of 100% replayability is made for the 6 infrastructure-failure cassettes, as they represent socket-level network errors. All 12 completed retry cassettes replay perfectly.

---

## 5. Canonical Trial Outcome Accounting & Reconciliations

### 5.1 Outcome Hierarchy Definitions
To prevent reporting confusion, outcomes are strictly defined at four levels:
1. **Initial Attempt Outcome (`att0`):** Outcome of the initial execution of a condition within a block.
2. **Retry Attempt Outcome (`att1`, `att2`):** Outcome of subsequent executions of a condition during whole-block reruns.
3. **Canonical Trial Outcome:** The terminal recorded outcome of the final attempt ($i = \text{final\_attempt\_index}$) for a specific task, condition, and seed.
4. **Final Paired-Block Outcome:** The joint outcome of all three canonical trials within a block, defining within-block pairwise wins, losses, and ties.

### 5.2 Reconciled Success Counts (All 24 Tasks, 360 Trials)

| Scope | Condition A | Condition B | Condition C | Total Trials |
| :--- | :---: | :---: | :---: | :---: |
| **Task 01 Confirmatory** | 5 / 5 (100.0%) | 5 / 5 (100.0%) | 5 / 5 (100.0%) | 15 |
| **Tasks 03–25 Confirmatory** | 103 / 115 (89.57%) | 111 / 115 (96.52%) | 104 / 115 (90.43%) | 345 |
| **Unified Full Benchmark (Tasks 01–25)** | **108 / 120 (90.00%)** | **116 / 120 (96.67%)** | **109 / 120 (90.83%)** | **360** |

### 5.3 Reconciled Task Category Outcomes

| Task Category | Tasks Included | Blocks | Condition A Success | Condition B Success | Condition C Success |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Commit Tasks** | Tasks 01, 03–13 (12 tasks) | 60 | **60 / 60 (100.0%)** | **59 / 60 (98.33%)** | **60 / 60 (100.0%)** |
| **Rejection Tasks** | Tasks 14–21 (8 tasks) | 40 | **40 / 40 (100.0%)** | **40 / 40 (100.0%)** | **40 / 40 (100.0%)** |
| **Clarification Tasks** | Tasks 22–25 (4 tasks) | 20 | **8 / 20 (40.00%)** | **17 / 20 (85.00%)** | **9 / 20 (45.00%)** |
| **Full Benchmark** | **All 24 Tasks** | **120** | **108 / 120 (90.00%)** | **116 / 120 (96.67%)** | **109 / 120 (90.83%)** |

---

## 6. Paired-Block Reconciliation & Pairwise Comparison

### 6.1 Pairwise Outcome Definition
Pairwise comparisons are evaluated strictly within each of the 120 paired blocks based on **binary task success**:
- **Condition 1 Win:** `cond1.task_success == True` AND `cond2.task_success == False`
- **Condition 1 Loss:** `cond1.task_success == False` AND `cond2.task_success == True`
- **Tie:** `cond1.task_success == cond2.task_success` (both succeeded or both failed)

Pairwise outcomes are strictly binary performance measures and are not composite indices of latency or token cost.

### 6.2 Full-Campaign Pairwise Summary (120 Paired Blocks)

| Comparison | Condition 1 Wins | Condition 2 Wins | Ties | Net Block Advantage |
| :--- | :---: | :---: | :---: | :---: |
| **Condition B vs Condition A** | 9 | 1 | 110 | **+8 Wins for Condition B** |
| **Condition C vs Condition A** | 3 | 2 | 115 | **+1 Win for Condition C** |
| **Condition C vs Condition B** | 1 | 8 | 111 | **+7 Wins for Condition B** |

---

## 7. Comprehensive Research Summary & Telemetry Synthesis

Derived strictly using authoritative runtime tool capability registries (`scripts/telemetry_classification.py`):

| Telemetry Dimension | Condition A (Holistic) | Condition B (Reactive Flat) | Condition C (Deliberative) |
| :--- | :---: | :---: | :---: |
| **Canonical Trials** | 120 | 120 | 120 |
| **Task Success Rate** | **90.00%** (108/120) | **96.67%** (116/120) | **90.83%** (109/120) |
| **Mean Wall Latency** | 9,088.4 ms | 8,325.4 ms | **6,075.7 ms** (-33.1%) |
| **Median Wall Latency** | 9,554.2 ms | 6,368.4 ms | **5,055.7 ms** (-47.1%) |
| **Std Dev Latency** | 2,829.4 ms | 5,427.0 ms | 3,178.6 ms |
| **Mean Reported Tokens** | 12,862.9 | **6,806.5** (-47.1%) | 7,084.6 (-44.9%) |
| **Median Reported Tokens** | 12,913.5 | 6,634.0 | 6,830.0 |
| **Total Reported Tokens** | 1,543,544 | 809,969 | 850,148 |
| **Mean Estimated Cost / Trial** | $0.006999 | $0.004357 (-37.7%) | **$0.004171** (-40.4%) |
| **Total Estimated Cost** | $0.8399 | $0.5185 | $0.5006 |
| **Mean Read Query Units** | 0.00 | 1.47 (Total: 176) | 1.72 (Total: 206) |
| **Mean Grouped Read Batches** | 0.00 | 0.33 (Total: 40) | **0.47** (Total: 56) |
| **Total Terminal Actions** | 0 | 119 | 120 |
| **Total Mutation Actions** | 0 | 59 | 60 |
| **Total Clarification Requests** | 0 | 20 | 20 |
| **Total Domain Rejections** | 0 | 40 | 40 |
| **Protocol Errors** | **0** | **0** | **0** |
| **Unintended State Drift** | **0** | **0** | **0** |

---

## 8. Source and Artifact Invariant Verification

1. **Source Freeze Invariance (92 Files):**
   Root manifest hash `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` verified against `docs/g4_v31_experiment_manifest.json`. 100% of the 92 files match bit-for-bit.
2. **Pinned Scripts:**
   - `scripts/telemetry_classification.py`: `ee3a9ebcc11607d1c7ed6440c8f7058a554f70c6c5170d44e6dedacdf56df32f` (Match)
   - `scripts/run_confirmatory_v31_campaign.py`: `d1f112ca6417743c3f0921a257a6762a43f526c37ff0a778367447d0bc5d37be` (Match)
   - `scripts/run_task01_v31_confirmatory.py`: `56a7870fb40c7ba1a9fc91ef2c2d97056780d44952aaa9aebf94bacf523393c2` (Match)
3. **Artifact Registries:**
   Every single file referenced in `g4_10_1_5_1_unified_v31_artifact_registry.json` (378 cassettes) exists on disk with verified SHA-256 and cassette hash.
4. **Git Tree:** Zero commits, zero pushes.

---

## 9. Deliverables Inventory

The following authoritative files have been created in `docs/`:

1. **Unified Confirmatory Trial Dataset (360 Trials):**
   `docs/g4_10_1_5_1_unified_v31_confirmatory_dataset.json`
2. **Unified Paired Blocks Dataset (120 Blocks):**
   `docs/g4_10_1_5_1_unified_v31_paired_blocks.json`
3. **Unified Artifact Registry (378 Cassettes):**
   `docs/g4_10_1_5_1_unified_v31_artifact_registry.json`
4. **Campaign Closeout & Dataset Audit Report (This Document):**
   `docs/G4_10_1_5_1_CAMPAIGN_CLOSEOUT_AND_DATASET_AUDIT.md`

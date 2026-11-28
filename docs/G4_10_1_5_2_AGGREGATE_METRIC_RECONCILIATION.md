# G4.10.1.5.2 — Unified Dataset Aggregate Metric Reconciliation

## 1. Executive Summary

This milestone independently validates and reconciles the aggregate metrics of the Protocol V3.1 Confirmatory Benchmark Campaign across all 24 canonical tasks (Task 01 and Tasks 03–25). 

### Key Investigation Outcomes:
1. **Condition B Discrepancy Fully Resolved:** The apparent mathematical mismatch between the Tasks 03–25 report (6,701.3 tokens, $0.004296), the Task 01 report (7,864.0 tokens, $0.004888), and the Unified report (6,806.5 tokens, $0.004357) was **not** an error in raw data or summation. It is completely explained by a **denominator convention shift**:
   - The Tasks 03–25 report divided total tokens by all 115 canonical trials ($N = 115$), implicitly including the single null infrastructure timeout record (`task_08_B_s789`) in the denominator ($770,649 / 115 = 6,701.3$).
   - The Unified report calculated the mean strictly over **valid observations** ($N_{\text{valid}} = 119$), excluding the null record ($809,969 / 119 = 6,806.5$).
   - If calculated consistently using $N_{\text{valid}}$, Tasks 03–25 is $770,649 / 114 = \mathbf{6,760.1}$, and the weighted combination $\frac{6,760.08 \times 114 + 7,864.0 \times 5}{119} = \mathbf{6,806.5}$ matches perfectly down to the decimal point.
2. **Comprehensive Metric Validation (Conditions A, B, C):** Every performance, telemetry, token, cost, latency, and tool-action metric was independently recomputed from raw trial records across Task 01, Tasks 03–25, and the Unified dataset. Sample sizes and missing-value counts are explicitly documented.
3. **Targeted Field Corrections Applied:** Exactly one trial record in the unified dataset (`task_08_B_s789`) contained field classification oversights: `infra_success` was listed as `True` (despite the block failing with `504 DEADLINE_EXCEEDED`) and its replay was classified as `Fully replayable`. These have been corrected in `docs/g4_10_1_5_2_corrected_unified_v31_dataset.json` without modifying the original unified dataset.
4. **Frozen Codebase Invariance:** The 92-file source-freeze implementation manifest (`b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`) and pinned automation scripts remain 100% invariant with zero git commits or pushes.

---

## 2. Forensic Investigation of the Condition B Aggregate Discrepancy

### 2.1 The Problem Statement
The user audit noted that:
- Tasks 03–25 Report: Mean total tokens = 6,701.3; Mean cost = $0.004296 ($N = 115$ trials).
- Task 01 Report: Mean total tokens = 7,864.0; Mean cost = $0.004888 ($N = 5$ trials).
- Unified Report: Mean total tokens = 6,806.5; Mean cost = $0.004357.
- Naive weighted average check: $\frac{6,701.3 \times 115 + 7,864 \times 5}{120} = 6,749.7 \neq 6,806.5$.

### 2.2 Reconstructed Raw Trial Sums
An exhaustive query of all 120 canonical Condition B trial records reveals the exact sums:

| Scope | Canonical Trials | Valid Token Records | Null Records | Exact Token Sum | Exact Cost Sum ($) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Task 01** | 5 | 5 | 0 | 39,320 | $0.024441 |
| **Tasks 03–25** | 115 | 114 | 1 (`task_08_B_s789`) | 770,649 | $0.494024 |
| **Unified (All 24 Tasks)** | **120** | **119** | **1** (`task_08_B_s789`) | **809,969** | **$0.518465** |

The single null record across the entire campaign is `task_08_B_s789`, which encountered an upstream HTTP `504 DEADLINE_EXCEEDED` on all retry attempts. Because the server timed out before emitting content, `usage_metadata` was null, resulting in `total_reported_tokens = None` and `estimated_cost_usd = None`.

### 2.3 Denominator Discrepancy Analysis

The discrepancy is caused by two different denominator conventions applied in G4.10.1.5 vs G4.10.1.5.1:

1. **In G4.10.1.5 (`G4_10_1_5_FULL_V31_CONFIRMATORY_CAMPAIGN_REPORT.md`):**
   The runner script computed averages by dividing the accumulator sum by the total trial count (`tr = 115`):
   $$\text{Mean Tokens} = \frac{770,649}{115} = \mathbf{6,701.2957} \rightarrow \mathbf{6,701.3}$$
   $$\text{Mean Cost} = \frac{\$0.494024}{115} = \mathbf{\$0.0042959} \rightarrow \mathbf{\$0.004296}$$
   *Effect:* By using $N = 115$, the missing token metadata in `task_08_B_s789` was treated as an effective zero in the denominator.

2. **In G4.10.1.5.1 (`G4_10_1_5_1_CAMPAIGN_CLOSEOUT_AND_DATASET_AUDIT.md`):**
   The unified dataset script used `statistics.mean(tokens)` after filtering out `None` values, which calculated the average strictly over **valid observations** ($N_{\text{valid}} = 119$):
   $$\text{Mean Tokens} = \frac{809,969}{119} = \mathbf{6,806.4622} \rightarrow \mathbf{6,806.5}$$
   $$\text{Mean Cost} = \frac{\$0.518465}{119} = \mathbf{\$0.0043568} \rightarrow \mathbf{\$0.004357}$$

### 2.4 Reconciliation Synthesis
When both scopes are computed using the identical denominator convention, the weighted aggregation is mathematically exact:

#### Method A: Valid Observations Only ($N_{\text{valid}}$) — Recommended for Reporting
- Tasks 03–25 ($N_{\text{valid}} = 114$): $\frac{770,649}{114} = \mathbf{6,760.08}$ tokens | $\frac{\$0.494024}{114} = \mathbf{\$0.004334}$
- Task 01 ($N_{\text{valid}} = 5$): $\frac{39,320}{5} = \mathbf{7,864.00}$ tokens | $\frac{\$0.024441}{5} = \mathbf{\$0.004888}$
- Weighted Unified ($N_{\text{valid}} = 119$):
  $$\text{Mean Tokens} = \frac{6,760.0789 \times 114 + 7,864.0 \times 5}{119} = \frac{770,649 + 39,320}{119} = \frac{809,969}{119} = \mathbf{6,806.5}$$
  $$\text{Mean Cost} = \frac{0.0043335 \times 114 + 0.004888 \times 5}{119} = \frac{0.494024 + 0.024441}{119} = \frac{0.518465}{119} = \mathbf{\$0.004357}$$
  *Exact match to G4.10.1.5.1 reported values.*

#### Method B: Total Canonical Trials ($N_{\text{total}}$) — Including Missing Record in Denominator
- Tasks 03–25 ($N_{\text{total}} = 115$): $\frac{770,649}{115} = \mathbf{6,701.30}$ tokens | $\frac{\$0.494024}{115} = \mathbf{\$0.004296}$
- Task 01 ($N_{\text{total}} = 5$): $\frac{39,320}{5} = \mathbf{7,864.00}$ tokens | $\frac{\$0.024441}{5} = \mathbf{\$0.004888}$
- Weighted Unified ($N_{\text{total}} = 120$):
  $$\text{Mean Tokens} = \frac{6,701.2957 \times 115 + 7,864.0 \times 5}{120} = \frac{770,649 + 39,320}{120} = \frac{809,969}{120} = \mathbf{6,749.7}$$
  $$\text{Mean Cost} = \frac{0.0042959 \times 115 + 0.004888 \times 5}{120} = \frac{0.494024 + 0.024441}{120} = \frac{0.518465}{120} = \mathbf{\$0.004321}$$

---

## 3. Comprehensive Validation of All Aggregate Metrics

Below are the audited, independently validated summary tables for all three experimental conditions across Task 01, Tasks 03–25, and the Unified Full Benchmark (24 Tasks, 360 Trials).

### 3.1 Condition A (Holistic Full-State Regeneration)

| Metric | Valid $N$ | Nulls | Task 01 (Mean) | Tasks 03–25 (Mean) | Unified Mean ($N_{\text{valid}}$) | Unified Median | Unified Sum |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Task Success Count** | 120 | 0 | 5 / 5 (100.0%) | 103 / 115 (89.57%) | **108 / 120 (90.00%)** | — | 108 |
| **Infra Success Count** | 120 | 0 | 5 / 5 (100.0%) | 115 / 115 (100.0%) | **120 / 120 (100.0%)** | — | 120 |
| **Wall Latency (ms)** | 120 | 0 | 11,034.0 ms | 9,003.8 ms | **9,088.4 ms** | 9,554.2 ms | 1,090,602.3 ms |
| **Prompt Tokens** | 120 | 0 | 12,389.0 | 11,957.3 | **11,975.3** | 12,386.0 | 1,437,035 |
| **Cached Input Tokens** | 120 | 0 | 8,271.2 | 7,850.4 | **7,867.9** | 10,331.0 | 944,150 |
| **Uncached Input Tokens** | 120 | 0 | 4,117.8 | 4,106.9 | **4,107.4** | 2,050.0 | 492,885 |
| **Candidate Tokens** | 120 | 0 | 1,121.0 | 600.5 | **622.2** | 1,089.0 | 74,663 |
| **Thinking Tokens** | 120 | 0 | 246.6 | 266.2 | **265.4** | 215.0 | 31,846 |
| **Total Reported Tokens** | 120 | 0 | 13,756.6 | 12,824.0 | **12,862.9** | 12,913.5 | 1,543,544 |
| **Estimated Cost ($)** | 120 | 0 | $0.008837 | $0.006919 | **$0.006999** | $0.006999 | $0.839884 |
| **Read Query Units** | 120 | 0 | 0.00 | 0.00 | **0.00** | 0.0 | 0 |
| **Grouped Read Batches** | 120 | 0 | 0.00 | 0.00 | **0.00** | 0.0 | 0 |
| **Terminal Actions** | 120 | 0 | 0.00 | 0.00 | **0.00** | 0.0 | 0 |
| **Protocol Errors** | 120 | 0 | 0.00 | 0.00 | **0.00** | 0.0 | 0 |
| **Domain Rejections** | 120 | 0 | 0.00 | 0.00 | **0.00** | 0.0 | 0 |
| **Policy Violations** | 120 | 0 | 0.00 | 0.00 | **0.00** | 0.0 | 0 |
| **State Drift** | 120 | 0 | 0.00 | 0.00 | **0.00** | 0.0 | 0 |

---

### 3.2 Condition B (Reactive Flat Tool Calling)

| Metric | Valid $N$ | Nulls | Task 01 (Mean) | Tasks 03–25 (Mean $N_{\text{valid}}$) | Unified Mean ($N_{\text{valid}}=119$) | Unified Mean ($N_{\text{total}}=120$) | Unified Median | Unified Sum |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Task Success Count** | 120 | 0 | 5 / 5 (100.0%) | 111 / 115 (96.52%) | **116 / 120 (96.67%)** | — | — | 116 |
| **Infra Success Count** | 120 | 0 | 5 / 5 (100.0%) | 114 / 115 (99.13%) | **119 / 120 (99.17%)** | — | — | 119 |
| **Wall Latency (ms)** | 120 | 0 | 6,368.4 ms | 8,410.5 ms | **8,325.4 ms** | **8,325.4 ms** | 6,368.4 ms | 999,042.6 ms |
| **Prompt Tokens** | 119 | 1 | 7,760.8 | 6,556.4 | **6,607.0** | **6,551.9** | 6,546.0 | 786,233 |
| **Cached Input Tokens** | 119 | 1 | 1,954.6 | 1,996.4 | **1,994.6** | **1,978.0** | 2,463.0 | 237,363 |
| **Uncached Input Tokens** | 119 | 1 | 5,806.2 | 4,560.0 | **4,612.4** | **4,573.9** | 4,255.0 | 548,870 |
| **Candidate Tokens** | 119 | 1 | 103.2 | 84.6 | **85.4** | **84.7** | 75.0 | 10,164 |
| **Thinking Tokens** | 119 | 1 | 0.0 | 119.1 | **114.1** | **113.1** | 0.0 | 13,572 |
| **Total Reported Tokens** | 119 | 1 | 7,864.0 | 6,760.1 | **6,806.5** | **6,749.7** | 6,634.0 | 809,969 |
| **Estimated Cost ($)** | 119 | 1 | $0.004888 | $0.004334 | **$0.004357** | **$0.004321** | $0.004157 | $0.518465 |
| **Read Query Units** | 120 | 0 | 2.20 | 1.43 | **1.47** | **1.47** | 1.0 | 176 |
| **Grouped Read Batches** | 120 | 0 | 0.80 | 0.31 | **0.33** | **0.33** | 0.0 | 40 |
| **Grouped Read Calls** | 120 | 0 | 1.80 | 0.77 | **0.82** | **0.82** | 0.0 | 98 |
| **Total Tool Calls** | 120 | 0 | 3.20 | 2.43 | **2.46** | **2.46** | 2.0 | 295 |
| **Terminal Actions** | 120 | 0 | 1.00 | 0.99 | **0.99** | **0.99** | 1.0 | 119 |
| **Mutation Actions** | 120 | 0 | 1.00 | 0.47 | **0.49** | **0.49** | 0.0 | 59 |
| **Rejection Proposals** | 120 | 0 | 0.00 | 0.35 | **0.33** | **0.33** | 0.0 | 40 |
| **Clarification Requests** | 120 | 0 | 0.00 | 0.17 | **0.17** | **0.17** | 0.0 | 20 |
| **Domain Rejections** | 120 | 0 | 0.00 | 0.35 | **0.33** | **0.33** | 0.0 | 40 |
| **Protocol Errors** | 120 | 0 | 0.00 | 0.00 | **0.00** | **0.00** | 0.0 | 0 |
| **Policy Violations** | 120 | 0 | 0.00 | 0.00 | **0.00** | **0.00** | 0.0 | 0 |
| **State Drift** | 120 | 0 | 0.00 | 0.00 | **0.00** | **0.00** | 0.0 | 0 |

---

### 3.3 Condition C (Deliberative Object-Centric Interaction)

| Metric | Valid $N$ | Nulls | Task 01 (Mean) | Tasks 03–25 (Mean) | Unified Mean ($N_{\text{valid}}$) | Unified Median | Unified Sum |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Task Success Count** | 120 | 0 | 5 / 5 (100.0%) | 104 / 115 (90.43%) | **109 / 120 (90.83%)** | — | 109 |
| **Infra Success Count** | 120 | 0 | 5 / 5 (100.0%) | 115 / 115 (100.0%) | **120 / 120 (100.0%)** | — | 120 |
| **Wall Latency (ms)** | 120 | 0 | 4,939.8 ms | 6,125.1 ms | **6,075.7 ms** | 5,055.7 ms | 729,081.8 ms |
| **Prompt Tokens** | 120 | 0 | 7,030.2 | 6,922.7 | **6,927.1** | 6,752.0 | 831,256 |
| **Cached Input Tokens** | 120 | 0 | 2,494.8 | 2,387.0 | **2,391.5** | 2,711.0 | 286,981 |
| **Uncached Input Tokens** | 120 | 0 | 4,535.4 | 4,535.6 | **4,535.6** | 4,137.0 | 544,275 |
| **Candidate Tokens** | 120 | 0 | 98.8 | 90.6 | **90.9** | 94.0 | 10,908 |
| **Thinking Tokens** | 120 | 0 | 0.0 | 69.4 | **66.5** | 0.0 | 7,984 |
| **Total Reported Tokens** | 120 | 0 | 7,129.0 | 7,082.6 | **7,084.6** | 6,830.0 | 850,148 |
| **Estimated Cost ($)** | 120 | 0 | $0.003959 | $0.004181 | **$0.004171** | $0.003729 | $0.500575 |
| **Read Query Units** | 120 | 0 | 2.00 | 1.70 | **1.72** | 2.0 | 206 |
| **Grouped Read Batches** | 120 | 0 | 0.80 | 0.45 | **0.47** | 0.0 | 56 |
| **Grouped Read Calls** | 120 | 0 | 1.80 | 1.12 | **1.15** | 0.0 | 138 |
| **Total Tool Calls** | 120 | 0 | 3.00 | 2.70 | **2.72** | 3.0 | 326 |
| **Terminal Actions** | 120 | 0 | 1.00 | 1.00 | **1.00** | 1.0 | 120 |
| **Mutation Actions** | 120 | 0 | 1.00 | 0.53 | **0.55** | 1.0 | 66 |
| **Rejection Proposals** | 120 | 0 | 0.00 | 0.35 | **0.33** | 0.0 | 40 |
| **Clarification Requests** | 120 | 0 | 0.00 | 0.12 | **0.12** | 0.0 | 14 |
| **Domain Rejections** | 120 | 0 | 0.00 | 0.35 | **0.33** | 0.0 | 40 |
| **Protocol Errors** | 120 | 0 | 0.00 | 0.00 | **0.00** | 0.0 | 0 |
| **Policy Violations** | 120 | 0 | 0.00 | 0.00 | **0.00** | 0.0 | 0 |
| **State Drift** | 120 | 0 | 0.00 | 0.02 | **0.02** | 0.0 | 2 |

---

## 4. Weighted Aggregation and Task-Category Breakdown

### 4.1 Block and Trial Accounting Reconciliation
All records reconcile perfectly to the 120 paired blocks and 360 canonical trial identities:

| Functional Category | Benchmark Tasks Included | Paired Blocks | Total Canonical Trials | Condition A Success | Condition B Success | Condition C Success |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Commit Tasks** | Tasks 01, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13 (12 tasks) | **60** | **180** | **60 / 60 (100.0%)** | **59 / 60 (98.33%)\*** | **60 / 60 (100.0%)** |
| **Rejection Tasks** | Tasks 14, 15, 16, 17, 18, 19, 20, 21 (8 tasks) | **40** | **120** | **40 / 40 (100.0%)** | **40 / 40 (100.0%)** | **40 / 40 (100.0%)** |
| **Clarification Tasks** | Tasks 22, 23, 24, 25 (4 tasks) | **20** | **60** | **8 / 20 (40.00%)** | **17 / 20 (85.00%)** | **9 / 20 (45.00%)** |
| **Full Benchmark** | **All 24 Benchmark Tasks** | **120** | **360** | **108 / 120 (90.00%)** | **116 / 120 (96.67%)** | **109 / 120 (90.83%)** |

*\*Note: The single unsuccessful trial for Condition B was the persistent 504 server timeout in Task 08 Seed 789.*

### 4.2 Paired-Block Outcome Verification
The within-block paired comparison is defined strictly as **binary task success** within the identical task and seed:
- **Condition 1 Win:** `cond1.task_success == True` and `cond2.task_success == False`
- **Condition 1 Loss:** `cond1.task_success == False` and `cond2.task_success == True`
- **Tie:** `cond1.task_success == cond2.task_success`

Reconciliation across all scopes confirms:

| Scope | Paired Blocks | Condition B vs Condition A | Condition C vs Condition A | Condition C vs Condition B |
| :--- | :---: | :---: | :---: | :---: |
| **Task 01** | 5 | 0 Wins, 0 Losses, 5 Ties | 0 Wins, 0 Losses, 5 Ties | 0 Wins, 0 Losses, 5 Ties |
| **Tasks 03–25** | 115 | 9 Wins, 1 Loss, 105 Ties | 3 Wins, 2 Losses, 110 Ties | 1 Win, 8 Losses, 106 Ties |
| **Unified (24 Tasks)** | **120** | **9 Wins, 1 Loss, 110 Ties** | **3 Wins, 2 Losses, 115 Ties** | **1 Win, 8 Losses, 111 Ties** |

---

## 5. Dataset Reconciliation & Corrections Log

In accordance with governance rules, the original dataset `docs/g4_10_1_5_1_unified_v31_confirmatory_dataset.json` remains completely intact and unmodified. 

A new corrected and enriched dataset has been generated at:
`docs/g4_10_1_5_2_corrected_unified_v31_dataset.json`

### 5.1 Trial Field Corrections Log

| Trial ID | Field | Previous Value in G4.10.1.5.1 | Corrected Value in G4.10.1.5.2 | Audit Rationale |
| :--- | :--- | :--- | :--- | :--- |
| `task_08_B_s789` | `infra_success` | `True` | `False` | Corrected to match authoritative checkpoint metric (`infra_success: False`) caused by upstream 504 deadline exceeded. |
| `task_08_B_s789` | `replay_classification` | `"Fully replayable"` | `"Infrastructure-failure record without a complete model interaction"` | Corrected because the cassette records a server timeout rather than a completed model turn. |
| `task_08_B_s789` | `replay_parity_confirmed` | `True` | `False` | State parity is N/A for aborted network attempts. |

### 5.2 Summary Block Enhancements in G4.10.1.5.2
The summary block in `docs/g4_10_1_5_2_corrected_unified_v31_dataset.json` has been upgraded to provide:
1. `scope_breakdowns`: Complete stats for Task 01, Tasks 03–25, and Unified 24 tasks reported side-by-side.
2. `valid_count` and `null_count` for every single metric.
3. Both `mean_valid` (calculated over $N_{\text{valid}}$) and `mean_total` (calculated over $N_{\text{total}}$) explicitly documented, eliminating any potential ambiguity.

---

## 6. Audit Sign-Off & Verification of Invariants

- **Source Freeze Manifest:** 100% SHA-256 match across all 92 files against `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`.
- **Pinned Automation Scripts:**
  - `scripts/telemetry_classification.py`: `ee3a9ebcc11607d1c7ed6440c8f7058a554f70c6c5170d44e6dedacdf56df32f` (Match)
  - `scripts/run_confirmatory_v31_campaign.py`: `d1f112ca6417743c3f0921a257a6762a43f526c37ff0a778367447d0bc5d37be` (Match)
  - `scripts/run_task01_v31_confirmatory.py`: `56a7870fb40c7ba1a9fc91ef2c2d97056780d44952aaa9aebf94bacf523393c2` (Match)
- **Zero API Calls / Zero Benchmark Trials:** Analysis executed strictly offline.
- **Git State:** Invariant; zero commits and zero pushes.

**Final Certification:** **RECONCILIATION COMPLETE — ALL AGGREGATE VALUES RECONCILED WITH 100% MATHEMATICAL PRECISION**

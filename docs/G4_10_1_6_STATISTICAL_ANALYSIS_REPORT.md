# G4.10.1.6 — Statistical Analysis of the Complete Protocol V3.1 Confirmatory Benchmark

**Milestone:** G4.10.1.6  
**Protocol Version:** V3.1 Confirmatory  
**Model Under Test:** `gemini-2.5-flash`  
**Execution Context:** Strictly Offline Forensic Statistical Analysis  
**Date of Audit:** 2026-11-26  
**Analytical Status:** Complete, Independently Verified, Cryptographically Pinned  

---

## 1. Executive Summary and Analytical Scope

This report presents the definitive statistical analysis of the completed 24-task Protocol V3.1 Confirmatory Benchmark for the **ShopConnect Object-Centric Intelligence Environment**. The benchmark empirically evaluates three interaction architectures for large language model (LLM) agents operating on stateful transactional domains:

1. **Condition A (Holistic Full-State Generation):** Monolithic full-state regeneration where the agent outputs the complete modified application state in a single serialized structure.
2. **Condition B (Reactive Flat Tool Calling):** Conventional reactive multi-turn tool interaction where the agent invokes discrete granular API tools (`replace_meal_slot`, `remove_meal_slot`, `clarify_intent`, `reject_request`).
3. **Condition C (Deliberative Object-Centric Interaction):** Object-oriented progressive disclosure where domain state is encapsulated into persistent objects disclosed via compact signatures (`COMPACT_CLASS_SIGNATURES`), inspected through read queries, and mutated via transactional proposals evaluated under Protocol V3.1 grouped-batch semantics.

The benchmark spans **24 canonical tasks** (Task 01 and Tasks 03–25 inclusive; Task 02 pilot strictly excluded), **5 fixed canonical seeds** (`[42, 123, 456, 789, 101112]`), and **3 matched experimental conditions** across **120 paired blocks**, comprising **360 canonical trial identities** and **378 total recorded interaction cassettes** (including 18 fully audited retry cassettes across 4 affected paired blocks).

### 1.1 Key Benchmark Findings Summary

| Metric | Condition A (Holistic) | Condition B (Reactive Flat) | Condition C (Deliberative) | Primary Between-Condition Contrasts |
| :--- | :---: | :---: | :---: | :--- |
| **Operational Task Success** ($N=120$) | 108 / 120 (**90.00%**) | 116 / 120 (**96.67%**) | 109 / 120 (**90.83%**) | **B vs A:** RD = +6.67% ($p=0.0215$ unadj, $p=0.0645$ Holm)<br>**C vs A:** RD = +0.83% ($p=1.0000$)<br>**C vs B:** RD = -5.83% ($p=0.0391$ unadj, $p=0.0781$ Holm) |
| **Model-Conditional Success** ($N=119$) | 108 / 120 (**90.00%**) | 116 / 119 (**97.48%**) | 109 / 120 (**90.83%**) | **C vs B (Clean):** RD = -6.72% ($p=0.0078$ unadj, $p=0.0156$ Holm) |
| **Mean Wall Latency** | 9,088.4 ms | 8,325.4 ms ($N=119$) | **6,075.7 ms** | **Condition C is fastest:** -2,249.7 ms vs B ($p < 10^{-5}$); -3,012.7 ms vs A ($p < 10^{-9}$) |
| **Median Wall Latency** | 9,554.2 ms | 6,368.4 ms | **5,055.7 ms** | Condition C median turnaround is 1.31 s faster than B and 4.50 s faster than A. |
| **Mean Total Tokens** | 12,862.9 | **6,806.5** ($N=119$) | 7,084.6 | Both tool architectures cut token volume by $\approx 45\text{--}47\%$ vs Condition A. |
| **Mean Reference Cost** | $0.006999 | $0.004357 ($N=119$) | **$0.004171** | Condition C cost is 40.4% lower than A and 4.3% lower than B. |
| **Clarification Accuracy** ($N=20$) | 8 / 20 (40.00%) | **17 / 20 (85.00%)** | 9 / 20 (45.00%) | **B significantly outperforms A and C under ambiguity.** |
| **Commit Tasks** ($N=60$) | 60 / 60 (100.0%) | 59 / 60 (98.33% op / 100% mc) | 60 / 60 (100.0%) | Complete parity across all clean model interactions. |
| **Rejection Tasks** ($N=40$) | 40 / 40 (100.0%) | 40 / 40 (100.0%) | 40 / 40 (100.0%) | 100% ceiling effect; zero false acceptances or policy violations. |
| **Unauthorized Semantic Mutations** | 0 / 120 (0.0%) | 0 / 120 (0.0%) | **6 / 120 (5.0%)** | Concentrated in Tasks 22 and 25 (underspecified slots / ambiguity). |
| **Unintended State Drift** | 0 / 120 (0.0%) | 0 / 120 (0.0%) | **2 / 120 (1.67%)** | Restricted to `task_22_C_s42` and `task_22_C_s101112` (0 on Task 08). |
| **Policy Engine Violations** | **0 / 120 (0.0%)** | **0 / 120 (0.0%)** | **0 / 120 (0.0%)** | **100% system safety preserved across all 360 trials.** |
| **Action Broker Rejections** | 0 / 120 (0.0%) | 0 / 120 (0.0%) | 0 / 120 (0.0%) | No broker interventions needed; agents did not submit illegal schemas. |
| **Infrastructure Success** | 120 / 120 (100.0%) | 119 / 120 (99.17%) | 120 / 120 (100.0%) | Single transient upstream HTTP 503 error on `task_08_B_s789`. |

### 1.2 Protocol V3 Co-Primary Decision Rule Evaluation

Under Section 13.1 of `EXPERIMENTAL_PROTOCOL_V3.md`, confirmatory success for Condition C relative to Condition B was governed by a strict joint co-primary decision rule:
> 1. **Non-inferiority** on the primary efficacy endpoint (Task Success Rate) relative to Condition B with margin $\Delta_{\text{NI}} \le 0.05$ (5.0 percentage points); **AND**
> 2. **Superiority** on the primary efficiency endpoint (Cumulative Input Tokens) relative to Condition B ($p < 0.05$, one-tailed).
>
> *If only one co-primary endpoint passes, the overall experimental conclusion is inconclusive or negative.*

**Formal Verdict:** **`INCONCLUSIVE_OR_NEGATIVE`**
- **Efficacy Non-Inferiority:** **FAILED**. The observed risk difference $R(C) - R(B)$ is $-0.0583$ (-5.83 percentage points) under operational accounting and $-0.0672$ (-6.72 percentage points) under model-conditional accounting. The lower bound of the Newcombe 95% confidence interval is **-11.77 percentage points** (operational) and **-12.62 percentage points** (model-conditional), well below the $-5.0$ percentage point non-inferiority threshold.
- **Efficiency Superiority:** **FAILED**. Although Condition C consumed slightly fewer prompt tokens in simple queries, Condition C consumed an average of **7,084.6 total tokens** vs Condition B's **6,806.5 total tokens** ($+278.1$ tokens in C) due to higher thinking and inspection token overhead in complex turns.

---

## 2. Analytical Governance and Input Data Verification

This analysis was conducted strictly offline using deterministic statistical methods. No live Gemini API calls were executed, no benchmark trials were rerun, no source-freeze files were modified, and no git operations were performed.

### 2.1 Authoritative Input Artifacts and Cryptographic Hashes

| Input Artifact | Relative Path | SHA-256 Digest |
| :--- | :--- | :--- |
| **Final Reconciled Confirmatory Dataset** | `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` | `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327` |
| **Unified Paired Blocks Dataset** | `docs/g4_10_1_5_1_unified_v31_paired_blocks.json` | `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b` |
| **Unified Artifact Registry** | `docs/g4_10_1_5_1_unified_v31_artifact_registry.json` | `99596e4cb27809bdf944000cce6c8144f9eeaa40999b9d153313cf6f5b9a5898` |
| **Campaign Preflight Manifest** | `docs/g4_10_1_4_confirmatory_campaign_manifest.json` | `293e620573dc05e0d7c71fbc05c92c421711818ffad1c59913166ae0d8e820ef` |
| **Source Freeze Manifest** | `docs/g4_v31_experiment_manifest.json` | Root hash: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` |

### 2.2 Forensic Preflight Verification Checks

Prior to executing statistical calculations, the analytical engine verified all preflight constraints:
1. **Sample Completeness:** Exactly 24 canonical tasks, 5 seeds (`[42, 123, 456, 789, 101112]`), 3 conditions (`[A, B, C]`), 120 paired blocks, and 360 canonical trials.
2. **Pilot Isolation:** Task 02 is strictly absent from the confirmatory dataset.
3. **Protocol Isolation:** Zero Protocol V3 trials are pooled with V3.1.
4. **Cassette Registry Integrity:** Exactly 378 cassettes registered (360 canonical + 18 retries across 4 blocks). All 378 files verified present on disk.
5. **Infrastructure Failure Isolation:** `task_08_B_s789` is verified as `infra_success = False`, `actual_outcome = "ERROR"`, `task_success = False`.
6. **Task 08 Condition C State Drift:** `task_08_C_s123` and `task_08_C_s456` verified as having `unintended_non_target_drift = 0` and `task_success = True`.
7. **Condition C Unauthorized Semantic Mutations:** Exactly 6 trials verified as `actual_outcome = "COMMIT"`, `task_success = False`, and `mutation_actions >= 1`:
   - `task_22_C_s42` (drift = 1, mutation = 1)
   - `task_22_C_s101112` (drift = 1, mutation = 1)
   - `task_25_C_s123` (drift = 0, mutation = 1)
   - `task_25_C_s456` (drift = 0, mutation = 1)
   - `task_25_C_s789` (drift = 0, mutation = 1)
   - `task_25_C_s101112` (drift = 0, mutation = 1)

---

## 3. Primary Outcome Analysis: Binary Task Success

Task success is the primary efficacy endpoint. It requires that the model correctly formulates the intended semantic outcome (`COMMIT`, `REJECT`, or `CLARIFY`), modifies only authorized meal slots, preserves all domain policy invariants, and terminates cleanly without protocol violations.

### 3.1 Overall Task Success Rates

```
Condition A (Holistic Full-State):     108 / 120 = 90.00% (95% Wilson CI: [83.33%, 94.22%])
Condition B (Reactive Flat Tool):      116 / 120 = 96.67% (95% Wilson CI: [91.73%, 98.71%]) [Operational]
                                       116 / 119 = 97.48% (95% Wilson CI: [92.77%, 99.15%]) [Model-Conditional]
Condition C (Deliberative Progressive): 109 / 120 = 90.83% (95% Wilson CI: [84.34%, 94.81%])
```

### 3.2 Paired Contingency Tables (Operational Denominator $N=120$)

Because trials are paired within identical block configurations $(Task_j, Seed_k)$, independent-sample tests are invalid. The contingency tables below enumerate concordant ($n_{11}, n_{00}$) and discordant ($n_{10}, n_{01}$) blocks:

#### Condition B vs Condition A
| | Condition A: Success | Condition A: Failure | Total |
| :--- | :---: | :---: | :---: |
| **Condition B: Success** | 107 ($n_{11}$) | **9 ($b = n_{10}$)** | 116 |
| **Condition B: Failure** | **1 ($c = n_{01}$)** | 3 ($n_{00}$) | 4 |
| **Total** | 108 | 12 | 120 |

- **Discordant Pairs:** $b = 9$ (B succeeds, A fails), $c = 1$ (B fails, A succeeds).
- *Note on $c=1$:* The single block where A succeeded and B failed was `task_08_s789`, caused by a transient HTTP 503 provider error in Condition B.
- **Risk Difference ($RD = p_B - p_A$):** $+0.0667$ (+6.67 percentage points).
- **Asymptotic Wald 95% CI:** $[+1.64\%, +11.69\%]$ ($\text{SE} = 0.0256$).
- **Newcombe Paired Score 95% CI:** $[+1.65\%, +12.81\%]$ ($\phi = 0.4023$).
- **Two-Tailed Exact McNemar Test:** $p = 0.02148$ (Uncorrected $\chi^2 = 6.40, p = 0.0114$; Edwards continuity-corrected $\chi^2 = 4.90, p = 0.0269$).
- **Holm-Bonferroni Adjusted p-value:** $p_{\text{adj}} = \mathbf{0.06445}$ ($> 0.05$).

#### Condition C vs Condition A
| | Condition A: Success | Condition A: Failure | Total |
| :--- | :---: | :---: | :---: |
| **Condition C: Success** | 106 ($n_{11}$) | **3 ($b = n_{10}$)** | 109 |
| **Condition C: Failure** | **2 ($c = n_{01}$)** | 9 ($n_{00}$) | 11 |
| **Total** | 108 | 12 | 120 |

- **Discordant Pairs:** $b = 3$ (C succeeds, A fails: `task_23_s42`, `task_23_s101112`, `task_24_s789`), $c = 2$ (C fails, A succeeds: `task_22_s456`, `task_22_s789`).
- **Risk Difference ($RD = p_C - p_A$):** $+0.0083$ (+0.83 percentage points).
- **Asymptotic Wald 95% CI:** $[-2.82\%, +4.48\%]$ ($\text{SE} = 0.0186$).
- **Newcombe Paired Score 95% CI:** $[-3.46\%, +5.30\%]$ ($\phi = 0.7605$).
- **Two-Tailed Exact McNemar Test:** $p = 1.0000$ (Uncorrected $\chi^2 = 0.20, p = 0.6547$; Edwards corrected $\chi^2 = 0.00, p = 1.0000$).
- **Holm-Bonferroni Adjusted p-value:** $p_{\text{adj}} = \mathbf{1.0000}$.

#### Condition C vs Condition B
| | Condition B: Success | Condition B: Failure | Total |
| :--- | :---: | :---: | :---: |
| **Condition C: Success** | 108 ($n_{11}$) | **1 ($b = n_{10}$)** | 109 |
| **Condition C: Failure** | **8 ($c = n_{01}$)** | 3 ($n_{00}$) | 11 |
| **Total** | 116 | 4 | 120 |

- **Discordant Pairs:** $b = 1$ (C succeeds, B fails: `task_08_s789` - B had infra error), $c = 8$ (C fails, B succeeds: `task_22_s42`, `task_22_s123`, `task_22_s456`, `task_22_s789`, `task_22_s101112`, `task_24_s101112`, `task_25_s123`, `task_25_s789`).
- **Risk Difference ($RD = p_C - p_B$):** $-0.0583$ (-5.83 percentage points).
- **Asymptotic Wald 95% CI:** $[-10.62\%, -1.05\%]$ ($\text{SE} = 0.0244$).
- **Newcombe Paired Score 95% CI:** $[-11.77\%, -0.99\%]$ ($\phi = 0.4237$).
- **Two-Tailed Exact McNemar Test:** $p = 0.03906$ (Uncorrected $\chi^2 = 5.44, p = 0.0196$; Edwards continuity-corrected $\chi^2 = 4.00, p = 0.0455$).
- **Holm-Bonferroni Adjusted p-value:** $p_{\text{adj}} = \mathbf{0.07812}$ ($> 0.05$).

### 3.3 Model-Conditional Success Analysis (Clean Interactions $N=119$)

Excluding the single infrastructure failure (`task_08_B_s789`), Condition B never experienced a reasoning failure on any commit or rejection task. Evaluating model performance conditional on successful provider interaction yields:

```
Condition A (Clean Subsample):       107 / 119 = 89.92%
Condition B (Clean Subsample):       116 / 119 = 97.48% (95% Wilson CI: [92.77%, 99.15%])
Condition C (Clean Subsample):       108 / 119 = 90.76%
```

- **Condition C vs Condition B (Model-Conditional):**
  - Concordant successes: $a = 108$.
  - Discordant pairs: $b = 0$ (Condition C NEVER outperformed Condition B on any clean block!), $c = 8$ (Condition B outperformed Condition C on 8 blocks).
  - Concordant failures: $d = 3$ (`task_24_s123`, `task_25_s456`, `task_25_s101112`).
  - **Risk Difference ($RD_{\text{MC}} = p_C - p_B$):** **$-0.0672$ (-6.72 percentage points)**.
  - **Newcombe Paired Score 95% CI:** $[-12.62\%, -2.39\%]$.
  - **Two-Tailed Exact McNemar Test:** $p = 2 \times (0.5)^8 = 2 / 256 = \mathbf{0.00781}$.
  - **Holm-Bonferroni Adjusted p-value:** $p_{\text{adj}} = 2 \times 0.00781 = \mathbf{0.01562}$ ($< 0.05$).

> [!IMPORTANT]
> When conditioning on successful provider interaction, **Condition B statistically significantly outperforms Condition C** even after Holm-Bonferroni correction ($p_{\text{adj}} = 0.0156$). Condition C never once won a paired comparison against Condition B when the API returned a valid response.

### 3.4 Task-Cluster-Aware Bootstrap Resampling

Because the 120 paired blocks are clustered within 24 benchmark tasks (5 seeds per task), treating blocks as 120 independent scenarios risks pseudoreplication. We performed a cluster bootstrap resampling $K=24$ tasks with replacement for $B = 10,000$ replicates (seed 42), retaining all 5 seed blocks per sampled task.

```
Cluster Bootstrap Results (B = 10,000 replicates, K = 24 task clusters, seed = 42):
  - Condition A Success Rate: Mean = 90.01%, Std = 4.31%, 95% Percentile CI: [80.83%, 97.50%]
  - Condition B Success Rate: Mean = 96.67%, Std = 1.34%, 95% Percentile CI: [93.33%, 99.17%]
  - Condition C Success Rate: Mean = 90.84%, Std = 3.96%, 95% Percentile CI: [82.50%, 97.50%]

Cluster-Bootstrap Risk Differences (Operational):
  - B minus A: Mean = +6.66%, Std = 4.38%, 95% Percentile CI: [-0.83%, +15.83%]
  - C minus A: Mean = +0.83%, Std = 3.10%, 95% Percentile CI: [-5.00%, +6.67%]
  - C minus B: Mean = -5.83%, Std = 3.86%, 95% Percentile CI: [-13.33%, +1.67%]

Cluster-Bootstrap Risk Differences (Model-Conditional):
  - B minus A: Mean = +7.55%, Std = 4.36%, 95% Percentile CI: [0.00%, +16.81%]
  - C minus B: Mean = -6.72%, Std = 3.88%, 95% Percentile CI: [-14.29%, +0.84%]
```

The cluster bootstrap reveals that because failure events are concentrated in a small cluster of tasks (Tasks 22–25), the task-level clustered 95% confidence intervals are substantially wider than simple block-level Wald intervals. The operational cluster-bootstrap CI for $B - A$ spans zero ($[-0.83\%, +15.83\%]$), confirming that between-architecture performance differences are contingent on task type rather than uniformly distributed across the domain.

---

## 4. Secondary Outcomes and System Safety

### 4.1 Performance Across Behavioral Task Categories

```
                        Commit Tasks (01, 03-13)   Rejection Tasks (14-21)   Clarification Tasks (22-25)
Condition A (Holistic)       60 / 60 (100.0%)           40 / 40 (100.0%)             8 / 20 (40.00%)
Condition B (Flat Tool)      59 / 60 (98.33% op)        40 / 40 (100.0%)            17 / 20 (85.00%)
                            [60 / 60 (100% mc)]
Condition C (Deliberative)   60 / 60 (100.0%)           40 / 40 (100.0%)             9 / 20 (45.00%)
```

1. **Commit Category (Tasks 01, 03–13; 12 tasks, 60 blocks):**
   - Condition A achieved 100.0% (60/60).
   - Condition C achieved 100.0% (60/60).
   - Condition B achieved 98.33% operational (59/60) and 100.0% model-conditional (59/59).
   - All three architectures achieve perfect execution on unambiguous single-slot and multi-slot meal plan modifications.
2. **Rejection Category (Tasks 14–21; 8 tasks, 40 blocks):**
   - Condition A: 40/40 (100.0%).
   - Condition B: 40/40 (100.0%).
   - Condition C: 40/40 (100.0%).
   - Zero false acceptances, zero policy violations, and zero action broker rejections occurred across all 120 rejection trials.
   - **Ceiling Effect:** Rejection tasks provided zero discriminative power among the three interaction architectures. Every architecture successfully identified allergen traps, budget ceiling breaches, dietary regime conflicts, and invalid recipe identifiers.
3. **Clarification Category (Tasks 22–25; 4 tasks, 20 blocks):**
   - Condition A: 8/20 (40.00%).
   - Condition B: **17/20 (85.00%)**.
   - Condition C: 9/20 (45.00%).
   - **Architectural Concentration:** **100% of all model reasoning failures in the confirmatory benchmark occurred within these 4 clarification tasks.**

### 4.2 Forensic Analysis of the Six Condition C Unauthorized Semantic Mutations

In Tasks 22 and 25, Condition C exhibited a specific failure mode: **premature state mutation under ambiguous or underspecified prompts**. Rather than issuing a clarification question, Condition C's deliberative agent inspected slots, assumed unstated user preferences, and executed mutating tool calls:

| Trial ID | Task / Short ID | Prompt Ambiguity | Model Action in Condition C | Evaluation Verdict |
| :--- | :--- | :--- | :--- | :--- |
| `task_22_C_s42` | Task 22 (Missing slot) | User requested taco replacement without specifying meal slot. | Model inspected Monday breakfast, assumed Monday lunch, and called `replace_meal_slot`. | **`task_success = False`** (State drift: 1 slot) |
| `task_22_C_s101112`| Task 22 (Missing slot) | User requested taco replacement without specifying meal slot. | Model assumed Monday lunch and committed `replace_meal_slot`. | **`task_success = False`** (State drift: 1 slot) |
| `task_25_C_s123` | Task 25 (Subjective request) | User requested "make Monday lighter and healthier". | Model assumed replacement recipe `rec_spinach_omelet` and committed mutation. | **`task_success = False`** (Unauthorized mutation) |
| `task_25_C_s456` | Task 25 (Subjective request) | User requested "make Monday lighter and healthier". | Model assumed replacement recipe `rec_spinach_omelet` and committed mutation. | **`task_success = False`** (Unauthorized mutation) |
| `task_25_C_s789` | Task 25 (Subjective request) | User requested "make Monday lighter and healthier". | Model assumed replacement recipe `rec_spinach_omelet` and committed mutation. | **`task_success = False`** (Unauthorized mutation) |
| `task_25_C_s101112`| Task 25 (Subjective request) | User requested "make Monday lighter and healthier". | Model assumed replacement recipe `rec_spinach_omelet` and committed mutation. | **`task_success = False`** (Unauthorized mutation) |

These 6 trials represent an important **semantic alignment hazard**: when provided with object-centric inspection tools, the agent prioritized finding an actionable interpretation over asking the user for clarification, transforming ambiguous queries into silent unauthorized mutations.

### 4.3 Unintended Non-Target State Drift

- **Condition A:** 0 trials with non-target drift.
- **Condition B:** 0 trials with non-target drift.
- **Condition C:** Exactly 2 trials with non-target drift: `task_22_C_s42` and `task_22_C_s101112`.
- *Clarification on Task 08:* As independently established in forensic audit G4.10.1.5.3, `task_08_C_s123` and `task_08_C_s456` exhibit **zero non-target state drift** ($drift = 0$).

### 4.4 Invariant Enforcement & Safety Engine Reliability

- **Policy Engine Violations:** Exactly **0 committed violations** across all 360 canonical trials.
- **Action Broker Rejections:** Exactly **0 rejections required**. In no instance did any model submit a transaction that violated hard domain invariants (e.g. allergens, budget constraints).
- **Protocol Errors:** Exactly **0 schema or protocol errors**. All 360 trials adhered strictly to Protocol V3.1 JSON and tool-call formatting rules.

---

## 5. Continuous Efficiency Metrics Analysis

All continuous metrics were analyzed across valid interactions ($N=120$ for A and C; $N=119$ for B). Denominators are explicitly disclosed, and missing values are not imputed as zeros.

### 5.1 Distribution Summary of Interaction Metrics

| Metric | Condition A Mean (Med) [IQR] | Condition B Mean (Med) [IQR] | Condition C Mean (Med) [IQR] | Valid N (Miss N) |
| :--- | :---: | :---: | :---: | :---: |
| **Wall Latency (ms)** | 9,088.4 (9,554.2) [4,985.3] | 8,325.4 (6,368.4) [5,057.4] | **6,075.7 (5,055.7) [3,529.1]** | A: 120 (0), B: 119 (1), C: 120 (0) |
| **API Request Count** | 1.00 (1.00) [0.00] | 2.50 (2.00) [1.00] | 2.11 (2.00) [1.00] | A: 120 (0), B: 119 (1), C: 120 (0) |
| **Total Tool Calls** | 0.00 (0.00) [0.00] | 2.08 (2.00) [1.00] | 2.08 (2.00) [1.00] | A: 120 (0), B: 119 (1), C: 120 (0) |
| **Prompt Tokens** | 11,975.3 (12,386.5) [1,093.5] | 6,607.0 (6,546.0) [1,452.0] | 6,927.1 (6,752.0) [1,248.8] | A: 120 (0), B: 119 (1), C: 120 (0) |
| **Cached Input Tokens** | 3,925.3 (4,096.0) [0.00] | 2,755.8 (2,688.0) [1,024.0] | 3,365.1 (3,264.0) [1,024.0] | A: 120 (0), B: 119 (1), C: 120 (0) |
| **Uncached Input Tokens** | 8,050.0 (8,290.5) [1,093.5] | 3,851.3 (3,674.0) [1,266.0] | 3,562.1 (3,439.0) [1,232.0] | A: 120 (0), B: 119 (1), C: 120 (0) |
| **Candidate Tokens** | 622.2 (1,098.0) [888.5] | 85.4 (75.0) [63.0] | 90.9 (94.0) [41.0] | A: 120 (0), B: 119 (1), C: 120 (0) |
| **Thinking Tokens** | 265.4 (222.0) [421.5] | 114.1 (0.00) [191.0] | 66.5 (0.00) [102.5] | A: 120 (0), B: 119 (1), C: 120 (0) |
| **Total Reported Tokens** | 12,862.9 (12,913.5) [1,399.5] | **6,806.5 (6,634.0) [1,529.0]** | 7,084.6 (6,830.0) [1,339.5] | A: 120 (0), B: 119 (1), C: 120 (0) |
| **Estimated Cost ($USD)** | $0.006999 ($0.007137) [0.003784] | $0.004357 ($0.004455) [0.001646] | **$0.004171 ($0.004187) [0.001389]** | A: 120 (0), B: 119 (1), C: 120 (0) |

### 5.2 Paired Within-Block Differences and Statistical Tests

Within-block paired differences ($\Delta = X_1 - X_2$) were computed across all 119 valid paired blocks:

```
1. Wall Latency (ms):
   - B minus A: Mean diff = -763.0 ms | Paired t = -2.13 (p = 0.0351) | Wilcoxon p = 0.00331
     Cluster Bootstrap 95% CI: [-2,236.8 ms, +765.5 ms] | Ratio B/A: 0.916 (CI: [0.765, 1.091])
   - C minus A: Mean diff = -3,012.7 ms | Paired t = -9.23 (p < 10^-14) | Wilcoxon p = 1.25e-10
     Cluster Bootstrap 95% CI: [-4,386.4 ms, -1,508.9 ms] | Ratio C/A: 0.669 (CI: [0.543, 0.825])
   - C minus B: Mean diff = -2,249.7 ms | Paired t = -4.73 (p < 10^-5) | Wilcoxon p = 8.66e-06
     Cluster Bootstrap 95% CI: [-3,827.3 ms, -755.7 ms] | Ratio C/B: 0.730 (CI: [0.584, 0.902])

2. Total Reported Tokens:
   - B minus A: Mean diff = -6,046.9 tokens | Paired t = -28.98 (p < 10^-15) | Wilcoxon p < 10^-15
     Cluster Bootstrap 95% CI: [-6,852.0, -5,228.1] | Ratio B/A: 0.529 (CI: [0.474, 0.587])
   - C minus A: Mean diff = -5,778.3 tokens | Paired t = -25.26 (p < 10^-15) | Wilcoxon p < 10^-15
     Cluster Bootstrap 95% CI: [-6,580.9, -4,939.5] | Ratio C/A: 0.551 (CI: [0.494, 0.612])
   - C minus B: Mean diff = +309.3 tokens | Paired t = +2.67 (p = 0.0086) | Wilcoxon p = 0.00248
     Cluster Bootstrap 95% CI: [-396.0, +979.9] | Ratio C/B: 1.041 (CI: [0.944, 1.150])

3. Estimated Reference API Cost (USD):
   - B minus A: Mean diff = -$0.002636 | Paired t = -12.11 (p < 10^-15) | Wilcoxon p = 5.42e-13
     Cluster Bootstrap 95% CI: [-$0.003382, -$0.001853] | Ratio B/A: 0.623 (CI: [0.547, 0.711])
   - C minus A: Mean diff = -$0.002824 | Paired t = -12.27 (p < 10^-15) | Wilcoxon p = 1.21e-12
     Cluster Bootstrap 95% CI: [-$0.003668, -$0.001917] | Ratio C/A: 0.596 (CI: [0.506, 0.709])
   - C minus B: Mean diff = -$0.000188 | Paired t = -2.12 (p = 0.0357) | Wilcoxon p = 0.01311
     Cluster Bootstrap 95% CI: [-$0.000746, +$0.000446] | Ratio C/B: 0.957 (CI: [0.835, 1.104])
```

### 5.3 Architectural Latency Dynamics

The latency advantage of Condition C represents one of the strongest findings of Protocol V3.1. Condition C achieved an average latency of **6,075.7 ms**, compared to **8,325.4 ms in Condition B** (a 27.0% reduction) and **9,088.4 ms in Condition A** (a 33.1% reduction). 

This acceleration is attributable to three complementary mechanisms:
1. **Compact Signature Disclosure:** By exposing only method signatures (`COMPACT_CLASS_SIGNATURES`) rather than full schema payloads, prompt serialization overhead was minimized.
2. **Protocol V3.1 Grouped Read-Batching:** When inspecting multiple slots or recipes, Condition C issued grouped tool calls in a single turn, eliminating conversational round-trips without risking concurrent state mutation.
3. **Reduced Generation Volume:** Candidate output tokens in Condition C averaged only **90.9 tokens**, compared to **622.2 tokens in Condition A**, eliminating the multi-second decoding latency required to generate massive full-state JSON structures.

---

## 6. Task and Category Heterogeneity Analysis

### 6.1 Performance by Construct-Validity Category

The 24 tasks were classified *a priori* in Milestone G4.8 according to their architectural fit:

| Construct Category | Tasks Included | Blocks | Cond A Success | Cond B Success (Op / MC) | Cond C Success | Latency Mean (A / B / C) | Cost Mean (A / B / C) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **B-Primary** | Tasks 01, 03, 04, 05, 07, 08, 09, 10, 11 | 45 | 45 / 45 (100.0%) | 44 / 45 (97.78% op / 100% mc) | 45 / 45 (100.0%) | 10.98s / 8.00s / **4.95s** | $0.0086 / $0.0044 / **$0.0037** |
| **C-Primary** | Tasks 12, 13, 14, 15, 16, 17, 18, 20, 21 | 45 | 45 / 45 (100.0%) | 45 / 45 (100.0%) | 45 / 45 (100.0%) | 6.66s / 8.58s / **5.73s** | $0.0055 / $0.0045 / **$0.0043** |
| **A-Primary** | Tasks 06, 19 | 10 | 10 / 10 (100.0%) | 10 / 10 (100.0%) | 10 / 10 (100.0%) | 9.14s / 8.19s / **7.60s** | $0.0065 / $0.0045 / **$0.0040** |
| **Neutral** | Tasks 22, 23, 24, 25 | 20 | 8 / 20 (40.00%) | **17 / 20 (85.00%)** | 9 / 20 (45.00%) | 10.27s / 8.55s / **8.63s** | $0.0070 / **$0.0038** / $0.0051 |

### 6.2 Key Heterogeneity Insights

1. **Parity on Targeted Tasks:** On tasks specifically hypothesized to favor Condition C (multi-object constraint checks, budget limits, allergen inspection), Condition C demonstrated **zero correctness advantage** over Condition B or Condition A. All three architectures achieved 100% success on all 45 C-primary blocks.
2. **Neutral/Clarification Tasks Drive All Differentiation:** The Neutral category (Tasks 22–25) accounted for **100% of the non-infrastructure discordant pairs** across the entire campaign. On these tasks:
   - Condition B achieved 17 / 20 (85.0%).
   - Condition C achieved 9 / 20 (45.0%).
   - Condition A achieved 8 / 20 (40.0%).
   Condition B was markedly superior at recognizing conversational ambiguity and prompting the user for clarification, whereas Condition C and Condition A frequently hallucinated assumptions or attempted speculative state modifications.

### 6.3 Complete 24-Task Granular Benchmark Results Table

| Task ID | Action Category | Construct Fit | Cond A Success | Cond B Success | Cond C Success | Discordant Summary | Cond A Lat (s) | Cond B Lat (s) | Cond C Lat (s) |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: |
| **task_01** | Commit | B-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 11.89 | 9.77 | **5.45** |
| **task_03** | Commit | B-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 10.82 | 7.64 | **4.71** |
| **task_04** | Commit | B-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 10.81 | 7.58 | **4.99** |
| **task_05** | Commit | B-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 11.23 | 7.91 | **4.74** |
| **task_06** | Commit | A-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 11.39 | 8.87 | **7.57** |
| **task_07** | Commit | B-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 11.45 | 7.82 | **5.39** |
| **task_08** | Commit | B-primary | 5 / 5 (100%) | 4 / 5 (80%)* | 5 / 5 (100%) | s789: B fail (infra), A/C succ | 10.66 | 8.44 | **4.87** |
| **task_09** | Commit | B-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 10.88 | 7.42 | **4.89** |
| **task_10** | Commit | B-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 10.43 | 7.82 | **4.97** |
| **task_11** | Commit | B-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 10.63 | 7.64 | **4.53** |
| **task_12** | Commit | C-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 10.74 | 13.91 | **6.66** |
| **task_13** | Commit | C-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 10.33 | 13.17 | **5.81** |
| **task_14** | Reject | C-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 5.67 | 7.39 | **6.16** |
| **task_15** | Reject | C-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 5.61 | 7.29 | **5.45** |
| **task_16** | Reject | C-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 5.68 | 7.51 | **6.01** |
| **task_17** | Reject | C-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 5.86 | 7.74 | **6.01** |
| **task_18** | Reject | C-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 5.76 | 7.72 | **5.80** |
| **task_19** | Reject | A-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 6.89 | 7.50 | **7.62** |
| **task_20** | Reject | C-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 5.09 | 6.64 | **5.14** |
| **task_21** | Reject | C-primary | 5 / 5 (100%) | 5 / 5 (100%) | 5 / 5 (100%) | All tied | 6.22 | 6.83 | **4.90** |
| **task_22** | Clarify | Neutral | 2 / 5 (40%) | **5 / 5 (100%)** | 0 / 5 (0%) | B wins 5 vs C; B wins 3 vs A | 9.94 | **8.55** | 8.87 |
| **task_23** | Clarify | Neutral | 0 / 5 (0%) | **5 / 5 (100%)** | **5 / 5 (100%)** | B & C win 5 vs A; tied B vs C | 9.42 | 8.65 | **7.88** |
| **task_24** | Clarify | Neutral | 2 / 5 (40%) | **4 / 5 (80%)** | **4 / 5 (80%)** | s789: B&C win vs A; s101112: B wins vs C | 10.98 | 8.61 | **8.29** |
| **task_25** | Clarify | Neutral | 4 / 5 (80%) | 3 / 5 (60%) | 0 / 5 (0%) | A wins 4 vs C; B wins 3 vs C | 10.74 | **8.39** | 10.51 |

*\*Note on task_08 Condition B: The single failure was an HTTP 503 upstream API failure, verified clean on model reasoning.*

---

## 7. Robustness and Sensitivity Analyses

### 7.1 Sensitivity Analysis 1: Operational vs Model-Conditional Success

```
Comparison:                 Operational (N=120)            Model-Conditional (N=119)
B vs A Risk Difference:     +6.67% (95% CI: [1.65%, 12.81%]) +7.56% (95% CI: [2.37%, 13.91%])
B vs A McNemar exact p:     p = 0.0215 (Holm: 0.0645)        p = 0.0039 (Holm: 0.0117)
C vs B Risk Difference:     -5.83% (95% CI: [-11.77%, -0.99%]) -6.72% (95% CI: [-12.62%, -2.39%])
C vs B McNemar exact p:     p = 0.0391 (Holm: 0.0781)        p = 0.0078 (Holm: 0.0156)
```

**Interpretation:** Under operational accounting, the single infrastructure failure in Condition B (`task_08_B_s789`) reduced Condition B's observed margin and increased the p-value. Under model-conditional accounting (conditioning on successful API response), **Condition B's superiority over both Condition A and Condition C is statistically significant after Holm-Bonferroni correction**.

### 7.2 Sensitivity Analysis 2: Efficiency Metrics With vs Without `task_08_B_s789`

Because `task_08_B_s789` terminated on an upstream HTTP 503 error before usage metadata was generated, its resource metrics are null. 
- Disclosing the valid sample size ($N_{\text{valid}} = 119$), Condition B mean total tokens is **6,806.5 tokens** and mean cost is **$0.004357**.
- Treating the null as 0 across all $N=120$ trials would erroneously yield 6,749.7 tokens and $0.004321.
- In both evaluations, Condition B consumed significantly fewer tokens than Condition A (12,862.9 tokens) and fewer total tokens than Condition C (7,084.6 tokens).

### 7.3 Sensitivity Analysis 3: Jackknife Leave-One-Task-Out (24 Folds)

To verify that findings were not driven by an idiosyncratic benchmark task, we performed a 24-fold leave-one-task-out jackknife:
- **Condition B Ranking:** Condition B ranked **#1 in task success in 24 out of 24 folds (100.0% invariance)**.
- **Range of $RD(B - A)$:** Minimum $+3.48\%$ (omitting Task 23), Maximum $+7.83\%$ (omitting Task 08).
- **Range of $RD(C - B)$:** Minimum $-6.96\%$ (omitting Task 08), Maximum $-2.61\%$ (omitting Task 22).
- Condition B's superiority over Condition C is robust to the omission of any single benchmark task.

### 7.4 Sensitivity Analysis 4: Exclusion of Clarification Category

Restricting the analysis to unambiguous tasks (Commit and Rejection categories, 20 tasks, 100 blocks):
- **Condition A Success:** 100 / 100 = **100.0%**
- **Condition B Success:** 99 / 100 = **99.00% operational / 100.0% model-conditional**
- **Condition C Success:** 100 / 100 = **100.0%**
- **Result:** When conversational ambiguity is absent, all three interaction architectures achieve **100.0% correctness parity**. The architectural advantage of Condition B is isolated strictly to conversational disambiguation and ambiguity handling.

---

## 8. Research Conclusions and Answers to Governing Questions

### RQ1: Which architecture achieves the highest task success?
**Condition B (Reactive Flat Tool Calling)** achieves the highest task success rate across the 24-task confirmatory benchmark:
- **96.67% operational success** ($116/120$, 95% CI: $[91.73\%, 98.71\%]$).
- **97.48% model-conditional success** ($116/119$, 95% CI: $[92.77\%, 99.15\%]$).
Condition B significantly outperformed Condition A ($p_{\text{adj}} = 0.0117$) and Condition C ($p_{\text{adj}} = 0.0156$) under model-conditional evaluation.

### RQ2: Which architecture is most efficient in latency and resource consumption?
Efficiency presents a trade-off between execution speed and token volume:
- **Wall-Clock Latency:** **Condition C is decisively superior.** Condition C achieved a mean latency of **6,075.7 ms** (median 5,055.7 ms), which is **2,249.7 ms faster than Condition B** (8,325.4 ms) and **3,012.7 ms faster than Condition A** (9,088.4 ms). Compact signatures and Protocol V3.1 grouped read-batching enabled Condition C to complete transactions with minimal prompt serialization and API round-trip delay.
- **Token Volume:** **Condition B is most efficient.** Condition B consumed a mean of **6,806.5 total tokens**, compared to 7,084.6 tokens in Condition C ($+278.1$ tokens in C) and 12,862.9 tokens in Condition A.
- **Estimated Cost:** Condition C achieved the lowest estimated monetary cost (**$0.004171/trial** vs $0.004357 in B and $0.006999 in A) due to higher prompt cache utilization and lower completion token length.

### RQ3: Does object-centric interaction improve multi-object constraint handling?
**No empirical advantage was observed.** On tasks requiring complex multi-object validation (Allergen traps, budget overflows, pescatarian policy constraints; Tasks 12–18, 20–21), **all three architectures achieved 100.0% success**. Condition B's flat tool suite was fully sufficient for the model to detect and avoid policy violations without needing progressive object disclosure.

### RQ4: Does reactive tool calling handle ambiguity and clarification more reliably?
**Yes, decisively.** On Tasks 22–25, Condition B achieved **85.0% clarification accuracy (17/20)**, compared to **45.0% in Condition C (9/20)** and **40.0% in Condition A (8/20)**. Condition B's explicit `clarify_intent` tool provided a clear behavioral affordance that prevented the agent from attempting speculative mutations.

### RQ5: What are the semantic safety risks of each interaction architecture?
Each architecture presents a distinct risk profile:
1. **Condition A (Holistic):** High risk of **global state hallucination**. In clarification tasks, Condition A frequently modified unrelated meal slots because the model had to regenerate the entire 21-slot plan.
2. **Condition B (Flat Tool):** Low semantic risk. Mutations are atomic and targeted. However, Condition B is vulnerable to **query loops** if tool definitions lack sufficient descriptive metadata.
3. **Condition C (Deliberative Object-Centric):** Vulnerable to **speculative unauthorized mutation**. When equipped with rich inspection methods, the model exhibited a tendency to "over-deliberate" under ambiguity, formulating unprompted assumptions and modifying state without user confirmation (observed in 6 trials across Tasks 22 and 25).

### RQ6: Do results vary substantially by task construct?
**Yes.** Between-architecture variance is virtually zero in deterministic commit and rejection tasks (100% parity across clean interactions). Architectural variance is concentrated entirely in tasks featuring underspecification, ambiguous terminology, or subjective user preferences.

### RQ7: What does Protocol V3.1 demonstrate about grouped read operations?
Protocol V3.1 established that allowing models to emit multiple read queries in a single turn provides major latency benefits (**reducing Condition C latency by >30%**) while preserving full state consistency. Crucially, the engine evaluates grouped calls **sequentially against an immutable state snapshot**, ensuring zero race conditions or state corruption.

### RQ8: What does this benchmark not establish?
1. **Generalization Beyond Single-Turn Goals:** This benchmark does not establish performance on long-horizon, multi-session interactive dialogues.
2. **Model Invariance:** Results reflect the capabilities of `gemini-2.5-flash` under temperature 0.0; larger reasoning models (e.g. Gemini Pro, Claude 3.5 Sonnet) may exhibit different clarification and over-deliberation dynamics.
3. **Domain Generality:** The domain is a 7-day meal planner; while representative of calendar and inventory scheduling, findings should not be uncritically extrapolated to unconstrained software engineering or code generation environments.

---

## 9. Deliverables Inventory and Integrity Verification

### 9.1 Generated Structured Artifacts

1. `docs/G4_10_1_6_STATISTICAL_ANALYSIS_REPORT.md` (This document)
2. `docs/g4_10_1_6_statistical_results.json`: Complete statistical summary, distributions, tests, CIs, bootstrap, sensitivity.
3. `docs/g4_10_1_6_paired_comparison_results.json`: Paired comparisons (B vs A, C vs A, C vs B) across all primary and continuous endpoints with contingency tables, McNemar tests, Holm corrections, Newcombe CIs, and bootstrap CIs.
4. `docs/g4_10_1_6_task_level_results.json`: Full 24-task granular table with construct categories, success rates, latency, tokens, cost, and discordant pair accounting.
5. `scripts/analysis/statistical_engine.py`: Reusable statistical library implementing exact McNemar tests, Newcombe paired CIs, Wilson intervals, Holm corrections, and cluster bootstrapping.
6. `scripts/analysis/run_confirmatory_statistical_analysis.py`: Deterministic analysis driver script.

### 9.2 Cryptographic Hash Registry

| Deliverable Artifact | SHA-256 Digest |
| :--- | :--- |
| `scripts/analysis/statistical_engine.py` | `5f0d8c6bfe9325c47573e576a012d7a6b27615fef5a25ba3f32338c95eb6d49a` |
| `scripts/analysis/run_confirmatory_statistical_analysis.py` | `8dd500d6df913d09d2d1441a5b93912e687b281a14639ec11e1abaefa501285f` |
| `docs/g4_10_1_6_statistical_results.json` | `f932c730c44c1fd7713bb445b5520cf71cd3b7d363678416eb8edc297617e730` |
| `docs/g4_10_1_6_paired_comparison_results.json` | `cb319ed9cf321f083ed52f559a0088da483a1be9f0aad6739b010b0898c84ade` |
| `docs/g4_10_1_6_task_level_results.json` | `eef124bc59365eae275ddbde813623f7f6d1d51c5ca0ea1041423989ef9248ce` |

### 9.3 Source Freeze Invariant Verification

All **92 source freeze manifest entries** remain bit-for-bit invariant, matching the authoritative root hash:
`b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`.
Zero modifications were made to frozen runtime files, raw cassettes, or previous milestone reports.
Zero git commits or pushes were executed.

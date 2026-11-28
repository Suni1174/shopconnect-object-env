# G4.10.1.6.4 — Cluster Dependence and Inferential Validity Audit

## Executive Summary & Audit Mandate

This report constitutes the independent, strictly offline, read-only methodological audit of the Protocol V3.1 confirmatory statistical evidence base (Milestones G4.10.1.6 through G4.10.1.6.3) prior to academic paper drafting.

The audit was conducted under rigid research governance constraints:
- **Zero** new benchmark trials or live Gemini API calls.
- **Zero** modifications to frozen runtime source code (92-entry manifest root hash invariant: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`).
- **Zero** modifications to historical cassettes or datasets (`docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`: `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327`).
- **Zero** overwriting or alteration of G4.10.1.6, G4.10.1.6.1, G4.10.1.6.2, or G4.10.1.6.3 deliverables.
- **Zero** Git commits or pushes.

### Audit Mandate & Scope

The purpose of this milestone is to resolve four foundational methodological questions:
1. **Experimental Dependence:** Evaluate the statistical validity of treating the 120 paired blocks as independent observations given that they represent 5 repeated seed runs clustered across 24 benchmark tasks.
2. **Inferential Hierarchy:** Clarify the exact inferential target, estimand, and population scope of block-level exact McNemar tests, model-conditional sensitivity tests, unstratified task-cluster bootstrap, and construct-stratified task-cluster bootstrap.
3. **Robustness & Concentration:** Investigate whether the observed performance differences between architectures are concentrated in a small subset of task clusters, and conduct cluster-level sensitivity testing appropriate for small cluster counts ($K=24$).
4. **Publication Recommendations:** Formulate an authoritative hierarchy of primary, secondary, and sensitivity analyses, define explicit claims to weaken or remove, and specify the exact evidential status of clean-block McNemar significance.

```
================================================================================
                    AUDIT VERDICT: PASS WITH QUALIFICATIONS
================================================================================
```

The underlying empirical dataset is cryptographically sound, verified, and reproducible. However, because 100% of the non-infrastructure success difference between architectures is concentrated in **exactly three task clusters** (Tasks 22, 24, and 25), treating the 120 blocks as independent observations introduces severe cluster-level dependence. Academic manuscript drafting must adhere to the four mandatory inferential qualifications established in Section 5.

---

## 1. Experimental Dependence & Intra-Cluster Correlation

### 1.1 Cluster Structure of the Benchmark
The Protocol V3.1 Confirmatory Benchmark comprises:
$$24 \text{ canonical tasks} \times 5 \text{ seeds} \times 3 \text{ experimental conditions} = 360 \text{ trials (120 paired blocks)}$$

The 120 paired blocks are organized as $K = 24$ clusters of $m = 5$ repeated seed blocks each:
- **Shared Cluster Context:** Within each task cluster $k \in \{1, \dots, 24\}$, all 5 seed runs share the identical user prompt, initial environment catalogue structure, goal predicates, mutation policies, and available API tools.
- **Intra-Cluster Correlation (ICC):** When a task presents an ambiguous user instruction (e.g., Task 22 or Task 25), the LLM agent's architectural affordances are triggered identically across multiple seeds. Conversely, when a task is straightforward and completely specified (e.g., Tasks 01–21), all five seeds succeed across all conditions.
- **Empirical Intra-Cluster Correlation:** Across the 24 tasks, within-task concordance is near-perfect:
  - In 20 tasks: $100\%$ concordance across all 5 seeds in all 3 conditions (5/5 A, 5/5 B, 5/5 C).
  - In Task 23: $100\%$ concordance across all 5 seeds (5/5 A, 5/5 B, 5/5 C).
  - In Task 08: 5/5 A, 4/5 B (1 infrastructure failure), 5/5 C.
  - In Tasks 22, 24, 25: Strong cluster-level clustering of errors.
  Because response variance is dominated by between-task variation rather than within-task seed variation, the 120 paired blocks **cannot be treated as 120 independent degrees of freedom**. The effective sample size for testing architectural generalization across task types is bounded by the number of independent tasks ($K = 24$).

### 1.2 Assumptions of the Block-Level Exact McNemar Test
The exact McNemar test evaluates marginal homogeneity in paired binary data:
$$H_0: p_b = p_c \quad \text{vs.} \quad H_1: p_b \ne p_c$$
where $b$ is the number of pairs where Condition 1 succeeds and Condition 2 fails, and $c$ is the number of pairs where Condition 1 fails and Condition 2 succeeds.

The validity of the exact binomial McNemar p-value ($2 \times \sum_{i=0}^k \binom{n}{i} 0.5^n$ with $n = b + c, k = \min(b, c)$) strictly requires that:
1. **Exchangeability under $H_0$:** Discordant pairs represent independent Bernoulli trials with success probability $p = 0.5$.
2. **Mutual Independence of Observations:** Each discordant pair $(Y_{1i}, Y_{2i})$ must be independent of every other pair $(Y_{1j}, Y_{2j})$ for $i \ne j$.

**Violation in the Benchmark:**
On clean blocks ($N=119$), the exact McNemar test evaluates $b = 9, c = 0$ for Condition B vs Condition A. The test computes $p = 2 \times (0.5)^9 = 0.00391$, assuming 9 independent coin flips.
However, these 9 discordant blocks are **not independent**:
- 4 blocks originate from Task 22.
- 2 blocks originate from Task 24.
- 3 blocks originate from Task 25.
They represent only **three independent task environments**. The 4 wins in Task 22 stem from the single underlying prompt ambiguity of Task 22 interacting with Condition B's `clarify_intent` tool. Treating them as 4 independent coin flips artificially deflates the p-value by ignoring intra-cluster correlation.

### 1.3 Role of Shared Seed Identifiers Across Tasks
The benchmark reuses the identical five seeds `[42, 123, 456, 789, 101112]` across all 24 tasks, establishing a two-factor crossed experimental design ($\text{Task} \times \text{Seed}$):
- **Empirical Seed Effect Check:**
  - Seed 42: A = 21/24, B = 23/24, C = 22/24 (Total success = 66/72 = 91.7%)
  - Seed 123: A = 21/24, B = 23/24, C = 22/24 (Total success = 66/72 = 91.7%)
  - Seed 456: A = 23/24, B = 23/24, C = 22/24 (Total success = 68/72 = 94.4%)
  - Seed 789: A = 22/24, B = 23/24, C = 22/24 (Total success = 67/72 = 93.1%)
  - Seed 101112: A = 21/24, B = 24/24, C = 21/24 (Total success = 66/72 = 91.7%)
- **Finding:** The seed main effect is negligible (seed success rates vary by only $\pm 1.4\%$). The seed parameter initializes minor catalogue noise and pseudo-random numbers, but does not induce significant cross-task correlation. The primary dependence structure is almost entirely **intra-task clustering**, not cross-task seed dependence.

---

## 2. Task-Level Concentration Analysis

A forensic audit of all 24 tasks and 120 paired blocks reveals extreme concentration of architectural differences:

### 2.1 Task-by-Task Outcome Matrix

| Task ID | Action Category | Construct Stratum | Condition A (Success/5) | Condition B (Success/5) | Condition C (Success/5) | Difference B - A | Difference C - B | Discordant Pairs (B vs A) | Discordant Pairs (C vs B) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **task_01** | Commit | B-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_03** | Commit | B-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_04** | Commit | B-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_05** | Commit | B-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_06** | Read-Only | A-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_07** | Commit | B-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_08** | Commit | B-Primary | 5 / 5 | 4 / 5\* | 5 / 5 | -1 (op) / 0 (cl) | +1 (op) / 0 (cl) | (0, 1) op / (0, 0) cl | (1, 0) op / (0, 0) cl |
| **task_09** | Commit | B-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_10** | Commit | B-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_11** | Commit | B-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_12** | Commit | C-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_13** | Commit | C-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_14** | Commit | C-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_15** | Commit | C-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_16** | Commit | C-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_17** | Commit | C-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_18** | Commit | C-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_19** | Read-Only | A-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_20** | Commit | C-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_21** | Commit | C-Primary | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_22** | Clarify | Neutral | 1 / 5 | 5 / 5 | 3 / 5 | **+4** | **-2** | **(4, 0)** | **(0, 2)** |
| **task_23** | Clarify | Neutral | 5 / 5 | 5 / 5 | 5 / 5 | 0 | 0 | (0, 0) | (0, 0) |
| **task_24** | Clarify | Neutral | 0 / 5 | 2 / 5 | 0 / 5 | **+2** | **-2** | **(2, 0)** | **(0, 2)** |
| **task_25** | Clarify | Neutral | 2 / 5 | 5 / 5 | 1 / 5 | **+3** | **-4** | **(3, 0)** | **(0, 4)** |

*\*Note: Task 08 Seed 789 failure was an external HTTP 503 outage on Condition B.*

### 2.2 Mathematical Concentration Findings
1. **Zero Difference Across 21 Tasks (87.5% of Benchmark):**
   Across 21 out of 24 tasks (105 blocks), there is **zero performance difference** between Condition A, Condition B, and Condition C on clean blocks ($b = 0, c = 0$). All three conditions achieve $100\%$ task success.
2. **100% of Non-Infrastructure Discordance in 3 Tasks (12.5% of Benchmark):**
   Every single non-infrastructure discordant pair in the entire 120-block campaign ($b = 9$ for B vs A; $c = 8$ for C vs B) is concentrated in **exactly three tasks: Task 22, Task 24, and Task 25**.
3. **Domain Localization:**
   Tasks 22, 24, and 25 are all clarification tasks with intentionally ambiguous user instructions. Therefore, the observed superiority of Condition B is **100% localized to ambiguous prompt handling**, where Condition B's dedicated `clarify_intent` tool prevents speculative mutation.

---

## 3. Small-Cluster Sensitivity Analysis ($K=24$ Task Clusters)

Because the effective degrees of freedom are governed by the 24 task clusters rather than the 120 paired blocks, small-cluster-appropriate sensitivity analyses were executed directly against the task-level mean success rates:
$$\bar{y}_{k}^{(\text{cond})} = \frac{1}{m_k} \sum_{j=1}^{m_k} y_{kj}^{(\text{cond})}$$
where $m_k = 5$ (operational) or $m_k \in \{4, 5\}$ (clean blocks).

### 3.1 Cluster-Level Sensitivity Results

| Method | Inferential Unit | Condition B vs A ($p$-value) | Condition C vs B ($p$-value) | Condition C vs A ($p$-value) |
| :--- | :--- | :---: | :---: | :---: |
| **Block-Level Exact McNemar (Operational, $N=120$)** | 120 Paired Blocks | $p_{\text{raw}} = 0.0215$<br>**$p_{\text{adj}} = 0.0645$** | $p_{\text{raw}} = 0.0391$<br>**$p_{\text{adj}} = 0.0781$** | $p_{\text{raw}} = 1.0000$<br>**$p_{\text{adj}} = 1.0000$** |
| **Block-Level Exact McNemar (Clean, $N=119$)** | 119 Clean Blocks | $p_{\text{raw}} = 0.0039$<br>**$p_{\text{adj}} = 0.0117$** | $p_{\text{raw}} = 0.0078$<br>**$p_{\text{adj}} = 0.0156$** | $p_{\text{raw}} = 1.0000$<br>**$p_{\text{adj}} = 1.0000$** |
| **Exact Task-Cluster Permutation Test (Clean, $K=24$)** | 24 Task Clusters | **$p = 0.2500$** | **$p = 0.2500$** | **$p = 1.0000$** |
| **Exact Task-Level Sign Test (Clean, $K=24$)** | 24 Task Clusters | **$p = 0.2500$** (3 wins, 0 losses) | **$p = 0.2500$** (0 wins, 3 losses) | **$p = 1.0000$** (1 win, 1 loss) |
| **Exact Task-Level Wilcoxon Signed-Rank (Clean, $K=24$)** | 24 Task Clusters | **$p = 0.2500$** ($W = 0$) | **$p = 0.2500$** ($W = 0$) | **$p = 1.0000$** ($W = 1$) |
| **Paired Student's t-test on Task Means (Clean, $K=24$)** | 24 Task Clusters | $t(23) = 1.740$<br>**$p = 0.0952$** | $t(23) = -1.696$<br>**$p = 0.1034$** | $t(23) = 0.440$<br>**$p = 0.6641$** |

### 3.2 Methodological Significance of the $p = 0.2500$ Bound
Notice that for all non-parametric cluster-level tests (permutation test, sign test, Wilcoxon signed-rank test), the two-tailed p-value for B vs A and C vs B is **identically $0.2500$**.

This is a mathematical necessity arising from task concentration:
- There are only $n = 3$ task clusters with non-zero differences.
- Even if Condition B wins all 3 tasks with 100% dominance ($3 - 0$), the number of possible sign permutations is $2^3 = 8$.
- The two most extreme outcomes (all positive or all negative) have probability:
  $$p_{\text{exact}} = \frac{2}{2^3} = \frac{2}{8} = \mathbf{0.2500}$$
- **Conclusion:** It is mathematically impossible for any non-parametric cluster-level test to achieve significance at $\alpha = 0.05$ when differences exist in only 3 task clusters. A non-parametric test requires at least **6 discordant clusters** ($2 \times 0.5^6 = 0.03125$) to reject the null hypothesis at $\alpha = 0.05$.
- Therefore, **the apparent statistical significance of Condition B ($p_{\text{adj}} = 0.0117$) is entirely dependent on the assumption of block-level independence**. When the task cluster is properly treated as the unit of analysis, the evidence does not achieve statistical significance ($p = 0.0952$ paired t-test; $p = 0.2500$ non-parametric).

---

## 4. Inferential Hierarchy & Estimand Formulation

To establish scientific rigor in the academic manuscript, the statistical results must be mapped to explicit inferential targets and populations:

```
+---------------------------------------------------------------------------------------------------------+
| LEVEL 1: PRIMARY OPERATIONAL INTENT-TO-TREAT (N=120 Blocks)                                             |
| Estimand: Operational performance across all executed benchmark blocks under live API conditions.       |
| Multiple Testing: Holm-Bonferroni correction across 3 pairwise comparisons.                             |
| Finding: B vs A (+6.67 pp, p_adj=0.0645); C vs B (-5.83 pp, p_adj=0.0781); C vs A (+0.83 pp, p=1.0000).|
| Scientific Verdict: INCONCLUSIVE (No pairwise contrast achieves statistical significance at alpha=0.05).|
+---------------------------------------------------------------------------------------------------------+
                                                     |
+---------------------------------------------------------------------------------------------------------+
| LEVEL 2: SECONDARY MODEL-CONDITIONAL SENSITIVITY (N=119 Clean Blocks)                                   |
| Estimand: Block-level algorithmic efficacy assuming ideal, uninterrupted model provider infrastructure. |
| Scope: Symmetrical exclusion of block task_08_s789_r0 (transient 503 error on Condition B).            |
| Finding: B vs A (+7.56 pp, p_adj=0.0117); C vs B (-6.72 pp, p_adj=0.0156).                             |
| Scientific Verdict: STATISTICALLY SIGNIFICANT AT BLOCK LEVEL ONLY.                                      |
| Limitation: Assumes block-level exchangeability; ignores intra-cluster correlation across tasks.        |
+---------------------------------------------------------------------------------------------------------+
                                                     |
+---------------------------------------------------------------------------------------------------------+
| LEVEL 3: CLUSTER-LEVEL ROBUSTNESS SENSITIVITY (K=24 Task Clusters)                                      |
| Estimand: Architectural generalizability across independent shopping task definitions.                 |
| Methods: Task-level aggregation, exact cluster permutation, exact sign test, paired t-test.             |
| Finding: Exact permutation p = 0.2500; paired t-test p = 0.0952.                                        |
| Scientific Verdict: INSUFFICIENT CLUSTER DEGREES OF FREEDOM to establish cross-task generalization.     |
+---------------------------------------------------------------------------------------------------------+
                                                     |
+---------------------------------------------------------------------------------------------------------+
| LEVEL 4: TASK-CLUSTER BOOTSTRAP SENSITIVITY (10,000 Replicates)                                         |
| 4A. Unstratified Bootstrap: Estimand = Arbitrary superpopulation of interactive tasks.                 |
|     Finding: 95% CIs span zero (B-A: [-0.83%, +15.83%]; C-B: [-15.00%, +0.83%]).                       |
| 4B. Construct-Stratified Bootstrap: Estimand = Superpopulation matching fixed benchmark mixture.        |
|     Finding: 95% CIs strictly bounded away from zero (B-A: [+1.67%, +11.67%]; C-B: [-10.83%, -0.83%]).  |
| Scientific Verdict: B's advantage is robust CONDITIONAL ON FIXED CLARIFICATION PROPORTIONS (16.7%),     |
|                      but DOES NOT generalize to benchmarks with fewer clarification tasks.              |
+---------------------------------------------------------------------------------------------------------+
                                                     |
+---------------------------------------------------------------------------------------------------------+
| LEVEL 5: EXPLORATORY PROTOCOL V3 SECTION 13.1 CO-PRIMARY RULE (Inherited Benchmark)                     |
| Estimand: Dual confirmation of Non-Inferiority (Delta_NI <= 0.05) and Input Token Superiority.          |
| Status: Inherited exploratory diagnostic; unratified in Protocol V3.1.                                  |
| Finding: Failed non-inferiority (lower bound -11.77% << -5.0%); Failed token superiority (+350.4 tokens)|
| Scientific Verdict: INCONCLUSIVE_OR_NEGATIVE.                                                           |
+---------------------------------------------------------------------------------------------------------+
```

---

## 5. Authoritative Publication Recommendations

### 5.1 Recommendations on Evidence Classification
1. **Primary Analysis:**
   The paper must present the **Operational Intent-to-Treat paired analysis ($N=120$)** as the primary efficacy endpoint. The paper must state clearly:
   > *"Under the primary operational intent-to-treat analysis across all 120 paired blocks, Condition B achieved a higher observed success rate (96.67%) than Condition A (90.00%) and Condition C (90.83%). However, after Holm-Bonferroni correction for multiple comparisons, these differences do not achieve statistical significance at $\alpha = 0.05$ ($p_{\text{adj}} = 0.0645$ for B vs A; $p_{\text{adj}} = 0.0781$ for C vs B)."*
2. **Secondary Sensitivity Analysis:**
   The **Model-Conditional Clean-Block analysis ($N=119$)** must be classified strictly as a **secondary sensitivity analysis under uninterrupted infrastructure**. Authors must explicitly state that the statistically significant result ($p_{\text{adj}} = 0.0117$) assumes block-level independence and is sensitive to the post hoc exclusion of an infrastructure failure.
3. **Cluster-Level Robustness Reporting:**
   The paper must transparently report the **Task-Level Sensitivity Analysis ($K=24$)**, documenting that when observations are aggregated by task cluster, the difference is not statistically significant ($p = 0.2500$ exact permutation; $p = 0.0952$ paired t-test) due to the concentration of differences in 3 tasks.
4. **Descriptive & Efficiency Reporting:**
   - **Continuous Metrics:** Report clean-block latency ($N=119$: Condition C is 1,807.3 ms faster than B, $p = 0.0010$) and token usage ($N=119$: Condition B consumed 6,806.5 total tokens vs C's 7,115.7 tokens).
   - **Construct Stratification:** Report that on the 20 single-turn and compound tasks, all three architectures achieved 100% success; the entire non-infrastructure divergence occurred on the 4 clarification tasks.

### 5.2 Mandatory Claims to Weaken or Remove

| Original / Tentative Claim | Required Revision / Action | Justification |
| :--- | :--- | :--- |
| *"Condition B is statistically significantly superior to Condition A and Condition C in operational benchmark execution."* | **REMOVE.** Replace with: *"Condition B achieved higher observed operational success, but the difference does not achieve statistical significance after Holm-Bonferroni correction ($p_{\text{adj}} = 0.0645$)."* | Factually incorrect at $N=120$ after multiplicity control. |
| *"The clean-block McNemar test confirms the superiority of Condition B."* | **REVISE.** Must be framed as: *"Under a secondary sensitivity analysis excluding a single provider infrastructure failure and assuming block-level independence, Condition B achieved higher success ($p_{\text{adj}} = 0.0117$)."* | Clean-block McNemar significance is a block-level sensitivity finding, not confirmatory proof. It ignores task-level clustering. |
| *"Condition C achieves superior token efficiency via progressive disclosure."* | **REMOVE.** Condition C consumed $+350.4$ more prompt tokens and $+309.3$ more total tokens than Condition B on clean blocks. | Directly contradicted by empirical token accounting ($p = 0.9622$ one-tailed against superiority). |
| *"Parallel read batching and object-centric progressive disclosure caused a 27% latency reduction."* | **REVISE.** Must be framed as an **observed empirical association**: *"Condition C exhibited 22.9% lower wall latency on clean blocks (6,098.6 ms vs 7,905.9 ms, $p = 0.0010$), which is associated with parallel tool querying and higher turn efficiency."* | Conditions differ across prompt design, tool signatures, and state presentation. Causal attribution requires factorial ablation. |
| *"Protocol V3 Section 13.1 co-primary decision rule was pre-registered for Protocol V3.1."* | **REVISE.** Clarify that the V3 co-primary rule and OD-05 margin ($\Delta_{\text{NI}} \le 0.05$) are **inherited exploratory benchmarks**, as Protocol V3.1 contained no re-registration of Section 13.1. | Provenance audit established lack of formal re-registration in V3.1. |

---

## 6. Cryptographic Baseline & Audit Verification

All input datasets, prior milestone reports, and the newly generated audit deliverable were cryptographically verified:

| File Path | Role | SHA-256 Checksum | Audit Status |
| :--- | :--- | :--- | :--- |
| `docs/G4_10_1_6_4_CLUSTER_DEPENDENCE_AND_INFERENTIAL_VALIDITY_AUDIT.md` | Master Methodological Audit Report | *Computed upon creation* | Generated & Locked |
| `docs/g4_10_1_6_3_statistical_results.json` | G4.10.1.6.3 Reconciled Statistics | `1570bc6c47b019ca2a9c344b76d0c3a8dd7e865a774218dfd45f1c3eeba04919` | Verified Unchanged |
| `docs/g4_10_1_6_3_paired_comparison_results.json` | G4.10.1.6.3 Paired Comparisons | `1b36a8b65c60ae255befd041ad471c65f79d54378e872a28e76300da9b10a432` | Verified Unchanged |
| `docs/g4_10_1_6_3_task_level_results.json` | G4.10.1.6.3 Task Level Results | `78ebb17e99f9568e877b8e2d4a2137345c90b5d931950ca7b626ea8dfc2fe876` | Verified Unchanged |
| `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` | Canonical 360-Trial Dataset | `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327` | Verified Unchanged |
| `docs/g4_10_1_5_1_unified_v31_paired_blocks.json` | Canonical 120 Paired Blocks | `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b` | Verified Unchanged |
| `docs/G4_10_1_6_STATISTICAL_ANALYSIS_REPORT.md` | Milestone G4.10.1.6 Report | `d209a5e54daeab775a8fcb880022b20b96ba3c833c5248b5c563fe64b7d5c031` | Verified Unchanged |
| `docs/G4_10_1_6_1_STATISTICAL_REVIEW_AND_CORRECTIONS.md` | Milestone G4.10.1.6.1 Report | `76636e603a3449704c268f81742023fdacdd6532e8d5f70ee16440bec7d78ede` | Verified Unchanged |
| `docs/G4_10_1_6_2_FINAL_STATISTICAL_AND_RESEARCH_READINESS_REPORT.md` | Milestone G4.10.1.6.2 Report | `2f4b58bd1da184ae0c1a463e9542526c9ed3c47b4a90dc77c7c64c9a6b353b8b` | Verified Unchanged |
| `docs/G4_10_1_6_3_INDEPENDENT_STATISTICAL_CONSISTENCY_AUDIT.md` | Milestone G4.10.1.6.3 Report | `4143160e9f6b91a02e82099ff26257fee855979fff338c522705de7b9d4a456e` | Verified Unchanged |
| `docs/g4_v31_experiment_manifest.json` | 92 Frozen Source Manifest Entries | `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` | Verified Invariant (0 mismatches) |

---

## 7. Final Audit Conclusion

Milestone **G4.10.1.6.4** provides the definitive methodological foundation for academic paper drafting. 

The core scientific conclusion of the Protocol V3.1 Confirmatory Campaign is **nuanced, defensible, and compelling**:
1. When user requests are clear and fully specified (Tasks 01–21), all three LLM interaction architectures achieve near-perfect execution (100% success across 100 paired blocks).
2. The architectures diverge decisively under **task ambiguity and underspecification** (Tasks 22–25):
   - **Reactive Flat Tool Calling (Condition B)** provides a dedicated conversational affordance (`clarify_intent`) that prevents speculative mutations, achieving 85.0% accuracy under ambiguity with zero state drift.
   - **Deliberative Object-Centric Interaction (Condition C)** delivers superior wall latency (~23% faster on clean blocks) and competitive token usage, but exhibits a behavioral propensity toward speculative mutation under ambiguity (6 unauthorized commits, 2 state drift events), achieving only 45.0% accuracy.
   - **Holistic Full-State Generation (Condition A)** incurs severe token inflation (~45–47% higher total tokens) and slower latency without accuracy advantages.
3. Because performance differences are concentrated in 3 tasks, statistical significance conditional on block-level independence ($p_{\text{adj}} = 0.0117$) does not survive cluster-level aggregation ($p = 0.0952$ paired t-test; $p = 0.2500$ exact permutation). Scientific honesty requires reporting both levels, emphasizing domain-specific architectural affordances under ambiguity rather than unconstrained universal superiority.

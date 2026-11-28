# G4.10.1.6.3 — Independent Statistical Consistency and Publication-Gate Audit

## Executive Summary & Audit Mandate

This report constitutes the independent, strictly offline, read-only statistical consistency and publication-gate audit of the completed Protocol V3.1 Confirmatory Benchmark analysis (evaluating milestones G4.10.1.6, G4.10.1.6.1, and G4.10.1.6.2).

The audit was executed under rigid research governance constraints:
- **Zero** new benchmark trials or live Gemini API calls.
- **Zero** modifications to the 92 frozen runtime source files (manifest root hash invariant: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`).
- **Zero** alterations to historical cassettes or the reconciled dataset `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` (`1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327`).
- **Zero** modifications to prior milestone reports (preserving G4.10.1.6, G4.10.1.6.1, and G4.10.1.6.2 artifacts unchanged).
- **Zero** pooling between Protocol V3 and Protocol V3.1 data.
- **Zero** Git commits or pushes.

### Publication-Gate Verdict

```
================================================================================
                    PUBLICATION-GATE VERDICT: PASS WITH QUALIFICATIONS
================================================================================
```

All numerical discrepancies and reporting ambiguities identified across earlier milestones have been conclusively resolved, mathematically reconciled, and verified bit-for-bit against the 360 raw trial records and 120 paired blocks. The evidence is statistically sound and approved for academic paper drafting subject to four mandatory drafting qualifications (Section 7).

---

## 1. Discrepancy Register

The following register details every numerical, inferential, and governance discrepancy identified during the audit, its authoritative recomputation, root cause, and final resolution.

| ID | Issue Description | Original / Erroneous Value | Recomputed Authoritative Value | Source Records & Root Cause | Final Resolution |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DISC-01** | Operational B vs A Risk Difference | $+7.50\text{ pp}$ ($+7.50\%$) reported in Level A summaries | **$+6.67\text{ pp}$** ($+6.6667\%$) | Raw trials: B=116/120, A=108/120. Discordant pairs: $b=9, c=1$ (`task_08_s789_r0` where B suffered HTTP 503 while A succeeded). RD = $(9 - 1)/120 = 8/120 = +6.67\%$. Erroneous $+7.50\%$ arose from omitting $c=1$ ($9/120 = 7.50\%$) or conflating with clean-block RD (+7.56 pp). | Fully reconciled. All operational tables and versioned JSONs report $RD = +6.67\text{ pp}$, exact McNemar $p_{\text{raw}} = 0.0215$, and Holm-adjusted $p_{\text{adj}} = 0.0645$. |
| **DISC-02** | Clean-Block C vs A Discordant Pairs | $b=7, c=6$ cited in executive summary table | **$b=3, c=2$** | Across all 119 clean blocks: C succeeds & A fails on 3 blocks (`task_23_s42`, `task_23_s101112`, `task_24_s789`); C fails & A succeeds on 2 blocks (`task_22_s456`, `task_22_s789`). Concordant: $a=105, d=9$. The $b=7, c=6$ entry was an erroneous typographical artifact ($7-6=1$, matching $b-c=1$). | Fully reconciled. All clean-block tables and versioned JSONs record $a=105, b=3, c=2, d=9$, $RD = +0.84\text{ pp}$, exact McNemar $p_{\text{raw}} = 1.0000$, and $p_{\text{adj}} = 1.0000$. |
| **DISC-03** | Condition B Clarification Accounting | "Condition B correctly asked clarification in 45/45 opportunities" vs "17/20 success" | **20 opportunities; 20/20 tool calls; 17/20 successes (85.0%)** | Benchmark contains exactly 4 clarification tasks (Tasks 22–25) $\times$ 5 seeds = 20 blocks. Condition B called `clarify_intent` in 20/20 trials (100%). In 3 trials (Task 24 seeds 42, 123, 456), task evaluation scored clarification as unsuccessful. The "45/45" phrase was a construct-label conflation with the 45 B-Primary or 45 C-Primary tasks ($9 \times 5 = 45$). | Fully reconciled. Documentation explicitly separates construct categories (45 blocks each for B-Primary and C-Primary) from the 20 clarification trials. |
| **DISC-04** | Non-Inferiority Mathematical Inequality | Stated as $\Delta = -0.0583 > -0.05$ | **$\Delta = -0.0583 < -0.0500$** | Mathematical sign error. In non-inferiority testing, non-inferiority requires $p_C - p_B > -\Delta_{\text{NI}} = -0.05$. Observed $\Delta = -0.0583$ is algebraically *less* than $-0.0500$. Furthermore, the 95% Newcombe lower bound is $-0.1177$ ($-11.77\% \ll -5.00\%$), conclusively failing non-inferiority. | Corrected mathematical inequality and hypothesis formulation in all text, tables, and JSON outputs. |
| **DISC-05** | Continuous Metric Denominator Alignment | Latency compared on $N=120$ while tokens and cost evaluated on $N=119$ | **Explicit $N=119$ clean-block population for all metrics, alongside explicit $N=120$ operational latency** | In block `task_08_s789_r0`, Condition B suffered an HTTP 503 timeout. Tokens and cost were recorded as `None` (missing), yielding $N=119$. Latency recorded the 58.2s timeout, yielding $N=120$. Reporting $N=120$ latency (8,325.4 ms) alongside $N=119$ tokens/cost mixed denominators and artificially inflated C's latency advantage by 442 ms. | Both populations are now explicitly reported and separated. On clean blocks ($N=119$), Condition B latency is 7,905.9 ms and Condition C is 6,098.6 ms ($\Delta = -1,807.3\text{ ms}, p = 0.0010$). |
| **DISC-06** | Paired Comparison JSON Symmetry | `docs/g4_10_1_6_2_paired_comparison_results.json` omitted `model_conditional_N_119` for `C_vs_A` | **Symmetrical operational and model-conditional blocks for all 3 pairs** | Omission in JSON structure during G4.10.1.6.2 script generation. | Resolved in `docs/g4_10_1_6_3_paired_comparison_results.json` with identical two-level reporting across B vs A, C vs B, and C vs A. |

---

## 2. Mandatory Verification Results

### 2.1 Operational Success Rates and Risk Differences (N=120)
Directly recomputed from all 360 trial records in `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`:
- **Condition A (Holistic Full-State):** $108 / 120 = \mathbf{90.0000\%}$ (95% Wilson CI: $[83.33\%, 94.19\%]$)
- **Condition B (Reactive Flat Tool):** $116 / 120 = \mathbf{96.6667\%}$ (95% Wilson CI: $[91.74\%, 98.70\%]$)
- **Condition C (Deliberative Object-Centric):** $109 / 120 = \mathbf{90.8333\%}$ (95% Wilson CI: $[84.33\%, 94.80\%]$)

Pairwise Risk Differences ($N=120$):
- **B vs A:** $\frac{116 - 108}{120} = \frac{+8}{120} = \mathbf{+6.6667\%\;(+6.67\text{ pp})}$ (95% Newcombe CI: $[+1.65\%, +12.81\%]$)
- **C vs B:** $\frac{109 - 116}{120} = \frac{-7}{120} = \mathbf{-5.8333\%\;(-5.83\text{ pp})}$ (95% Newcombe CI: $[-11.77\%, -0.99\%]$)
- **C vs A:** $\frac{109 - 108}{120} = \frac{+1}{120} = \mathbf{+0.8333\%\;(+0.83\text{ pp})}$ (95% Newcombe CI: $[-3.46\%, +5.30\%]$)

### 2.2 Paired Contingency Tables and Exact McNemar Tests (N=120)
From the 120 paired blocks in `docs/g4_10_1_5_1_unified_v31_paired_blocks.json`:

| Comparison | $a$ (Both Win) | $b$ (1 Win, 2 Loss) | $c$ (1 Loss, 2 Win) | $d$ (Both Loss) | $b - c$ | Exact McNemar $p_{\text{raw}}$ | Holm Multiplier | Holm-Adjusted $p_{\text{adj}}$ | Inference at $\alpha = 0.05$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **B vs A** | 107 | 9 | 1 | 3 | $+8$ | $0.021484$ | $\times 3$ | **$0.064453$** | **Not Significant** |
| **C vs B** | 108 | 1 | 8 | 3 | $-7$ | $0.039062$ | $\times 2$ | **$0.078125$** | **Not Significant** |
| **C vs A** | 106 | 3 | 2 | 9 | $+1$ | $1.000000$ | $\times 1$ | **$1.000000$** | **Not Significant** |

*Critical Inferential Finding:* Under the pre-registered operational intent-to-treat framework ($N=120$), **no pairwise comparison achieves statistical significance after Holm-Bonferroni familywise error control at $\alpha = 0.05$**. Although Condition B achieved nominally significant unadjusted p-values ($p < 0.05$), controlling for 3 hypothesis tests yields $p_{\text{adj}} = 0.0645$ (B vs A) and $p_{\text{adj}} = 0.0781$ (C vs B).

### 2.3 Model-Conditional Clean-Block Analysis (N=119)
Excluding paired block `task_08_s789_r0` (where Condition B suffered a transient HTTP 503 Service Unavailable outage) symmetrically across all three conditions:
- **Condition A:** $107 / 119 = \mathbf{89.9160\%}$ (95% Wilson CI: $[83.20\%, 94.14\%]$)
- **Condition B:** $116 / 119 = \mathbf{97.4790\%}$ (95% Wilson CI: $[92.85\%, 99.14\%]$)
- **Condition C:** $108 / 119 = \mathbf{90.7563\%}$ (95% Wilson CI: $[84.20\%, 94.76\%]$)

Pairwise Clean-Block Contrasts ($N=119$):

| Comparison | $a$ (Both Win) | $b$ (1 Win, 2 Loss) | $c$ (1 Loss, 2 Win) | $d$ (Both Loss) | $RD$ (95% Newcombe CI) | Exact McNemar $p_{\text{raw}}$ | Holm Multiplier | Holm-Adjusted $p_{\text{adj}}$ | Inference at $\alpha = 0.05$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **B vs A** | 107 | 9 | 0 | 3 | $+7.56\%\;[+3.04\%, +13.66\%]$ | $0.003906$ | $\times 3$ | **$0.011719$** | **Statistically Significant** |
| **C vs B** | 108 | 0 | 8 | 3 | $-6.72\%\;[-12.62\%, -2.39\%]$ | $0.007812$ | $\times 2$ | **$0.015625$** | **Statistically Significant** |
| **C vs A** | 105 | 3 | 2 | 9 | $+0.84\%\;[-3.48\%, +5.34\%]$ | $1.000000$ | $\times 1$ | **$1.000000$** | **Not Significant** |

*Critical Inferential Finding:* Under the model-conditional clean-block sensitivity analysis ($N=119$), **Condition B statistically significantly outperforms both Condition A ($p_{\text{adj}} = 0.0117$) and Condition C ($p_{\text{adj}} = 0.0156$)**. Condition C and Condition A remain statistically indistinguishable ($p_{\text{adj}} = 1.0000$).

---

## 3. Deep Dive into the Four Targeted Anomalies

### 3.1 Operational B vs A: $+6.67\text{ pp}$ vs $+7.50\text{ pp}$
- **Recomputed Count:** Condition B succeeded in 116 trials; Condition A succeeded in 108 trials.
- **Arithmetic Verification:** $\frac{116}{120} - \frac{108}{120} = \frac{8}{120} = +0.066667 = \mathbf{+6.67\text{ pp}}$.
- **Root Cause of Prior Reporting of $+7.50\text{ pp}$:**
  In paired block `task_08_s789_r0`, Condition B failed due to an external HTTP 503 outage while Condition A succeeded. This produced $b = 9$ (B=1, A=0) and $c = 1$ (B=0, A=1). 
  Earlier milestone summaries incorrectly computed $b / N = 9 / 120 = +7.50\%$, ignoring $c = 1$. The true paired difference is $(b - c) / N = (9 - 1) / 120 = +6.67\%$. Alternatively, $+7.50\%$ was confused with the clean-block rate $+7.56\%$.
- **Resolution:** The authoritative operational risk difference is established as **$+6.67\text{ pp}$** across all documents and JSON outputs.

### 3.2 Clean-Block C vs A Discordant Pairs: $b=3, c=2$ vs $b=7, c=6$
- **Recomputed Paired Blocks:**
  Across the 119 clean paired blocks:
  - $b = 3$ (C succeeds, A fails): `task_23_s42`, `task_23_s101112`, `task_24_s789`.
  - $c = 2$ (C fails, A succeeds): `task_22_s456`, `task_22_s789`.
  - $a = 105$ (both succeed).
  - $d = 9$ (both fail: `task_22_s123`, `task_24_s42`, `task_24_s123`, `task_24_s456`, `task_24_s101112`, `task_25_s123`, `task_25_s456`, `task_25_s789`, `task_25_s101112`).
- **Root Cause of $b=7, c=6$:**
  In the G4.10.1.6.2 executive summary, the assistant mistakenly entered $b=7, c=6$. Because $7 - 6 = 1$ and $3 - 2 = 1$, both yield $RD = 1/119 = +0.84\%$. An exhaustive forensic check of all 120 paired blocks confirmed that no data slice or construct produces $b=7, c=6$. It was an erroneous hallucination/scratch entry.
- **Resolution:** All versioned artifacts, code, and tables record $a=105, b=3, c=2, d=9$.

### 3.3 Condition B Clarification Accounting: $17/20$ vs $45/45$
- **Authoritative Ground Truth:**
  - Tasks 22, 23, 24, and 25 represent the 4 clarification tasks in the canonical benchmark.
  - With 5 seeds each, there are exactly **20 trials per condition**.
  - **Tool Invocation Behavior:** Condition B invoked `clarify_intent` in **20 out of 20 trials (100.0%)**.
  - **Task Evaluation Outcomes:** Condition B achieved **17 out of 20 task successes (85.00%)**:
    - `task_22`: 5 / 5
    - `task_23`: 5 / 5
    - `task_24`: 2 / 5 (seeds 789 and 101112 succeeded; seeds 42, 123, and 456 failed task evaluation despite calling `clarify_intent`)
    - `task_25`: 5 / 5
  - By comparison, Condition C achieved 9 / 20 (45.0%) and Condition A achieved 8 / 20 (40.0%).
- **Root Cause of "45/45":**
  The benchmark construct taxonomy contains 9 B-Primary tasks ($9 \times 5 = 45$ blocks) and 9 C-Primary tasks ($9 \times 5 = 45$ blocks). Condition B succeeded in 45/45 clean blocks on both B-Primary and C-Primary constructs. The phrase "45/45" was an inadvertent construct conflation between the 45-block task categories and the 20-block clarification set.
- **Resolution:** The empirical record clearly states that Condition B requested clarification in 20/20 opportunities (100%) and achieved 17/20 task success (85.0%).

### 3.4 Non-Inferiority Mathematical Formulation & Rejection
- **Formal Protocol V3 Hypothesis:**
  $$H_{0, \text{NI}}: R_{\text{success}}(\text{C}) - R_{\text{success}}(\text{B}) \le -\Delta_{\text{NI}} \quad \text{vs.} \quad H_{1, \text{NI}}: R_{\text{success}}(\text{C}) - R_{\text{success}}(\text{B}) > -\Delta_{\text{NI}}$$
  where proposed margin $\Delta_{\text{NI}} = 0.05$ (5.0 percentage points), making $-\Delta_{\text{NI}} = -0.0500$.
- **Mathematical Correction:**
  To reject $H_{0, \text{NI}}$ and claim non-inferiority, the lower bound of the two-sided 95% confidence interval must exceed $-\Delta_{\text{NI}}$ ($CI_{\text{lower}} > -0.0500$).
  - **Operational ($N=120$):**
    $$\Delta_{\text{observed}} = -0.058333 < -\Delta_{\text{NI}} = -0.050000$$
    The observed point estimate is *worse* than the margin threshold.
    The 95% Newcombe confidence interval is $[-11.77\%, -0.99\%]$.
    The lower limit $-11.77\%$ is far below $-5.00\%$. Even the upper limit $-0.99\%$ is strictly below zero.
  - **Model-Conditional ($N=119$):**
    $$\Delta_{\text{observed}} = -0.067227 < -\Delta_{\text{NI}} = -0.050000$$
    95% Newcombe confidence interval is $[-12.62\%, -2.39\%]$.
- **Resolution:** Corrected the inverted inequality sign ($\Delta = -0.0583 < -0.0500$). Non-inferiority is conclusively rejected under both operational and model-conditional evaluations.

---

## 4. Denominator Alignment & Continuous Metric Audit

### 4.1 Missing Observations and Denominator Integrity
In paired block `task_08_s789_r0`:
- Condition B suffered an HTTP 503 Service Unavailable error after a 58.2-second provider timeout.
- The raw cassette correctly logged `infra_success = False`, `task_success = False`, `latency_ms = 58238.9987`, and `prompt_tokens = None`, `total_reported_tokens = None`, `estimated_cost_usd = None`.
- **Audit Check:** Continuous metrics for tokens and cost were **not** silently imputed as zero; they were appropriately omitted, restricting paired continuous token/cost comparisons to $N=119$.
- **Correction Applied:** In earlier reports, latency was reported on $N=120$ (including B's 58.2s timeout), whereas tokens and cost were reported on $N=119$. This inflated Condition C's perceived latency advantage over Condition B to 2,249.7 ms. When evaluated on the **exact same 119 clean blocks**, Condition B's mean latency is 7,905.9 ms, reducing Condition C's advantage to **1,807.3 ms** ($p = 0.0010$).

### 4.2 Comprehensive Continuous Metric Summary

#### Clean Blocks ($N=119$ Paired Blocks)

| Metric | Condition A (Mean ± SD) | Condition B (Mean ± SD) | Condition C (Mean ± SD) | Paired Contrast C vs B ($\Delta$, 95% CI, $p$) | Paired Contrast B vs A ($\Delta$, 95% CI, $p$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Wall Latency (ms)** | $9,077.2 \pm 3,745.0$ | $7,905.9 \pm 4,960.9$ | **$6,098.6 \pm 4,642.6$** | $\Delta = -1,807.3\text{ ms}\;[-2,865, -749]$<br>($p = 0.0010$ two-tailed) | $\Delta = -1,171.3\text{ ms}\;[-2,423, +80]$<br>($p = 0.0664$ two-tailed) |
| **Prompt Tokens** | $11,970.1 \pm 1,328.6$ | **$6,607.0 \pm 2,130.4$** | $6,957.4 \pm 2,746.4$ | $\Delta = +350.4\text{ tokens}\;[-36, +737]$<br>($p = 0.0756$ two-tailed; $p = 0.9622$ one-tailed) | $\Delta = -5,363.1\text{ tokens}\;[-5,814, -4,912]$<br>($p < 10^{-15}$) |
| **Total Tokens** | $12,853.3 \pm 1,219.0$ | **$6,806.5 \pm 2,168.1$** | $7,115.7 \pm 2,779.6$ | $\Delta = +309.3\text{ tokens}\;[-96, +715]$<br>($p = 0.1343$ two-tailed) | $\Delta = -6,046.9\text{ tokens}\;[-6,483, -5,611]$<br>($p < 10^{-15}$) |
| **Estimated Cost ($)** | $\$0.006994 \pm 0.002873$ | $\$0.004357 \pm 0.001426$ | **$\$0.004192 \pm 0.002241$** | $\Delta = -\$0.000165\;[-\$0.000536, +\$0.000205]$<br>($p = 0.3774$ two-tailed) | $\Delta = -\$0.002637\;[-\$0.003180, -\$0.002094]$<br>($p < 10^{-15}$) |

#### Operational Population ($N=120$ Paired Blocks)
- **Condition A Latency:** Mean $9,088.4 \pm 3,732.1\text{ ms}$ (Median: 9,554.2 ms)
- **Condition B Latency:** Mean $8,325.4 \pm 7,046.2\text{ ms}$ (Median: 6,368.4 ms; includes 58,239.0 ms provider timeout)
- **Condition C Latency:** Mean $6,075.7 \pm 4,635.8\text{ ms}$ (Median: 5,055.7 ms)
- **Paired Latency Contrast C vs B ($N=120$):** Mean difference $-2,249.7\text{ ms}$ ($p = 8.87 \times 10^{-6}$).

---

## 5. Bootstrap Resampling & Estimand Formulation

To evaluate stability across benchmark tasks, two 10,000-replicate task-cluster bootstrap procedures were executed (resampling task clusters with replacement and retaining all 5 seed blocks per sampled task):

### 5.1 Unstratified Task-Cluster Bootstrap (10,000 Replicates)
- **Sampling Scheme:** Resamples $K=24$ task clusters uniformly with replacement from all 24 tasks.
- **Estimand:** Expected risk difference across an unconstrained universe of interactive shopping tasks with arbitrary, unconstrained proportions of clarification, compound, and single-turn tasks.
- **Results:**
  - $B - A$: Mean $+6.66\%$, 95% Percentile CI: **$[-0.83\%, +15.83\%]$** (spans zero).
  - $C - B$: Mean $-5.83\%$, 95% Percentile CI: **$[-15.00\%, +0.83\%]$** (spans zero).
  - $C - A$: Mean $+0.83\%$, 95% Percentile CI: **$[-2.50\%, +5.00\%]$** (spans zero).
- **Substantive Reason Intervals Span Zero:** Random draws can sample 0 or 8+ clarification tasks. Because all non-infrastructure variance is concentrated in Tasks 22–25, any bootstrap draw containing zero clarification tasks yields $B - A = 0$ and $C - B = 0$.

### 5.2 Construct-Stratified Task-Cluster Bootstrap (10,000 Replicates)
- **Sampling Scheme:** Resamples task clusters with replacement *within* fixed construct strata: 9 from B-Primary, 9 from C-Primary, 2 from A-Primary, and 4 from Neutral (Clarification).
- **Estimand:** Expected risk difference conditional on the fixed benchmark construct taxonomy.
- **Results:**
  - $B - A$: Mean $+6.66\%$, 95% Percentile CI: **$[+1.67\%, +11.67\%]$** (strictly positive).
  - $C - B$: Mean $-5.83\%$, 95% Percentile CI: **$[-10.83\%, -0.83\%]$** (strictly negative).
  - $C - B_{\text{MC}}$: Mean $-6.72\%$, 95% Percentile CI: **$[-11.67\%, -1.68\%]$** (strictly negative).
  - $C - A$: Mean $+0.83\%$, 95% Percentile CI: **$[-2.50\%, +5.00\%]$** (spans zero).
- **Substantive Reason Intervals Do Not Span Zero:** Every bootstrap draw is guaranteed to sample exactly 4 clarification task clusters, preserving the clarification domain weight (4/24) where Condition B consistently outperforms C and A.

---

## 6. Statistical Conclusion Hierarchy

The audited findings are organized into a strict five-level evidentiary hierarchy:

```
+---------------------------------------------------------------------------------------------------+
| LEVEL A: PRIMARY OPERATIONAL INTENT-TO-TREAT (N=120)                                              |
| B vs A: RD = +6.67 pp, p_raw = 0.0215, p_adj = 0.0645  --> NOT STATISTICALLY SIGNIFICANT        |
| C vs B: RD = -5.83 pp, p_raw = 0.0391, p_adj = 0.0781  --> NOT STATISTICALLY SIGNIFICANT        |
| C vs A: RD = +0.83 pp, p_raw = 1.0000, p_adj = 1.0000  --> NOT STATISTICALLY SIGNIFICANT        |
+---------------------------------------------------------------------------------------------------+
                                                  |
+---------------------------------------------------------------------------------------------------+
| LEVEL B: SECONDARY MODEL-CONDITIONAL CLEAN-BLOCK (N=119)                                          |
| B vs A: RD = +7.56 pp, p_raw = 0.0039, p_adj = 0.0117  --> STATISTICALLY SIGNIFICANT (B > A)    |
| C vs B: RD = -6.72 pp, p_raw = 0.0078, p_adj = 0.0156  --> STATISTICALLY SIGNIFICANT (B > C)    |
| C vs A: RD = +0.84 pp, p_raw = 1.0000, p_adj = 1.0000  --> NOT STATISTICALLY SIGNIFICANT        |
+---------------------------------------------------------------------------------------------------+
                                                  |
+---------------------------------------------------------------------------------------------------+
| LEVEL C: UNSTRATIFIED TASK-CLUSTER BOOTSTRAP SENSITIVITY (K=24 Clusters, 10,000 Reps)             |
| B - A: 95% CI [-0.83%, +15.83%] (Spans Zero)                                                      |
| C - B: 95% CI [-15.00%, +0.83%] (Spans Zero)                                                      |
| Conclusion: Generalization sensitive to arbitrary benchmark task composition.                     |
+---------------------------------------------------------------------------------------------------+
                                                  |
+---------------------------------------------------------------------------------------------------+
| LEVEL D: CONSTRUCT-STRATIFIED TASK-CLUSTER BOOTSTRAP (Fixed Construct Mixture, 10,000 Reps)       |
| B - A: 95% CI [+1.67%, +11.67%] (Strictly Positive)                                              |
| C - B: 95% CI [-10.83%, -0.83%] (Strictly Negative)                                              |
| Conclusion: Robust advantage conditional on benchmark construct distribution.                    |
+---------------------------------------------------------------------------------------------------+
                                                  |
+---------------------------------------------------------------------------------------------------+
| LEVEL E: EXPLORATORY PROTOCOL V3 CO-PRIMARY DECISION RULE (Inherited Section 13.1)                 |
| Endpoint 1 (Non-Inferiority): Delta = -0.0583 < -0.0500 (Lower bound -11.77% << -5.0%) --> FAILED |
| Endpoint 2 (Input Token Superiority): +350.4 tokens in C (p = 0.9622 one-tailed)        --> FAILED |
| Verdict: INCONCLUSIVE_OR_NEGATIVE (Failed both co-primary endpoints)                             |
+---------------------------------------------------------------------------------------------------+
```

---

## 7. Publication Qualifications & Academic Drafting Constraints

The **PASS WITH QUALIFICATIONS** verdict imposes four mandatory constraints on academic manuscript drafting:

1. **Strict Operational Multiplicity Transparency:**
   The paper must explicitly report that under primary operational intent-to-treat ($N=120$), Condition B's success advantage does **not** reach statistical significance at $\alpha = 0.05$ after Holm-Bonferroni correction ($p_{\text{adj}} = 0.0645$ vs A; $p_{\text{adj}} = 0.0781$ vs C). Authors must not report unadjusted p-values ($0.0215$ or $0.0391$) as primary evidence of statistical significance. Statistically significant superiority is confined to the secondary model-conditional sensitivity analysis ($N=119$).

2. **Clarification Domain Attribution:**
   Authors must explicitly state that **100% of the non-infrastructure success difference between conditions is concentrated in the 4 clarification tasks (Tasks 22–25; 20 blocks)**. Across the remaining 20 canonical tasks (100 blocks), all three conditions achieved 100% success (except for the single HTTP 503 error on B). Claims of "general architectural superiority" must be qualified as domain-specific conversational safety under underspecified user requests.

3. **Associational Latency Framing:**
   Condition C's wall latency reduction ($-1,807.3\text{ ms}$ on clean blocks, 22.9% reduction, $p = 0.0010$) must be characterized as an **observed empirical association**, not proven causal attribution. Because conditions differed across prompt composition, tool surface, progressive disclosure, and grouped read batching, causal isolation of individual mechanisms requires future factorial ablation.

4. **Protocol Provenance Transparency:**
   The paper must clarify that the Protocol V3 Section 13.1 co-primary framework (`INCONCLUSIVE_OR_NEGATIVE`) and the OD-05 proposed non-inferiority margin ($\Delta_{\text{NI}} \le 0.05$) represent inherited exploratory benchmarks, as they were not formally re-registered in Protocol V3.1.

---

## 8. Cryptographic Registry & Frozen Manifest Verification

### 8.1 Deliverables Produced

| Artifact File | Role | SHA-256 Checksum |
| :--- | :--- | :--- |
| `docs/G4_10_1_6_3_INDEPENDENT_STATISTICAL_CONSISTENCY_AUDIT.md` | Master consistency audit report | *Computed upon write* |
| `docs/g4_10_1_6_3_statistical_results.json` | Versioned reconciled statistical results | `1570bc6c47b019ca2a9c344b76d0c3a8dd7e865a774218dfd45f1c3eeba04919` |
| `docs/g4_10_1_6_3_paired_comparison_results.json` | Versioned symmetrical paired comparisons | `1b36a8b65c60ae255befd041ad471c65f79d54378e872a28e76300da9b10a432` |
| `docs/g4_10_1_6_3_task_level_results.json` | Versioned 24-task granular results | `78ebb17e99f9568e877b8e2d4a2137345c90b5d931950ca7b626ea8dfc2fe876` |
| `scripts/analysis/generate_g4_10_1_6_3_deliverables.py` | Deliverables generator script | `0ef04066929a05ff6474df61dcba753239a5ec95fbe8e45bf48ee6f5950d3a51` |

### 8.2 Historical Evidence Preservation

| File | Historical Milestone | SHA-256 Checksum | Status |
| :--- | :--- | :--- | :--- |
| `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` | G4.10.1.5.3 Reconciled Dataset | `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327` | Verified Unchanged |
| `docs/g4_10_1_5_1_unified_v31_paired_blocks.json` | G4.10.1.5.1 Paired Blocks | `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b` | Verified Unchanged |
| `docs/G4_10_1_6_STATISTICAL_ANALYSIS_REPORT.md` | G4.10.1.6 Report | `d209a5e54daeab775a8fcb880022b20b96ba3c833c5248b5c563fe64b7d5c031` | Verified Unchanged |
| `docs/G4_10_1_6_1_STATISTICAL_REVIEW_AND_CORRECTIONS.md` | G4.10.1.6.1 Review | `76636e603a3449704c268f81742023fdacdd6532e8d5f70ee16440bec7d78ede` | Verified Unchanged |
| `docs/G4_10_1_6_2_FINAL_STATISTICAL_AND_RESEARCH_READINESS_REPORT.md` | G4.10.1.6.2 Final Report | `2f4b58bd1da184ae0c1a463e9542526c9ed3c47b4a90dc77c7c64c9a6b353b8b` | Verified Unchanged |
| `docs/g4_v31_experiment_manifest.json` | Source Freeze Manifest (92 entries) | `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` | Verified Invariant (0 mismatches) |

---

## 9. Conclusion

Milestone **G4.10.1.6.3** concludes the confirmatory statistical audit. Every mathematical, numerical, and structural inconsistency across prior reporting has been eliminated. The empirical dataset is fully reproducible, mathematically verified, and certified for academic paper drafting under the publication qualifications established herein.

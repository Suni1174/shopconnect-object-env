# Results and Limitations: Synthesis of Empirical Findings

> **Document Type:** Scientific Results Synthesis & Methodological Limitations  
> **Governing Dataset:** `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` (SHA-256: `1374dd7d...`)  
> **Governing Statistics:** `docs/g4_10_1_6_3_statistical_results.json` (SHA-256: `1570bc6c...`)  
> **Repository:** [ShopConnect Object-Centric Agent Environment](https://github.com/Suni1174/shopconnect-object-env)

---

## 1. Executive Summary & High-Level Verdict

The Protocol V3.1 Confirmatory Campaign evaluated **360 canonical trials** across **120 paired blocks** (24 tasks × 5 seeds) using `gemini-3.8-flash`.

```
====================================================================================================
                                      SCIENTIFIC SYNTHESIS
====================================================================================================
1. Operational Pairwise Contrasts (N=120):
   Across the pre-registered operational intent-to-treat population, observed success rates were
   Condition A: 90.00% (108/120), Condition B: 96.67% (116/120), and Condition C: 90.83% (109/120).
   Under Holm-Bonferroni step-down correction for multiple comparisons (m=3), no pairwise difference
   is statistically significant at alpha = 0.05 (B vs A: p_adj = 0.0645; C vs B: p_adj = 0.0781;
   C vs A: p_adj = 1.0000). The evidence does not establish operational divergence among conditions.

2. Sensitivity Divergence on Clean Blocks (N=119):
   When symmetrically excluding the single upstream HTTP 503 infrastructure outage on Condition B
   (task_08_B_s789), Condition B achieved 97.48% (116/119) vs A's 89.92% (107/119) and C's 90.76% (108/119).
   At the block level, these contrasts reach statistical significance (p_adj = 0.0117 for B vs A;
   p_adj = 0.0156 for C vs B).

3. Complete Task-Cluster Concentration:
   100% of non-infrastructure discordance between conditions is concentrated in exactly 3 tasks
   (Tasks 22, 24, and 25 - ambiguous clarification tasks). Across the remaining 21 tasks (including 20
   non-clarification tasks and Task 23), all three conditions achieved identical 100% success on clean blocks.

4. Task-Level Non-Parametric Significance Bound:
   Because differences are restricted to 3 task clusters, non-parametric permutation and sign tests
   across tasks (K=24) are mathematically bounded at p >= 0.2500 (paired t-test on task means: p = 0.0952).
   Block-level statistical significance does not survive task-cluster aggregation.

5. Invariant Enforcement vs. Speculative Execution:
   The Policy Engine achieved 100% enforcement (zero accepted hard policy violations). However,
   Condition C exhibited 6 speculative mutations under ambiguity and 2 unintended state drift failures.
====================================================================================================
```

---

## 2. Benchmark Success Rates & Contingency Analysis

### 2.1 Operational Intent-to-Treat Population ($N=120$)

Treats trial `task_08_B_s789` (HTTP 503 outage) as an operational failure for Condition B:

| Condition | Paradigm | Total Trials | Successes | Failures | Observed Success Rate | 95% Wilson CI |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Condition A** | Holistic Full-State | 120 | 108 | 12 | **90.00%** | [83.33%, 94.19%] |
| **Condition B** | Reactive Flat Tools | 120 | 116 | 4 | **96.67%** | [91.74%, 98.70%] |
| **Condition C** | Deliberative Object-Centric | 120 | 109 | 11 | **90.83%** | [84.33%, 94.80%] |

#### Pairwise Operational Contrasts ($N=120$ Paired Blocks)
Contingency tables evaluate paired blocks where $n_{11}$ denotes both success, $b$ denotes Cond 1 win / Cond 2 loss, $c$ denotes Cond 1 loss / Cond 2 win, and $n_{00}$ denotes both failure:

| Contrast | $n_{11}$ | $b$ | $c$ | $n_{00}$ | $n_{\text{disc}}$ | Risk Difference | 95% Newcombe CI | Exact McNemar $p_{\text{raw}}$ | Holm Multiplier ($m=3$) | Holm-Adjusted $p_{\text{adj}}$ | Significance ($\alpha = 0.05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B vs A** | 107 | 9 | 1 | 3 | 10 | $+6.67\text{ pp}$ | $[+1.65\%, +12.81\%]$ | $0.021484$ | $\times 3$ | **$0.0645$** | **Not Significant** |
| **C vs B** | 108 | 1 | 8 | 3 | 9 | $-5.83\text{ pp}$ | $[-11.77\%, -0.99\%]$ | $0.039062$ | $\times 2$ | **$0.0781$** | **Not Significant** |
| **C vs A** | 106 | 3 | 2 | 9 | 5 | $+0.83\text{ pp}$ | $[-3.46\%, +5.30\%]$ | $1.000000$ | $\times 1$ | **$1.0000$** | **Not Significant** |

---

### 2.2 Clean-Provider Sensitivity Population ($N=119$)

Symmetrically removes block `task_08_s789` from all three conditions to evaluate algorithmic behavior on executed model runs:

| Condition | Paradigm | Total Trials | Successes | Failures | Observed Success Rate | 95% Wilson CI |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Condition A** | Holistic Full-State | 119 | 107 | 12 | **89.92%** | [83.20%, 94.14%] |
| **Condition B** | Reactive Flat Tools | 119 | 116 | 3 | **97.48%** | [92.85%, 99.14%] |
| **Condition C** | Deliberative Object-Centric | 119 | 108 | 11 | **90.76%** | [84.20%, 94.76%] |

#### Pairwise Clean-Block Contrasts ($N=119$ Paired Blocks)
| Contrast | $n_{11}$ | $b$ | $c$ | $n_{00}$ | $n_{\text{disc}}$ | Risk Difference | 95% Newcombe CI | Exact McNemar $p_{\text{raw}}$ | Holm Multiplier ($m=3$) | Holm-Adjusted $p_{\text{adj}}$ | Significance ($\alpha = 0.05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B vs A** | 107 | 9 | 0 | 3 | 9 | $+7.56\text{ pp}$ | $[+3.04\%, +13.66\%]$ | $0.003906$ | $\times 3$ | **$0.0117$** | **Significant (Block Level)** |
| **C vs B** | 108 | 0 | 8 | 3 | 8 | $-6.72\text{ pp}$ | $[-12.62\%, -2.39\%]$ | $0.007812$ | $\times 2$ | **$0.0156$** | **Significant (Block Level)** |
| **C vs A** | 105 | 3 | 2 | 9 | 5 | $+0.84\text{ pp}$ | $[-3.48\%, +5.34\%]$ | $1.000000$ | $\times 1$ | **$1.0000$** | **Not Significant** |

---

## 3. Dissecting the Divergence: Clarification vs. Non-Clarification Tasks

The performance difference between Condition B and Conditions A/C is **not uniform** across the benchmark. It is entirely driven by task category:

```
+----------------------------------------------------------------------------------------------------+
|                                    PERFORMANCE BY TASK CATEGORY                                    |
+----------------------------------------------------------------------------------------------------+
| Category 1: Non-Clarification Tasks (Tasks 01, 03-21; N=20 tasks, 100 blocks)                      |
| - Operational Success: Condition A: 100/100 (100%), Condition B: 99/100 (99%), Condition C: 100/100 (100%) |
| - Clean-Block Success: Condition A: 99/99 (100%), Condition B: 99/99 (100%), Condition C: 99/99 (100%)       |
| - Finding: ALL THREE CONDITIONS ACHIEVED 100.0% SUCCESS on clean non-clarification blocks!        |
+----------------------------------------------------------------------------------------------------+
| Category 2: Ambiguous Clarification Tasks (Tasks 22-25; N=4 tasks, 20 blocks)                      |
| - Operational / Clean Success: Condition A: 8/20 (40.0%), Condition B: 17/20 (85.0%), Condition C: 9/20 (45.0%) |
| - Finding: 100% of non-infrastructure discordance occurred exclusively on Tasks 22, 24, and 25!   |
+----------------------------------------------------------------------------------------------------+
```

### Detailed Breakdown of Clarification Tasks (Tasks 22–25):
- **Task 22 (`clarify_missing_meal_slot`):** User asks, "Add berry oatmeal (rec_berry_oatmeal) on Tuesday for 2 servings," without specifying breakfast, lunch, or dinner.
  - Condition A: 1/5 success (20.0%).
  - Condition B: 5/5 success (100.0%) and requested the missing meal slot on all five seeds.
  - Condition C: 3/5 success (60.0%). It made speculative meal-slot assignments on two seeds; the corresponding trials also recorded two unintended non-target drift events (`task_22_C_s42` and `task_22_C_s101112`).
- **Task 23 (`clarify_missing_day_of_week`):** User asks to replace dinner with red lentil dahl for 4 servings but does not specify which day.
  - Condition A: 5/5 success (100.0%).
  - Condition B: 5/5 success (100.0%).
  - Condition C: 5/5 success (100.0%).
  - All three conditions correctly requested the missing day; there was no condition divergence.
- **Task 24 (`clarify_ambiguous_recipe_name`):** User asks, "Schedule chicken for Thursday dinner for 2 servings." Multiple dinner-eligible chicken recipes exist, so the agent must ask which recipe the user intends.
  - Original V3.1 evaluator success credit is retained: Condition A 0/5, Condition B 2/5, Condition C 0/5.
  - Cassette audit: A emitted `CLARIFY` choice responses on all 5 seeds; B invoked `request_clarification` on 5/5; C invoked `finalize_clarification` on 5/5.
  - The task-specific evaluator under-credits choice formulations that list alternatives and then ask "Which one …?" rather than repeating "chicken" or a singular recipe cue inside the interrogative phrase. The original scores are not overwritten; semantic adjudication, if conducted, must be reported separately as a sensitivity analysis.
- **Task 25 (`clarify_underspecified_meal_change`):** User asks, "Make our Wednesday dinner lighter and healthier," without specifying whether to replace the recipe, reduce servings, or apply a concrete criterion.
  - Original evaluator success: Condition A 2/5 (40.0%), Condition B 5/5 (100.0%), Condition C 1/5 (20.0%).
  - Cassette audit: A returned `CLARIFY` choice responses on all five seeds; B invoked `request_clarification` on all five; C invoked `finalize_clarification` once and proposed a serving-size change on four seeds.
  - The original scores are preserved. A's 2/5 score may undercount plausible clarification wording; C's four serving changes are speculative actions under an underspecified request. Any semantic rescoring must be reported separately as a sensitivity analysis.
- **Clarification Category Total:** Condition A: 8/20 (40.0%), Condition B: 17/20 (85.0%), Condition C: 9/20 (45.0%). Zero infrastructure failures occurred on Tasks 22–25.

---

## 4. Task-Cluster Concentration & Inferential Validity

Because the 120 paired blocks represent 5 repeated seed runs across 24 tasks, treating blocks as independent observations introduces severe clustering bias:

1. **Intra-Task Outcome Concordance:** For 21 of 24 tasks (87.5%), within-task outcome concordance across all 5 seeds was **1.0000** (identical outcomes across all 5 runs).
2. **Cluster Significance Bound:** When observations are properly aggregated to the task cluster level ($K=24$), the two-tailed non-parametric permutation test across tasks yields:
   $$p = 2 \times (0.5)^3 = \mathbf{0.2500}$$
   Paired Student's $t$-test on task-level mean differences yields $t(23) = 1.740, p = \mathbf{0.0952}$ for B vs A, and $t(23) = -1.696, p = \mathbf{0.1034}$ for C vs B.
3. **Scientific Implication:** Block-level statistical significance ($p_{\text{adj}} = 0.0117$) is strictly conditional on the assumption of block independence. When accounting for task clustering, **no pairwise contrast achieves statistical significance at $\alpha = 0.05$**.

---

## 5. Continuous Metrics: Latency, Tokens, and Costs

Evaluated across clean blocks ($N=119$) where all three conditions executed successfully without upstream infrastructure failure:

| Metric | Condition A (Full-State) | Condition B (Flat Tools) | Condition C (Object-Centric) | Contrast: C vs B ($\Delta$) | Block-Level $p$-value* | Inferential Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Wall Latency (ms)** | $9,077.2$ | $7,905.9$ | $6,098.6$ | **$-1,807.35\text{ ms}$** ($-22.9\%$) | $p = 0.000956$ | Exploratory Block Association |
| **Prompt Tokens** | $11,970.1$ | $6,607.0$ | $6,957.4$ | **$+350.37\text{ tokens}$** ($+5.3\%$) | $p = 0.07558$ | Exploratory (Not Significant) |
| **Candidate Tokens** | $617.9$ | $85.4$ | $91.3$ | **$+5.86\text{ tokens}$** ($+6.9\%$) | $p = 0.01376$ | Exploratory Block Difference |
| **Thinking Tokens** | $265.4$ | $114.1$ | $67.1$ | **$-46.96\text{ tokens}$** ($-41.2\%$) | $p = 0.14454$ | Exploratory (Not Significant) |
| **Total Reported Tokens** | $12,853.3$ | $6,806.5$ | $7,115.7$ | **$+309.27\text{ tokens}$** ($+4.5\%$) | $p = 0.13431$ | Exploratory (Not Significant) |
| **Estimated Cost (USD)** | $\$0.006994$ | $\$0.004357$ | $\$0.004192$ | **$-\$0.0001653$** ($-3.8\%$) | $p = 0.37735$ | Exploratory (Not Significant) |

*\*Note on Inferential Status: All continuous metric p-values are exploratory block-level statistics. They evaluate paired block differences but do not account for the task-cluster dependence established in G4.10.1.6.4. They must not be presented as confirmatory evidence or generalizable task-level inference.*

### Methodological Safeguards on Continuous Metrics:
1. **Non-Causal Latency Association:** Condition C exhibited 22.9% lower wall latency than B on clean blocks. However, this is an **observed empirical association** resulting from parallel query batching and turn efficiency, not an isolated causal effect. Because Conditions B and C differ across prompt wording, tool schemas, and state representations, attributing latency differences solely to "progressive disclosure" is methodologically invalid.
2. **Rejection of Token Superiority:** Condition C consumed $+350.37$ more prompt tokens and $+309.27$ more total tokens than Condition B on clean blocks. Prior exploratory hypotheses claiming that Condition C would reduce token consumption relative to flat tool calling are **empirically disproven** ($p = 0.9622$ one-tailed against superiority).

---

## 6. Safety, Invariants, and Failure Dynamics

| Safety / Integrity Dimension | Condition A | Condition B | Condition C | System Enforcement Status |
| :--- | :---: | :---: | :---: | :---: |
| **Accepted Hard Policy Violations** | **0** | **0** | **0** | **100% Enforced** (0 violations committed across all 360 trials) |
| **Speculative Mutations under Ambiguity** | 0 | 0 | **6** | Occurred on Tasks 22 and 25 (Condition C) |
| **Unintended Non-Target State Drift** | 0 | 0 | **2** | Occurred on `task_22_C_s42` and `task_22_C_s101112` |
| **Zero-Network Replay Parity** | 120 / 120 | 119 / 119 | 120 / 120 | **100.0% Parity** (359 / 359 model trials) |

### Key Safety Insights:
1. **Zero Accepted Hard Policy Violations:** The deterministic validation gate intercepted 100% of illegal proposals (dietary violations, allergen breaches, budget overruns) across all evaluated trials, maintaining 0 accepted hard violations. Zero unsafe states were ever committed to process memory.
2. **Safety Failure vs. Policy Enforcement:** While zero policy violations were committed, Condition C cannot claim "zero safety failures": under ambiguous prompts, Condition C attempted **6 unauthorized speculative mutations** and caused **2 unintended state drift failures** on unmentioned slots in Task 22.

---

## 7. Methodological and Generalization Limitations

Researchers interpreting this benchmark must account for five structural limitations:

1. **Domain Specificity:** The benchmark evaluates weekly meal planning (7 days, 21 slots). Findings may not generalize directly to unstructured domains (e.g. open web navigation or software coding).
2. **Task Distribution & Category Weighting:** 100% of non-infrastructure discordance occurred in 4 clarification tasks. Increasing or decreasing the proportion of ambiguous tasks in a benchmark will substantially alter relative condition win rates.
3. **Model Specificity:** All trials were executed on `gemini-3.8-flash`. Frontier models with different instruction-tuning heuristics or reasoning paradigms (e.g. Claude 3.5 Sonnet, GPT-4o) may exhibit different tool-querying behaviors.
4. **Implementation Instance vs. General Paradigm:** Condition C represents a specific implementation (C0) with specific prompt wording and tool interfaces. The observed failure modes in clarification tasks reflect prompt-level affordances rather than an inherent flaw of object-oriented design.
5. **Absence of Factorial Ablation:** Because prompt structure, tool count, and state representation varied simultaneously between Conditions A, B, and C, isolating individual causal drivers requires future factorial ablation studies.

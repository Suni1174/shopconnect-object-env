# G4.10.1.7 — Final Research Results and Evidence Closeout

## 1. Executive Summary

This closeout document establishes the authoritative, internally consistent, and final research record for the ShopConnect Protocol V3.1 Confirmatory Benchmark. It consolidates and reconciles findings across all confirmatory milestones:
- **G4.10.1.5.3:** Final V3.1 dataset reconciliation and Condition C drift audit
- **G4.10.1.6.2:** Final statistical and research readiness report
- **G4.10.1.6.3:** Independent statistical consistency audit
- **G4.10.1.6.4:** Cluster dependence and inferential validity audit
- **G4.10.1.6.4.1:** Final inferential reporting errata

All results documented herein have been verified directly against the underlying 360 trial records, 120 paired blocks, execution checkpoints, and offline replay cassettes. This document serves as the permanent baseline for project archival, Git release, and academic manuscript drafting.

### Core Scientific Findings:
1. **Ambiguity as the Decisive Divergence Axis:** Under clear, fully specified user requests (Tasks 01–21), all three LLM interaction architectures achieve near-perfect execution (100.0% clean-block success across 100 paired blocks). The architectures diverge decisively under **task ambiguity and underspecification** (Tasks 22–25):
   - **Condition B (Reactive Flat Tool Calling):** Achieves **85.0% accuracy (17/20)** under ambiguity with zero state drift and zero unauthorized speculative mutations, supported by its dedicated `clarify_intent` conversational affordance (20/20 invocations).
   - **Condition C (Deliberative Object-Centric):** Delivers a **22.9% reduction in wall latency on clean blocks** (6,098.6 ms vs. 7,905.9 ms, $p = 0.0010$) with competitive token usage, but exhibits a behavioral vulnerability to speculative mutation under ambiguity (6 unauthorized commits, 2 unintended state drift events, achieving only **45.0% accuracy**).
   - **Condition A (Holistic Full-State Generation):** Incurs massive token overhead (~45–47% higher total tokens) and higher latency without accuracy benefits (**40.0% accuracy** under ambiguity).
2. **Inferential Duality:** 
   - Under the primary **Operational Intent-to-Treat ($N=120$)** framework, Condition B's higher observed success (96.67% vs. 90.00% in A and 90.83% in C) **does not achieve statistical significance after Holm-Bonferroni correction** ($p_{\text{adj}} = 0.0645$ for B vs A; $p_{\text{adj}} = 0.0781$ for C vs B).
   - Under the secondary **Clean-Provider Sensitivity ($N=119$)** framework, Condition B achieves statistically significant block-level superiority ($p_{\text{adj}} = 0.0117$ vs A; $p_{\text{adj}} = 0.0156$ vs C). However, this significance relies strictly on the assumption of block-level independence; when aggregated to the task cluster level ($K=24$), the difference is not statistically significant ($p = 0.2500$ exact permutation; $p = 0.0952$ paired t-test) because 100% of the non-infrastructure difference is concentrated in just three tasks.

---

## 2. Canonical Benchmark Description

The Protocol V3.1 Confirmatory Benchmark is an offline-reproducible, paired-block evaluation of tool-augmented LLM interaction paradigms within an e-commerce meal-planning and grocery environment:

- **Benchmark Tasks:** Exactly **24 canonical tasks** (Tasks 01 and Tasks 03–25 inclusive). Task 02 is a pilot characterization task and is permanently excluded from the confirmatory dataset.
- **Canonical Seeds:** Exactly **5 canonical seeds**: `[42, 123, 456, 789, 101112]`.
- **Experimental Conditions:** Exactly **3 interaction architectures**:
  - **Condition A:** Holistic full-state generation (generates complete meal plan and basket state per turn).
  - **Condition B:** Reactive flat tool calling (fine-grained tool calls: item lookup, recipe lookup, plan update, basket modify, clarify intent).
  - **Condition C:** Deliberative object-centric progressive disclosure (read-only queries, staged mutation proposals, object validation, terminal commit/reject).
- **Execution Units:**
  - $24 \text{ tasks} \times 5 \text{ seeds} \times 3 \text{ conditions} = \mathbf{360} \text{ canonical trial identities}$.
  - $24 \text{ tasks} \times 5 \text{ seeds} = \mathbf{120} \text{ paired blocks}$ (each block executes Conditions A, B, and C under the same task and seed).
- **Model Configuration:** Fixed model `gemini-3.8-flash` via Google GenAI SDK. Reasoning effort anchored via `thinking_level='medium'`. Temperature omitted per provider specification for reasoning models. Fixed max output tokens: 2,048.
- **Zero-Network Offline Replay:** All 360 canonical trials were recorded into raw JSON cassettes. 359 model-executed trials were replayed offline with zero external network access via `CacheReplayProvider`, achieving **100.0% replay parity** (exact bit-for-bit trajectory, tool call, token, and state-hash matches). Exactly 1 trial (`task_08_B_s789_r0_att0`) suffered an upstream HTTP 503 Service Unavailable timeout and could not be replayed.

---

## 3. Final Condition Comparison & Success Metrics

### 3.1 Authoritative Success Matrix

| Population Scope | Paired Blocks | Condition A (Holistic Full-State) | Condition B (Reactive Flat Tool) | Condition C (Deliberative Object-Centric) | Inferential Interpretation & Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Non-Clarification (Operational)** | Tasks 01–21 (20 tasks)<br>$N=100$ | **100 / 100 (100.0%)** | **99 / 100 (99.0%)** | **100 / 100 (100.0%)** | **Operational Intent-to-Treat.** Condition B experienced 1 infrastructure failure in `task_08_s789_r0` (HTTP 503 outage). |
| **Non-Clarification (Clean Provider)** | Tasks 01–21 (20 tasks)<br>$N=99$ | **99 / 99 (100.0%)** | **99 / 99 (100.0%)** | **99 / 99 (100.0%)** | **Clean-Provider Sensitivity.** Excludes `task_08_s789_r0` symmetrically. On clean model-executable blocks, non-clarification success is 100% across all conditions. |
| **Clarification Tasks** | Tasks 22–25 (4 tasks)<br>$N=20$ | **8 / 20 (40.0%)** | **17 / 20 (85.0%)** | **9 / 20 (45.0%)** | **Identical in Operational & Clean.** Zero infrastructure failures occurred on Tasks 22–25. Condition B called `clarify_intent` in 20/20 trials. |
| **Complete Benchmark (Operational)** | All 24 Tasks<br>$N=120$ | **108 / 120 (90.00%)**<br>95% Wilson: [83.33%, 94.19%] | **116 / 120 (96.67%)**<br>95% Wilson: [91.74%, 98.70%] | **109 / 120 (90.83%)**<br>95% Wilson: [84.33%, 94.80%] | **Primary Operational Endpoint.** B vs A: $+6.67\text{ pp}$ ($p_{\text{adj}} = 0.0645$); C vs B: $-5.83\text{ pp}$ ($p_{\text{adj}} = 0.0781$). Not statistically significant. |
| **Complete Benchmark (Clean Provider)** | All 24 Tasks<br>$N=119$ | **107 / 119 (89.92%)**<br>95% Wilson: [83.20%, 94.14%] | **116 / 119 (97.48%)**<br>95% Wilson: [92.85%, 99.14%] | **108 / 119 (90.76%)**<br>95% Wilson: [84.20%, 94.76%] | **Secondary Block-Level Sensitivity.** B vs A: $+7.56\text{ pp}$ ($p_{\text{adj}} = 0.0117$); C vs B: $-6.72\text{ pp}$ ($p_{\text{adj}} = 0.0156$). Significant assuming block independence. |

---

## 4. Primary and Sensitivity Inferential Contrasts

### 4.1 Primary Operational Intent-to-Treat Paired Contrasts ($N=120$)

| Pairwise Comparison | $a$ (Both 1) | $b$ (1 Win, 2 Loss) | $c$ (1 Loss, 2 Win) | $d$ (Both 0) | Risk Difference (95% Newcombe CI) | Exact McNemar $p_{\text{raw}}$ | Holm Multiplier | Holm-Adjusted $p_{\text{adj}}$ | Inference ($\alpha = 0.05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Condition B vs A** | 107 | 9 | 1 | 3 | **$+6.67\%\;[+1.65\%, +12.81\%]$** | $0.0215$ | $\times 3$ | **$0.0645$** | **Not Statistically Significant** |
| **Condition C vs B** | 108 | 1 | 8 | 3 | **$-5.83\%\;[-11.77\%, -0.99\%]$** | $0.0391$ | $\times 2$ | **$0.0781$** | **Not Statistically Significant** |
| **Condition C vs A** | 106 | 3 | 2 | 9 | **$+0.83\%\;[-3.46\%, +5.30\%]$** | $1.0000$ | $\times 1$ | **$1.0000$** | **Not Statistically Significant** |

*Core Methodological Takeaway:* Under primary intent-to-treat standards with pre-registered familywise multiplicity control, **no interaction architecture is statistically significantly superior to any other in operational benchmark execution**.

### 4.2 Secondary Model-Conditional Clean-Block Contrasts ($N=119$)

| Pairwise Comparison | $a$ (Both 1) | $b$ (1 Win, 2 Loss) | $c$ (1 Loss, 2 Win) | $d$ (Both 0) | Risk Difference (95% Newcombe CI) | Exact McNemar $p_{\text{raw}}$ | Holm Multiplier | Holm-Adjusted $p_{\text{adj}}$ | Inference ($\alpha = 0.05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Condition B vs A** | 107 | 9 | 0 | 3 | **$+7.56\%\;[+3.04\%, +13.66\%]$** | $0.0039$ | $\times 3$ | **$0.0117$** | **Statistically Significant ($B > A$)** |
| **Condition C vs B** | 108 | 0 | 8 | 3 | **$-6.72\%\;[-12.62\%, -2.39\%]$** | $0.0078$ | $\times 2$ | **$0.0156$** | **Statistically Significant ($B > C$)** |
| **Condition C vs A** | 105 | 3 | 2 | 9 | **$+0.84\%\;[-3.48\%, +5.34\%]$** | $1.0000$ | $\times 1$ | **$1.0000$** | **Not Statistically Significant** |

*Core Methodological Takeaway:* The clean-block result constitutes **secondary sensitivity evidence under ideal infrastructure**. It cannot be cited as confirmatory proof because it relies on post hoc exclusion of an infrastructure outage and assumes block-level independence.

---

## 5. Task-Cluster Findings & Small-Cluster Robustness ($K=24$)

### 5.1 Extreme Concentration of Architectural Differences
A forensic audit across all 24 tasks confirms that performance differences are heavily localized:
- **Zero Difference in 21 Tasks (87.5% of Benchmark):** Across Tasks 01, 03–07, 09–21, and 23, all three conditions achieved 100% clean-block success ($b=0, c=0$).
- **100% of Non-Infrastructure Differences in 3 Tasks (12.5% of Benchmark):**
  - All 9 clean discordant blocks for B vs A ($b=9, c=0$) occur in **Task 22** (4 blocks), **Task 24** (2 blocks), and **Task 25** (3 blocks).
  - All 8 clean discordant blocks for C vs B ($b=0, c=8$) occur in **Task 22** (2 blocks), **Task 24** (2 blocks), and **Task 25** (4 blocks).
  - The 5 discordant blocks for C vs A ($b=3, c=2$) occur in **Task 22** (2 wins for C) and **Task 25** (1 win for C, 2 wins for A).

### 5.2 Small-Cluster Statistical Tests ($K=24$ Tasks)
When the analysis treats the task cluster as the unit of independent observation ($\bar{y}_k \in [0, 1]$), the degrees of freedom are governed by $K=24$ rather than $N=119$:

| Method | Level of Aggregation | Condition B vs A | Condition C vs B | Condition C vs A |
| :--- | :--- | :---: | :---: | :---: |
| **Exact Task-Cluster Permutation Test** | $K=24$ Task Clusters | **$p = 0.2500$** | **$p = 0.2500$** | **$p = 1.0000$** |
| **Exact Task-Level Sign Test** | $K=24$ Task Clusters | **$p = 0.2500$** (3 wins, 0 losses) | **$p = 0.2500$** (0 wins, 3 losses) | **$p = 1.0000$** (1 win, 1 loss) |
| **Exact Task-Level Wilcoxon Signed-Rank** | $K=24$ Task Clusters | **$p = 0.2500$** ($W = 0$) | **$p = 0.2500$** ($W = 0$) | **$p = 1.0000$** ($W = 1$) |
| **Paired Student's t-test on Task Means** | $K=24$ Task Clusters | $t(23) = 1.740, \mathbf{p = 0.0952}$ | $t(23) = -1.696, \mathbf{p = 0.1034}$ | $t(23) = 0.440, \mathbf{p = 0.6641}$ |

*The $p = 0.2500$ Non-Parametric Bound:* Because non-zero differences exist in only $n=3$ task clusters, even if Condition B wins all 3 tasks with 100% dominance ($3 - 0$), the minimum possible two-tailed p-value for any permutation, sign, or Wilcoxon test is:
$$p_{\text{exact}} = 2 \times \left(\frac{1}{2}\right)^3 = \frac{2}{8} = \mathbf{0.2500}$$
A non-parametric test requires at least 6 discordant clusters ($2 \times 0.5^6 = 0.03125$) to reject the null hypothesis at $\alpha = 0.05$. Therefore, **the apparent statistical significance of Condition B ($p_{\text{adj}} = 0.0117$) is entirely dependent on assuming block-level independence**. When task clustering is modeled, cross-task generalizability is not statistically established ($p = 0.0952$ paired t-test; $p = 0.2500$ non-parametric).

---

## 6. Efficiency Metrics & Denominator Alignment

Continuous metrics were evaluated on the common clean-block population ($N=119$) where all three conditions completed valid model executions without infrastructure interruption:

| Metric | Condition A (Mean ± SD) | Condition B (Mean ± SD) | Condition C (Mean ± SD) | Paired Contrast C vs B ($\Delta$, 95% CI, $p$) | Paired Contrast B vs A ($\Delta$, 95% CI, $p$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Clean Wall Latency (ms)** | $9,077.2 \pm 3,745.0$ | $7,905.9 \pm 4,960.9$ | **$6,098.6 \pm 4,642.6$** | $\Delta = -1,807.3\text{ ms}\;[-2,865, -749]$<br>($p = 0.0010$ two-tailed) | $\Delta = -1,171.3\text{ ms}\;[-2,423, +80]$<br>($p = 0.0664$ two-tailed) |
| **Prompt Tokens** | $11,970.1 \pm 1,328.6$ | **$6,607.0 \pm 2,130.4$** | $6,957.4 \pm 2,746.4$ | $\Delta = +350.4\text{ tokens}\;[-36, +737]$<br>($p = 0.0756$ two-tailed; $p = 0.9622$ one-tailed) | $\Delta = -5,363.1\text{ tokens}\;[-5,814, -4,912]$<br>($p < 10^{-15}$) |
| **Total Tokens** | $12,853.3 \pm 1,219.0$ | **$6,806.5 \pm 2,168.1$** | $7,115.7 \pm 2,779.6$ | $\Delta = +309.3\text{ tokens}\;[-96, +715]$<br>($p = 0.1343$ two-tailed) | $\Delta = -6,046.9\text{ tokens}\;[-6,483, -5,611]$<br>($p < 10^{-15}$) |
| **Estimated Cost ($)** | $\$0.006994 \pm 0.002873$ | $\$0.004357 \pm 0.001426$ | **$\$0.004192 \pm 0.002241$** | $\Delta = -\$0.000165\;[-\$0.000536, +\$0.000205]$<br>($p = 0.3774$ two-tailed) | $\Delta = -\$0.002637\;[-\$0.003180, -\$0.002094]$<br>($p < 10^{-15}$) |

*(Note: Under operational $N=120$ latency, Condition B's mean is 8,325.4 ms due to the 58.2s timeout on the HTTP 503 error, yielding an operational latency contrast C vs B of $-2,249.7\text{ ms}$, $p < 10^{-5}$).*

---

## 7. Safety, Policy Invariants & State Integrity

1. **Policy Engine Invariant Preservation (100% Enforcement):**
   Across all 360 canonical trials, exactly **zero committed policy violations** occurred (`committed_policy_violations = 0`). The runtime validation layer strictly prevented invalid meal plans or restricted item transactions across all three conditions.
2. **Speculative Mutations Under Ambiguity:**
   On the four clarification tasks (Tasks 22–25, 20 blocks per condition), where requests were deliberately underspecified:
   - Condition B committed **0 mutation actions** (invoked `clarify_intent` in 20/20 trials).
   - Condition A committed **0 mutation actions**.
   - Condition C committed **6 unauthorized speculative mutation actions** (Task 22 seeds 42 and 101112; Task 25 seeds 123, 456, 789, and 101112), transitioning directly to `COMMIT` instead of asking clarification.
3. **Unintended Non-Target State Drift:**
   - Across the entire 360-trial dataset, exactly **two trials** exhibited persistent unintended state drift (`unintended_non_target_drift = 1`): `task_22_C_s42` and `task_22_C_s101112`.
   - In both trials, Condition C mutated an unrequested meal slot (Tuesday breakfast) on an underspecified prompt. Both trials were evaluated as task failures (`task_success = False`, `actual_outcome = "COMMIT"`).
   - The earlier report's mention of Task 08 drift was a prose typographical error; Task 08 Condition C exhibited zero state drift.

---

## 8. Statistical Assumptions & Methodological Safeguards

The following eleven methodological safeguards govern all scientific interpretations:

1. **Operational Success Numbers:** Operational intent-to-treat success rates must be reported as A = 108/120 (90.00%), B = 116/120 (96.67%), and C = 109/120 (90.83%).
2. **Operational Significance:** Operational pairwise comparisons are **not statistically significant** after Holm-Bonferroni correction ($p_{\text{adj}} = 0.0645$ and $0.0781$).
3. **Clean-Block McNemar Status:** Clean-block McNemar significance ($p_{\text{adj}} = 0.0117$) is strictly **secondary sensitivity evidence under ideal infrastructure**, not confirmatory proof. Its block-level independence assumptions are invalid for generalizing across task definitions.
4. **Task Concentration:** Meaningful success differences are concentrated in **Tasks 22, 24, and 25** (3 tasks). In the other 21 tasks, clean-block success is 100% across all conditions.
5. **Non-Clarification Population Duality:** Non-clarification tasks (Tasks 01–21) must distinguish:
   - Operational ($N=100$): A = 100/100, B = 99/100, C = 100/100.
   - Common clean-provider population ($N=99$): A = 99/99, B = 99/99, C = 99/99.
   The discrepancy is the single HTTP 503 infrastructure failure in `task_08_B_s789_r0`.
6. **No Formal ICC Claims:** Do not claim that an Intra-Cluster Correlation (ICC) was formally estimated, as within-cluster variance is degenerate ($\sigma_w^2 = 0$) on 20 of 24 tasks. Use **"observed within-task outcome concordance"** (100% on 21 of 24 clean tasks).
7. **No Unqualified Shared-Seed Independence Claims:** Marginal seed success rates alone (91.7% to 94.4%) do not prove independence in a crossed $\text{Task} \times \text{Seed}$ design. While matched Cochran's Q tests across seeds show no statistically significant seed main effect ($p \ge 0.17$), cross-task seed dependence and interaction effects remain **insufficiently characterized** due to having $n=1$ trial per cell.
8. **Accurate Bootstrap Estimands:**
   - The **Unstratified Bootstrap (10,000 reps)** resamples the **empirical distribution of the observed benchmark tasks**; its 95% CIs span zero ($B-A: [-0.83\%, +15.83\%]$) because random draws from the empirical pool can draw 0 to 8+ clarification tasks.
   - The **Construct-Stratified Bootstrap (10,000 reps)** resamples within fixed strata, targeting stability **conditional on the benchmark's fixed construct mixture** ($B-A: [+1.67\%, +11.67\%]$).
   - Neither bootstrap establishes unconstrained generalizability to arbitrary task environments.
9. **Associational Latency Framing:** Condition C's clean-block latency reduction ($-1,807.3\text{ ms}$, 22.9%, $p = 0.0010$) is an **observed empirical association**, not proven causal attribution, pending factorial ablation.
10. **Non-Causal Clarification Framing:** Do not attribute Condition B's clarification advantage solely to the `clarify_intent` tool without an ablation; report it as an observed association and discuss competing hypotheses (prompts, loop architecture, evaluator scoring).
11. **Protocol Governance Scope:** The Protocol V3 Section 13.1 co-primary framework (`INCONCLUSIVE_OR_NEGATIVE`) is an **inherited exploratory diagnostic**, not a pre-registered Protocol V3.1 requirement.

---

## 9. Definitive Claims Guidance for Publication

### 9.1 Claims Strictly Supported by Evidence
- **Task Success under Specification:** On well-specified shopping and meal-planning tasks (Tasks 01–21), all three LLM interaction architectures achieve 100% clean-block execution success.
- **Conversational Safety under Ambiguity:** Under underspecified requests, Condition B achieves substantially higher accuracy (85.0% vs. 45.0% in C and 40.0% in A) with zero unauthorized mutations and zero state drift, associated with its dedicated clarification affordance.
- **Latency Efficiency:** Condition C exhibits 22.9% lower wall latency on clean blocks than Condition B ($p = 0.0010$) and 32.8% lower latency than Condition A ($p < 10^{-9}$), associated with parallel query batching and turn efficiency.
- **Token Inefficiency of Full-State Generation:** Condition A consumes ~45–47% more total tokens than Conditions B and C without accuracy benefits.
- **Infrastructure Robustness:** The benchmark achieved 99.7% operational completion (359/360 trials), with 100% replay reproducibility across all model executions.

### 9.2 Claims That Must NOT Be Made
- **DO NOT CLAIM** that Condition B demonstrated "statistically significant operational superiority" over Condition A or C. (Operational comparisons are not significant after Holm correction: $p_{\text{adj}} = 0.0645$ and $0.0781$).
- **DO NOT CLAIM** that clean-block McNemar tests provide "confirmatory proof" of architectural superiority across general tasks. (They are block-level sensitivity tests that ignore task clustering).
- **DO NOT CLAIM** that Condition C achieved "input token superiority" via progressive disclosure. (Condition C consumed $+350.4$ more input tokens than Condition B).
- **DO NOT CLAIM** that parallel querying or progressive disclosure was the sole proven cause of latency reductions without an ablation.
- **DO NOT CLAIM** that the Protocol V3 Section 13.1 co-primary framework was pre-registered for Protocol V3.1.

---

## 10. Authoritative Source and Artifact Registry

All authoritative input datasets, milestone audits, and the final closeout deliverable are locked with verified SHA-256 cryptographic hashes:

| Artifact File | Role in Project Closeout | SHA-256 Checksum | Verification Status |
| :--- | :--- | :--- | :--- |
| `docs/G4_10_1_7_FINAL_RESEARCH_RESULTS_AND_EVIDENCE_CLOSEOUT.md` | Master Final Research Closeout Deliverable | *Computed upon creation* | Generated & Verified |
| `docs/G4_10_1_6_4_1_FINAL_INFERENTIAL_REPORTING_ERRATA.md` | Inferential Reporting Errata Report | `95b08240ea24a75d1d1236ec724e588290dc3158e0c17c5660eaaf965ca507ee` | Verified Invariant |
| `docs/G4_10_1_6_4_CLUSTER_DEPENDENCE_AND_INFERENTIAL_VALIDITY_AUDIT.md` | Cluster Dependence & Validity Audit | `1b594047a87ecf0158b1253ee067f553f05907374b98dcdf4af8949c27f22265` | Verified Invariant |
| `docs/G4_10_1_6_3_INDEPENDENT_STATISTICAL_CONSISTENCY_AUDIT.md` | Consistency Audit Report | `4143160e9f6b91a02e82099ff26257fee855979fff338c522705de7b9d4a456e` | Verified Invariant |
| `docs/g4_10_1_6_3_statistical_results.json` | Reconciled Statistical JSON Dataset | `1570bc6c47b019ca2a9c344b76d0c3a8dd7e865a774218dfd45f1c3eeba04919` | Verified Invariant |
| `docs/g4_10_1_6_3_paired_comparison_results.json` | Reconciled Paired Comparison JSON | `1b36a8b65c60ae255befd041ad471c65f79d54378e872a28e76300da9b10a432` | Verified Invariant |
| `docs/g4_10_1_6_3_task_level_results.json` | Reconciled Task-Level JSON Dataset | `78ebb17e99f9568e877b8e2d4a2137345c90b5d931950ca7b626ea8dfc2fe876` | Verified Invariant |
| `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` | Canonical Reconciled 360-Trial Dataset | `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327` | Verified Invariant |
| `docs/g4_10_1_5_1_unified_v31_paired_blocks.json` | Canonical 120 Paired Blocks Dataset | `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b` | Verified Invariant |
| `docs/G4_10_1_6_2_FINAL_STATISTICAL_AND_RESEARCH_READINESS_REPORT.md` | Final Statistical Report | `2f4b58bd1da184ae0c1a463e9542526c9ed3c47b4a90dc77c7c64c9a6b353b8b` | Verified Invariant |
| `docs/G4_10_1_6_1_STATISTICAL_REVIEW_AND_CORRECTIONS.md` | Statistical Review Report | `76636e603a3449704c268f81742023fdacdd6532e8d5f70ee16440bec7d78ede` | Verified Invariant |
| `docs/G4_10_1_6_STATISTICAL_ANALYSIS_REPORT.md` | Statistical Analysis Report | `d209a5e54daeab775a8fcb880022b20b96ba3c833c5248b5c563fe64b7d5c031` | Verified Invariant |
| `docs/g4_v31_experiment_manifest.json` | Source Freeze Manifest (92 entries) | `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` | Verified Invariant (0 mismatches) |

---

## 11. Final Closeout Conclusion

Milestone **G4.10.1.7** officially closes the research and evidentiary phase of the ShopConnect Object-Centric Agent research project. 

The empirical record is complete, fully reconciled, mathematically verified, and frozen. All numerical and inferential findings across all 24 tasks, 5 seeds, and 3 experimental conditions are permanently locked. The project is fully certified for final testing, archival, Git release, and academic publication drafting under the governance safeguards established in this report.

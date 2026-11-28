# G4.10.1.6.4.1 — Final Inferential Reporting Errata

## Executive Summary & Governance Compliance

This errata document establishes narrow, authoritative inferential corrections to the reporting of the Protocol V3.1 Confirmatory Benchmark, reconciling findings from Milestones G4.10.1.6.3 and G4.10.1.6.4 prior to academic manuscript drafting.

This milestone is strictly offline:
- **Zero** new benchmark trials or live Gemini API calls.
- **Zero** modifications to the 92 frozen runtime source files (manifest root hash invariant: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`).
- **Zero** modifications to historical cassettes or historical datasets (`docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`: `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327`).
- **Zero** alterations to historical milestone reports (all prior reports remain preserved as historical records).
- **Zero** Git commits or pushes.

---

## 1. Authoritative Corrected Reporting Table

The following table presents the definitive, audited success rates across the complete benchmark, distinguishing non-clarification tasks (Tasks 01–21) from clarification tasks (Tasks 22–25) and separating operational intent-to-treat ($N=120$) from the common clean-provider population ($N=119$).

| Benchmark Subpopulation | Task Scope & Blocks | Condition A (Holistic Full-State) | Condition B (Reactive Flat Tool) | Condition C (Deliberative Object-Centric) | Analytical Status & Discrepancy Reconciliation |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Non-Clarification (Operational)** | Tasks 01–21 (20 tasks)<br>$N=100$ Paired Blocks | **100 / 100 (100.0%)** | **99 / 100 (99.0%)** | **100 / 100 (100.0%)** | **Operational Intent-to-Treat.** Condition B experienced 1 infrastructure failure in `task_08_s789_r0` (HTTP 503 outage). A and C succeeded. |
| **Non-Clarification (Clean Provider)** | Tasks 01–21 (20 tasks)<br>$N=99$ Clean Blocks | **99 / 99 (100.0%)** | **99 / 99 (100.0%)** | **99 / 99 (100.0%)** | **Clean-Provider Sensitivity.** Excludes `task_08_s789_r0` symmetrically. On clean model-executable blocks, non-clarification success is 100% across all conditions. |
| **Clarification Tasks** | Tasks 22–25 (4 tasks)<br>$N=20$ Paired Blocks | **8 / 20 (40.0%)** | **17 / 20 (85.0%)** | **9 / 20 (45.0%)** | **Identical across Operational & Clean.** Zero infrastructure failures occurred on Tasks 22–25. Condition B called `clarify_intent` in 20/20 trials. |
| **Total Benchmark (Operational)** | All 24 Tasks<br>$N=120$ Paired Blocks | **108 / 120 (90.00%)**<br>95% Wilson: [83.33%, 94.19%] | **116 / 120 (96.67%)**<br>95% Wilson: [91.74%, 98.70%] | **109 / 120 (90.83%)**<br>95% Wilson: [84.33%, 94.80%] | **Primary Operational Endpoint.** B vs A: $+6.67\text{ pp}$ ($p_{\text{adj}} = 0.0645$); C vs B: $-5.83\text{ pp}$ ($p_{\text{adj}} = 0.0781$). Not statistically significant. |
| **Total Benchmark (Clean Provider)** | All 24 Tasks<br>$N=119$ Clean Blocks | **107 / 119 (89.92%)**<br>95% Wilson: [83.20%, 94.14%] | **116 / 119 (97.48%)**<br>95% Wilson: [92.85%, 99.14%] | **108 / 119 (90.76%)**<br>95% Wilson: [84.20%, 94.76%] | **Secondary Block-Level Sensitivity.** B vs A: $+7.56\text{ pp}$ ($p_{\text{adj}} = 0.0117$); C vs B: $-6.72\text{ pp}$ ($p_{\text{adj}} = 0.0156$). Significant assuming block independence. |

---

## 2. Itemized Reporting Errata & Changed Claims

### Erratum 1: Non-Clarification Success Accounting
- **Previous Imprecise Claim:** Prior summaries colloquially stated that *"all three conditions achieved 100% success across 20 tasks and 100 operational blocks."*
- **Corrected Formulation:**
  - **Operational Intent-to-Treat ($N=100$ blocks):** Condition A achieved **100/100 (100.0%)**, Condition B achieved **99/100 (99.0%)**, and Condition C achieved **100/100 (100.0%)**.
  - **Clean-Provider Population ($N=99$ blocks):** When block `task_08_s789_r0` is symmetrically excluded due to an upstream HTTP 503 Service Unavailable error affecting Condition B, all three conditions achieved **99/99 (100.0%)** success.
  - **Scientific Explanation:** The single failure in Condition B on non-clarification tasks was an external provider 503 error, not an agent execution or policy failure. Authors must distinguish the 99/100 operational count from the 99/99 clean-block count.

### Erratum 2: Intra-Cluster Correlation (ICC) Terminology
- **Previous Imprecise Claim:** Prior drafts mentioned "Intra-Cluster Correlation (ICC)" without providing a formally estimated numerical coefficient $\hat{\rho}$ and standard error.
- **Corrected Formulation:**
  - In 20 of the 24 tasks, within-task outcome variance is degenerate ($\sigma_w^2 = 0$) because all five seeds achieved identical binary outcomes across all conditions.
  - Reporting must avoid asserting a formally estimated ICC unless accompanied by the specific estimator (e.g., ANOVA-based or binary Fleiss-Cuzick estimator) and its confidence interval.
  - Recommended terminology: **"observed within-task outcome concordance"** or **"within-cluster response uniformity"**. In 21 of 24 tasks on clean blocks, observed within-task concordance across all conditions is $100\%$.

### Erratum 3: Cross-Task Seed Dependence Characterization
- **Previous Imprecise Claim:** Stated that cross-task seed dependence is "minimal" based solely on marginal seed success rates (which ranged between 91.7% and 94.4%).
- **Corrected Formulation:**
  - Marginal equivalence across seeds does not establish independence in a crossed $\text{Task} \times \text{Seed}$ design.
  - A formal matched **Cochran's Q test** across the five seeds (matched by task, $df = 4$) yields:
    - Condition A: $Q = 6.400, df = 4, p = 0.1712$ (seed sums: 21, 21, 23, 22, 21)
    - Condition B: $Q = 1.600, df = 4, p = 0.8088$ (seed sums: 23, 23, 23, 23, 24)
    - Condition C: $Q = 1.600, df = 4, p = 0.8088$ (seed sums: 22, 22, 22, 22, 21)
    - Clarification subset (Tasks 22–25): Condition A $p = 0.1712$, Condition B $p = 0.4060$, Condition C $p = 0.8088$.
  - **Required Reporting Caveat:** While matched Cochran's Q tests across the five seeds do not detect statistically significant seed main effects ($p \ge 0.17$), cross-task seed dependence and higher-order $\text{Task} \times \text{Seed}$ interactions **remain insufficiently characterized** due to having exactly one trial per $\text{Task} \times \text{Seed}$ cell ($n=1$). Researchers must acknowledge this design limitation rather than asserting complete cross-task seed independence.

### Erratum 4: Bootstrap Sampling Interpretation
- **Previous Imprecise Claim:** Described the unstratified bootstrap as sampling an "arbitrary clarification-proportion universe."
- **Corrected Formulation:**
  - **Unstratified Task-Cluster Bootstrap (10,000 Replicates):** Resamples $K=24$ task clusters with replacement from the **empirical distribution of the observed benchmark tasks**. It evaluates estimator sensitivity to the specific mix of tasks included in this benchmark campaign. Because random draws can draw 0 to 8+ clarification tasks from the empirical pool, the 95% bootstrap intervals span zero ($B-A: [-0.83\%, +15.83\%]$).
  - **Construct-Stratified Task-Cluster Bootstrap (10,000 Replicates):** Resamples task clusters with replacement *within* the four pre-specified construct strata (9 B-primary, 9 C-primary, 2 A-primary, 4 Neutral/Clarification). It evaluates estimator stability **conditional on the benchmark's fixed construct mixture** (37.5% B-primary, 37.5% C-primary, 8.3% A-primary, 16.7% clarification).
  - **Generalization Boundary:** Neither bootstrap permits unconstrained generalization to arbitrary e-commerce interaction environments without explicit assumptions regarding the prevalence of prompt ambiguity.

### Erratum 5: Non-Causal Framing of Clarification Behavior
- **Previous Imprecise Claim:** Attributed Condition B's 85% clarification accuracy solely to the `clarify_intent` tool.
- **Corrected Formulation:**
  - Condition B achieved 85.0% accuracy (17/20) under ambiguity, compared to 45.0% (9/20) in Condition C and 40.0% (8/20) in Condition A. Condition B invoked `clarify_intent` in 20/20 trials.
  - In the absence of a direct ablation experiment (e.g., evaluating Condition B without `clarify_intent` or Condition C with `clarify_intent`), this performance difference must be described as an **observed empirical association**.
  - Authors must explicitly discuss competing and complementary explanations:
    1. The behavioral affordance of a dedicated `clarify_intent` tool signature.
    2. Differences in condition-specific system prompt instructions and behavioral examples.
    3. Structural differences in agent loops (Condition B's reactive flat tool loop vs. Condition C's proposal/validation state machine).
    4. Evaluator scoring heuristics for clarification and rejection states.

### Erratum 6: Governance and Pre-Registration Scoping
- **Previous Imprecise Claim:** Certain summaries referred to the Protocol V3 Section 13.1 co-primary decision rule as "pre-registered."
- **Corrected Formulation:**
  - A comprehensive protocol audit confirms that **Protocol V3.1 contains no independent re-registration of Section 13.1** or ratification of the Table 17.1 parameter OD-05 ($\Delta_{\text{NI}} \le 0.05$).
  - The Protocol V3 Section 13.1 co-primary framework (`INCONCLUSIVE_OR_NEGATIVE`) is strictly an **inherited exploratory diagnostic benchmark**, not a pre-registered Protocol V3.1 confirmatory mandate.
  - The only pre-registered confirmatory components of Protocol V3.1 are the 24 task specifications, 5 canonical seeds, 3 conditions, interaction budgets, and metric definitions.

---

## 3. Publication-Readiness Recommendation

The empirical and statistical evidence base for Protocol V3.1 is **fully certified for academic manuscript drafting**, subject to the following five publication guidelines:

1. **Primary Headline Result:**
   Report the primary operational intent-to-treat analysis across all 120 paired blocks: Condition B achieved 96.67% success vs. 90.00% (A) and 90.83% (C). State unequivocally that after Holm-Bonferroni correction, **no pairwise contrast achieves statistical significance at $\alpha = 0.05$** ($p_{\text{adj}} = 0.0645$ for B vs A; $p_{\text{adj}} = 0.0781$ for C vs B).
2. **Secondary Sensitivity Result:**
   Report the clean-provider sensitivity analysis ($N=119$) where Condition B achieves statistically significant block-level superiority ($p_{\text{adj}} = 0.0117$ vs A; $p_{\text{adj}} = 0.0156$ vs C). State clearly that this result assumes block-level independence and excludes an upstream infrastructure outage.
3. **Cluster-Level Robustness Reporting:**
   Transparently report that when the analysis aggregates to the task-cluster level ($K=24$), the differences do not reach statistical significance ($p = 0.2500$ exact permutation; $p = 0.0952$ paired t-test) because 100% of the non-infrastructure variance is concentrated in 3 clarification tasks.
4. **Efficiency Trade-Off Framing:**
   Highlight the core empirical trade-off: Condition C delivers a **22.9% reduction in wall latency on clean blocks** (6,098.6 ms vs. 7,905.9 ms, $p = 0.0010$) with competitive token usage, but exhibits speculative mutation risk under ambiguity (45% accuracy). Condition B provides robust conversational safety under ambiguity (85% accuracy with 0 state drift), but exhibits longer latency.
5. **No Universal Superiority Claims:**
   Avoid claiming universal superiority for any single architecture. On well-specified shopping tasks (Tasks 01–21), all three architectures achieve 100% clean-block execution. Architectural choices matter critically when user intent is underspecified.

---

## 4. Cryptographic Baseline Verification

All historical artifacts and the new errata document were verified:

| File Path | Description | SHA-256 Checksum | Verification Status |
| :--- | :--- | :--- | :--- |
| `docs/G4_10_1_6_4_1_FINAL_INFERENTIAL_REPORTING_ERRATA.md` | Master Errata Document | *Computed upon creation* | Generated & Verified |
| `docs/G4_10_1_6_4_CLUSTER_DEPENDENCE_AND_INFERENTIAL_VALIDITY_AUDIT.md` | G4.10.1.6.4 Methodological Audit | `1b594047a87ecf0158b1253ee067f553f05907374b98dcdf4af8949c27f22265` | Verified Invariant |
| `docs/G4_10_1_6_3_INDEPENDENT_STATISTICAL_CONSISTENCY_AUDIT.md` | G4.10.1.6.3 Consistency Audit | `4143160e9f6b91a02e82099ff26257fee855979fff338c522705de7b9d4a456e` | Verified Invariant |
| `docs/g4_10_1_6_3_statistical_results.json` | Reconciled Statistics Dataset | `1570bc6c47b019ca2a9c344b76d0c3a8dd7e865a774218dfd45f1c3eeba04919` | Verified Invariant |
| `docs/g4_10_1_6_3_paired_comparison_results.json` | Reconciled Paired Comparisons | `1b36a8b65c60ae255befd041ad471c65f79d54378e872a28e76300da9b10a432` | Verified Invariant |
| `docs/g4_10_1_6_3_task_level_results.json` | Reconciled Task-Level Results | `78ebb17e99f9568e877b8e2d4a2137345c90b5d931950ca7b626ea8dfc2fe876` | Verified Invariant |
| `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` | Canonical 360-Trial Dataset | `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327` | Verified Invariant |
| `docs/g4_10_1_5_1_unified_v31_paired_blocks.json` | Canonical 120 Paired Blocks | `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b` | Verified Invariant |
| `docs/g4_v31_experiment_manifest.json` | 92 Frozen Source Manifest Entries | `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` | Verified Invariant (0 mismatches) |

---

*Milestone G4.10.1.6.4.1 is complete. Per user instructions, execution has halted following production of this final errata document.*

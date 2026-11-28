# G4.10.1.6.1 — Statistical Inference, Protocol Provenance and Research Interpretation Audit

**Milestone:** G4.10.1.6.1  
**Audit Type:** Statistical Inference, Protocol Provenance, and Scientific Review  
**Protocol Version:** V3.1 Confirmatory  
**Date of Audit:** 2026-11-26  
**Status:** Completed, Independently Reconciled, Cryptographically Pinned  
**Execution Constraints:** Strictly Offline Analysis; Zero Live API Calls; Zero Benchmark Trials; 92 Frozen Manifest Files Invariant; Zero Git Commits/Pushes  

---

## 1. Executive Summary & Audit Governance

This milestone conducts an independent, exhaustive review and reconciliation of the completed **G4.10.1.6 Statistical Analysis** for the ShopConnect Protocol V3.1 Confirmatory Benchmark. 

The audit addresses and resolves six critical methodological, archival, and inferential dimensions:
1. **Model & Generation Configuration:** Corrects the model identity and parameter attribution from `gemini-2.5-flash at temperature 0.0` to the authoritative configuration verified across all 378 cassettes: **`gemini-3.8-flash`**, **`thinking_level: medium`**, **`max_output_tokens: 2048`**, and **`temperature: None`** (`omitted_per_provider_specification`).
2. **Protocol Decision-Rule Provenance:** Traces the co-primary decision rule (Section 13.1 of Protocol V3) through the Protocol V3.1 amendment documents, establishing that the rule and its proposed $\Delta_{\text{NI}} = 0.05$ non-inferiority margin operate as an **inherited exploratory decision framework** from Protocol V3, rather than an independently re-registered V3.1 confirmatory mandate.
3. **Primary Operational vs. Model-Conditional Inference:** Reconciles the primary operational pairwise comparisons ($N=120$) with multiple-comparison controls, demonstrating that while Condition B exhibits the highest operational success (96.67%), its operational contrasts are **nominally significant unadjusted but do NOT reach significance after Holm-Bonferroni correction** ($p_{\text{adj}} = 0.0645$ vs A; $p_{\text{adj}} = 0.0781$ vs C). Conversely, the model-conditional analysis ($N=119$) is properly established as a **sensitivity analysis**, where Condition B's superiority over Condition C is statistically significant ($p_{\text{adj}} = 0.0156$).
4. **Co-Primary Efficiency Endpoint Disentanglement:** Disentangles cumulative prompt/input tokens, cached tokens, uncached tokens, candidate tokens, thinking tokens, total reported tokens, and estimated monetary cost. Demonstrates that Condition C consumed an average of **+350.4 more prompt tokens** ($p = 0.9622$ one-tailed) and **+309.3 more total tokens** than Condition B, failing the input-token superiority endpoint under any legitimate reading.
5. **Cluster-Aware Bootstrap Verification:** Audits the 10,000-replicate task-cluster bootstrap ($K=24$ tasks, seed 42) and introduces a **stratified cluster bootstrap** preserving task-construct proportions (9 B-primary, 9 C-primary, 2 A-primary, 4 Neutral), proving that under the benchmark's fixed construct design, Condition B's advantage is robustly separated from zero (95% CI: $[+1.67\%, +11.67\%]$ vs A; $[-10.83\%, -0.83\%]$ vs C).
6. **Scientific Claim Calibration:** Corrects and calibrates statements regarding semantic safety, clarification performance, object-centric constraint handling, grouped read batching, and architectural risk profiles.

All original G4.10.1.6 artifacts are preserved intact for historical auditability. New, versioned deliverables (`docs/g4_10_1_6_1_*`) have been created and cryptographically registered.

---

## 2. Model and Generation Configuration Audit

### 2.1 Archival Cassette and Manifest Audit

The G4.10.1.6 report text erroneously stated that the benchmark evaluated `gemini-2.5-flash at temperature 0.0`. 

A forensic audit of all **378 cassette files** under `artifacts/confirmatory_v3_1/`, the authoritative reconciled dataset [`docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_10_1_5_3_final_reconciled_v31_dataset.json), and the experiment manifest [`docs/g4_v31_experiment_manifest.json`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_v31_experiment_manifest.json) establishes the true runtime configuration:

| Configuration Parameter | Stated in G4.10.1.6 Report | Actual Runtime Setting in Cassettes | Verification Evidence |
| :--- | :---: | :---: | :--- |
| **Model Name** | `gemini-2.5-flash` | **`gemini-3.8-flash`** | 378 of 378 cassettes (`metadata.model == "gemini-3.8-flash"`). |
| **Thinking Level / Reasoning Effort** | Unstated | **`medium`** | 378 of 378 cassettes (`metadata.thinking_level == "medium"`). |
| **Maximum Output Tokens** | Unstated | **`2048`** | 378 of 378 cassettes (`metadata.max_output_tokens == 2048`). |
| **Sampling Temperature** | `0.0` | **`None` (Omitted)** | 378 of 378 cassettes (`metadata.temperature is None`). |
| **Provider Protocol Status** | Unstated | **`omitted_per_provider_specification`** | Documented protocol deviation in cassette metadata. |

### 2.2 Provider Specification & Justification

Under Google GenAI Gemini 3.8 migration guidelines (`google-genai 3.1.0`), sampling temperature is deprecated and incompatible when reasoning effort (`thinking_level`) is enabled. When `thinking_level = "medium"` is active, the provider specification requires that `temperature` be omitted entirely from `GenerateContentConfig`.

Execution determinism across repetitions is anchored by:
1. Fixed canonical integer trial seeds (`42, 123, 456, 789, 101112`).
2. Pinned reasoning effort (`thinking_level = "medium"`).
3. The recording and cache replay harness (`RecordingProvider` and `CacheReplayProvider`).

**Correction:** All references to `gemini-2.5-flash` and `temperature 0.0` are corrected. The model under test is formally designated as **`gemini-3.8-flash` with thinking level `medium` and max output tokens `2048`**.

---

## 3. Protocol Decision-Rule Provenance

### 3.1 Origin in Protocol V3

The co-primary decision rule applied in G4.10.1.6 originates in Section 13.1 of [`docs/EXPERIMENTAL_PROTOCOL_V3.md`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/EXPERIMENTAL_PROTOCOL_V3.md#L545-L555):
> **Joint Co-Primary Decision Rule (Protocol V3 Section 13.1):**  
> A positive confirmatory conclusion requires that Condition C demonstrates:  
> 1. **Non-inferiority** on the primary efficacy endpoint (Task Success Rate) relative to Condition B with margin $\Delta_{\text{NI}} \le 0.05$; **AND**  
> 2. **Superiority** on the primary efficiency endpoint (Cumulative Input Tokens) relative to Condition B ($p < 0.05$, one-tailed).  
> *If only one co-primary endpoint passes, the overall experimental conclusion is inconclusive or negative.*

### 3.2 Formal Status of the Non-Inferiority Margin ($\Delta_{\text{NI}}$)

Inspection of Protocol V3 Table 17.1 reveals Open Decision **OD-05**:
- **Parameter:** Non-Inferiority Margin ($\Delta_{\text{NI}}$)
- **Status in Protocol V3:** **`OPEN`**
- **Text:** *"In multi-step meal planning, an absolute degradation of >5% in task success represents an unacceptable operational degradation for end users. Propose $\Delta_{\text{NI}} = 0.05$ (5.0 percentage points) on the primary efficacy endpoint. [PROPOSED PARAMETER — REQUIRES FORMAL RESEARCHER APPROVAL prior to confirmatory execution]."*

Prior to the confirmatory campaign, formal researcher sign-off on OD-05 was not ratified as an invariant gate.

### 3.3 Status in Protocol V3.1 Amendment

A comprehensive audit of [`docs/EXPERIMENTAL_PROTOCOL_V3_1.md`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/EXPERIMENTAL_PROTOCOL_V3_1.md) and [`docs/G4_10_1_2_V31_AMENDMENT_RATIONALE.md`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/G4_10_1_2_V31_AMENDMENT_RATIONALE.md) reveals:
- Protocol V3.1 is an amendment addressing **parallel read-only query batching, query budget accounting, immutable snapshot consistency, and Task 01 paired rerun governance**.
- Protocol V3.1 **does NOT contain an independent Statistical Analysis Plan (SAP)** or an explicit re-specification of Section 13.1.
- Protocol V3.1 does not mention or formally lock OD-05.

### 3.4 Governance Determination

Applying Section 13.1 and the $\Delta_{\text{NI}} = 0.05$ margin to the V3.1 campaign is an **inherited exploratory decision framework** from Protocol V3. It provides valuable post-campaign decision guidance, but **it must NOT be described as a formally pre-registered confirmatory mandate of Protocol V3.1**.

---

## 4. Primary Operational and Model-Conditional Analyses

### 4.1 Operational Task Success Analysis ($N=120$ Scheduled Blocks)

All 120 scheduled canonical paired blocks are evaluated under the operational intent-to-treat principle.

```
Condition A (Holistic Full-State):     108 / 120 = 90.00% (95% Wilson CI: [83.33%, 94.22%])
Condition B (Reactive Flat Tool):      116 / 120 = 96.67% (95% Wilson CI: [91.73%, 98.71%])
Condition C (Deliberative Progressive): 109 / 120 = 90.83% (95% Wilson CI: [84.34%, 94.81%])
```

#### Operational Paired Comparisons Table ($N=120$)

| Pairwise Comparison | Concordant Success ($n_{11}$) | Discordant ($b = n_{10}$) | Discordant ($c = n_{01}$) | Concordant Fail ($n_{00}$) | Paired Risk Difference ($p_1 - p_2$) | 95% Newcombe Paired Score CI | Exact McNemar Unadjusted $p$ | Holm-Bonferroni Adjusted $p$ | Statistical Significance ($\alpha = 0.05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B vs A** | 107 | **9** | **1** | 3 | **+0.0667** (+6.67%) | $[+1.65\%, +12.81\%]$ | $p = 0.02148$ | **$p_{\text{adj}} = \mathbf{0.06445}$** | **Not Significant** |
| **C vs A** | 106 | **3** | **2** | 9 | **+0.0083** (+0.83%) | $[-3.46\%, +5.30\%]$ | $p = 1.00000$ | **$p_{\text{adj}} = \mathbf{1.00000}$** | **Not Significant** |
| **C vs B** | 108 | **1** | **8** | 3 | **-0.0583** (-5.83%) | $[-11.77\%, -0.99\%]$ | $p = 0.03906$ | **$p_{\text{adj}} = \mathbf{0.07813}$** | **Not Significant** |

> [!CRITICAL]
> **Multiple-Comparison Finding:**  
> Under operational accounting across all 120 blocks, **no pairwise comparison achieves statistical significance at $\alpha = 0.05$ after Holm-Bonferroni multiple-comparison correction**:
> - B vs A: unadjusted $p = 0.0215 \implies \mathbf{p_{\text{adj}} = 0.0645}$ ($> 0.05$).
> - C vs B: unadjusted $p = 0.0391 \implies \mathbf{p_{\text{adj}} = 0.0781}$ ($> 0.05$).
> 
> Describing Condition B's operational superiority over Condition A or Condition C as statistically significant without qualifying that it fails family-wise error rate control is methodologically incorrect.

### 4.2 Model-Conditional Sensitivity Analysis ($N=119$ Clean Blocks)

In Condition B, trial `task_08_B_s789` terminated due to an upstream HTTP 503 provider failure (`UNAVAILABLE`), before an assistant interaction turn was generated.

#### Why the Denominator Changes from 120 to 119
In benchmark evaluation of LLM agent architectures, an upstream provider infrastructure outage prevents the model from generating any reasoning trace. Excluding `task_08_B_s789` and evaluating the 119 clean paired blocks measures **model-conditional reasoning performance**:

```
Condition A (Clean Subsample):       107 / 119 = 89.92%
Condition B (Clean Subsample):       116 / 119 = 97.48% (95% Wilson CI: [92.77%, 99.15%])
Condition C (Clean Subsample):       108 / 119 = 90.76%
```

#### Model-Conditional Paired Comparisons Table ($N=119$)

| Pairwise Comparison | Concordant Success ($n_{11}$) | Discordant ($b = n_{10}$) | Discordant ($c = n_{01}$) | Concordant Fail ($n_{00}$) | Paired Risk Difference | 95% Newcombe Paired Score CI | Exact McNemar Unadjusted $p$ | Holm-Bonferroni Adjusted $p$ | Statistical Significance ($\alpha = 0.05$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B vs A** (Conditional) | 107 | **9** | **0** | 3 | **+0.0756** (+7.56%) | $[+2.37\%, +13.91\%]$ | $p = 0.00391$ | **$p_{\text{adj}} = \mathbf{0.01172}$** | **Statistically Significant** |
| **C vs B** (Conditional) | 108 | **0** | **8** | 3 | **-0.0672** (-6.72%) | $[-12.62\%, -2.39\%]$ | $p = 0.00781$ | **$p_{\text{adj}} = \mathbf{0.01562}$** | **Statistically Significant** |

**Interpretation:** When conditioning on successful provider interaction, **Condition B statistically significantly outperforms Condition C ($p_{\text{adj}} = 0.0156$) and Condition A ($p_{\text{adj}} = 0.0117$)**. Across the 119 clean blocks, Condition C never won a single paired comparison against Condition B ($b = 0$), while Condition B won 8 blocks ($c = 8$).

However, this result is strictly a **sensitivity analysis** and does not displace the primary operational result.

---

## 5. Co-Primary Efficiency Endpoint Audit

Protocol V3 Section 13.1.2 defines the primary efficiency endpoint as **Cumulative Input Tokens**:
$$H_{0, \text{eff}}: \mu(T_{\text{in, C}}) \ge \mu(T_{\text{in, B}}) \quad \text{vs.} \quad H_{1, \text{eff}}: \mu(T_{\text{in, C}}) < \mu(T_{\text{in, B}})$$
tested via a one-sided paired comparison at $\alpha = 0.05$.

### 5.1 Component Breakdown Across Valid Blocks ($N=119$)

The table below breaks down all interaction components between Condition C and Condition B:

| Metric | Condition B Mean | Condition C Mean | Paired Difference $(C - B)$ Mean $\pm$ SE | 95% Wald CI for Difference | Paired $t$-stat | Two-Tailed $p$ | One-Tailed $p$ ($H_1: C < B$) | Wilcoxon Signed-Rank $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Prompt Tokens ($T_{\text{in}}$)** | **6,607.0** | 6,957.4 | **+350.4 $\pm$ 197.2** | $[-36.1, +736.8]$ | $+1.777$ | $0.0756$ | **$0.9622$** | $2.70 \times 10^{-7}$ (Higher in C) |
| **Cached Input Tokens** | 1,994.6 | 2,400.5 | **+405.8 $\pm$ 83.0** | $[+243.2, +568.5]$ | $+4.891$ | $1.00 \times 10^{-6}$ | $1.0000$ | $4.29 \times 10^{-7}$ |
| **Uncached Input Tokens** | 4,612.4 | 4,556.9 | **-55.5 $\pm$ 151.8** | $[-352.9, +242.0]$ | $-0.366$ | $0.7148$ | $0.3574$ | $0.2312$ |
| **Candidate Tokens** | 85.4 | 91.3 | **+5.9 $\pm$ 2.4** | $[+1.2, +10.5]$ | $+2.464$ | $0.0138$ | $0.9931$ | $0.0301$ |
| **Thinking Tokens** | 114.1 | 67.1 | **-47.0 $\pm$ 32.2** | $[-110.0, +16.1]$ | $-1.459$ | $0.1445$ | $0.0723$ | $0.0010$ (Lower in C) |
| **Total Reported Tokens** | **6,806.5** | 7,115.7 | **+309.3 $\pm$ 206.5** | $[-95.6, +714.1]$ | $+1.497$ | $0.1343$ | **$0.9328$** | $0.0025$ (Higher in C) |
| **Estimated Cost ($USD)** | $0.004357 | **$0.004183** | **-$0.000174 $\pm$ $0.000197** | [-$0.000560, +$0.000213] | $-0.883$ | $0.3774$ | **$0.1887$** | $0.0131$ (Lower in C) |

### 5.2 Efficiency Endpoint Audit Findings

1. **Cumulative Input Tokens (Prompt Tokens):** Condition C consumed **+350.4 more prompt tokens** on average than Condition B. The one-sided test for superiority of Condition C yields $p = \mathbf{0.9622}$. Condition C strictly **FAILS** the input-token superiority endpoint.
2. **Total Reported Tokens:** Condition C consumed **+309.3 more total tokens** on average than Condition B ($p = 0.9328$ one-tailed).
3. **Monetary Cost:** Condition C was slightly less expensive on average (-$0.000174 per trial), primarily due to higher prompt cache utilization and lower thinking token volume. However, the cost difference is **not statistically significant** under a paired $t$-test ($p = 0.3774$ two-tailed, $p = 0.1887$ one-tailed).
4. **Conclusion:** Whether defined as prompt tokens, total reported tokens, or monetary cost, **Condition C does not demonstrate statistically superior efficiency over Condition B**.

---

## 6. Task-Cluster-Aware Inference Audit

### 6.1 Resampling Structure Verification

The cluster bootstrap in `scripts/analysis/statistical_engine.py` was audited:
- **Number of Replicates:** Exactly 10,000.
- **Random Seed:** Pinned to 42.
- **Resampling Unit:** Tasks ($K=24$ task clusters sampled with replacement).
- **Cluster Integrity:** For each selected task, all 5 seed blocks are retained. Trials are never resampled individually, preventing pseudoreplication.
- **Confidence Interval Method:** Percentile method ($[q_{0.025}, q_{0.975}]$).

### 6.2 Comparison of Unstratified vs. Stratified Cluster Bootstrap

To assess how task-category composition influences inferential uncertainty, we executed both unstratified and construct-stratified bootstrap procedures:

```
Procedure 1: Unstratified Task-Cluster Bootstrap (10,000 reps, seed=42)
  - RD(B - A): Mean = +6.66%, 95% Percentile CI = [-0.83%, +15.83%]  (Spans Zero)
  - RD(C - A): Mean = +0.82%, 95% Percentile CI = [-2.50%, +5.00%]   (Spans Zero)
  - RD(C - B): Mean = -5.84%, 95% Percentile CI = [-15.00%, +0.83%]  (Spans Zero)
  - RD(C - B) [Model-Conditional]: Mean = -6.73%, 95% CI = [-15.13%, 0.00%]

Procedure 2: Construct-Stratified Task-Cluster Bootstrap (10,000 reps, seed=42)
  (Preserving 9 B-primary, 9 C-primary, 2 A-primary, and 4 Neutral tasks per replicate)
  - RD(B - A): Mean = +6.66%, 95% Percentile CI = [+1.67%, +11.67%]  (Robustly Above Zero)
  - RD(C - A): Mean = +0.83%, 95% Percentile CI = [-2.50%, +5.00%]   (Spans Zero)
  - RD(C - B): Mean = -5.83%, 95% Percentile CI = [-10.83%, -0.83%]  (Robustly Below Zero)
  - RD(C - B) [Model-Conditional]: Mean = -6.72%, 95% CI = [-11.67%, -1.68%] (Robustly Below Zero)
```

### 6.3 Inferential Implications

1. **Unstratified Bootstrap (Domain Sampling Model):** If tasks are viewed as random draws from an infinite domain of tasks, the CI spans zero ($[-0.83\%, +15.83\%]$ for $B-A$). This occurs because bootstrap samples that randomly omit the 4 clarification tasks exhibit 0% difference among conditions, while samples that oversample clarification tasks exhibit large differences.
2. **Stratified Bootstrap (Fixed Benchmark Model):** When preserving the fixed construct proportions of the benchmark design (where 16.7% of tasks represent conversational ambiguity), **Condition B's advantage over Condition A and Condition C is robustly bounded away from zero**.

---

## 7. Continuous-Outcome Statistical Methods Audit

### 7.1 Methodological Summary by Endpoint

| Endpoint | Analysis Unit | Statistical Distribution | Recommended Summary | Primary Test | Paired Difference Effect Size | Confidence Interval |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Wall Latency** | Paired block ($N=119$) | Positively skewed (long tail in Condition A and B) | Median and IQR | Wilcoxon signed-rank test | Median diff: -1,312.7 ms (C vs B); -4,498.5 ms (C vs A) | Cluster Bootstrap 95% CI: C vs B: $[-3,827.3, -755.7\text{ ms}]$ |
| **Prompt Tokens** | Paired block ($N=119$) | Moderately symmetric | Mean and Std | Paired $t$-test & Wilcoxon | Mean diff: +350.4 tokens (C vs B) | 95% CI: $[-36.1, +736.8\text{ tokens}]$ |
| **Candidate Tokens** | Paired block ($N=119$) | Bimodal in A; compact in B and C | Median and IQR | Wilcoxon signed-rank test | Median diff: 0.0 tokens (C vs B); -1,004.0 tokens (C vs A) | 95% CI: $[+1.2, +10.5\text{ tokens}]$ (C vs B) |
| **Thinking Tokens** | Paired block ($N=119$) | Zero-inflated (median 0 in B and C) | Median and IQR | Wilcoxon signed-rank test | Median diff: 0.0 tokens (C vs B); -222.0 tokens (C vs A) | Wilcoxon $p = 0.0010$ (C vs B) |
| **Total Tokens** | Paired block ($N=119$) | Moderately symmetric | Mean and Std | Paired $t$-test & Wilcoxon | Mean diff: +309.3 tokens (C vs B) | 95% CI: $[-95.6, +714.1\text{ tokens}]$ |
| **Estimated Cost** | Paired block ($N=119$) | Mild positive skew | Mean and Median | Paired $t$-test & Wilcoxon | Mean diff: -$0.000174 (C vs B) | 95% CI: [-$0.000560, +$0.000213] |

### 7.2 Multiple-Comparison Accounting for Continuous Endpoints

In Protocol V3 Section 13.4, continuous secondary endpoints were slated for Benjamini-Hochberg False Discovery Rate (FDR) control at $q = 0.05$. Applying FDR control across the continuous pairwise comparisons:
- Latency reduction in Condition C remains significant ($q < 0.001$).
- Candidate token reduction in B and C vs A remains significant ($q < 0.001$).
- Total token reduction in B and C vs A remains significant ($q < 0.001$).
- Token difference between B and C does not achieve FDR significance ($q > 0.10$).
- Cost difference between B and C does not achieve FDR significance ($q > 0.20$).

---

## 8. Corrected Scientific Interpretations

### 8.1 Claim A: Condition-Specific Operational Superiority
- **Previous Statement:** "Condition B significantly outperformed Condition A ($p=0.0215$) and Condition C ($p=0.0391$)."
- **Correction:** Condition B achieved the highest observed operational success rate (96.67%). However, after Holm-Bonferroni correction for the three pairwise comparisons, its operational differences are **nominally significant unadjusted but do NOT reach statistical significance at $\alpha = 0.05$** ($p_{\text{adj}} = 0.0645$ vs A; $p_{\text{adj}} = 0.0781$ vs C). Statistical significance is achieved only under the model-conditional sensitivity analysis ($p_{\text{adj}} = 0.0156$ vs C; $p_{\text{adj}} = 0.0117$ vs A).

### 8.2 Claim B: Semantic Safety and Policy Violations
- **Previous Statement:** "Zero Policy Engine violations across all 360 trials proves complete state preservation and semantic safety."
- **Correction:** The Policy Engine verified hard domain invariants (allergens, budget limits, slot overlap), preventing state corruption across 100% of trials. However, **zero policy violations does not equal user-intent alignment**. In Tasks 22 and 25, Condition C executed **six unauthorized semantic mutations**, including two non-target state drift events. System safety mechanisms held, but model-level semantic intent failed.

### 8.3 Claim C: Clarification Performance Scope
- **Previous Statement:** "Reactive tool calling fundamentally handles ambiguity and clarification better than object-centric interaction."
- **Correction:** On the four clarification tasks (Tasks 22–25; 20 blocks), Condition B achieved 85.0% accuracy (17/20), compared to 45.0% in Condition C (9/20) and 40.0% in Condition A (8/20). While this difference is striking and drives 100% of the non-infrastructure variance in the benchmark, **it is observed across exactly 4 distinct prompt patterns and 5 seeds**. Broad architectural claims must be qualified by this task-sample limitation.

### 8.4 Claim D: Object-Centric Constraint Handling
- **Previous Statement:** "Object-centric interaction provides no benefit for multi-object constraint handling."
- **Correction:** On the 9 tasks designed to test multi-object constraints (Tasks 12–18, 20–21; 45 blocks), all three conditions achieved **100.0% success (a complete ceiling effect)**. Therefore, this benchmark demonstrates **no observed advantage on the current benchmark tasks**, but cannot rule out benefits in more complex combinatorial or cross-table transactional domains.

### 8.5 Claim E: Grouped Read Batching and Latency
- **Previous Statement:** "Protocol V3.1 parallel read batching caused a >30% reduction in Condition C latency."
- **Correction:** Protocol V3.1 successfully accepted grouped read queries and evaluated them sequentially against an immutable snapshot. While Condition C latency was substantially lower than Condition B and Condition A, this relationship is an **observed association**, not a formally proven causal effect, because Protocol V3.1 did not include an unbatched Condition C control group in the same campaign.

### 8.6 Claim F: Architectural Risk Categorization
- **Previous Statement:** Asserted theoretical risks (e.g. query loops in Condition B) alongside observed empirical failures.
- **Correction:** Empirically observed failure modes (speculative mutation in Condition C; global state hallucination in Condition A; provider HTTP 503 in Condition B) are strictly partitioned from theoretical architectural risks.

---

## 9. Deliverables Inventory and Cryptographic Signatures

### 9.1 Deliverables Produced in Milestone G4.10.1.6.1

1. [`docs/G4_10_1_6_1_STATISTICAL_REVIEW_AND_CORRECTIONS.md`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/G4_10_1_6_1_STATISTICAL_REVIEW_AND_CORRECTIONS.md): This comprehensive audit report.
2. [`docs/g4_10_1_6_1_statistical_results.json`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_10_1_6_1_statistical_results.json): Versioned statistical results incorporating cassette-verified model configuration, protocol provenance, stratified bootstrap CIs, and complete token component statistics.
3. [`docs/g4_10_1_6_1_paired_comparison_results.json`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_10_1_6_1_paired_comparison_results.json): Versioned paired comparison results with clarified Holm significance statements.
4. [`docs/g4_10_1_6_1_task_level_results.json`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_10_1_6_1_task_level_results.json): Versioned task-level results with audited configuration metadata.
5. [`scripts/analysis/run_statistical_audit_and_reconciliation.py`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/scripts/analysis/run_statistical_audit_and_reconciliation.py): Deterministic review and reconciliation driver.

### 9.2 Cryptographic Digest Registry

| Deliverable Artifact | Relative File Path | SHA-256 Digest |
| :--- | :--- | :--- |
| **Versioned Statistical Dataset** | `docs/g4_10_1_6_1_statistical_results.json` | `8b0fde801f08fd9ba39c8ab1a76b0d46defa1e720103728f62b4298756a8a1f5` |
| **Versioned Paired Comparisons** | `docs/g4_10_1_6_1_paired_comparison_results.json` | `8882a9efda3a10b786aedbd204a8451be6492735ac5e4c86379af1dffbfe84f9` |
| **Versioned Task-Level Dataset** | `docs/g4_10_1_6_1_task_level_results.json` | `112b5469ca737a857fc422fb6cad1e2387c1556df28cef4a1b9a1d31e1606636` |
| **Reconciliation Driver Script** | `scripts/analysis/run_statistical_audit_and_reconciliation.py` | `4e05643f0a2d2793f5f2eb79b7b727b44946215b96e9bbf3441da39b03fdcfe3` |
| **Original Statistical Report** | `docs/G4_10_1_6_STATISTICAL_ANALYSIS_REPORT.md` | `d209a5e54daeab775a8fcb880022b20b96ba3c833c5248b5c563fe64b7d5c031` (Preserved Intact) |
| **Original Statistical Dataset** | `docs/g4_10_1_6_statistical_results.json` | `f932c730c44c1fd7713bb445b5520cf71cd3b7d363678416eb8edc297617e730` (Preserved Intact) |

### 9.3 Source Freeze Verification

All **92 manifest entries** in [`docs/g4_v31_experiment_manifest.json`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_v31_experiment_manifest.json) were verified bit-for-bit against disk:
- Root Manifest Hash: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`.
- Violations: **0 mismatches out of 92 files**.
- Historical raw cassettes and previous milestone datasets remain 100% untouched.

---

## 10. Final Evidence Assessment & Benchmark Readiness

### 10.1 Supported Findings
- **High Deterministic Reliability:** All three architectures achieve 100% correctness on deterministic meal plan commits (Tasks 01, 03–13) and rejections (Tasks 14–21) across all clean model interactions.
- **Substantial Latency Advantage in Condition C:** Condition C achieved an average latency of 6,075.7 ms, representing a 27.0% reduction vs Condition B and a 33.1% reduction vs Condition A ($p < 10^{-5}$).
- **Token Compression over Monolithic State:** Both tool calling (6,806.5 tokens) and progressive disclosure (7,084.6 tokens) cut token consumption by ~45–47% relative to full-state generation (12,862.9 tokens).
- **Condition B Ambiguity Handling:** Condition B demonstrated superior accuracy under prompt ambiguity (85.0% vs 45.0% in C and 40.0% in A).

### 10.2 Comparisons with Statistically Significant Evidence
- **Model-Conditional Task Success:** Condition B outperforms Condition C ($p_{\text{adj}} = 0.0156$) and Condition A ($p_{\text{adj}} = 0.0117$) when conditioning on successful API execution.
- **Latency Contrasts:** Condition C is significantly faster than Condition B ($p < 10^{-5}$) and Condition A ($p < 10^{-9}$).
- **Token Contrasts vs. Condition A:** Both Condition B and Condition C consume significantly fewer total tokens than Condition A ($p < 10^{-15}$).

### 10.3 Descriptive Findings (Not Statistically Significant)
- **Operational Task Success Contrasts:** While Condition B had the highest point estimate (96.67%), the operational contrasts are nominally significant unadjusted ($p=0.0215$ vs A; $p=0.0391$ vs C), but **do not reach family-wise significance after Holm-Bonferroni correction** ($p_{\text{adj}} = 0.0645$ and $p_{\text{adj}} = 0.0781$).
- **Monetary Cost Contrast (C vs B):** Condition C is slightly less expensive on average (-$0.000174/trial), but the difference is not statistically significant ($p = 0.3774$).

### 10.4 Decision-Rule Applicability
- The Protocol V3 Section 13.1 co-primary decision rule functions as an inherited evaluative framework. Under this rule, Condition C fails non-inferiority on task success and fails input-token superiority over Condition B, yielding a joint verdict of **`INCONCLUSIVE_OR_NEGATIVE`**.

### 10.5 Research-Paper Readiness
The dataset and reconciled analytical suite are **fully validated, cryptographically pinned, and ready for research-paper drafting**. The distinctions established in this audit—between operational vs. conditional performance, system invariant safety vs. user semantic alignment, and domain sampling vs. fixed construct bootstrap inference—provide the rigorous methodological foundation necessary for publication.

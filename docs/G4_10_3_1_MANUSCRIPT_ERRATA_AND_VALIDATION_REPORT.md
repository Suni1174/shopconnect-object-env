# G4.10.3.1 — Academic Manuscript Errata and Validation Report

**Milestone:** G4.10.3.1 (Academic Manuscript Factual, Statistical and Bibliographic Errata)  
**Repository:** `Suni1174/shopconnect-object-env`  
**Base Commit:** `bc7c6fafec3036bad2df4a147d5f0fb2cd0f8249`  
**Governing Protocol:** Protocol V3.1 Confirmatory  
**Date:** November 2026  

---

## 1. Executive Summary

Milestone G4.10.3.1 performs an exhaustive, rigorous correction pass on the first academic research paper draft produced in Milestone G4.10.3. The purpose of this milestone is to align the manuscript (`paper/manuscript.md` and its byte-identical mirror `docs/G4_10_3_FIRST_ACADEMIC_RESEARCH_PAPER_DRAFT.md`) and the evidence register (`docs/G4_10_3_MANUSCRIPT_SOURCE_REGISTER.md`) with the authoritative experiment records, cluster-dependence audits, and primary-source literature.

This was conducted as a strictly offline, documentation-only milestone in compliance with research governance:
- Zero live model API queries were executed.
- Zero new benchmark trials were launched.
- All 43 runtime source files in `src/shopconnect_env/` remain bit-for-bit invariant against the manifest root SHA-256 (`b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`).
- Canonical datasets and historical milestone audit files remain untouched.
- No new experimental architectures (e.g., C2 or H1) were implemented.

---

## 2. Itemized Errata and Corrections

### A. Statistical Language and Equivalence Claims

**Issue:** The initial draft contained phrasing such as "Primary Operational Equivalence" and "demonstrating operational equivalence under standard multiplicity control," which incorrectly conflated the failure to reject the null hypothesis at $N=120$ ($p_{\text{adj}} \ge 0.0645$) with proof of equivalence.  
**Correction:**
1. Completely removed all instances of "operational equivalence," "statistical equivalence," and equivalent language.
2. Injected the mandatory authoritative statement in the Abstract, Section 1 (Contribution 3), Section 7.2, and Section 15 (Conclusion):
   > *"No pairwise difference reached statistical significance after Holm adjustment in the primary operational intent-to-treat analysis (B vs. A: $p_{\text{adj}} = 0.0645$; C vs. B: $p_{\text{adj}} = 0.0781$; C vs. A: $p_{\text{adj}} = 1.0000$). These results are inconclusive with respect to architectural differences and do not establish statistical equivalence."*
3. Maintained the clean-provider $N=119$ analysis strictly as a secondary sensitivity analysis under uninterrupted infrastructure, emphasizing that its nominal significance ($p_{\text{adj}} = 0.0117$) assumes block independence and is sensitive to the exclusion of an infrastructure outage.

---

### B. Table 5 Standard Deviations

**Issue:** In the previous version of Table 5, standard deviations for continuous metrics did not match the exact audited `std_dev` values in the canonical JSON file `docs/g4_10_1_6_3_statistical_results.json` (`continuous_efficiency_metrics.clean_blocks_N119`).  
**Correction:** Verified and updated all standard deviations against the exact JSON values:

| Metric | Condition A Mean (SD) | Condition B Mean (SD) | Condition C Mean (SD) | Exact JSON Path (`clean_blocks_N119`) | Status |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **Wall Latency (ms)** | $9,077.2$ ($3,625.3$) | $7,905.9$ ($5,309.8$) | $6,098.6$ ($4,647.6$) | `.latency_ms.condition_summary_N119.*.std_dev` | **Corrected** |
| **Prompt Tokens** | $11,970.1$ ($781.5$) | $6,607.0$ ($2,088.3$) | $6,957.4$ ($1,851.2$) | `.prompt_tokens.condition_summary_N119.*.std_dev` | **Corrected** |
| **Candidate Tokens** | $617.9$ ($531.6$) | $85.4$ ($32.2$) | $91.3$ ($32.7$) | `.candidate_tokens.condition_summary_N119.*.std_dev` | **Corrected** |
| **Thinking Tokens** | $265.4$ ($254.8$) | $114.1$ ($181.6$) | $67.1$ ($340.1$) | `.thinking_tokens.condition_summary_N119.*.std_dev` | **Corrected** |
| **Total Reported Tokens** | $12,853.3$ ($966.0$) | $6,806.5$ ($2,087.8$) | $7,115.7$ ($2,061.5$) | `.total_reported_tokens.condition_summary_N119.*.std_dev` | **Corrected** |
| **Estimated Cost (USD)** | $\$0.006994$ ($\$0.003330$) | $\$0.004357$ ($\$0.001401$) | $\$0.004192$ ($\$0.002053$) | `.estimated_cost_usd.condition_summary_N119.*.std_dev` | **Corrected** |

All paired contrasts ($\Delta$) and exploratory block-level paired t-test p-values were cross-checked and verified invariant:
- Latency C vs. B: $\Delta = -1,807.35\text{ ms}$, $p = 0.000956$
- Prompt Tokens C vs. B: $\Delta = +350.37\text{ tokens}$, $p = 0.07558$
- Candidate Tokens C vs. B: $\Delta = +5.86\text{ tokens}$, $p = 0.01376$
- Thinking Tokens C vs. B: $\Delta = -46.96\text{ tokens}$, $p = 0.14454$
- Total Tokens C vs. B: $\Delta = +309.27\text{ tokens}$, $p = 0.13431$
- Estimated Cost C vs. B: $\Delta = -\$0.0001653$, $p = 0.37735$

---

### C. Task-Cluster Bootstrap Sensitivity Reporting

**Issue:** Section 8 of the previous draft reported only task-cluster aggregation and permutation bounds, omitting the two task-cluster bootstrap analyses from `docs/G4_10_1_6_4_CLUSTER_DEPENDENCE_AND_INFERENTIAL_VALIDITY_AUDIT.md`.  
**Correction:** Added Subsection 8.3 reporting both bootstrap procedures (10,000 replicates) and explaining their distinct estimands:

1. **Unstratified Task-Cluster Bootstrap:**
   - **Target Estimand:** Arbitrary superpopulation of interactive shopping tasks.
   - **B minus A 95% CI:** $[-0.83\%, +15.83\%]$ (spans zero).
   - **C minus B 95% CI:** $[-15.00\%, +0.83\%]$ (spans zero).
   - **Inferential Implication:** Condition B's superiority cannot be claimed across an unconstrained task superpopulation.
2. **Construct-Stratified Task-Cluster Bootstrap:**
   - **Target Estimand:** Task population conditional on the fixed benchmark construct taxonomy and proportions (16.7% clarification tasks).
   - **B minus A 95% CI:** $[+1.67\%, +11.67\%]$ (bounded away from zero).
   - **C minus B 95% CI:** $[-10.83\%, -0.83\%]$ (bounded away from zero).
   - **Inferential Implication:** Condition B's advantage is statistically robust *conditional on the benchmark's specific category mixture*.
3. **Scientific Explanation:** Explained that the two analyses differ because all non-infrastructure divergence is concentrated in clarification tasks; resampling with fixed category weights preserves this signal, while unconstrained resampling dilutes it when few clarification tasks are drawn.
4. **Preserved Bounds:** Maintained exact task permutation bound ($p = 0.2500$) and paired task-mean t-tests (B vs A $p = 0.0952$; C vs B $p = 0.1034$).

---

### D. Methodology and Reproducibility Language

**Issue:** Previous wording stated that "all benchmark executions were conducted in strict offline sandboxes without unrecorded external API queries," which could be misinterpreted as claiming that live Gemini model calls were executed offline.  
**Correction:**
1. Rigorously distinguished three operational phases:
   - **Phase 1: Live Gemini Provider Execution:** The original confirmatory benchmark campaign executed live API calls against Google Gemini endpoints via `google-genai==3.1.0` (`gemini-3.8-flash`, `thinking_level='medium'`, `max_output_tokens=2048`, temperature omitted).
   - **Phase 2: Local Deterministic Application Core:** State transitions, candidate deepcopy staging, `PolicyEngine` invariant verification, and derived grocery re-computations executed entirely in pure local Python (Python 3.14.7) without network egress.
   - **Phase 3: Offline Cassette Replay:** All raw live responses were recorded into canonical JSON cassettes. Subsequent automated testing and verification runs replay these cassettes via `CacheReplayProvider` with network access disabled.
2. Clarified that **359/359 replay parity** is a cassette replay verification result demonstrating deterministic execution of the local runtime and test harness, not proof of live model determinism.
3. Explicitly documented that the single HTTP 503 outage trial (`task_08_B_s789`) recorded token telemetry as missing (`None`), not assumed zero.

---

### E. Hypothesis and Causal Language

**Issue:** Overly broad claims such as "empirical disproof of H1," causal claims that latency reductions were "driven by batching," and unqualified assertions of "quadratic token costs."  
**Correction:**
1. **Hypothesis H1:** Replaced "empirical disproof" with a measured statement:
   - Condition C consumed $+350.37$ prompt tokens and $+309.27$ total tokens versus Condition B on average across clean blocks.
   - These observed point estimates do not support the predicted C-vs-B token savings in the evaluated benchmark configuration.
   - They do not establish that no token savings are possible in alternative implementations, different prompt designs, or other task populations.
2. **Latency Causality:** Replaced "driven by" with non-causal associational wording: "observed alongside parallel query batching and turn consolidation," explicitly acknowledging that without isolated factorial ablations, causal attribution is unproven.
3. **Quadratic Scaling Derivation:** Explicitly stated the assumptions under which quadratic scaling arises:
   - Under naive conversational history retention where complete state snapshots accumulate across turns, token volume scales as $\sum_{t=1}^T (S \cdot t) = O(S \cdot T^2)$ for state snapshot size $S$ and dialogue horizon $T$.
4. **Safety and Intent Alignment:**
   - Accurately stated: 0 accepted or committed hard policy violations, 6 unauthorized speculative mutation actions by Condition C under ambiguity, and 2 unintended non-target drift cases by Condition C.
   - Emphasized that deterministic policy enforcement by `PolicyEngine` (preventing invariant violations) does not establish or imply user-intent authorization.

---

### F. Primary-Source Bibliography Audit

**Issue:** Several citations had minor bibliographic errors, incorrect DOIs, omitted co-authors, or conflated benchmark names with paper titles.  
**Correction:** Audited all 24 citations against primary sources (publisher pages, ISBN registries, ACL Anthology, NeurIPS proceedings, ICLR/OpenReview, and official arXiv records):

| Ref # | Original Citation Issue | Corrected Primary-Source Record | Primary Source Evidence |
| :---: | :--- | :--- | :--- |
| **1** | Donner & Klar: Incorrect DOI `10.1002/sim.1098` (was a book review in Stat Med). | **Donner, A., & Klar, N. (2000).** *Design and Analysis of Cluster Randomization Trials in Health Research*. Arnold, London (co-published in the Americas by Oxford University Press). ISBN: 0-340-69153-0 / 978-0340691533. | Verified via publisher records and library catalog. Review DOI removed. |
| **2** | NOOA: Truncated author list ("Furgale, P., et al."). | **Furgale, P., Klingler, S., Nolan, J., Staats, M., & Di Lorenzo, G. (2026).** NVIDIA-labs OO Agents: Native Python Object-Oriented Agents. *arXiv preprint arXiv:2607.20709*. | Verified via official arXiv:2607.20709. |
| **6** | API-Bank: Omitted author Yingxiu Zhao, incorrect author order. | **Li, M., Zhao, Y., Yu, B., Song, F., Li, H., Yu, H., Li, Z., Huang, F., & Li, Y. (2023).** API-Bank: A Comprehensive Benchmark for Tool-Augmented LLMs. *EMNLP 2023*, pages 3102–3116. ACL: 2023.emnlp-main.187. DOI: 10.18653/v1/2023.emnlp-main.187. | Verified via ACL Anthology. |
| **7** | OCM: Incorrect title ("for Stateful Agent Reasoning"), incorrect authors ("Li, X., et al."). | **Li, Y., Ma, T., Wang, Z., Ma, Y., & Ye, Y. (2026).** Object-Centric Environment Modeling for Agentic Tasks. *arXiv preprint arXiv:2607.02846*. | Verified via official arXiv:2607.02846. |
| **8** | Scroll: Incorrect first author ("Lin, K."), missing exact arXiv ID. | **Lin, Y., Ang, E., Zhu, E., Ding, B., & Zhou, J. (2026).** Context as an Environment: Programmatic Context Management for Long-Horizon Agents (Scroll). *arXiv preprint arXiv:2608.21690*. | Verified via official arXiv:2608.21690. |
| **10** | Self-Refine: Omitted author Katherine Hermann. | **Madaan, A., Tandon, N., Gupta, P., Hallinan, S., Gao, L., Wiegreffe, S., Alon, U., Dziri, N., Prabhumoye, S., Yang, Y., Gupta, S., Majumder, B. P., Hermann, K., Welleck, S., Yazdanbakhsh, A., & Clark, P. (2023).** Self-Refine: Iterative Refinement with Self-Feedback. *NeurIPS 2023*, 36. | Verified via NeurIPS proceedings. |
| **15** | ToolBench / ToolLLM: Paper title conflated with ToolBench, incorrect author list and OpenReview ID. | **Qin, Y., Liang, S., Ye, Y., Zhu, K., Lan, Y., Lu, Y., Lin, Y., Cong, X., Tang, X., Qian, B., Zhao, S., Tian, R., Xie, R., Zhou, J., Gerstein, M., Li, D., Liu, Z., & Sun, M. (2024).** ToolLLM: Facilitating Large Language Models to Master 16000+ Real-world APIs. *ICLR 2024*. OpenReview: dHng2O0Jjr. arXiv: 2307.16789. | Verified via OpenReview ICLR 2024 and arXiv. |
| **16** | CaveAgent: Incorrect title ("LLMs as Stateful Runtime Operators in Complex Environments"), wrong first author ("Ran, Y."). | **Ran, M., Wan, Z., Lin, C., Zhang, Y., Xin, H., Fan, H., Xu, Y., Luo, B., Zhou, Y., Zhao, W., Yang, L., Feng, L., Yang, F., Wu, J., Huang, Y., Ma, C., Huang, Y., Jiang, D., Deng, J., Han, S., You, Y., An, B., Guo, Y., & Song, J. (2026).** CaveAgent: Transforming LLMs into Stateful Runtime Operators. *arXiv preprint arXiv:2601.01569*. | Verified via official arXiv:2601.01569. |
| **24** | WebArena: Omitted author Tianyue Ou. | **Zhou, S., Xu, F. F., Zhu, H., Zhou, X., Lo, R., Sridhar, A., Cheng, X., Ou, T., Bisk, Y., Fried, D., Alon, U., & Neubig, G. (2024).** WebArena: A Realistic Web Environment for Building Autonomous Agents. *ICLR 2024*. OpenReview: oKnGrAwcWT. | Verified via OpenReview ICLR 2024. |

---

### G. Authorship and Affiliation Placeholders

**Issue:** The initial draft used placeholder team identities ("Research Team (ShopConnect Project)", "Autonomous Agent Architecture Research Group"), which could be misconstrued as formal author or institutional entities.  
**Correction:** Replaced with explicit academic review placeholders:
- **Authors:** `[Author names to be confirmed]`
- **Affiliation:** `[Affiliations to be confirmed]`

---

### H. Denominator and Task-Count Clarity

**Issue:** Text references occasionally reported "21 tasks" alongside "100 blocks," conflating the 20 non-clarification tasks with the 21 concordance tasks.  
**Correction:** Standardized all task denominators across text and tables:
- **20 Non-Clarification Tasks (Tasks 01, 03–21):** $N = 100$ operational paired blocks, $N = 99$ clean paired blocks after symmetric exclusion of `task_08_s789`.
- **21 Zero-Divergence Tasks (Adding Task 23):** $N = 105$ operational paired blocks, $N = 104$ clean paired blocks, achieving 100.0% clean-block concordance across all three architectures.
- **4 Ambiguous Clarification Tasks (Tasks 22–25):** $N = 20$ paired blocks.
- **Total Confirmatory Benchmark:** 24 tasks $\times$ 5 seeds = 120 operational paired blocks (360 trial identities); 119 clean paired blocks (357 model executions).

---

## 3. Cryptographic and Environmental Validation

### 3.1 Manuscript Copy Parity
The primary manuscript file and its mirrored documentation copy were verified for exact byte-for-byte SHA-256 identity:

| File Path | SHA-256 Checksum | Match Status |
| :--- | :--- | :---: |
| `paper/manuscript.md` | `67df1fdff8085703c8fcfd7cf318f3051d99aa3ce4c60025014e142486cc366e` | **Identical** |
| `docs/G4_10_3_FIRST_ACADEMIC_RESEARCH_PAPER_DRAFT.md` | `67df1fdff8085703c8fcfd7cf318f3051d99aa3ce4c60025014e142486cc366e` | **Identical** |

### 3.2 Runtime Source and Dataset Invariance
All 43 runtime source files in `src/shopconnect_env/` and canonical experimental datasets were verified against the authoritative manifest root and dataset checksums:

| Component / Artifact | Path | Reference Hash / Status | Validation Result |
| :--- | :--- | :--- | :---: |
| **Runtime Source (43 files)** | `src/shopconnect_env/` | Manifest Root: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` | **0 mismatches (100% Invariant)** |
| **Confirmatory 360 Dataset** | `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` | `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327` | **100% Invariant** |
| **Paired Blocks 120 Dataset** | `docs/g4_10_1_5_1_unified_v31_paired_blocks.json` | `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b` | **100% Invariant** |
| **Statistical Results JSON** | `docs/g4_10_1_6_3_statistical_results.json` | `1570bc6c47b019ca2a9c344b76d0c3a8dd7e865a774218dfd45f1c3eeba04919` | **100% Invariant** |
| **Task-Level Results JSON** | `docs/g4_10_1_6_3_task_level_results.json` | `78ebb17e99f9568e877b8e2d4a2137345c90b5d931950ca7b626ea8dfc2fe876` | **100% Invariant** |

### 3.3 Automated Regression Verification
The offline unit and integration test suite was executed to confirm zero code or test regressions:
- **Total Tests Executed:** 727 tests
- **Passed:** 727
- **Failed / Errors:** 0
- **Execution Time:** ~19.2s (offline sandbox, zero network egress)

*(Note: Test execution generated a temporary dry-run directory `artifacts/phase6_5_gemini_pilot/gemini_pilot_dry_run_*` which was cleaned prior to release staging).*

---

## 4. Residual Search and Compliance Verification

An automated regex scan was performed across the updated manuscript files:
1. **Disallowed Equivalence Terms:** Searched for `"operational equivalence"`, `"statistical equivalence"`, and unhedged equivalence assertions. **Found: 0 occurrences.**
2. **Causal Latency Language:** Searched for `"driven by"`, `"caused by"`, and unhedged causal attribution. **Found: 0 occurrences.**
3. **Hypothesis Disproof Language:** Searched for `"empirical disproof of H1"`. **Found: 0 occurrences.**
4. **Blanket Offline Execution Claims:** Searched for `"fully offline"` or `"egress blocked"` describing original model execution. **Found: 0 occurrences.**
5. **Secrets & Tokens:** Scanned for Google API keys (`AIza...`), auth tokens, and credentials. **Found: 0 secrets.**

---

## 5. Unresolved Items and Future Author Decisions

The following items are explicitly recorded for author attention during subsequent pre-submission manuscript preparation:
1. **Author List and Institutional Affiliations:** Final author identities, ordering, and institutional affiliations must be populated to replace the review placeholders `[Author names to be confirmed]` and `[Affiliations to be confirmed]`.
2. **Target Journal / Conference Formatting:** The current manuscript is formatted in standard GitHub Flavored Markdown. Conversion to LaTeX / BibTeX templates (e.g., IEEE, ACM, or NeurIPS/ICLR styles) will be required upon final venue selection.
3. **Factorial Ablation Roadmap:** As acknowledged in Section 13, future experimental campaigns must isolate the causal contribution of progressive disclosure through factorial ablations that hold prompt wording and turn structure strictly constant.

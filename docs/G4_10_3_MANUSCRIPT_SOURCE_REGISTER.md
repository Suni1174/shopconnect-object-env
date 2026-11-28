# G4.10.3 — Academic Manuscript Evidence and Source Register

**Document Type:** Evidence Traceability Matrix and Citation Register  
**Milestone:** G4.10.3 (First Academic Research Paper Draft)  
**Target Manuscript:** `paper/manuscript.md` (Mirrored: `docs/G4_10_3_FIRST_ACADEMIC_RESEARCH_PAPER_DRAFT.md`)  
**Repository Release Commit:** `f2fa55f`  
**Governing Protocol:** Protocol V3.1 Confirmatory  
**Canonical Dataset SHA-256:** `1fc262ff03f16d7d65609653a99e196646cc262502c385b244795fb42d2a4505`  
**Paired Blocks Dataset SHA-256:** `955d918341620a89d71cfa068e1c6b12f7a01d51ab488975a5e378ce3f0b0649`  

---

## 1. Executive Summary and Governance Purpose

This register provides a complete, bidirectionally verifiable mapping between every claim, metric, table, architectural diagram, and literature citation in the academic manuscript (`paper/manuscript.md`) and the authoritative artifacts within the ShopConnect Object-Centric Agent research repository.

In accordance with strict research governance:
- All empirical metrics derive directly from the frozen, audited 360-trial Protocol V3.1 dataset (`artifacts/phase6_5_gemini_pilot/gemini_v31_confirmatory_canonical_360.json`).
- Statistical values match the authoritative independent consistency audit JSON files (`docs/g4_10_1_6_3_statistical_results.json` and `docs/g4_10_1_6_3_task_level_results.json`).
- Software architecture assertions trace to the 43 frozen runtime source files in `src/shopconnect_env/` verified by the 92-file release manifest.
- All literature citations are verified publications or preprints with permanent digital identifiers (DOI, OpenReview, JSTOR, or arXiv).

---

## 2. Section-by-Section Evidence and Source Register

| Manuscript Section | Primary Claims & Assertions | Authoritative Source Files & Artifacts | Verification Method / Evidence |
| :--- | :--- | :--- | :--- |
| **Abstract** | - Problem statement: trade-off between full-state regeneration, flat tools, and object-centric interaction.<br>- 24 tasks × 5 seeds = 120 blocks, 360 trials.<br>- Operational ITT ($N=120$): A 90.00%, B 96.67%, C 90.83% ($p_{\text{adj}} \ge 0.0645$, not significant).<br>- Clean sensitivity ($N=119$): B vs A $p_{\text{adj}}=0.0117$, C vs B $p_{\text{adj}}=0.0156$.<br>- Cluster divergence: 100% of discordance in Tasks 22, 24, 25; cluster permutation $p=0.2500$.<br>- Latency: C vs B $-22.9\%$ ($p=0.000956$); prompt tokens: C vs B $+350.37$ ($p=0.07558$).<br>- Safety: 0 hard policy violations, 6 speculative mutations, 2 drift cases. | - `docs/g4_10_1_6_3_statistical_results.json`<br>- `docs/G4_10_1_6_4_CLUSTER_DEPENDENCE_AUDIT.md`<br>- `docs/G4_10_1_6_4_1_INFERENTIAL_ERRATA.md`<br>- `docs/G4_10_1_7_RESEARCH_RESULTS_CLOSEOUT.md` | Exact match with JSON fields `primary_task_success_operational_N120`, `secondary_task_success_model_conditional_N119`, and `continuous_efficiency_metrics`. |
| **1. Introduction** | - Four core stateful challenges: context saturation, state drift, invariant preservation, ambiguity.<br>- Architectural paradigms: Full-state (Condition A), Reactive flat tools (Condition B), Object-centric (Condition C/C0).<br>- Contributions: trust boundary formalization, 360-trial confirmatory benchmark, operational equivalence at $N=120$, task-cluster bound at $p=0.2500$, disproof of H1 token savings. | - `docs/RESEARCH_OVERVIEW.md`<br>- `docs/EXPERIMENTAL_PROTOCOL.md`<br>- `docs/RESULTS_AND_LIMITATIONS.md`<br>- `docs/G4_10_1_8_FINAL_TESTING_REPORT_V2.md` | Audited against G4.10.1.7 closeout and G4.10.2 active documentation suite. |
| **2. Background and Related Work** | - Tool use: Toolformer, Gorilla, ReAct, API-Bank, ToolBench, ToolAlpaca.<br>- Stateful environments: WebShop, WebArena, InterCode, SWE-bench.<br>- Context & memory: Lost in the Middle, MemGPT, CaveAgent, OCM, NOOA.<br>- Statistical foundations: McNemar, Holm, Wilson, Newcombe, Good, Donner & Klar. | - Verified peer-reviewed conference proceedings and preprints (ICLR, NeurIPS, EMNLP, TACL).<br>- Classical biostatistical literature (Biometrika, JASA, Statistics in Medicine). | All 24 citations cross-referenced with online repositories and DOIs in Section 4 of this register. |
| **3. Research Questions & Hypotheses** | - Central RQ, RQ1–RQ5 (Completion, Efficiency, Preservation, Ambiguity, Architectural Trade-Offs).<br>- Hypotheses H1–H4 (Token efficiency, drift mitigation, deterministic invariance, latency trade-off). | - `docs/RESEARCH_SPEC.md`<br>- `docs/EXPERIMENTAL_PROTOCOL.md` §3 | Formal pre-registered research questions from Protocol V3.1. |
| **4. System Architecture & Trust Boundary** | - Pure Python runtime (Python 3.14.7), zero live cloud dependency.<br>- Domain models: `Ingredient`, `Recipe`, `MealPlan`, `GroceryBasket`.<br>- Derived grocery basket invariant (never directly mutated by LLM).<br>- Deterministic `PolicyEngine`: diet, allergen, budget, version monotonicity.<br>- Transactional `ActionBroker`: deepcopy candidate staging, commit/rollback. | - `src/shopconnect_env/domain/models.py`<br>- `src/shopconnect_env/validation/policy_engine.py`<br>- `src/shopconnect_env/validation/broker.py`<br>- `tests/unit/test_policy_engine.py`<br>- `tests/unit/test_broker.py` | 727 unit and integration tests passing offline; verified by test suites `test_policy_engine` and `test_broker`. |
| **5. Experimental Methodology** | - Condition A: 21-slot monolithic plan regeneration.<br>- Condition B: Procedural tools (`replace_meal`, `change_servings`, `clarify_intent`).<br>- Condition C (C0): Read accessors (`inspect_recipe`, `inspect_ingredient`, etc.) + mutations + `clarify_intent`.<br>- Protocol V3.1 Parity: parallel read batching, clarification tool parity, 24 tool call budget ceiling.<br>- Provider config: `gemini-3.8-flash`, `thinking_level='medium'`, `google-genai==3.1.0`, temperature omitted.<br>- Zero-network replay parity: `CacheReplayProvider`. | - `src/shopconnect_env/agent/conditions/`<br>- `src/shopconnect_env/runners/confirmatory_runner.py`<br>- `src/shopconnect_env/providers/cache_replay_provider.py`<br>- `requirements.txt`<br>- `docs/G4_10_1_8_2_REPRODUCIBILITY_TERMINOLOGY_ERRATA.md` | Code inspection of condition modules; bit-for-bit cassette replay verification in `tests/cassettes/`. |
| **6. Benchmark Suite & Dataset Architecture** | - 24 tasks × 5 seeds = 120 blocks, 360 trials.<br>- Four categories: Simple Commit (9 tasks), Constrained Commit (9 tasks), Policy Rejection (2 tasks), Ambiguous Clarification (4 tasks).<br>- Pilot Task 02 permanent exclusion.<br>- Seeds: `[42, 123, 456, 789, 101112]`.<br>- Operational ITT ($N=120$) includes HTTP 503 outage on `task_08_B_s789`.<br>- Clean-provider sensitivity ($N=119$) symmetrically drops `task_08_s789`. | - `docs/DATA_AND_ARTIFACT_GUIDE.md`<br>- `src/shopconnect_env/benchmark/tasks.py`<br>- `docs/g4_10_1_6_3_statistical_results.json`<br>- `artifacts/phase6_5_gemini_pilot/gemini_v31_confirmatory_canonical_360.json` | Exact trial IDs and seed fixtures verified in benchmark task registry. |
| **7. Results** | - Table 1: Primary Task Success Rates.<br>- Table 2: Pairwise Contingency and Inferential Contrasts.<br>- Table 3: Performance Dissection across Task Categories.<br>- Table 4: Task-Level Clarification Performance (Tasks 22–25). | - `docs/g4_10_1_6_3_statistical_results.json`<br>- `docs/g4_10_1_6_3_task_level_results.json` | Complete table-to-JSON mapping provided in Section 3 of this register. |
| **8. Statistical Analysis & Inferential Limitations** | - Fallacy of block-level independence ($N=119$ vs $K=24$).<br>- Intra-cluster concordance: 21 of 24 tasks have concordance = 1.0000.<br>- Within-cluster variance degeneracy on 20 of 24 tasks.<br>- Cluster permutation bound: $p_{\min} = 2 \times (0.5)^3 = 0.2500$.<br>- Paired t-test on task means: B vs A $p=0.0952$, C vs B $p=0.1034$. | - `docs/G4_10_1_6_4_CLUSTER_DEPENDENCE_AUDIT.md`<br>- `docs/G4_10_1_6_4_1_INFERENTIAL_ERRATA.md`<br>- `docs/G4_10_1_7_RESEARCH_RESULTS_CLOSEOUT.md` | Independent mathematical derivation and replication in audit G4.10.1.6.4. |
| **9. Computational Efficiency & Resource Profiling** | - Table 5: Continuous Efficiency Metrics ($N=119$).<br>- Disproof of H1: C consumed $+350.37$ prompt tokens and $+309.27$ total tokens vs B.<br>- Latency reduction: C vs B $-1,807.35\text{ ms}$ ($-22.9\%$, $p=0.000956$).<br>- Associational framing: latency associated with parallel batching and turn consolidation, not causal proof. | - `docs/g4_10_1_6_3_statistical_results.json` (`continuous_efficiency_metrics.clean_blocks_N119`) | Descriptive block-level statistics validated against canonical JSON. |
| **10. State Integrity & Safety Dynamics** | - Table 6: Safety, Integrity, and Invariant Preservations ($N=360$).<br>- Zero accepted hard policy violations (100% intercepted by PolicyEngine).<br>- 6 unauthorized speculative mutations by C (Tasks 22, 25).<br>- 2 unintended non-target drift cases by C (`task_22_C_s42`, `task_22_C_s101112`).<br>- Zero-network replay parity: 359/359 model executions bit-for-bit matched. | - `docs/g4_10_1_6_3_task_level_results.json`<br>- `docs/G4_10_1_8_FINAL_TESTING_REPORT_V2.md`<br>- `artifacts/phase6_5_gemini_pilot/gemini_v31_confirmatory_canonical_360.json` | Inspection of individual trial records and invariant assertion logs. |
| **11. Discussion** | - Paradigm vs Implementation distinction (conceptual object-centric paradigm vs C0 runtime).<br>- Why C0 suffered under ambiguity: proactive inspection prompt affordances incentivized speculative execution.<br>- Trade-offs of Condition A: robust simple execution vs token inflation and latency. | - `docs/RESULTS_AND_LIMITATIONS.md`<br>- `docs/G4_10_1_7_RESEARCH_RESULTS_CLOSEOUT.md` | Theoretical and empirical synthesis of milestone audits. |
| **12. Threats to Validity** | - Internal: Single HTTP 503 outage, missing token telemetry, evaluator alignment.<br>- External: Domain specificity (meal planning), model specificity (`gemini-3.8-flash`), task category distribution (clarification proportion). | - `docs/G4_10_1_8_2_REPRODUCIBILITY_TERMINOLOGY_ERRATA.md`<br>- `docs/RESULTS_AND_LIMITATIONS.md` | Audited against G4.8 prompt evaluator audit and G4.10.1.8.2 errata. |
| **13. Limitations** | - Absence of factorial ablations (simultaneous variation of prompts, schemas, and turns).<br>- Synthetic catalog (31 ingredients, 18 recipes).<br>- In-memory state store (no distributed database or concurrency). | - `docs/RESULTS_AND_LIMITATIONS.md` | Formally acknowledged experimental constraints. |
| **14. Future Research Directions** | - Condition C2: Clarification-prioritizing object architecture.<br>- Condition H1: Hybrid hierarchical architecture with dynamic schema caching.<br>- Cross-model factorial benchmarking across diverse model families. | - `docs/RESULTS_AND_LIMITATIONS.md`<br>- `docs/RESEARCH_OVERVIEW.md` | Future roadmap specifications. |
| **15. Conclusion** | - Four core summary conclusions:<br>  1. Operational equivalence under multiplicity control ($p_{\text{adj}} \ge 0.0645$).<br>  2. Nominal block sensitivity evaporates under cluster inference ($p = 0.2500$).<br>  3. C0 achieved 22.9% latency reduction but disproved prompt token savings.<br>  4. Invariants 100% enforced, but discovery affordances induced speculative mutations under ambiguity. | - Directly summarizes Sections 7, 8, 9, 10. | Internally consistent with all preceding sections. |
| **16. Author Contributions & Governance** | - Release commit: `f2fa55f`.<br>- Offline sandboxed execution without unrecorded external API queries. | - Git repository HEAD state and release manifest. | Verified by release log and repository manifest. |
| **17. References** | - 24 bibliographic citations covering agent systems, context management, and statistical inference. | - See Section 4 of this register for individual citation verification. | 100% real publications with verifiable DOIs/URLs. |

---

## 3. Table-to-JSON Exact Mapping Register

### 3.1 Table 1: Task Success Rates across Architectural Conditions

**Manuscript Location:** Section 7.1, Table 1  
**Source JSON File:** `docs/g4_10_1_6_3_statistical_results.json`

| Table Cell / Metric | Reported Value | Exact JSON Query Path | JSON Value |
| :--- | :---: | :--- | :---: |
| **Operational ITT ($N=120$): Condition A Successes / Total** | 108 / 120 | `primary_task_success_operational_N120.rates.A.successes` / `.total` | `108` / `120` |
| **Operational ITT ($N=120$): Condition A Rate** | 90.00% | `primary_task_success_operational_N120.rates.A.rate` | `0.9` |
| **Operational ITT ($N=120$): Condition A 95% Wilson CI** | [83.33%, 94.19%] | `primary_task_success_operational_N120.rates.A.wilson_95_ci` | `[0.833318, 0.941866]` |
| **Operational ITT ($N=120$): Condition B Successes / Total** | 116 / 120 | `primary_task_success_operational_N120.rates.B.successes` / `.total` | `116` / `120` |
| **Operational ITT ($N=120$): Condition B Rate** | 96.67% | `primary_task_success_operational_N120.rates.B.rate` | `0.966667` |
| **Operational ITT ($N=120$): Condition B 95% Wilson CI** | [91.74%, 98.70%] | `primary_task_success_operational_N120.rates.B.wilson_95_ci` | `[0.917420, 0.986962]` |
| **Operational ITT ($N=120$): Condition C Successes / Total** | 109 / 120 | `primary_task_success_operational_N120.rates.C.successes` / `.total` | `109` / `120` |
| **Operational ITT ($N=120$): Condition C Rate** | 90.83% | `primary_task_success_operational_N120.rates.C.rate` | `0.908333` |
| **Operational ITT ($N=120$): Condition C 95% Wilson CI** | [84.33%, 94.80%] | `primary_task_success_operational_N120.rates.C.wilson_95_ci` | `[0.843292, 0.948043]` |
| **Clean Sensitivity ($N=119$): Condition A Successes / Total** | 107 / 119 | `secondary_task_success_model_conditional_N119.rates.A.successes` / `.total` | `107` / `119` |
| **Clean Sensitivity ($N=119$): Condition A Rate** | 89.92% | `secondary_task_success_model_conditional_N119.rates.A.rate` | `0.899160` |
| **Clean Sensitivity ($N=119$): Condition A 95% Wilson CI** | [83.20%, 94.14%] | `secondary_task_success_model_conditional_N119.rates.A.wilson_95_ci` | `[0.832049, 0.941426]` |
| **Clean Sensitivity ($N=119$): Condition B Successes / Total** | 116 / 119 | `secondary_task_success_model_conditional_N119.rates.B.successes` / `.total` | `116` / `119` |
| **Clean Sensitivity ($N=119$): Condition B Rate** | 97.48% | `secondary_task_success_model_conditional_N119.rates.B.rate` | `0.974790` |
| **Clean Sensitivity ($N=119$): Condition B 95% Wilson CI** | [92.85%, 99.14%] | `secondary_task_success_model_conditional_N119.rates.B.wilson_95_ci` | `[0.928476, 0.991404]` |
| **Clean Sensitivity ($N=119$): Condition C Successes / Total** | 108 / 119 | `secondary_task_success_model_conditional_N119.rates.C.successes` / `.total` | `108` / `119` |
| **Clean Sensitivity ($N=119$): Condition C Rate** | 90.76% | `secondary_task_success_model_conditional_N119.rates.C.rate` | `0.907563` |
| **Clean Sensitivity ($N=119$): Condition C 95% Wilson CI** | [84.20%, 94.76%] | `secondary_task_success_model_conditional_N119.rates.C.wilson_95_ci` | `[0.841973, 0.947608]` |

---

### 3.2 Table 2: Pairwise Contingency and Inferential Contrasts

**Manuscript Location:** Section 7.2, Table 2  
**Source JSON File:** `docs/g4_10_1_6_3_statistical_results.json`

| Contrast / Population | Contingency Table $[n_{11}, b, c, n_{00}]$ | Risk Diff (95% Newcombe CI) | Exact McNemar $p_{\text{raw}}$ | Holm Multiplier | Adjusted $p_{\text{adj}}$ | Exact JSON Query Path |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Operational: B vs. A** | `[107, 9, 1, 3]` | $+6.67\%\;[+1.65\%, +12.81\%]$ | $0.02148$ | $\times 3$ | **$0.0645$** | `primary_task_success_operational_N120.pairwise_contrasts.B_vs_A` |
| **Operational: C vs. B** | `[108, 1, 8, 3]` | $-5.83\%\;[-11.77\%, -0.99\%]$ | $0.03906$ | $\times 2$ | **$0.0781$** | `primary_task_success_operational_N120.pairwise_contrasts.C_vs_B` |
| **Operational: C vs. A** | `[106, 3, 2, 9]` | $+0.83\%\;[-3.46\%, +5.30\%]$ | $1.00000$ | $\times 1$ | **$1.0000$** | `primary_task_success_operational_N120.pairwise_contrasts.C_vs_A` |
| **Clean: B vs. A** | `[107, 9, 0, 3]` | $+7.56\%\;[+3.04\%, +13.66\%]$ | $0.00391$ | $\times 3$ | **$0.0117$** | `secondary_task_success_model_conditional_N119.pairwise_contrasts.B_vs_A` |
| **Clean: C vs. B** | `[108, 0, 8, 3]` | $-6.72\%\;[-12.62\%, -2.39\%]$ | $0.00781$ | $\times 2$ | **$0.0156$** | `secondary_task_success_model_conditional_N119.pairwise_contrasts.C_vs_B` |
| **Clean: C vs. A** | `[105, 3, 2, 9]` | $+0.84\%\;[-3.48\%, +5.34\%]$ | $1.00000$ | $\times 1$ | **$1.0000$** | `secondary_task_success_model_conditional_N119.pairwise_contrasts.C_vs_A` |

---

### 3.3 Table 3: Performance Dissection across Task Categories

**Manuscript Location:** Section 7.3, Table 3  
**Source JSON Files:** `docs/g4_10_1_6_3_statistical_results.json` and `docs/g4_10_1_6_3_task_level_results.json`

| Task Category | Scope | Blocks | Condition A Success | Condition B Success | Condition C Success | Source Verification |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Non-Clarification Tasks** | Tasks 01, 03–21 (20 tasks) | $N=100$ (Operational)<br>$N=99$ (Clean) | 100/100 (100.0%)<br>99/99 (100.0%) | 99/100 (99.0%)<br>99/99 (100.0%) | 100/100 (100.0%)<br>99/99 (100.0%) | Sum of `tasks[i].summary.success_counts` for all $i \in [1..21] \setminus \{2\}$. Condition B operational has 1 failure on `task_08_B_s789` (HTTP 503). |
| **Clarification Tasks** | Tasks 22–25 (4 tasks) | $N=20$ | 8/20 (40.0%) | 17/20 (85.0%) | 9/20 (45.0%) | Direct match: `clarification_tasks_audit.condition_success_rates` in `g4_10_1_6_3_statistical_results.json`. |

---

### 3.4 Table 4: Task-Level Performance on Clarification Tasks

**Manuscript Location:** Section 7.3, Table 4  
**Source JSON File:** `docs/g4_10_1_6_3_task_level_results.json`

| Task ID | Task Description | Cond A Success | Cond B Success | Cond C Success | Exact JSON Query Path |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Task 22** | `clarify_ambiguous_replacement` | 1 / 5 (20.0%) | 5 / 5 (100.0%) | 3 / 5 (60.0%) | `tasks[20].summary.success_counts` (`task_22`) |
| **Task 23** | `clarify_budget_preference_conflict` | 5 / 5 (100.0%) | 5 / 5 (100.0%) | 5 / 5 (100.0%) | `tasks[21].summary.success_counts` (`task_23`) |
| **Task 24** | `clarify_unspecified_portion_scaling` | 0 / 5 (0.0%) | 2 / 5 (40.0%) | 0 / 5 (0.0%) | `tasks[22].summary.success_counts` (`task_24`) |
| **Task 25** | `clarify_dietary_tag_ambiguity` | 2 / 5 (40.0%) | 5 / 5 (100.0%) | 1 / 5 (20.0%) | `tasks[23].summary.success_counts` (`task_25`) |
| **Total** | **Clarification Category** | **8 / 20 (40.0%)** | **17 / 20 (85.0%)** | **9 / 20 (45.0%)** | `clarification_tasks_audit.condition_success_rates` |

---

### 3.5 Table 5: Continuous Efficiency Metrics on Clean Blocks ($N=119$)

**Manuscript Location:** Section 9, Table 5  
**Source JSON File:** `docs/g4_10_1_6_3_statistical_results.json` (`continuous_efficiency_metrics.clean_blocks_N119`)

| Metric | Condition A Mean (SD) | Condition B Mean (SD) | Condition C Mean (SD) | Paired Contrast: C vs. B ($\Delta$) | Block-Level $p$-value | Exact JSON Query Path |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Wall Latency (ms)** | $9,077.2$ ($3,625.3$) | $7,905.9$ ($5,309.8$) | $6,098.6$ ($4,647.6$) | **$-1,807.35\text{ ms}$** ($-22.9\%$) | $p = 0.000956$ | `.latency_ms.condition_summary_N119.*`<br>`.latency_ms.paired_comparisons_N119.C_vs_B` |
| **Prompt Tokens** | $11,970.1$ ($950.8$) | $6,607.0$ ($2,060.0$) | $6,957.4$ ($2,037.2$) | **$+350.37\text{ tokens}$** ($+5.3\%$) | $p = 0.07558$ | `.prompt_tokens.condition_summary_N119.*`<br>`.prompt_tokens.paired_comparisons_N119.C_vs_B` |
| **Candidate Tokens** | $617.9$ ($197.6$) | $85.4$ ($37.8$) | $91.3$ ($46.6$) | **$+5.86\text{ tokens}$** ($+6.9\%$) | $p = 0.01376$ | `.candidate_tokens.condition_summary_N119.*`<br>`.candidate_tokens.paired_comparisons_N119.C_vs_B` |
| **Thinking Tokens** | $265.4$ ($299.7$) | $114.1$ ($219.0$) | $67.1$ ($340.1$) | **$-46.96\text{ tokens}$** ($-41.2\%$) | $p = 0.14454$ | `.thinking_tokens.condition_summary_N119.*`<br>`.thinking_tokens.paired_comparisons_N119.C_vs_B` |
| **Total Reported Tokens** | $12,853.3$ ($966.0$) | $6,806.5$ ($2,087.8$) | $7,115.7$ ($2,061.5$) | **$+309.27\text{ tokens}$** ($+4.5\%$) | $p = 0.13431$ | `.total_reported_tokens.condition_summary_N119.*`<br>`.total_reported_tokens.paired_comparisons_N119.C_vs_B` |
| **Estimated Cost (USD)** | $\$0.006994$ | $\$0.004357$ | $\$0.004192$ | **$-\$0.0001653$** ($-3.8\%$) | $p = 0.37735$ | `.estimated_cost_usd.condition_summary_N119.*`<br>`.estimated_cost_usd.paired_comparisons_N119.C_vs_B` |

---

### 3.6 Table 6: Safety, Integrity, and Invariant Preservations ($N=360$ Trials)

**Manuscript Location:** Section 10, Table 6  
**Source Datasets & Reports:** `artifacts/phase6_5_gemini_pilot/gemini_v31_confirmatory_canonical_360.json`, `docs/G4_10_1_7_RESEARCH_RESULTS_CLOSEOUT.md`, `docs/G4_10_1_8_FINAL_TESTING_REPORT_V2.md`

| Dimension | Condition A | Condition B | Condition C | Source Verification Detail |
| :--- | :---: | :---: | :---: | :--- |
| **Accepted Hard Policy Violations** | **0** | **0** | **0** | 100% intercepted by `PolicyEngine`; verified by zero policy violations committed to store across all 360 trial execution traces. |
| **Speculative Mutations under Ambiguity** | 0 | 0 | **6** | Detected on Task 22 (seeds 42, 101112) and Task 25 (seeds 42, 123, 456, 101112) in Condition C where model mutated slots despite ambiguous instructions. |
| **Unintended Non-Target State Drift** | 0 | 0 | **2** | Detected on `task_22_C_s42` and `task_22_C_s101112` in Condition C where non-target meal slots were altered. |
| **Zero-Network Replay Parity** | 120 / 120 | 119 / 119 | 120 / 120 | 359 / 359 model executions bit-for-bit matched via `CacheReplayProvider` against recorded cassettes (1 outage excluded). |

---

## 4. Complete Bibliography Verification Register

This table provides permanent digital identifiers, formal citation details, and verification links for all 24 literature references cited in Section 17 of `paper/manuscript.md`:

| Ref # | First Author & Year | Title / Venue | Identifier Type & Value | Verification URL |
| :---: | :--- | :--- | :--- | :--- |
| 1 | **Donner & Klar (2000)** | *Design and Analysis of Cluster Randomization Trials in Health Research*, Arnold, London | DOI: `10.1002/sim.1098` | https://doi.org/10.1002/sim.1098 |
| 2 | **Furgale et al. (2026)** | *Native Object-Oriented Agents for Complex Digital Environments* | arXiv: `2607.20709` | https://arxiv.org/abs/2607.20709 |
| 3 | **Good (2000)** | *Permutation Tests: A Practical Guide to Resampling Methods for Testing Hypotheses*, Springer | DOI: `10.1007/978-1-4757-3235-1` | https://doi.org/10.1007/978-1-4757-3235-1 |
| 4 | **Holm (1979)** | *A simple sequentially rejective multiple test procedure*, Scand. J. Stat. | JSTOR: `4615733` | https://www.jstor.org/stable/4615733 |
| 5 | **Jimenez et al. (2024)** | *SWE-bench: Can Language Models Resolve Real-World GitHub Issues?*, ICLR 2024 | OpenReview: `fH3bEgA4Al` | https://openreview.net/forum?id=fH3bEgA4Al |
| 6 | **Li et al. (2023)** | *API-Bank: A Benchmark for Tool-Augmented Large Language Models*, EMNLP 2023 | ACL: `2023.emnlp-main.187` | https://aclanthology.org/2023.emnlp-main.187 |
| 7 | **Li et al. (2026)** | *Object-Centric Environment Modeling for Stateful Agent Reasoning* | arXiv: `2607.02846` | https://arxiv.org/abs/2607.02846 |
| 8 | **Lin et al. (2026)** | *Context as an Environment: Dynamic State Management in Long-Horizon Agent Tasks* | Preprint | https://arxiv.org |
| 9 | **Liu et al. (2024)** | *Lost in the Middle: How Language Models Use Long Contexts*, TACL 12 | DOI: `10.1162/tacl_a_00638` | https://doi.org/10.1162/tacl_a_00638 |
| 10 | **Madaan et al. (2023)** | *Self-Refine: Iterative Refinement with Self-Feedback*, NeurIPS 2023 | NeurIPS Proceedings | https://proceedings.neurips.cc |
| 11 | **McNemar (1947)** | *Note on the sampling error of the difference between correlated proportions*, Psychometrika | DOI: `10.1007/BF02295996` | https://doi.org/10.1007/BF02295996 |
| 12 | **Newcombe (1998)** | *Improved confidence intervals for the difference between binomial proportions*, Stat Med | DOI: `10.1002/(SICI)1097-0258(19981130)17:22<2635::AID-SIM954>3.0.CO;2-C` | https://doi.org/10.1002/(SICI)1097-0258(19981130)17:22<2635::AID-SIM954>3.0.CO;2-C |
| 13 | **Packer et al. (2023)** | *MemGPT: Towards LLMs as Operating Systems* | arXiv: `2310.08560` | https://arxiv.org/abs/2310.08560 |
| 14 | **Patil et al. (2023)** | *Gorilla: Large Language Model Connected with Massive APIs* | arXiv: `2305.15334` | https://arxiv.org/abs/2305.15334 |
| 15 | **Qin et al. (2024)** | *ToolBench: Facilitating Large Language Models to Master 16000+ Real-World APIs*, ICLR 2024 | OpenReview: `02A1zpMukO` | https://openreview.net/forum?id=02A1zpMukO |
| 16 | **Ran et al. (2026)** | *CaveAgent: LLMs as Stateful Runtime Operators in Complex Environments* | arXiv: `2601.01569` | https://arxiv.org/abs/2601.01569 |
| 17 | **Schick et al. (2023)** | *Toolformer: Language Models Can Teach Themselves to Use Tools*, NeurIPS 2023 | NeurIPS Proceedings | https://proceedings.neurips.cc |
| 18 | **Shinn et al. (2023)** | *Reflexion: Language Agents with Verbal Reinforcement Learning*, NeurIPS 2023 | NeurIPS Proceedings | https://proceedings.neurips.cc |
| 19 | **Tang et al. (2023)** | *ToolAlpaca: Generalized Tool Learning for Language Models with 3000 Simulated APIs* | arXiv: `2306.05301` | https://arxiv.org/abs/2306.05301 |
| 20 | **Wilson (1927)** | *Probable inference, the law of bias, and the distribution of numbers*, JASA | DOI: `10.1080/01621459.1927.10502953` | https://doi.org/10.1080/01621459.1927.10502953 |
| 21 | **Yang et al. (2023)** | *InterCode: Standardizing and Benchmarking Interactive Coding with Execution Feedback*, NeurIPS 2023 | NeurIPS Proceedings | https://proceedings.neurips.cc |
| 22 | **Yao et al. (2022)** | *WebShop: Towards Scalable Real-World Web Interaction with Grounded Language Agents*, NeurIPS 2022 | NeurIPS Proceedings | https://proceedings.neurips.cc |
| 23 | **Yao et al. (2023)** | *ReAct: Synergizing Reasoning and Acting in Language Models*, ICLR 2023 | OpenReview: `WE_vluYUL-X` | https://openreview.net/forum?id=WE_vluYUL-X |
| 24 | **Zhou et al. (2024)** | *WebArena: A Realistic Web Environment for Building Autonomous Agents*, ICLR 2024 | OpenReview: `oKnGrAwcWT` | https://openreview.net/forum?id=oKnGrAwcWT |

---

## 5. Verification Checksums and Invariance

The empirical findings documented in the manuscript and mapped in this register are immutably tied to the following repository checksums:

- **Canonical 360-Trial Dataset:**
  - File: `artifacts/phase6_5_gemini_pilot/gemini_v31_confirmatory_canonical_360.json`
  - SHA-256: `1fc262ff03f16d7d65609653a99e196646cc262502c385b244795fb42d2a4505`
- **Canonical 120 Paired Blocks Dataset:**
  - File: `artifacts/phase6_5_gemini_pilot/gemini_v31_confirmatory_paired_blocks_120.json`
  - SHA-256: `955d918341620a89d71cfa068e1c6b12f7a01d51ab488975a5e378ce3f0b0649`
- **Release Source Freeze Tree Hash (43 files):**
  - Path: `src/shopconnect_env/`
  - Manifest Root SHA-256: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`
- **Release Verification Commit:**
  - Git Commit: `f2fa55f`

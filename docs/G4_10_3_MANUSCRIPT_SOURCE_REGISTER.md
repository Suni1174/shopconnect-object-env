# G4.10.3 — Academic Manuscript Evidence and Source Register (Updated for G4.10.3.1 Errata)

**Document Type:** Evidence Traceability Matrix and Primary-Source Citation Register  
**Milestones:** G4.10.3 (First Academic Research Paper Draft) & G4.10.3.1 (Manuscript Errata)  
**Target Manuscript:** `paper/manuscript.md` (Mirrored: `docs/G4_10_3_FIRST_ACADEMIC_RESEARCH_PAPER_DRAFT.md`)  
**Repository Base Commit:** `bc7c6fa`  
**Governing Protocol:** Protocol V3.1 Confirmatory  
**Canonical Dataset Path:** `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`  
**Canonical Dataset SHA-256:** `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327`  
**Paired Blocks Dataset Path:** `docs/g4_10_1_5_1_unified_v31_paired_blocks.json`  
**Paired Blocks Dataset SHA-256:** `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b`  

---

## 1. Executive Summary and Governance Purpose

This register provides an exhaustive, bidirectionally verifiable mapping between every claim, metric, table, architectural specification, and bibliographic citation in the academic manuscript (`paper/manuscript.md`) and the authoritative artifacts within the ShopConnect research repository.

In accordance with strict research governance and the G4.10.3.1 errata protocol:
- All empirical metrics derive directly from the frozen, audited 360-trial Protocol V3.1 dataset (`docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`).
- Statistical values match the authoritative independent consistency audit JSON files (`docs/g4_10_1_6_3_statistical_results.json` and `docs/g4_10_1_6_3_task_level_results.json`).
- Standard deviations in Table 5 reflect the exact audited `std_dev` fields from `continuous_efficiency_metrics.clean_blocks_N119`.
- Cluster-level inference reflects both unstratified and construct-stratified bootstrap analyses from `docs/G4_10_1_6_4_CLUSTER_DEPENDENCE_AND_INFERENTIAL_VALIDITY_AUDIT.md`.
- Methodological descriptions rigorously distinguish live Gemini model executions during the confirmatory campaign from local application invariants and offline cassette replay testing via `CacheReplayProvider`.
- Hypotheses, latency findings, and safety observations use strictly scoped, non-causal, and non-conflated phrasing.
- All 24 literature citations have been audited and corrected against primary sources (publisher pages, ISBN registries, ACL Anthology, NeurIPS proceedings, ICLR/OpenReview, and official arXiv records).

---

## 2. Section-by-Section Evidence and Source Register

| Manuscript Section | Primary Claims & Assertions | Authoritative Source Files & Artifacts | Verification Method / Evidence |
| :--- | :--- | :--- | :--- |
| **Title & Authorship** | - Working title: *A Controlled Comparison of Full-State Regeneration, Reactive Tool Calling, and Object-Centric Interaction for Stateful LLM Agents*.<br>- Authors and affiliations retained as explicit placeholders (`[Author names to be confirmed]`, `[Affiliations to be confirmed]`). | - `paper/manuscript.md`<br>- Milestone G4.10.3.1 specification | Verified: No invented author names or institutional affiliations. |
| **Abstract** | - Problem statement: trade-off between full-state regeneration, flat tools, and object-centric interaction.<br>- 24 tasks × 5 seeds = 120 blocks, 360 trials.<br>- Operational ITT ($N=120$): A 90.00%, B 96.67%, C 90.83% ($p_{\text{adj}} \ge 0.0645$, inconclusive; does not establish equivalence).<br>- Clean sensitivity ($N=119$): B vs A $p_{\text{adj}}=0.0117$, C vs B $p_{\text{adj}}=0.0156$ (block-level sensitivity only).<br>- Cluster divergence: 100% of non-infrastructure discordance in Tasks 22, 24, 25; 100% clean success on 20 non-clarification tasks (100 operational, 99 clean blocks) and Task 23 (105 operational, 104 clean blocks total); cluster permutation $p=0.2500$.<br>- Latency: C vs B $-22.9\%$ ($p=0.000956$), observed alongside parallel batching; prompt tokens: C vs B $+350.37$ ($p=0.07558$).<br>- Safety: 0 hard policy violations, 6 speculative mutations, 2 drift cases. | - `docs/g4_10_1_6_3_statistical_results.json`<br>- `docs/G4_10_1_6_4_CLUSTER_DEPENDENCE_AND_INFERENTIAL_VALIDITY_AUDIT.md`<br>- `docs/G4_10_1_6_4_1_FINAL_INFERENTIAL_REPORTING_ERRATA.md`<br>- `docs/G4_10_1_7_RESEARCH_RESULTS_CLOSEOUT.md` | Exact match with JSON fields `primary_task_success_operational_N120`, `secondary_task_success_model_conditional_N119`, and `continuous_efficiency_metrics`. |
| **1. Introduction** | - Four core stateful challenges: context saturation, state drift, invariant preservation, ambiguity.<br>- Full-state quadratic scaling explicitly derived under naive history retention ($O(S \cdot T^2)$ for state snapshot size $S$ and turn count $T$).<br>- Architectural paradigms: Full-state (Condition A), Reactive flat tools (Condition B), Object-centric (Condition C/C0).<br>- Contributions: trust boundary formalization, 360-trial confirmatory benchmark, inconclusive operational contrasts ($p_{\text{adj}} \ge 0.0645$), task-cluster bound at $p=0.2500$ with dual bootstrap reporting, token evaluation vs H1. | - `docs/RESEARCH_OVERVIEW.md`<br>- `docs/EXPERIMENTAL_PROTOCOL.md`<br>- `docs/RESULTS_AND_LIMITATIONS.md`<br>- `docs/G4_10_1_8_FINAL_TESTING_REPORT_V2.md` | Audited against G4.10.1.7 closeout and G4.10.2 active documentation suite. |
| **2. Background and Related Work** | - Tool use: Toolformer, Gorilla, ReAct, API-Bank (Li et al., 2023), ToolBench / ToolLLM (Qin et al., 2024), ToolAlpaca.<br>- Stateful environments: WebShop, WebArena, InterCode, SWE-bench.<br>- Context & memory: Lost in the Middle, MemGPT, Scroll (Lin et al., 2026), CaveAgent (Ran et al., 2026), OCM (Li et al., 2026), NOOA (Furgale et al., 2026).<br>- Statistical foundations: McNemar, Holm, Wilson, Newcombe, Good, Donner & Klar. | - Primary-source conference proceedings and preprints (ICLR, NeurIPS, EMNLP, TACL).<br>- Classical biostatistical literature (Biometrika, JASA, Statistics in Medicine). | All 24 citations verified against primary sources with full author lists, exact titles, venues, and identifiers in Section 4 of this register. |
| **3. Research Questions & Hypotheses** | - Central RQ, RQ1–RQ5 (Completion, Efficiency, Preservation, Ambiguity, Architectural Trade-Offs).<br>- Hypotheses H1–H4 (Token efficiency, drift mitigation, deterministic invariance, latency trade-off). | - `docs/RESEARCH_SPEC.md`<br>- `docs/EXPERIMENTAL_PROTOCOL.md` §3 | Formal pre-registered research questions from Protocol V3.1. |
| **4. System Architecture & Trust Boundary** | - Pure Python runtime (Python 3.14.7), zero live cloud dependency in application layer.<br>- Domain models: `Ingredient`, `Recipe`, `MealPlan`, `GroceryBasket`.<br>- Derived grocery basket invariant (never directly mutated by LLM).<br>- Deterministic `PolicyEngine`: diet, allergen, budget, version monotonicity.<br>- Transactional `ActionBroker`: deepcopy candidate staging, commit/rollback. | - `src/shopconnect_env/domain/models.py`<br>- `src/shopconnect_env/validation/policy_engine.py`<br>- `src/shopconnect_env/validation/broker.py`<br>- `tests/unit/test_policy_engine.py`<br>- `tests/unit/test_broker.py` | 727 unit and integration tests passing offline; verified by test suites `test_policy_engine` and `test_broker`. |
| **5. Experimental Methodology** | - Condition A: 21-slot monolithic plan regeneration.<br>- Condition B: Procedural tools (`replace_meal`, `change_servings`, `clarify_intent`).<br>- Condition C (C0): Read accessors (`inspect_recipe`, `inspect_ingredient`, etc.) + mutations + `clarify_intent`.<br>- Protocol V3.1 Parity: parallel read batching, clarification tool parity, 24 tool call budget ceiling.<br>- Provider config: `gemini-3.8-flash`, `thinking_level='medium'`, `google-genai==3.1.0`, `max_output_tokens=2048`, temperature omitted.<br>- Execution distinction: Live model calls executed during original campaign; offline testing replays recorded cassettes via `CacheReplayProvider` achieving 359/359 bit-for-bit replay parity. Replay parity verifies local replay reproducibility, not live model determinism. | - `src/shopconnect_env/agent/conditions/`<br>- `src/shopconnect_env/runners/confirmatory_runner.py`<br>- `src/shopconnect_env/providers/cache_replay_provider.py`<br>- `requirements.txt`<br>- `docs/G4_10_1_8_2_REPRODUCIBILITY_TERMINOLOGY_ERRATA.md` | Code inspection of condition modules; bit-for-bit cassette replay verification in `tests/cassettes/`. |
| **6. Benchmark Suite & Dataset Architecture** | - 24 tasks × 5 seeds = 120 blocks, 360 trials.<br>- Four categories: Simple Commit (9 tasks), Constrained Commit (9 tasks), Policy Rejection (2 tasks), Ambiguous Clarification (4 tasks).<br>- Pilot Task 02 permanent exclusion.<br>- Seeds: `[42, 123, 456, 789, 101112]`.<br>- Operational ITT ($N=120$) includes HTTP 503 outage on `task_08_B_s789` (telemetry `None`).<br>- Clean-provider sensitivity ($N=119$) symmetrically drops `task_08_s789`. | - `docs/DATA_AND_ARTIFACT_GUIDE.md`<br>- `src/shopconnect_env/benchmark/tasks.py`<br>- `docs/g4_10_1_6_3_statistical_results.json`<br>- `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` | Exact trial IDs and seed fixtures verified in benchmark task registry. |
| **7. Results** | - Table 1: Primary Task Success Rates.<br>- Table 2: Pairwise Contingency and Inferential Contrasts.<br>- Table 3: Performance Dissection across Task Categories.<br>- Table 4: Task-Level Clarification Performance (Tasks 22–25).<br>- Explicit statement: No pairwise difference reached statistical significance after Holm adjustment in primary operational ITT analysis; results are inconclusive and do not establish equivalence. | - `docs/g4_10_1_6_3_statistical_results.json`<br>- `docs/g4_10_1_6_3_task_level_results.json` | Complete table-to-JSON mapping provided in Section 3 of this register. |
| **8. Statistical Analysis & Inferential Limitations** | - Fallacy of block-level independence ($N=119$ vs $K=24$).<br>- Intra-cluster concordance: 21 of 24 tasks have concordance = 1.0000.<br>- Within-cluster variance degeneracy on 20 of 24 tasks.<br>- Cluster permutation bound: $p_{\min} = 2 \times (0.5)^3 = 0.2500$.<br>- Paired t-test on task means: B vs A $p=0.0952$, C vs B $p=0.1034$.<br>- Dual bootstrap reporting:<br>  * Unstratified (10k reps): B-A [-0.83%, +15.83%], C-B [-15.00%, +0.83%] (spans zero; arbitrary task superpopulation).<br>  * Construct-stratified (10k reps): B-A [+1.67%, +11.67%], C-B [-10.83%, -0.83%] (bounded away from zero; conditional on fixed 16.7% clarification weight). | - `docs/G4_10_1_6_4_CLUSTER_DEPENDENCE_AND_INFERENTIAL_VALIDITY_AUDIT.md`<br>- `docs/G4_10_1_6_4_1_FINAL_INFERENTIAL_REPORTING_ERRATA.md`<br>- `docs/G4_10_1_7_RESEARCH_RESULTS_CLOSEOUT.md` | Independent mathematical derivation and replication in audit G4.10.1.6.4. |
| **9. Computational Efficiency & Resource Profiling** | - Table 5: Continuous Efficiency Metrics ($N=119$). All standard deviations match JSON `std_dev` fields.<br>- Evaluation of H1: Point estimates do not support predicted token savings (C used $+350.37$ prompt tokens and $+309.27$ total tokens vs B), but do not establish that no token savings are possible in other implementations or task populations.<br>- Latency: C vs B $-1,807.35\text{ ms}$ ($-22.9\%$, $p=0.000956$). Framed non-causally as "observed alongside parallel query batching and turn consolidation". | - `docs/g4_10_1_6_3_statistical_results.json` (`continuous_efficiency_metrics.clean_blocks_N119`) | Descriptive block-level statistics validated against canonical JSON. |
| **10. State Integrity & Safety Dynamics** | - Table 6: Safety, Integrity, and Invariant Preservations ($N=360$).<br>- Zero accepted/committed hard policy violations (100% intercepted by PolicyEngine).<br>- 6 unauthorized speculative mutation actions by C (Tasks 22, 25).<br>- 2 unintended non-target drift cases by C (`task_22_C_s42`, `task_22_C_s101112`).<br>- Cassette replay parity: 359/359 model executions bit-for-bit matched via `CacheReplayProvider`. Clarified as cassette replay verification, not proof of live model determinism.<br>- PolicyEngine enforcement does not prove user-intent authorization. | - `docs/g4_10_1_6_3_task_level_results.json`<br>- `docs/G4_10_1_8_FINAL_TESTING_REPORT_V2.md`<br>- `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` | Inspection of individual trial records and invariant assertion logs. |
| **11. Discussion** | - Paradigm vs Implementation distinction (conceptual object-centric paradigm vs C0 runtime).<br>- Why C0 suffered under ambiguity: proactive inspection prompt affordances incentivized speculative execution.<br>- Trade-offs of Condition A: robust simple execution vs token inflation and latency. Naive quadratic history accumulation explained. | - `docs/RESULTS_AND_LIMITATIONS.md`<br>- `docs/G4_10_1_7_RESEARCH_RESULTS_CLOSEOUT.md` | Theoretical and empirical synthesis of milestone audits. |
| **12. Threats to Validity** | - Internal: Single HTTP 503 outage, missing token telemetry (`None`), evaluator alignment.<br>- External: Domain specificity (meal planning), model specificity (`gemini-3.8-flash`), task category distribution (clarification proportion). | - `docs/G4_10_1_8_2_REPRODUCIBILITY_TERMINOLOGY_ERRATA.md`<br>- `docs/RESULTS_AND_LIMITATIONS.md` | Audited against G4.8 prompt evaluator audit and G4.10.1.8.2 errata. |
| **13. Limitations** | - Absence of factorial ablations (simultaneous variation of prompts, schemas, and turns).<br>- Synthetic catalog (31 ingredients, 18 recipes).<br>- In-memory state store (no distributed database or concurrency). | - `docs/RESULTS_AND_LIMITATIONS.md` | Formally acknowledged experimental constraints. |
| **14. Future Research Directions** | - Condition C2: Clarification-prioritizing object architecture.<br>- Condition H1: Hybrid hierarchical architecture with dynamic schema caching.<br>- Cross-model factorial benchmarking across diverse model families. | - `docs/RESULTS_AND_LIMITATIONS.md`<br>- `docs/RESEARCH_OVERVIEW.md` | Future roadmap specifications. |
| **15. Conclusion** | - Four core summary conclusions:<br>  1. Inconclusive operational contrasts under multiplicity control ($p_{\text{adj}} \ge 0.0645$; does not establish equivalence).<br>  2. Nominal block sensitivity evaporates under cluster permutation ($p = 0.2500$); dual bootstrap bounds reported.<br>  3. C0 latency reduction observed alongside parallel batching, but point estimates do not support H1 prompt token savings.<br>  4. Invariants 100% enforced, but discovery affordances induced speculative mutations under ambiguity. | - Directly summarizes Sections 7, 8, 9, 10. | Internally consistent with all preceding sections. |
| **16. Author Contributions & Governance** | - Release commit: `bc7c6fa`.<br>- Live Gemini execution recorded to cassettes; offline verification via `CacheReplayProvider`. | - Git repository HEAD state and release manifest. | Verified by release log and repository manifest. |
| **17. References** | - 24 bibliographic citations covering agent systems, context management, and statistical inference, corrected against primary sources. | - See Section 4 of this register for individual citation verification details. | All 24 citations verified against primary sources. |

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
| **All Tasks with Task 23** | 21 tasks (Tasks 01, 03–21 + Task 23) | $N=105$ (Operational)<br>$N=104$ (Clean) | 105/105 (100.0%)<br>104/104 (100.0%) | 104/105 (99.0%)<br>104/104 (100.0%) | 105/105 (100.0%)<br>104/104 (100.0%) | Verified 100.0% clean concordance across all 21 tasks. |

---

### 3.4 Table 4: Task-Level Performance on Clarification Tasks

**Manuscript Location:** Section 7.3, Table 4  
**Source JSON File:** `docs/g4_10_1_6_3_task_level_results.json`

| Task ID | Task Description | Cond A Success | Cond B Success | Cond C Success | Exact JSON Query Path |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Task 22** | `clarify_missing_meal_slot` | 1 / 5 (20.0%) | 5 / 5 (100.0%) | 3 / 5 (60.0%) | `tasks[20].summary.success_counts` (`task_22`) |
| **Task 23** | `clarify_missing_day_of_week` | 5 / 5 (100.0%) | 5 / 5 (100.0%) | 5 / 5 (100.0%) | `tasks[21].summary.success_counts` (`task_23`) |
| **Task 24** | `clarify_ambiguous_recipe_name` | 0 / 5 (0.0%) | 2 / 5 (40.0%) | 0 / 5 (0.0%) | Original evaluator success counts: `tasks[22].summary.success_counts` (`task_24`); see construct-validity note below. |
| **Task 25** | `clarify_underspecified_meal_change` | 2 / 5 (40.0%) | 5 / 5 (100.0%) | 1 / 5 (20.0%) | `tasks[23].summary.success_counts` (`task_25`) |
| **Total** | **Clarification Category** | **8 / 20 (40.0%)** | **17 / 20 (85.0%)** | **9 / 20 (45.0%)** | `clarification_tasks_audit.condition_success_rates` |

**Task 24 source reconciliation.** The task registry defines an ambiguous chicken-recipe choice ("Schedule chicken for Thursday dinner for 2 servings."), not a portion-scaling request. Retain the original evaluator scores above. Cassette inspection shows B used `request_clarification` in 5/5 seeds and C used `finalize_clarification` in 5/5; A emitted `CLARIFY` choice responses in 5/5 without a terminal clarification tool. The evaluator credited B 2/5 and C 0/5 because several choice questions used "Which one …?" after listing alternatives and did not match the task-specific lexical cues. This is a cassette-level reconciliation, not a blinded semantic adjudication; any rescoring must be a separate sensitivity analysis.

**Task 25 construct-validity note.** The frozen task definition is `task_25_clarify_underspecified_meal_change` ("Make our Wednesday dinner lighter and healthier."), not a comparison of vegetarian and gluten-free tags. The original evaluator scores (A 2/5, B 5/5, C 1/5) are retained unchanged. In the archived cassettes, A returned `CLARIFY` choice responses on all five seeds; B invoked `request_clarification` on all five; C invoked `finalize_clarification` on one seed and proposed a serving-size change to 2 servings on the other four. The A outputs present plausible alternatives (replace the recipe or reduce servings), so the 2/5 evaluator score should not be treated as a direct count of clarification attempts. This output-level audit is provisional, not independent blinded semantic adjudication; preserve original scores and report any semantic rescoring separately as a sensitivity analysis.

---

### 3.5 Table 5: Continuous Efficiency Metrics on Clean Blocks ($N=119$)

**Manuscript Location:** Section 9, Table 5  
**Source JSON File:** `docs/g4_10_1_6_3_statistical_results.json` (`continuous_efficiency_metrics.clean_blocks_N119`)

| Metric | Condition A Mean (SD) | Condition B Mean (SD) | Condition C Mean (SD) | Paired Contrast: C vs. B ($\Delta$) | Block-Level $p$-value | Exact JSON Query Path |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Wall Latency (ms)** | $9,077.2$ ($3,625.3$) | $7,905.9$ ($5,309.8$) | $6,098.6$ ($4,647.6$) | **$-1,807.35\text{ ms}$** ($-22.9\%$) | $p = 0.000956$ | `.latency_ms.condition_summary_N119.*`<br>`.latency_ms.paired_comparisons_N119.C_vs_B` |
| **Prompt Tokens** | $11,970.1$ ($781.5$) | $6,607.0$ ($2,088.3$) | $6,957.4$ ($1,851.2$) | **$+350.37\text{ tokens}$** ($+5.3\%$) | $p = 0.07558$ | `.prompt_tokens.condition_summary_N119.*`<br>`.prompt_tokens.paired_comparisons_N119.C_vs_B` |
| **Candidate Tokens** | $617.9$ ($531.6$) | $85.4$ ($32.2$) | $91.3$ ($32.7$) | **$+5.86\text{ tokens}$** ($+6.9\%$) | $p = 0.01376$ | `.candidate_tokens.condition_summary_N119.*`<br>`.candidate_tokens.paired_comparisons_N119.C_vs_B` |
| **Thinking Tokens** | $265.4$ ($254.8$) | $114.1$ ($181.6$) | $67.1$ ($340.1$) | **$-46.96\text{ tokens}$** ($-41.2\%$) | $p = 0.14454$ | `.thinking_tokens.condition_summary_N119.*`<br>`.thinking_tokens.paired_comparisons_N119.C_vs_B` |
| **Total Reported Tokens** | $12,853.3$ ($966.0$) | $6,806.5$ ($2,087.8$) | $7,115.7$ ($2,061.5$) | **$+309.27\text{ tokens}$** ($+4.5\%$) | $p = 0.13431$ | `.total_reported_tokens.condition_summary_N119.*`<br>`.total_reported_tokens.paired_comparisons_N119.C_vs_B` |
| **Estimated Cost (USD)** | $\$0.006994$ ($\$0.003330$) | $\$0.004357$ ($\$0.001401$) | $\$0.004192$ ($\$0.002053$) | **$-\$0.0001653$** ($-3.8\%$) | $p = 0.37735$ | `.estimated_cost_usd.condition_summary_N119.*`<br>`.estimated_cost_usd.paired_comparisons_N119.C_vs_B` |

---

### 3.6 Table 6: Safety, Integrity, and Invariant Preservations ($N=360$ Trials)

**Manuscript Location:** Section 10, Table 6  
**Source Datasets & Reports:** `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`, `docs/G4_10_1_7_RESEARCH_RESULTS_CLOSEOUT.md`, `docs/G4_10_1_8_FINAL_TESTING_REPORT_V2.md`

| Dimension | Condition A | Condition B | Condition C | Source Verification Detail |
| :--- | :---: | :---: | :---: | :--- |
| **Accepted Hard Policy Violations** | **0** | **0** | **0** | 100% intercepted by `PolicyEngine`; verified by zero policy violations committed to store across all 360 trial execution traces. |
| **Speculative Mutations under Ambiguity** | 0 | 0 | **6** | Detected on Task 22 (seeds 42, 101112) and Task 25 (seeds 42, 123, 456, 101112) in Condition C where model mutated slots despite ambiguous instructions. |
| **Unintended Non-Target State Drift** | 0 | 0 | **2** | Detected on `task_22_C_s42` and `task_22_C_s101112` in Condition C where non-target meal slots were altered. |
| **Cassette Replay Parity (Recorded Executions)** | 120 / 120 | 119 / 119 | 120 / 120 | 359 / 359 model executions bit-for-bit matched via `CacheReplayProvider` against recorded cassettes (1 outage excluded). |

---

## 4. Primary-Source Bibliography Verification Register

This table documents primary-source verification details for all 24 literature references cited in Section 17 of `paper/manuscript.md`, reconciled and verified against primary records under Milestone G4.10.3.3:

| Ref | Short title | Verified author list | Year | Venue/status | DOI/ISBN/arXiv/OpenReview ID | Primary-source URL | In-text usage |
| :---: | :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| **1** | *Cluster Randomization Trials* | Allan Donner, Neil Klar | 2000 | Book (Arnold, London / Oxford University Press); Verified from publisher/proceedings record | ISBN: `0-340-69153-0`<br>ISBN-13: `978-0-340-69153-3` | https://opac.loc.gov/vwebv/search?searchArg=0340691530 | Section 8.1 |
| **2** | *NVIDIA-labs OO Agents* | Paul Furgale, Severin Klingler, James Nolan, Matt Staats, Gaia Di Lorenzo, Elisa Martinez Abad, Christian Schüller, Razvan Dinu, Alessio Devoto, Pascal Berard, Gal Kaplun, Elad Sarafian, Riccardo Roveri, Leon Derczynski, Ricardo Silveira Cabral | 2026 | arXiv preprint; Verified from official arXiv record | arXiv: `2607.20709` | https://arxiv.org/abs/2607.20709 | Section 1, Section 2.3 |
| **3** | *Permutation Tests* | Phillip Good | 2000 | Book (Springer-Verlag New York, 2nd ed.); Verified from publisher/proceedings record | DOI: `10.1007/978-1-4757-3235-1`<br>ISBN: `978-0-387-98898-6` | https://doi.org/10.1007/978-1-4757-3235-1 | Section 8.2, Section 15 (Task-cluster non-parametric permutation / sign-test methodology; exploratory efficiency metrics in Section 9 use paired t-tests) |
| **4** | *Sequentially Rejective Multiple Test Procedure* | Sture Holm | 1979 | Scandinavian Journal of Statistics, 6(2), 65–70; Verified from publisher/proceedings record | JSTOR: `4615733` | https://www.jstor.org/stable/4615733 | Abstract, Section 1, Section 7.2, Section 8.3, Section 15 |
| **5** | *SWE-bench* | Carlos E. Jimenez, John Yang, Alexander Wettig, Shunyu Yao, Kexin Pei, Ofir Press, Karthik Narasimhan | 2024 | ICLR 2024; Verified from publisher/proceedings record | OpenReview: `VTF8yNQM66`<br>arXiv: `2310.06770` | https://openreview.net/forum?id=VTF8yNQM66 | Section 1, Section 2.2 |
| **6** | *API-Bank* | Minghao Li, Yingxiu Zhao, Bowen Yu, Feifan Song, Hangyu Li, Haiyang Yu, Zhoujun Li, Fei Huang, Yongbin Li | 2023 | EMNLP 2023, pp. 3102–3116; Verified from publisher/proceedings record | ACL: `2023.emnlp-main.187`<br>DOI: `10.18653/v1/2023.emnlp-main.187` | https://aclanthology.org/2023.emnlp-main.187/ | Section 2.1 |
| **7** | *Object-Centric Environment Modeling* | Yiyang Li, Tianyi Ma, Zehong Wang, Yijun Ma, Yanfang Ye | 2026 | arXiv preprint; Verified from official arXiv record | arXiv: `2607.02846` | https://arxiv.org/abs/2607.02846 | Section 1, Section 2.3 |
| **8** | *Context as an Environment (Scroll)* | Yin Lin, Elaine Ang, Erkang Zhu, Bolin Ding, Jingren Zhou | 2026 | arXiv preprint; Verified from official arXiv record | arXiv: `2608.21690` | https://arxiv.org/abs/2608.21690 | Section 1, Section 2.3 |
| **9** | *Lost in the Middle* | Nelson F. Liu, Kevin Lin, John Hewitt, Ashwin Paranjape, Michele Bevilacqua, Fabio Petroni, Percy Liang | 2024 | Transactions of the Association for Computational Linguistics (TACL), 12, 157–173; Verified from publisher/proceedings record | DOI: `10.1162/tacl_a_00638` | https://doi.org/10.1162/tacl_a_00638 | Section 1, Section 2.3 |
| **10** | *Self-Refine* | Aman Madaan, Niket Tandon, Prakhar Gupta, Skyler Hallinan, Luyu Gao, Sarah Wiegreffe, Uri Alon, Nouha Dziri, Shrimai Prabhumoye, Yiming Yang, Shashank Gupta, Bodhisattwa Prasad Majumder, Katherine Hermann, Sean Welleck, Amir Yazdanbakhsh, Peter Clark | 2023 | Advances in Neural Information Processing Systems (NeurIPS 2023), 36; Verified from publisher/proceedings record | NeurIPS 2023<br>arXiv: `2305.12304` | https://proceedings.neurips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html | Section 2.1 |
| **11** | *Sampling Error of Difference Between Correlated Proportions* | Quinn McNemar | 1947 | Psychometrika, 12(2), 153–157; Verified from publisher/proceedings record | DOI: `10.1007/BF02295996` | https://doi.org/10.1007/BF02295996 | Section 7.2 |
| **12** | *Confidence Intervals for Paired Proportions* | Robert G. Newcombe | 1998 | Statistics in Medicine, 17(22), 2635–2650; Verified from publisher/proceedings record | DOI: `10.1002/(SICI)1097-0258(19981130)17:22<2635::AID-SIM954>3.0.CO;2-C` | https://doi.org/10.1002/(SICI)1097-0258(19981130)17:22<2635::AID-SIM954>3.0.CO;2-C | Section 7.2 |
| **13** | *MemGPT* | Charles Packer, Sarah Wooders, Kevin Lin, Vivian Fang, Shishir G. Patil, Ion Stoica, Joseph E. Gonzalez | 2023 | arXiv preprint; Verified from official arXiv record | arXiv: `2310.08560` | https://arxiv.org/abs/2310.08560 | Section 1, Section 2.3 |
| **14** | *Gorilla* | Shishir G. Patil, Tianjun Zhang, Xin Wang, Joseph E. Gonzalez | 2023 | arXiv preprint; Verified from official arXiv record | arXiv: `2305.15334` | https://arxiv.org/abs/2305.15334 | Section 2.1 |
| **15** | *ToolLLM* | Yujia Qin, Shihao Liang, Yining Ye, Kunlun Zhu, Lan Yan, Yaxi Lu, Yankai Lin, Xin Cong, Xiangru Tang, Bill Qian, Sihan Zhao, Lauren Hong, Runchu Tian, Ruobing Xie, Jie Zhou, Mark Gerstein, Dahai Li, Zhiyuan Liu, Maosong Sun | 2024 | ICLR 2024; Verified from publisher/proceedings record | OpenReview: `dHng2O0Jjr`<br>arXiv: `2307.16789` | https://openreview.net/forum?id=dHng2O0Jjr | Section 1, Section 2.1 (API tool-use benchmark; ToolBench benchmark was introduced within ToolLLM) |
| **16** | *CaveAgent* | Maohao Ran, Zhenglin Wan, Cooper Lin, Yanting Zhang, Hongyu Xin, Hongwei Fan, Yibo Xu, Beier Luo, Yaxin Zhou, Wangbo Zhao, Lijie Yang, Lang Feng, Fuchao Yang, Jingxuan Wu, Yiqiao Huang, Chendong Ma, Yusen Huang, Dailing Jiang, Jianbo Deng, Sirui Han, Yang You, Bo An, Yike Guo, Jun Song | 2026 | arXiv preprint; Verified from official arXiv record | arXiv: `2601.01569` | https://arxiv.org/abs/2601.01569 | Section 1, Section 2.3 |
| **17** | *Toolformer* | Timo Schick, Jane Dwivedi-Yu, Roberto Dessì, Roberta Raileanu, Maria Lomeli, Eric Hambro, Luke Zettlemoyer, Nicola Cancedda, Thomas Scialom | 2023 | Advances in Neural Information Processing Systems (NeurIPS 2023), 36, 68539–68551; Verified from publisher/proceedings record | NeurIPS 2023<br>arXiv: `2302.04761` | https://proceedings.neurips.cc/paper_files/paper/2023/hash/d842425e4bf79ba039352da0f658a906-Abstract-Conference.html | Section 1, Section 2.1 |
| **18** | *Reflexion* | Noah Shinn, Federico Cassano, Ashwin Gopinath, Karthik Narasimhan, Shunyu Yao | 2023 | Advances in Neural Information Processing Systems (NeurIPS 2023), 36, 8634–8652; Verified from publisher/proceedings record | NeurIPS 2023<br>arXiv: `2303.11366` | https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html | Section 2.1 |
| **19** | *ToolAlpaca* | Qiaoyu Tang, Ziliang Deng, Hongyu Lin, Xianpei Han, Qiao Liang, Boxi Cao, Le Sun | 2023 | arXiv preprint; Verified from official arXiv record | arXiv: `2306.05301` | https://arxiv.org/abs/2306.05301 | Section 2.1 |
| **20** | *Probable Inference (Law of Succession)* | Edwin B. Wilson | 1927 | Journal of the American Statistical Association, 22(158), 209–212; Verified from publisher/proceedings record | DOI: `10.1080/01621459.1927.10502953` | https://doi.org/10.1080/01621459.1927.10502953 | Section 7.1, Section 7.2 |
| **21** | *InterCode* | John Yang, Akshara Prabhakar, Karthik Narasimhan, Shunyu Yao | 2023 | Advances in Neural Information Processing Systems (NeurIPS 2023), 36, 11467–11497; Verified from publisher/proceedings record | NeurIPS 2023<br>arXiv: `2306.14898` | https://proceedings.neurips.cc/paper_files/paper/2023/hash/4b175d846fb008d540d233c188379ff9-Abstract.html | Section 2.2 |
| **22** | *WebShop* | Shunyu Yao, Howard Chen, John Yang, Karthik Narasimhan | 2022 | Advances in Neural Information Processing Systems (NeurIPS 2022), 35, 20744–20757; Verified from publisher/proceedings record | NeurIPS 2022<br>arXiv: `2207.01206` | https://proceedings.neurips.cc/paper_files/paper/2022/hash/82ad13ec01f9fe44c01cb91814fd7b8c-Abstract-Conference.html | Section 1, Section 2.2 |
| **23** | *ReAct* | Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik Narasimhan, Yuan Cao | 2023 | ICLR 2023; Verified from publisher/proceedings record | OpenReview: `WE_vluYUL-X`<br>arXiv: `2210.03629` | https://openreview.net/forum?id=WE_vluYUL-X | Section 1, Section 2.1 |
| **24** | *WebArena* | Shuyan Zhou, Frank F. Xu, Hao Zhu, Xuhui Zhou, Robert Lo, Abishek Sridhar, Xianyi Cheng, Tianyue Ou, Yonatan Bisk, Daniel Fried, Uri Alon, Graham Neubig | 2024 | ICLR 2024; Verified from publisher/proceedings record | OpenReview: `oKn9c6ytLx`<br>arXiv: `2307.13854` | https://openreview.net/forum?id=oKn9c6ytLx | Section 1, Section 2.2 |

---

## 5. Verification Checksums and Invariance

The empirical findings documented in the manuscript and mapped in this register are immutably tied to the following repository checksums:

- **Canonical 360-Trial Dataset:**
  - File: `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`
  - SHA-256: `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327`
- **Canonical 120 Paired Blocks Dataset:**
  - File: `docs/g4_10_1_5_1_unified_v31_paired_blocks.json`
  - SHA-256: `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b`
- **Release Source Freeze Tree Hash (43 files):**
  - Path: `src/shopconnect_env/`
  - Manifest Root SHA-256: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`
- **Governing Release Commits:**
  - Base Commit: `d9ba705` (G4.10.3.3 baseline; incorporates G4.10.3 `bc7c6fa`, G4.10.3.1 `5c5de28`, and G4.10.3.2 `d9ba705`)

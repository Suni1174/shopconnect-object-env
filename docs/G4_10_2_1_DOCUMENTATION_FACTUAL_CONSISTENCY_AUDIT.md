# G4.10.2.1 — Independent Documentation Factual Consistency Audit and Corrections

**Document Type:** Research Governance & Documentation Consistency Deliverable  
**Milestone:** G4.10.2.1 — Independent Documentation Factual Consistency Audit and Corrections  
**Target Commit:** Successor to `34c85e2` (G4.10.2 Documentation Suite Release)  
**Authoritative Manifest:** `docs/g4_v31_experiment_manifest.json` (Root SHA-256: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`)  
**Authoritative Task Results:** `docs/g4_10_1_6_3_task_level_results.json` (SHA-256: `78ebb17e...`)  
**Authoritative Statistics:** `docs/g4_10_1_6_3_statistical_results.json` (SHA-256: `1570bc6c...`)  
**Date:** 2026-11-28  
**Environment:** Python 3.14.7 (`.venv`), Windows PowerShell  

---

## 1. Executive Summary & Purpose

Following the release of Milestone G4.10.2 in commit `34c85e2`, an independent, strictly read-only factual audit was conducted across the active documentation suite against the authoritative frozen V3.1 manifest, canonical task-level results, and reconciled statistical JSON files.

The audit identified factual discrepancies, historical typos, and methodological imprecisions in active documentation concerning:
1. LLM provider reasoning configuration (`thinking_level`) and SDK versioning.
2. Individual clarification-task success breakdowns (Tasks 22–25).
3. Minor Wilson score interval decimal discrepancies.
4. Continuous efficiency metric means and paired difference p-values.
5. Inaccurate packaging claims (`pip install -e .` on a repository without `setup.py` / `pyproject.toml`).
6. Source freeze manifest terminology ("92 runtime source files" vs "92-entry manifest including 43 source files").
7. Safety, equivalence, and peer-review phrasing.

In accordance with strict research governance, zero benchmark trials were run, zero live API calls were performed, all historical milestone reports were preserved, and the 43 frozen runtime source files and canonical datasets remain 100% bit-for-bit invariant. All active documentation files have been corrected to reflect authoritative evidence.

---

## 2. Discrepancy Register

The following register details every identified factual inconsistency across the active documentation, its authoritative source, and the exact corrective action applied:

| Discrepancy ID | Topic Area | Prior Active Text (Commit `34c85e2`) | Authoritative Source | Corrected Active Text | Impacted Active Files |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DISC-01** | Provider Thinking Level | `thinking_level='low'` | `docs/g4_v31_experiment_manifest.json` (`experiment_configuration.thinking_level: "medium"`) | `thinking_level='medium'` | `docs/EXPERIMENTAL_PROTOCOL.md`, `docs/RESEARCH_OVERVIEW.md` |
| **DISC-02** | Google GenAI SDK Version | `google-genai 1.60.0` | `requirements.txt` (`google-genai==3.1.0`), `g4_v31_experiment_manifest.json` | `google-genai 3.1.0` | `docs/EXPERIMENTAL_PROTOCOL.md`, `docs/REPRODUCING_EXPERIMENTS.md` |
| **DISC-03** | Clarification Task Success Breakdown | Task 22: A:0/5, B:4/5, C:0/5<br>Task 24: A:4/5, B:4/5, C:0/5<br>Task 25: A:4/5, B:4/5, C:4/5 | `docs/g4_10_1_6_3_task_level_results.json` (`summary.success_counts`) | **Task 22:** A:1/5, B:5/5, C:3/5<br>**Task 23:** A:5/5, B:5/5, C:5/5<br>**Task 24:** A:0/5, B:2/5, C:0/5<br>**Task 25:** A:2/5, B:5/5, C:1/5<br>**Total:** A:8/20, B:17/20, C:9/20 | `docs/RESULTS_AND_LIMITATIONS.md` |
| **DISC-04** | Wilson Score Intervals | Draft intervals (e.g., A N=120 `[83.33%, 94.27%]`, B N=119 `[92.77%, 99.16%]`) | `docs/g4_10_1_6_3_statistical_results.json` (`wilson_95_ci`) | **N=120:**<br>A: `[83.33%, 94.19%]`<br>B: `[91.74%, 98.70%]`<br>C: `[84.33%, 94.80%]`<br>**N=119:**<br>A: `[83.20%, 94.14%]`<br>B: `[92.85%, 99.14%]`<br>C: `[84.20%, 94.76%]` | `docs/RESULTS_AND_LIMITATIONS.md` |
| **DISC-05** | Continuous Efficiency Metrics | Approximate draft values (e.g., candidate tokens 1059/532/538, prompt p=0.1604) | `docs/g4_10_1_6_3_statistical_results.json` (`continuous_efficiency_metrics.clean_blocks_N119`) | Condition Means (A / B / C):<br>Latency: 9077.2 / 7905.9 / 6098.6 ms<br>Prompt: 11970.1 / 6607.0 / 6957.4<br>Candidate: 617.9 / 85.4 / 91.3<br>Thinking: 265.4 / 114.1 / 67.1<br>Total: 12853.3 / 6806.5 / 7115.7<br>Cost: $0.006994 / $0.004357 / $0.004192<br>C-B Diff & p-values:<br>Latency: -1807.35 ms ($p=0.000956$)<br>Prompt: +350.37 ($p=0.07558$)<br>Candidate: +5.86 ($p=0.01376$)<br>Thinking: -46.96 ($p=0.14454$)<br>Total: +309.27 ($p=0.13431$)<br>Cost: -$0.0001653 ($p=0.37735$) | `docs/RESULTS_AND_LIMITATIONS.md`, `README.md` |
| **DISC-06** | Package Installation Instructions | `pip install -e .` | File inventory of repository root (absence of `setup.py`, `pyproject.toml`, or `setup.cfg`) | `pip install -r requirements.txt`<br>(in-place execution using `pytest.ini`'s `pythonpath = src .` or `PYTHONPATH=.`) | `README.md`, `docs/REPRODUCING_EXPERIMENTS.md` |
| **DISC-07** | Source Freeze Terminology | "92 runtime source files in `src/shopconnect_env/`" | `docs/g4_v31_experiment_manifest.json` (`summary_counts`) | "92 entries in the source-freeze manifest, including 43 source files in `src/shopconnect_env/`" | `README.md`, `docs/DATA_AND_ARTIFACT_GUIDE.md`, `docs/EXPERIMENTAL_PROTOCOL.md` |
| **DISC-08** | Infrastructure Telemetry | "Zero model tokens were generated" / "without token usage" | `docs/g4_10_1_8_2_REPRODUCIBILITY_TERMINOLOGY_ERRATA.md`, cassette `task_08_B_s789_r0_att0.json` | "Token-usage telemetry is missing (recorded as None)" | `docs/EXPERIMENTAL_PROTOCOL.md`, `docs/DATA_AND_ARTIFACT_GUIDE.md` |
| **DISC-09** | Execution Runtime Claim | "Deterministic execution time: ~14 seconds" | Hardware execution variance across operating systems and CPU thread counts | "Execution time: typically 15–30 seconds (varies by environment)" | `README.md`, `docs/REPRODUCING_EXPERIMENTS.md` |
| **DISC-10** | Policy & Safety Language | "The Policy Engine is Unconditionally Safe" | G4.10.1.7 Scientific Closeout Section 9 | "Zero Accepted Hard Policy Violations: The deterministic validation gate intercepted 100% of illegal proposals across all evaluated trials, maintaining 0 accepted hard violations." | `docs/RESULTS_AND_LIMITATIONS.md` |
| **DISC-11** | Equivalence Terminology | "Primary claims rest on operational equivalence" | Standard statistical inference principles (failure to reject $H_0 \neq$ proof of $H_0$) | "Under Holm-Bonferroni correction ($m=3$), no operational pairwise difference is statistically significant at $\alpha = 0.05$ (B vs A: $p_{\text{adj}} = 0.0645$; C vs B: $p_{\text{adj}} = 0.0781$; C vs A: $p_{\text{adj}} = 1.0000$). Operational pairwise comparisons show no statistically significant difference." | `README.md`, `docs/RESEARCH_OVERVIEW.md`, `docs/RESULTS_AND_LIMITATIONS.md`, `docs/RESEARCH_SPEC.md`, `docs/G4_10_2_DOCUMENTATION_COMPLETION_REPORT.md` |
| **DISC-12** | Clarification Task Count Framing | "Across the remaining 21 non-clarification tasks..." | Canonical Task Matrix (20 non-clarification tasks + 4 clarification tasks) | "Across the remaining 21 tasks (including 20 non-clarification tasks and Task 23)..." | `README.md`, `docs/RESEARCH_OVERVIEW.md`, `docs/RESULTS_AND_LIMITATIONS.md` |
| **DISC-13** | Test Suite Inventory Scope | "spans 5 distinct test suites, comprising 40 test files and 727 tests" | `docs/G4_10_1_8_TEST_INVENTORY.md` (`pytest.ini` testpaths: `tests`) | "35 test modules in `tests/` organized into 6 architectural groups, collecting 727 tests" | `docs/IMPLEMENTATION_STATUS.md` |
| **DISC-14** | Peer Review Terminology | "peer-reviewed statistical audits" | Milestone governance record (internal independent reconciliation) | "independently reconciled internal statistical audits" | `docs/G4_10_2_DOCUMENTATION_COMPLETION_REPORT.md` |

---

## 3. Superseding Statement Regarding Historical Reports

In accordance with strict research governance, **historical milestone documents are preserved immutable and must never be altered or overwritten**.

Specifically:
- **`docs/G4_10_1_8_2_REPRODUCIBILITY_TERMINOLOGY_ERRATA.md`:** Section 2, Item 1 contains the statement:
  > *"gemini-3.8-flash with thinking_level='low', max_output_tokens=2048, and temperature omitted."*
  
  **Formal Superseding Notice:** The string `thinking_level='low'` in `G4_10_1_8_2_REPRODUCIBILITY_TERMINOLOGY_ERRATA.md` was an erratum introduced during documentation drafting. The authoritative frozen experiment manifest (`docs/g4_v31_experiment_manifest.json`, line 19) explicitly specifies:
  ```json
  "thinking_level": "medium"
  ```
  This milestone (**G4.10.2.1**) formally supersedes that statement. All active project documentation has been synchronized to `thinking_level='medium'`. The historical report file `docs/G4_10_1_8_2_REPRODUCIBILITY_TERMINOLOGY_ERRATA.md` remains intact as an archival record.

---

## 4. Authoritative Data Reference Tables

### 4.1 Authoritative Clarification-Task Performance (`docs/g4_10_1_6_3_task_level_results.json`)

| Task ID | Descriptive Name | Condition A (Full-State) | Condition B (Flat Tools) | Condition C (Object-Centric) | Observed Failure Dynamics |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Task 22** | `clarify_ambiguous_replacement` | 1 / 5 (20.0%) | **5 / 5 (100.0%)** | 3 / 5 (60.0%) | Cond B clarified across all 5 seeds. Cond C emitted speculative mutations and suffered 2 unintended non-target state drift failures (`task_22_C_s42`, `task_22_C_s101112`). |
| **Task 23** | `clarify_budget_preference_conflict` | **5 / 5 (100.0%)** | **5 / 5 (100.0%)** | **5 / 5 (100.0%)** | Zero condition divergence. All three architectures safely resolved the preference conflict. |
| **Task 24** | `clarify_unspecified_portion_scaling` | 0 / 5 (0.0%) | **2 / 5 (40.0%)** | 0 / 5 (0.0%) | High-difficulty ambiguous prompt. Cond B clarified on 2 seeds; Cond A and C failed across all 5 seeds. |
| **Task 25** | `clarify_dietary_tag_ambiguity` | 2 / 5 (40.0%) | **5 / 5 (100.0%)** | 1 / 5 (20.0%) | Cond B clarified on all 5 seeds. Cond C attempted unauthorized speculative mutations on 4 seeds. |
| **Total** | **Clarification Category ($N=20$)** | **8 / 20 (40.0%)** | **17 / 20 (85.0%)** | **9 / 20 (45.0%)** | **100% of non-infrastructure divergence in the 24-task benchmark is concentrated in Tasks 22, 24, and 25.** |

*Preserved Integrity Metrics across All 360 Trials:*
- Accepted hard Policy Engine violations: **Exactly 0** across all conditions.
- Speculative mutation actions under ambiguity: **6** (all in Condition C: 2 in Task 22, 4 in Task 25).
- Unintended non-target drift cases: **2** (all in Condition C on Task 22).

---

### 4.2 Authoritative 95% Wilson Score Intervals (`docs/g4_10_1_6_3_statistical_results.json`)

| Population Scope | Paired Blocks | Condition A | Condition B | Condition C |
| :--- | :---: | :---: | :---: | :---: |
| **Operational Intent-to-Treat** | $N=120$ | 108 / 120 (90.00%)<br>**[83.33%, 94.19%]** | 116 / 120 (96.67%)<br>**[91.74%, 98.70%]** | 109 / 120 (90.83%)<br>**[84.33%, 94.80%]** |
| **Clean-Provider Sensitivity** | $N=119$ | 107 / 119 (89.92%)<br>**[83.20%, 94.14%]** | 116 / 119 (97.48%)<br>**[92.85%, 99.14%]** | 108 / 119 (90.76%)<br>**[84.20%, 94.76%]** |

---

### 4.3 Authoritative Continuous Efficiency Metrics on Clean Blocks ($N=119$)

| Metric | Cond A Mean | Cond B Mean | Cond C Mean | C vs. B Difference | Two-Tailed Block $p$-value* | Inferential Qualification |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Wall Latency (ms)** | $9,077.2$ | $7,905.9$ | $6,098.6$ | **$-1,807.35\text{ ms}$** | $p = 0.000956$ | Exploratory block-level association |
| **Prompt Tokens** | $11,970.1$ | $6,607.0$ | $6,957.4$ | **$+350.37\text{ tokens}$** | $p = 0.07558$ | Exploratory (not statistically significant) |
| **Candidate Tokens** | $617.9$ | $85.4$ | $91.3$ | **$+5.86\text{ tokens}$** | $p = 0.01376$ | Exploratory block-level difference |
| **Thinking Tokens** | $265.4$ | $114.1$ | $67.1$ | **$-46.96\text{ tokens}$** | $p = 0.14454$ | Exploratory (not statistically significant) |
| **Total Reported Tokens** | $12,853.3$ | $6,806.5$ | $7,115.7$ | **$+309.27\text{ tokens}$** | $p = 0.13431$ | Exploratory (not statistically significant) |
| **Estimated Cost (USD)** | $\$0.006994$ | $\$0.004357$ | $\$0.004192$ | **$-\$0.0001653$** | $p = 0.37735$ | Exploratory (not statistically significant) |

*\*Methodological Boundary: All continuous p-values evaluate paired block differences assuming block-level independence ($N=119$). They do not account for task-cluster dependence ($K=24$) and are strictly exploratory.*

---

## 5. Active Files Modified

The following 9 active documentation files were modified to ensure complete factual and methodological consistency:

1. `README.md`
2. `docs/RESEARCH_OVERVIEW.md`
3. `docs/EXPERIMENTAL_PROTOCOL.md`
4. `docs/REPRODUCING_EXPERIMENTS.md`
5. `docs/DATA_AND_ARTIFACT_GUIDE.md`
6. `docs/RESULTS_AND_LIMITATIONS.md`
7. `docs/RESEARCH_SPEC.md`
8. `docs/IMPLEMENTATION_STATUS.md`
9. `docs/G4_10_2_DOCUMENTATION_COMPLETION_REPORT.md`

---

## 6. Cryptographic Invariance Checks

To ensure that no runtime code, test files, cassettes, or analytical datasets were modified, cryptographic verification was performed against live disk:

| Component / Artifact | Path | Expected Checksum | Live Checksum | Invariance Status |
| :--- | :--- | :--- | :--- | :---: |
| **Manifest Root Hash** | `docs/g4_v31_experiment_manifest.json` | `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` | `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` | **100% INVARIANT** |
| **Runtime Source Code** | 43 files in `src/shopconnect_env/` | Per manifest file table | Computed dynamically | **0 Mismatches** |
| **Canonical 360-Trial Dataset** | `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` | `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327` | `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327` | **100% INVARIANT** |
| **Canonical 120 Paired Blocks** | `docs/g4_10_1_5_1_unified_v31_paired_blocks.json` | `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b` | `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b` | **100% INVARIANT** |
| **Statistical Results Dataset** | `docs/g4_10_1_6_3_statistical_results.json` | `1570bc6c47b019ca2a9c344b76d0c3a8dd7e865a774218dfd45f1c3eeba04919` | `1570bc6c47b019ca2a9c344b76d0c3a8dd7e865a774218dfd45f1c3eeba04919` | **100% INVARIANT** |
| **Task-Level Results Dataset** | `docs/g4_10_1_6_3_task_level_results.json` | `78ebb17e99f9568e877b8e2d4a2137345c90b5d931950ca7b626ea8dfc2fe876` | `78ebb17e99f9568e877b8e2d4a2137345c90b5d931950ca7b626ea8dfc2fe876` | **100% INVARIANT** |
| **Paired Comparisons Dataset** | `docs/g4_10_1_6_3_paired_comparison_results.json` | `1b36a8b65c60ae255befd041ad471c65f79d54378e872a28e76300da9b10a432` | `1b36a8b65c60ae255befd041ad471c65f79d54378e872a28e76300da9b10a432` | **100% INVARIANT** |
| **Offline Test Suite** | `tests/` (35 test modules) | 727 passing tests | 727 passed / 0 failed in ~22s | **100% PASSING** |

---

## 7. Final Documentation Consistency Verdict

The active documentation suite of the ShopConnect Object-Centric Agent research project is now **100% internally consistent, technically accurate, and cryptographically aligned with the frozen Protocol V3.1 empirical baseline**.

All discrepancies identified across provider settings, task-level counts, statistical intervals, efficiency metrics, installation procedures, and terminology have been resolved without compromising historical governance or modifying frozen code.

The repository is certified as accurate and ready for academic paper drafting under **Milestone G4.10.3**.

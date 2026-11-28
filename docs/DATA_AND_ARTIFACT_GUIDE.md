# Data and Artifact Guide: Data Dictionary & Navigation Map

> **Document Type:** Research Data Dictionary & Artifact Reference  
> **Governing Dataset:** `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` (SHA-256: `1374dd7d...`)  
> **Repository:** [ShopConnect Object-Centric Agent Environment](https://github.com/Suni1174/shopconnect-object-env)

---

## 1. Overview & Artifact Hierarchy

This guide provides an authoritative data dictionary and navigation map for all datasets, cassettes, registries, manifests, and verification scripts in the ShopConnect research repository.

```
+----------------------------------------------------------------------------------------------------+
|                                    RESEARCH ARTIFACT HIERARCHY                                     |
+----------------------------------------------------------------------------------------------------+
| Level 1: Authoritative Research Datasets & Paired Blocks (Primary Ground Truth)                    |
| - `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` (360 canonical trials)                      |
| - `docs/g4_10_1_5_1_unified_v31_paired_blocks.json` (120 paired blocks)                            |
+----------------------------------------------------------------------------------------------------+
| Level 2: Authoritative Statistical Results & Comparisons                                           |
| - `docs/g4_10_1_6_3_statistical_results.json` (Reconciled N=120 & N=119 inferential statistics)    |
| - `docs/g4_10_1_6_3_paired_comparison_results.json` (Discordant pairs, t-tests, Holm adjustments)  |
| - `docs/g4_10_1_6_3_task_level_results.json` (Task-level cluster success aggregations)             |
+----------------------------------------------------------------------------------------------------+
| Level 3: Historical Recorded Execution Cassettes & Traces                                          |
| - `artifacts/cassettes/gemini_3.8_flash/` (359 serialized model execution cassettes)              |
| - `artifacts/confirmatory_v3_1/` (Per-task checkpoints and raw task outputs)                       |
+----------------------------------------------------------------------------------------------------+
| Level 4: Research Governance, Audits & Source Freeze                                               |
| - `docs/g4_v31_experiment_manifest.json` (SHA-256 manifest of 92 frozen runtime source files)       |
| - Milestone Reports: G4.10.1.5 through G4.10.1.9                                                   |
+----------------------------------------------------------------------------------------------------+
| Level 5: Preserved Analysis, Audit & Verification Scripts                                          |
| - `scripts/analysis/` (Canonical statistical engine and deliverable generators)                    |
| - `scratch/` (108 categorized verification, diagnostic, and experiment tools)                       |
+----------------------------------------------------------------------------------------------------+
```

---

## 2. Authoritative Datasets & Data Dictionary

### 2.1 The Canonical 360-Trial Dataset
- **File Path:** [`docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`](g4_10_1_5_3_final_reconciled_v31_dataset.json)
- **SHA-256 Checksum:** `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327`
- **Scope:** 360 trial records (24 tasks × 5 seeds × 3 conditions).
- **Status:** **AUTHORITATIVE & IMMUTABLE GROUND TRUTH**.

#### Record Schema (per trial object in `trials` array):
| Field | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `trial_id` | string | Unique trial identifier | `"task_01_A_s42_r0"` |
| `task_id` | string | Full benchmark task name | `"task_01_commit_meal_replacement_mon_lunch"` |
| `short_task_id` | string | Normalized task identifier | `"task_01"` |
| `condition` | string | Experimental condition | `"A"`, `"B"`, or `"C"` |
| `seed` | integer | Random seed initialization | `42`, `123`, `456`, `789`, `101112` |
| `repetition` | integer | Repetition index | `0` |
| `task_success` | boolean | Final evaluation outcome | `true` or `false` |
| `evaluation_result` | string | Categorical outcome tag | `"SUCCESS"`, `"FAILED_VERIFICATION"` |
| `has_infra_failure`| boolean | Upstream service failure tag | `false` (except `task_08_B_s789`: `true`) |
| `replay_verified` | boolean | Replay parity confirmation | `true` |
| `latency_ms` | float | Wall-clock execution time (ms) | `12745.82` |
| `prompt_tokens` | integer | Cumulative prompt input tokens | `13760` |
| `candidate_tokens` | integer | Cumulative model output tokens | `520` |
| `thinking_tokens` | integer | Model reasoning tokens | `120` |
| `total_tokens` | integer | Total reported token sum | `14280` |
| `cost_usd` | float | Estimated cost based on pricing | `0.014433` |
| `unintended_drift` | integer | Non-target slot drift count | `0` (or `1` if drift occurred) |
| `speculative_mut` | integer | Mutations without clarification| `0` (or `1` on Tasks 22/25) |

---

### 2.2 The Unified Paired Blocks Dataset
- **File Path:** [`docs/g4_10_1_5_1_unified_v31_paired_blocks.json`](g4_10_1_5_1_unified_v31_paired_blocks.json)
- **SHA-256 Checksum:** `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b`
- **Scope:** 120 blocks uniting Conditions A, B, and C under identical `(task_id, seed)` keys.
- **Status:** **AUTHORITATIVE GROUND TRUTH FOR PAIRED CONTRASTS**.

#### Block Structure:
Each block maps:
- `block_id`: e.g. `"task_01_s42_r0"`
- `condition_results`: Sub-objects for `'A'`, `'B'`, and `'C'` with individual trial metrics.
- `paired_comparison`: Pre-computed pairwise outcomes:
  - `B_vs_A`: `"WIN"`, `"LOSS"`, or `"TIE"`
  - `C_vs_B`: `"WIN"`, `"LOSS"`, or `"TIE"`
  - `C_vs_A`: `"WIN"`, `"LOSS"`, or `"TIE"`
- `has_infra_failure`: `true` for block `task_08_s789` (Condition B HTTP 503).

---

## 3. Authoritative Statistical Results Artifacts

All inferential statistics, McNemar discordant counts, Holm adjustments, and task-cluster bootstrap outputs are stored in `docs/`:

1. **[`docs/g4_10_1_6_3_statistical_results.json`](g4_10_1_6_3_statistical_results.json)** (SHA-256: `1570bc6c...`):
   - Contains operational ($N=120$) and clean-block ($N=119$) success rates, risk differences with Newcombe/Wald intervals, discordant counts (`b`, `c`), exact McNemar p-values, and Holm-Bonferroni adjusted p-values.
2. **[`docs/g4_10_1_6_3_paired_comparison_results.json`](g4_10_1_6_3_paired_comparison_results.json)** (SHA-256: `1b36a8b6...`):
   - Detailed continuous metric paired contrasts across clean blocks ($N=119$): wall latency, prompt tokens, candidate tokens, thinking tokens, and costs.
3. **[`docs/g4_10_1_6_3_task_level_results.json`](g4_10_1_6_3_task_level_results.json)** (SHA-256: `78ebb17e...`):
   - Aggregated task-level success proportions across $K=24$ tasks, paired $t$-tests on task means, exact sign tests, and permutation test bounds ($p = 0.2500$).

---

## 4. Historical Cassettes and Traces

- **Execution Cassettes (`artifacts/cassettes/gemini_3.8_flash/`):**
  - Contains **359 JSON files** corresponding to every successfully executed trial.
  - Each cassette archives the prompt messages, model completion payloads, token usage, and state hashes.
  - Note: Trial `task_08_B_s789` contains error records documenting upstream HTTP 503 responses across 3 attempts with missing token usage telemetry (recorded as None).
- **Confirmatory Task Outputs (`artifacts/confirmatory_v3_1/`):**
  - Organized by task directory (`task_01/` to `task_25/`).
  - Contains intermediate checkpoints, per-seed cassettes, and normalization logs.

---

## 5. Source Freeze Manifest & Historical Governance

- **Source Freeze Manifest:** [`docs/g4_v31_experiment_manifest.json`](g4_v31_experiment_manifest.json)
  - Records the SHA-256 checksums of all **92 entries in the source-freeze manifest, including 43 source files** in `src/shopconnect_env/`.
  - Authoritative Root Hash: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` (100% invariant).
- **Historical Milestone Audits:**
  - `G4_10_1_5_FULL_V31_CONFIRMATORY_CAMPAIGN_REPORT.md`: Raw campaign completion.
  - `G4_10_1_6_STATISTICAL_ANALYSIS_REPORT.md`: Initial statistical analysis.
  - `G4_10_1_6_1_STATISTICAL_REVIEW_AND_CORRECTIONS.md`: Model configuration correction.
  - `G4_10_1_6_2_FINAL_STATISTICAL_AND_RESEARCH_READINESS_REPORT.md`: Denominator reconciliation.
  - `G4_10_1_6_3_INDEPENDENT_STATISTICAL_CONSISTENCY_AUDIT.md`: Numerical audit.
  - `G4_10_1_6_4_CLUSTER_DEPENDENCE_AND_INFERENTIAL_VALIDITY_AUDIT.md`: Cluster dependence analysis.
  - `G4_10_1_6_4_1_FINAL_INFERENTIAL_REPORTING_ERRATA.md`: Inferential reporting errata.
  - `G4_10_1_7_FINAL_RESEARCH_RESULTS_AND_EVIDENCE_CLOSEOUT.md`: Closeout audit.
  - `G4_10_1_8_FINAL_TESTING_AND_REPRODUCIBILITY_REPORT_v2.md`: Test suite & reproducibility report.
  - `G4_10_1_8_1_FINAL_STATISTICAL_CLAIM_RECONCILIATION.md`: Operational p-value reconciliation.
  - `G4_10_1_8_2_REPRODUCIBILITY_TERMINOLOGY_ERRATA.md`: Temperature, HTTP 503, and variance errata.
  - `G4_10_1_9_GIT_FINALISATION_AND_RELEASE_REPORT.md`: Git release report.

---

## 6. Complete Classification of the 108 Scripts in `scratch/`

All 108 Python scripts in `scratch/` are preserved to guarantee full experimental transparency. They are classified into three distinct functional categories:

### Category 1: Reusable Verification & Statistical Diagnostic Tools (35 Scripts)
Tools designed to audit datasets, recompute statistics, verify checksums, and inspect security:

| Script Name | Purpose & Functionality |
| :--- | :--- |
| `audit_clarifications.py` | Audits agent actions, question phrasing, and mutations on clarification tasks (Tasks 22–25). |
| `audit_cluster_bootstrap.py`| Computes unstratified and construct-stratified task-cluster bootstrap confidence intervals. |
| `audit_cond_c_terminals.py` | Analyzes terminal turn behaviors and stop conditions for Condition C. |
| `audit_continuous.py` | Evaluates continuous metric distributions (latency, tokens, cost) across paired clean blocks. |
| `audit_dataset_discrepancies.py` | Scans across intermediate dataset versions for field discrepancies. |
| `audit_investigation.py` | Cross-checks trial evaluations against recorded dialogue trace outputs. |
| `audit_model_config.py` | Verifies model name (`gemini-3.8-flash`) and parameters across raw cassettes. |
| `audit_replayability.py` | Comprehensive replay audit script confirming bit-for-bit parity across all 359 trials. |
| `audit_retries_and_task03.py`| Inspects retry loops, HTTP backoff, and Task 03 execution traces. |
| `audit_state_and_safety.py` | Checks hard policy enforcement, unauthorized mutations, and state drift. |
| `audit_task08_drift_details.py`| Examines slot-level state in Task 08 trials to verify non-target preservation. |
| `audit_token_metrics.py` | Reconciles prompt, candidate, and cached token sums against provider bills. |
| `git_readiness_scan.py` | Audits git status, untracked files, and working tree cleanliness prior to release. |
| `scan_for_secrets.py` | Scans all repository files for potential API keys, credentials, or private keys. |
| `seed_diagnostic.py` | Evaluates Cochran's Q test and Task × Seed interaction diagnostics. |
| `seed_effects.py` | Analyzes performance variance across the 5 canonical seeds. |
| `task_concentration.py` | Computes discordant pair concentration and non-parametric bounds across tasks. |
| `verify_24_tasks.py` | Asserts the 24-task benchmark composition and confirms Task 02 exclusion. |
| `verify_all_27.py` | Validates completeness of pilot and confirmatory registries. |
| `verify_all_attempts_parity.py`| Checks replay parity across multi-attempt trials. |
| `verify_all_audit.py` | Master audit runner executing end-to-end dataset assertions. |
| `verify_all_final.py` | Validates final dataset consistency across all 360 trial records. |
| `verify_all_numbers.py` | Recomputes and verifies every quantitative figure cited in closeout reports. |
| `verify_artifact_integrity.py` | Cryptographic checksum validator for all canonical JSON and MD files. |
| `verify_clean_block_stats.py` | Computes clean-block ($N=119$) 2×2 contingency tables and McNemar tests. |
| `verify_errata.py` | Verifies implementation of errata corrections across report files. |
| `verify_final_closeout.py` | Asserts milestone closeout checklist items against repository files. |
| `verify_freeze_and_cassettes.py`| Validates source freeze manifest against physical files on disk. |
| `verify_g4_10_1_6_4.py` | Evaluates cluster dependence models and exact permutation tests. |
| `verify_manifest_cassettes.py`| Checks cassette paths and hashes registered in campaign manifests. |
| `verify_manifest_integrity.py`| Computes root SHA-256 hash across the 92 frozen runtime source files. |
| `verify_paired_math.py` | Audits mathematical formulas for risk differences and confidence intervals. |
| `verify_server.py` | Validates Observatory HTTP server routes and API responses. |
| `verify_tool_classification_all.py`| Confirms read/write tool classifications across all agent definitions. |
| `verify_tool_use_prompt.py` | Verifies tool documentation strings injected into agent prompts. |

---

### Category 2: Historical Experiment Runners & Preflight Utilities (10 Scripts)
Scripts authored during campaign execution to generate manifests and preflight environments:

| Script Name | Purpose & Historical Role |
| :--- | :--- |
| `build_campaign_manifest.py` | Generated initial campaign manifest mapping tasks, seeds, and conditions. |
| `build_corrected_dataset.py` | Generated intermediate corrected dataset during milestone G4.10.1.5.2. |
| `build_g4_10_1_5_3_final_dataset.py`| Built the authoritative canonical dataset from validated task outputs. |
| `build_preflight_report.py` | Assembled preflight validation report prior to launching full confirmatory runs. |
| `build_updated_pilot_dataset.py`| Assembled preliminary pilot benchmark records. |
| `dry_run_task01.py` | Executed 0-network mock dry-runs on Task 01 to verify runner pipelines. |
| `preflight_statistical_input.py`| Validated contingency table formatting prior to running statistical analysis. |
| `preflight_task01.py` | Preflight checks specifically targeting Task 01 environment initialization. |
| `preflight_verification_g4_10_1_5.py`| Comprehensive environment preflight checks before Stage 5 confirmatory runs. |
| `test_campaign_runner_offline.py`| Unit test harness verifying the campaign runner loop with test doubles. |

---

### Category 3: Exploratory, Inspection & Prototyping Scripts (63 Scripts)
Single-purpose analytical scripts, intermediate data generators, and exploratory diagnostics used during forensic investigations. (Includes: `analyze_benchmark_tasks.py`, `analyze_latencies.py`, `analyze_prompts.py`, `analyze_test_markers.py`, `calculate_costs.py`, `categorize_tests.py`, `check_formula_match.py`, `check_root_hash.py`, `check_tool_use_prompt.py`, `cluster_tests.py`, `compile_task_inventory.py`, `extract_g48_tasks.py`, `find_match.py`, `find_user_prompt.py`, `fix_cost_precision.py`, `generate_comprehensive_tables.py`, `generate_corrected_dataset.py`, `generate_reconciled_clean.py`, `generate_reconciled_dataset.py`, `generate_task_documentation_blocks.py`, `generate_task_sections.py`, `inspect_9_trials.py`, `inspect_action_broker.py`, `inspect_agent_implementations.py`, `inspect_agents_code.py`, `inspect_all_cassettes.py`, `inspect_all_tasks_detail.py`, `inspect_cassette_latencies.py`, `inspect_failed.py`, `inspect_failed_trials.py`, `inspect_fixture_details.py`, `inspect_forensic_latency.py`, `inspect_g42_cassettes.py`, `inspect_hashes.py`, `inspect_interaction_messages.py`, `inspect_latency_sources.py`, `inspect_pilot_cassettes.py`, `inspect_seed456_turns.py`, `inspect_task01_reg.py`, `inspect_task08_chk.py`, `inspect_task22_drift.py`, `inspect_token_keys.py`, `inspect_tokens.py`, `inspect_tools_schemas.py`, `investigate_cond_b.py`, `investigate_drift_cases.py`, `list_agent_tools.py`, `list_all_tasks.py`, `print_all_task_successes.py`, `print_all_tasks.py`, `recompute_all_metrics.py`, `test_cost_calc.py`, `test_endpoints.py`, `test_event_extractor.py`, `test_filters.py`, `test_grouped_formatting.py`, `test_stats_engine.py`, `timeline_analysis.py`, `update_inventory_and_coverage.py`, `update_norm_dataset_metadata.py`, `update_normalized_dataset_costs.py`, `update_pilot_dataset_costs.py`, `validate_metrics.py`).

---

## 7. Authoritative vs. Historical Artifact Status

To avoid confusion when navigating the repository:

| Artifact Status | Files Included | Scientific Usage |
| :--- | :--- | :--- |
| **Authoritative (Ground Truth)** | `g4_10_1_5_3_final_reconciled_v31_dataset.json`, `g4_10_1_5_1_unified_v31_paired_blocks.json`, `g4_10_1_6_3_*.json`, `g4_v31_experiment_manifest.json` | Used for all official reporting, academic paper figures, and statistical inferences. |
| **Historical (Audit Record)** | Milestone reports G4.10.1.5 through G4.10.1.7, intermediate datasets (`g4_10_1_5_1_*.json`, `g4_10_1_5_2_*.json`) | Immutable historical record of the forensic audit progression; superseded by authoritative files. |
| **Diagnostic & Reusable** | Scripts in `scripts/analysis/`, Category 1 scripts in `scratch/` | Tools for independent verification, reproduction, and re-running statistical audits. |
| **Exploratory & Prototyping** | Category 2 & 3 scripts in `scratch/` | Retained for complete transparency into ad-hoc debugging and audit investigations. |

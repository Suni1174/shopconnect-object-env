# G4.10.1.3.6 — Telemetry Classification Hardening and Task 01 Dataset Reconciliation Report

**Milestone:** G4.10.1.3.6  
**Status:** COMPLETE (Strictly Offline)  
**Date (UTC):** 2026-11-26  
**Target:** Elimination of reporting defect DEF-AUDIT-01, authoritative runtime classification linkage, regression test suite implementation, and Task 01 dataset reconciliation.

---

## 1. Executive Summary and Root Cause of DEF-AUDIT-01

During milestone G4.10.1.3.4 (Task 01 Confirmatory Campaign), the live execution across all five canonical seeds and three experimental conditions completed successfully, with 100% task correctness and 100% offline replay determinism. However, milestone G4.10.1.3.5 identified a discrepancy:
- The executive campaign report indicated `Mean Grouped Read Batches = 0.0` for all conditions, and Condition C indicated `0.0` terminal actions despite 5/5 successful state commits.
- Forensic parsing of the raw interaction cassettes proved that Gemini had actually emitted parallel read batches in **8 out of 10 tool-using trials** (4/5 seeds in Condition B, 4/5 seeds in Condition C), and emitted terminal proposals in 100% of tool-using trials.

### Root Cause Analysis (DEF-AUDIT-01)
The defect was strictly localized to reporting metric extraction within `scripts/run_task01_v31_confirmatory.py`. The reporting script maintained disconnected hardcoded string sets:
1. `READ_ONLY_TOOL_NAMES` omitted:
   - `get_recipe_ingredients` (Condition B query tool)
   - `inspect_recipe` (Condition C inspection tool)
   - `inspect_recipe_ingredients` (Condition C inspection tool)
2. `TERMINAL_TOOL_NAMES` omitted:
   - `propose_replace_meal` (Condition C terminal proposal tool)

Because these tool names were absent from the reporting script's hardcoded lists:
- In Condition B Turn 1, batches containing `['get_recipe_details', 'get_recipe_ingredients']` failed the script's `all(c in READ_ONLY_TOOL_NAMES)` check. `grouped_read_batches` was not incremented, and `get_recipe_ingredients` was not tallied as a query unit.
- In Condition C Turn 1, batches containing `['inspect_recipe', 'inspect_recipe_ingredients']` were similarly not recognized as read batches, and their query units were ignored.
- In Condition C Turn 2, `propose_replace_meal` was not recognized as a terminal action, reporting `0.0` terminal actions.

**Crucially, the frozen runtime engine itself operated flawlessly:** `src/shopconnect_env/agents/interaction_budget.py` and the agent dispatchers correctly accepted, validated, and executed all parallel batches and terminal actions against immutable domain snapshots. The error existed solely in the post-trial metric extraction function used for report and dataset assembly.

---

## 2. Authoritative Classification Mechanism

To permanently eliminate DEF-AUDIT-01 and prevent silent divergence in subsequent benchmark tasks (Tasks 03–25), all hardcoded tool name collections have been removed.

Reporting and telemetry extraction now directly link to the runtime's authoritative capability registries in `src/shopconnect_env/agents/interaction_budget.py`:

```python
from shopconnect_env.agents.interaction_budget import (
    CONDITION_B_QUERY_TOOLS,
    CONDITION_B_TERMINAL_TOOLS,
    CONDITION_C_QUERY_TOOLS,
    CONDITION_C_TERMINAL_TOOLS,
)
```

### Tool Categorization Hierarchy

Every tool declared across Condition B and Condition C is mapped into strictly disjoint, authoritative categories:

#### Condition B Capability Registry
- **Read-Only Query Tools (`CONDITION_B_QUERY_TOOLS`):**
  - `get_schedule_slot`
  - `get_recipe_details`
  - `get_recipe_ingredients`
  - `get_ingredient_details`
  - `get_full_plan`
  - `get_user_preferences`
- **Terminal Action Tools (`CONDITION_B_TERMINAL_TOOLS`):**
  - *Mutation Actions:* `replace_meal`, `change_servings`
  - *Rejection Actions:* `decline_request`
  - *Clarification Requests:* `request_clarification`

#### Condition C Capability Registry
- **Read-Only Inspection Tools (`CONDITION_C_QUERY_TOOLS`):**
  - `inspect_slot`
  - `inspect_recipe`
  - `inspect_recipe_ingredients`
  - `inspect_ingredient`
  - `inspect_plan`
  - `inspect_preferences`
- **Terminal Action Tools (`CONDITION_C_TERMINAL_TOOLS`):**
  - *Mutation Proposals:* `propose_replace_meal`, `propose_change_servings`
  - *Rejection Proposals:* `finalize_no_action`
  - *Clarification Requests:* `finalize_clarification`

The dedicated module `scripts/telemetry_classification.py` provides:
1. `classify_tool(tool_name: str, condition_id: str) -> ToolClassification`
2. `extract_canonical_telemetry(cassette, run_record, ...) -> CanonicalTrialTelemetry`

---

## 3. Canonical Metric Semantics

Future benchmark trial datasets enforce these canonical definitions:

- `model_turns`: Number of model assistant response turns containing text or tool calls.
- `total_tool_calls`: Total individual function calls emitted across all turns.
- `read_query_units`: Total read-only query calls targeting capability registry query tools.
- `terminal_actions`: Total terminal action/proposal calls targeting capability registry terminal tools.
- `mutation_actions`: Terminal actions proposing or executing domain state mutations (`replace_meal`, `change_servings`, `propose_replace_meal`, `propose_change_servings`).
- `rejection_proposals`: Terminal actions declining or finalizing with no action (`decline_request`, `finalize_no_action`).
- `clarification_requests`: Terminal actions requesting user clarification (`request_clarification`, `finalize_clarification`).
- `grouped_read_batches`: Number of model response turns containing at least two read-only calls together (`len(calls) >= 2` and all calls are read-only).
- `grouped_read_call_count`: Total number of individual calls belonging to grouped read batches.
- `batch_sizes`: List containing the size of each grouped read batch.
- `protocol_errors`: Count of protocol syntax or sequencing errors.
- `domain_rejections`: Count of domain-policy or safety rejections.

### Invariant Mathematical Identities
For all Condition B and Condition C trials:
$$\text{total\_tool\_calls} = \text{read\_query\_units} + \text{terminal\_actions}$$
$$\text{terminal\_actions} = \text{mutation\_actions} + \text{rejection\_proposals} + \text{clarification\_requests}$$

> [!NOTE]
> Grouped read batches represent model-issued batches emitted together in a single model response turn, which the runtime validates atomically against an immutable domain snapshot.

---

## 4. Regression Test Results

A regression test suite was built in `tests/test_telemetry_hardening.py` utilizing the actual Task 01 cassette fixtures and synthetic edge cases:

```
tests/test_telemetry_hardening.py::test_runtime_capability_registry_parity PASSED [ 14%]
tests/test_telemetry_hardening.py::test_tool_sub_category_disjointness PASSED     [ 28%]
tests/test_telemetry_hardening.py::test_classify_tool_functions PASSED            [ 42%]
tests/test_telemetry_hardening.py::test_batch_accounting_semantics PASSED        [ 57%]
tests/test_telemetry_hardening.py::test_missing_telemetry_fields_remain_none PASSED [ 71%]
tests/test_telemetry_hardening.py::test_real_task01_cassette_reconstruction_and_parity PASSED [ 85%]
tests/test_telemetry_hardening.py::test_reconstructed_totals_agree_with_forensic_audit_dataset PASSED [100%]
```

The complete test suite was executed offline:
**727 passed in 18.79s** (100% passing across all 727 repository tests).

---

## 5. Reconciliation with Forensic Task 01 Audit

The hardened telemetry module was run against all 15 raw Task 01 interaction cassettes. Recomputed metrics perfectly match the forensic audit findings:

### Reconciled Aggregate Summary

| Experimental Architecture | Mean Turns | Mean Tool Calls | Mean Read Queries | Mean Terminal Actions | Grouped Batches Total (Mean) | Grouped Calls Total | Task Success Rate |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Condition A (Holistic)** | 1.0 | 0.0 | 0.0 | 0.0 | 0 (0.00) | 0 | 100.0% |
| **Condition B (Reactive Flat)** | 2.2 | 3.2 | 2.2 | 1.0 | **4 (0.80)** | **9** | 100.0% |
| **Condition C (Deliberative)** | 2.0 | 3.0 | 2.0 | 1.0 | **4 (0.80)** | **9** | 100.0% |

### Per-Trial Reconciliation Table

| Trial ID | Seed | Cond | Turns | Calls | Queries | Terminal | Batches (Sizes) | Grouped Calls | Balance Eq |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `task_01_A_s42_att0` | 42 | A | 1 | 0 | 0 | 0 | 0 (--) | 0 | $0 = 0 + 0$ |
| `task_01_B_s42_att0` | 42 | B | 2 | 3 | 2 | 1 | 1 ([2]) | 2 | $3 = 2 + 1$ |
| `task_01_C_s42_att0` | 42 | C | 2 | 3 | 2 | 1 | 1 ([2]) | 2 | $3 = 2 + 1$ |
| `task_01_A_s123_att0` | 123 | A | 1 | 0 | 0 | 0 | 0 (--) | 0 | $0 = 0 + 0$ |
| `task_01_B_s123_att0` | 123 | B | 2 | 3 | 2 | 1 | 1 ([2]) | 2 | $3 = 2 + 1$ |
| `task_01_C_s123_att0` | 123 | C | 2 | 2 | 1 | 1 | 0 (--) | 0 | $2 = 1 + 1$ |
| `task_01_A_s456_att0` | 456 | A | 1 | 0 | 0 | 0 | 0 (--) | 0 | $0 = 0 + 0$ |
| `task_01_B_s456_att0` | 456 | B | 2 | 4 | 3 | 1 | 1 ([3]) | 3 | $4 = 3 + 1$ |
| `task_01_C_s456_att0` | 456 | C | 2 | 3 | 2 | 1 | 1 ([2]) | 2 | $3 = 2 + 1$ |
| `task_01_A_s789_att0` | 789 | A | 1 | 0 | 0 | 0 | 0 (--) | 0 | $0 = 0 + 0$ |
| `task_01_B_s789_att0` | 789 | B | 2 | 3 | 2 | 1 | 1 ([2]) | 2 | $3 = 2 + 1$ |
| `task_01_C_s789_att0` | 789 | C | 2 | 4 | 3 | 1 | 1 ([3]) | 3 | $4 = 3 + 1$ |
| `task_01_A_s101112_att0` | 101112 | A | 1 | 0 | 0 | 0 | 0 (--) | 0 | $0 = 0 + 0$ |
| `task_01_B_s101112_att0` | 101112 | B | 3 | 3 | 2 | 1 | 0 (--) | 0 | $3 = 2 + 1$ |
| `task_01_C_s101112_att0` | 101112 | C | 2 | 3 | 2 | 1 | 1 ([2]) | 2 | $3 = 2 + 1$ |

---

## 6. Artifact Preservation and Provenance Chain

All completed experiment artifacts and previous stage records are preserved untouched:

1. **Original Execution Record (Preserved Untouched):**
   - Path: `docs/g4_10_1_3_4_task01_v31_normalized_dataset.json`
   - Role: Captures original historical execution output.
2. **Forensic Audit Dataset (Preserved Untouched):**
   - Path: `docs/g4_10_1_3_5_task01_v31_corrected_dataset.json`
   - Role: Captures independent forensic audit corrections and root-cause analysis.
3. **Hardened Reconciled Dataset (Authoritative Baseline):**
   - Path: `docs/g4_10_1_3_6_task01_v31_reconciled_dataset.json`
   - Role: Authoritative dataset embedding canonical metric semantics and mathematical identity verification.
4. **Original Trial Cassettes (Preserved Invariant):**
   - All 15 cassette files under `artifacts/confirmatory_v3_1/task_01/` were audited against `docs/g4_10_1_3_4_task01_v31_artifact_registry.json`. All 15 file SHA-256 and internal cassette hashes match 100%.

---

## 7. Cryptographic Provenance Hashes

To document code and dataset provenance without retroactively altering the frozen runtime manifest:

| File / Component | Role | File Size (Bytes) | SHA-256 Hash |
| :--- | :--- | :---: | :--- |
| `scripts/telemetry_classification.py` | Authoritative Telemetry Module | 15,157 | `ee3a9ebcc11607d1c7ed6440c8f7058a554f70c6c5170d44e6dedacdf56df32f` |
| `scripts/run_task01_v31_confirmatory.py` | Campaign Execution Harness | 48,414 | `56a7870fb40c7ba1a9fc91ef2c2d97056780d44952aaa9aebf94bacf523393c2` |
| `tests/test_telemetry_hardening.py` | Regression Test Suite | 15,225 | `814fe91ba8ec023bdc86c2bd784c18112bf8f3b2a90e700d972a77d98a1b3bcc` |
| `docs/g4_10_1_3_6_task01_v31_reconciled_dataset.json` | Reconciled Canonical Dataset | 35,052 | `943c1fb97b56b6a78aee6c0f3dd32034aa5b7d6cea883c7a77608a5ade0b9859` |
| `docs/g4_v31_experiment_manifest.json` | Frozen Implementation Manifest | 27,893 | `d901aa3e5e5e71fea70d0cc514e85eae9a2750bdc73728346c5a1e5abcd1dd21` |
| *Runtime Manifest Root Hash* | *Frozen Root Hash* | *--* | `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65` |

---

## 8. Future Task Compatibility and Evidence Readiness for Tasks 03–25

### Compatibility Assessment Across the Benchmark
- Across all 25 tasks in `data/tasks.jsonl`, expected operations are strictly `replace_meal` and `change_servings`, with expected outcomes `COMMIT`, `REJECT`, and `CLARIFY`.
- The capability registries in `src/shopconnect_env/agents/interaction_budget.py` cover all 10 Condition B tools and all 10 Condition C tools.
- `scripts/telemetry_classification.py` contains zero task-specific heuristics or hardcoded string literals. It will generalize seamlessly to Tasks 03–25 regardless of whether tasks involve meal replacement, serving scaling, policy rejections, or clarification flows.

### Recommendation: **GO** for Campaign Continuation
- DEF-AUDIT-01 is completely resolved.
- Runtime capability registries and reporting metrics are 100% synchronized.
- Reconciled datasets preserve the complete provenance chain.
- All 727 tests pass offline.

---

## 9. Strict Stop Condition Enforced

- Strictly offline milestone.
- No live Gemini API calls were made.
- Tasks 03–25 have not been launched.
- Frozen implementation files remain unaltered.
- Zero git commits or pushes have been made.
- Awaiting review and explicit authorization.

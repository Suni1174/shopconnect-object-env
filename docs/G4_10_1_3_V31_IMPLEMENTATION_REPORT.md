# G4.10.1.3 — Implementation Report: Protocol V3.1 Parallel Read Batching

**Status:** COMPLETE (Offline Verified)  
**Date:** 2026-11-25  
**Governing Documents:**  
- [EXPERIMENTAL_PROTOCOL_V3_1.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/EXPERIMENTAL_PROTOCOL_V3_1.md)  
- [G4_10_1_2_V31_AMENDMENT_RATIONALE.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/G4_10_1_2_V31_AMENDMENT_RATIONALE.md)  
- [EXPERIMENTAL_PROTOCOL_V3.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/EXPERIMENTAL_PROTOCOL_V3.md) (Preserved Unmodified)  

---

## 1. Executive Summary

This milestone successfully implements **Experimental Protocol V3.1: Parallel Read-Only Tool Batching Amendment** across the ShopConnect runtime, agent provider layers, validation broker, dialogue tracer, evaluation runner, and automated test suite. 

The amendment safely enables Conditions B (Conventional Tool Agent) and C (Object-Centric Progressive Disclosure Agent) to accept multiple independent read-only queries in a single model turn, while strictly preserving:
1. **Single-mutation atomicity:** Actions that alter domain state (`replace_meal`, `change_servings`, `propose_replace_meal`, `propose_change_servings`) or terminate dialogues (`decline_request`, `request_clarification`, `finalize_no_action`, `finalize_clarification`) MUST be the sole tool call in a response. Multiple mutations (`unsupported_multiple_mutations`) or mixed batches (`unsupported_mixed_tool_batch`) fail closed immediately.
2. **Deterministic snapshot immutability ($\mathcal{S}_t$):** All read queries within a parallel batch execute sequentially against a cryptographically invariant domain snapshot. The domain plan and grocery basket hashes are proven 100% identical before and after batch execution.
3. **Fail-closed atomic validation:** Batches are validated in full prior to dispatching any tool. If any call in the batch violates capability registry permissions, duplicates a call ID, or exceeds the remaining query budget (ceiling of 5 total queries per trial), the entire batch is rejected with zero partial dispatches.
4. **Gemini SDK multi-tool response alignment:** Function responses are packaged in original call order with explicit `(call_id, name)` pairings, maintaining provider thought signatures and history replay fidelity.
5. **Prompt parity:** Symmetrical operational rules and budgets are provided to Conditions B and C.

All verification steps were conducted **strictly offline** with zero live Gemini API invocations, zero benchmark executions, zero git commits or pushes, and zero pooling of V3 and V3.1 data. The full regression test suite passed with **702 passed tests out of 702 (100% pass rate)**.

---

## 2. Source Modifications and Architectural Implementation

### 2.1 Interaction Budget & Capability Registry (`src/shopconnect_env/agents/interaction_budget.py`)

- **Capability Registry Enforcement:** Added explicit classification sets:
  - `READ_ONLY_TOOLS`: `{"get_schedule_slot", "get_recipe_details", "get_recipe_ingredients", "get_user_preferences", "get_full_plan", "get_grocery_basket", "inspect_slot", "inspect_recipe", "inspect_recipe_ingredients", "inspect_preferences", "inspect_plan", "inspect_basket"}`
  - `MUTATING_ACTIONS`: `{"replace_meal", "change_servings", "decline_request", "request_clarification", "propose_replace_meal", "propose_change_servings", "finalize_no_action", "finalize_clarification"}`
- **Batch Validation (`validate_tool_batch`):**
  - Detects duplicate `id` / `call_id` in a single response, rejecting with `duplicate_tool_call_id`.
  - Rejects unknown tools in multi-call batches with `unknown_tool_call`.
  - Rejects batches containing $\ge 2$ mutating or terminal actions with `unsupported_multiple_mutations`.
  - Rejects batches mixing read-only queries with mutating/terminal actions with `unsupported_mixed_tool_batch`.
  - Rejects read batches whose call count $M$ exceeds remaining query units with `query_budget_exceeded`.
- **Atomic Debit on Rejection (`record_batch_rejection`):** When a batch fails validation, all emitted calls are debited to `counters.invalid_tool_calls` without executing any member.
- **Parallel Query Batch Counter (`parallel_query_batches`):** Maintained on `InteractionBudget` and exported via `to_metadata_dict()` as `"parallel_query_batches"`, while leaving `TelemetryCounters` strictly at the 11 canonical Protocol V3 dataclass fields to preserve 100% backward compatibility with existing tests and serialized schemas.

### 2.2 Conventional Tool Agent (`src/shopconnect_env/agents/condition_b_agent.py`)

- **Prompt Parity:** Updated initial prompt instructions per Protocol V3.1 Section 6.2, explicitly permitting multiple read queries up to the remaining query budget of 5 total, requiring exactly one terminal proposal call, and prohibiting mixing.
- **Batch Dispatch:**
  - Evaluates `budget.validate_tool_batch(list(tool_calls))` fail-closed.
  - Sequentially executes read queries against immutable accessor snapshot $\mathcal{S}_t$.
  - Preserves original call order and attaches matching `(tool_call_id, name)` to each response part.
  - Verifies post-batch plan version invariance (`plan_version == snapshot_version`).
  - Correctly marks `"protocol_error": True` in metadata on rejection.

### 2.3 Object-Centric Progressive Disclosure Agent (`src/shopconnect_env/agents/condition_c_agent.py`)

- **Prompt Parity:** Updated initial prompt instructions per Protocol V3.1 Section 6.2, maintaining exact behavioral parity with Condition B.
- **Batch Dispatch:**
  - Validates full inspection batch via `budget.validate_tool_batch`.
  - Dispatches inspection queries sequentially through `ObjectInspector`, recording disclosure steps and cache hits.
  - Verifies domain plan version invariance across batches.
  - Sets `"parallel_query_batches"` telemetry and emits structured dialogue trace events for each query result.

### 2.4 Context Builders & System Prompts (`src/shopconnect_env/context/`)

- **`ToolContextBuilder.SYSTEM_PROMPT` (`tool_context.py`):** Updated rules per Protocol V3.1 Section 6.2, informing the model of parallel query permissions and single-mutation constraints.
- **`ObjectContextBuilder.SYSTEM_PROMPT` (`object_context.py`):** Symmetrically updated per Protocol V3.1 Section 6.2.

### 2.5 Evaluation Runner & Protocol Error Classification (`src/shopconnect_env/evaluation/runner.py`)

- **`OutcomeEvaluator.evaluate()`:** Added classification for Protocol V3.1 rejection codes (`"unsupported_multiple_mutations"`, `"unsupported_mixed_tool_batch"`, `"query_budget_exceeded"`, `"duplicate_tool_call_id"`, `"unknown_tool_call"`) as `PROTOCOL_ERROR`.
- Decouples protocol failures from domain rejections (`actual_outcome = 'PROTOCOL_ERROR'`, `task_success = False`, `model_decision_correct = False`, `infra_success = True`).

---

## 3. Query-Budget Accounting and Telemetry Semantics

Under Protocol V3.1, query accounting strictly follows the amendment specifications:

| Interaction Scenario | Debited Queries | Debited Turns | Parallel Batches | Cache Hits | Status Code | Final Outcome |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Single read query ($M=1$) | 1 | 1 | 0 | 0 or 1 | `ok` | In Progress / Terminal |
| Parallel read queries ($M=2$, both new) | 2 | 1 | 1 | 0 | `ok` | In Progress / Terminal |
| Parallel read queries ($M=4$, all valid) | 4 | 1 | 1 | 0 | `ok` | In Progress / Terminal |
| Parallel read queries ($M=2$, 1 duplicate) | 2 | 1 | 1 | 1 | `ok` | In Progress / Terminal |
| Parallel read batch ($M=5$, budget=5) | 5 | 1 | 1 | 0 | `ok` | Terminal Only |
| Parallel batch ($M=4$, budget=3) | 4 (invalid) | 1 | 0 | 0 | `query_budget_exceeded` | `PROTOCOL_ERROR` |
| Multiple mutations ($M=2$) | 2 (invalid) | 1 | 0 | 0 | `unsupported_multiple_mutations` | `PROTOCOL_ERROR` |
| Mixed read + mutation ($M=2$) | 2 (invalid) | 1 | 0 | 0 | `unsupported_mixed_tool_batch` | `PROTOCOL_ERROR` |
| Duplicate call IDs in batch | 2 (invalid) | 1 | 0 | 0 | `duplicate_tool_call_id` | `PROTOCOL_ERROR` |

**Invariant:** In all cases, $Q_{\text{used}} + Q_{\text{remaining}} = 5$. Total query consumption never exceeds 5.

---

## 4. Comprehensive Offline Verification Results

A dedicated test suite `tests/test_parallel_read_tools.py` was authored covering all 20 required verification cases (A through T) and all test cases from Table 8.1 in `docs/EXPERIMENTAL_PROTOCOL_V3_1.md`:

| Case | Test Function | Description / Verification Target | Status |
| :--- | :--- | :--- | :--- |
| **Case A** | `test_case_a_valid_two_query_batch` | Valid 2-query batch in Condition B; debits 2 queries, 1 turn, 1 parallel batch. | **PASSED** |
| **Case B** | `test_case_b_valid_four_query_batch` | Valid 4-query batch in Condition C; debits 4 queries, 1 turn, 1 parallel batch. | **PASSED** |
| **Case C** | `test_case_c_batch_exactly_equal_to_remaining_budget` | Batch of 5 queries exactly exhausts remaining budget of 5. | **PASSED** |
| **Case D** | `test_case_d_batch_exceeding_remaining_budget` | Batch of 4 queries when budget=3 fails closed with `query_budget_exceeded`. | **PASSED** |
| **Case E** | `test_case_e_budget_accumulation_across_multiple_turns` | 2 queries turn 1 + 2 queries turn 2 = 4 queries, 1 remaining, 2 parallel batches. | **PASSED** |
| **Case F** | `test_case_f_invalid_tool_in_otherwise_valid_batch` | Unknown tool in batch fails entire batch with `unknown_tool_call`; 0 dispatches. | **PASSED** |
| **Case G** | `test_case_g_invalid_arguments_in_one_member_of_batch` | Malformed arguments return tool error result; other valid members evaluate. | **PASSED** |
| **Case H** | `test_case_h_duplicate_call_ids` | Duplicate call IDs in batch fail closed with `duplicate_tool_call_id`. | **PASSED** |
| **Case I** | `test_case_i_function_name_call_id_mismatch` | Responses verify exact 1-to-1 matching of `tool_call_id` and tool name. | **PASSED** |
| **Case J** | `test_case_j_multi_mutation_rejection` | 2 mutating tools fail closed with `unsupported_multiple_mutations`; zero state changes. | **PASSED** |
| **Case K** | `test_case_k_mixed_read_write_rejection` | Mixed read query + proposal fails closed with `unsupported_mixed_tool_batch`. | **PASSED** |
| **Case L** | `test_case_l_no_partial_dispatch_after_batch_rejection` | Rejections in D, F, H, J, K execute zero partial dispatches; disclosures = 0. | **PASSED** |
| **Case M** | `test_case_m_all_queries_observe_same_snapshot` | All queries in a parallel batch evaluate against identical immutable $\mathcal{S}_t$. | **PASSED** |
| **Case N** | `test_case_n_persistent_hashes_unchanged_after_accepted_reads` | Plan & basket hashes remain 100% invariant across accepted read batches. | **PASSED** |
| **Case O** | `test_case_o_persistent_hashes_unchanged_after_rejected_proposals` | Plan & basket hashes remain 100% invariant when proposals are rejected. | **PASSED** |
| **Case P** | `test_case_p_grouped_function_responses_preserve_original_call_order` | Grouped tool responses strictly preserve model emission order $[q_1, q_2, q_3]$. | **PASSED** |
| **Case Q** | `test_case_q_exact_function_names_and_call_ids_survive_grouped_delivery` | Grouped delivery preserves exact call IDs and names in message payload. | **PASSED** |
| **Case R** | `test_case_r_thought_signatures_and_model_history_survive_replay` | Thought signatures, finish reasons, and raw contents survive replay loop. | **PASSED** |
| **Case S** | `test_case_s_serial_single_query_behavior_remains_compatible` | Serial single queries continue working identically with backward compatibility. | **PASSED** |
| **Case T** | `test_case_t_condition_b_c_prompt_permission_parity` | Prompt analysis verifies exact parity of parallel read permissions in B and C. | **PASSED** |
| **Eval** | `test_outcome_evaluator_classifies_v31_protocol_errors` | `OutcomeEvaluator` classifies all V3.1 protocol statuses as `PROTOCOL_ERROR`. | **PASSED** |

### 4.1 Full Regression Suite Execution

The entire test suite across the repository was executed to ensure zero side-effects or regressions:
- **Total Tests Collected:** 702
- **Total Tests Passed:** 702
- **Total Tests Failed:** 0
- **Total Execution Time:** 22.11s

---

## 5. Artifact Invariance and Integrity Audit

Strict offline governance mandates were verified:

1. **Protocol V3 Preservation:**  
   `docs/EXPERIMENTAL_PROTOCOL_V3.md` was inspected via `git diff`. Diff is completely empty. Protocol V3 is 100% unmodified.
2. **Confirmatory Task 01 Cassette Invariance:**  
   All 15 Task 01 cassette files in `artifacts/confirmatory/task_01/` were independently hashed with SHA-256 and compared against `docs/g4_10_1_task01_artifact_registry.json`.  
   **Result:** **15 of 15 cassettes matched their registry SHA-256 hashes identically.** Zero cassettes were modified or overwritten.
3. **No Live API Calls:**  
   Zero network calls were initiated to Google Gemini API or Groq API during this implementation phase.
4. **No Git Commits or Pushes:**  
   `git status` confirms zero commits and zero pushes have occurred.
5. **No Data Pooling:**  
   Protocol V3 and V3.1 datasets remain strictly isolated.

---

## 6. Limitations, Identified Risks, and Next Steps

### 6.1 Limitations and Boundary Conditions
- **Local Sequential Dispatch:** Within a single parallel turn, read queries are executed sequentially against snapshot $\mathcal{S}_t$. While this guarantees zero race conditions and perfect determinism without thread contention, it does not execute queries concurrently on multiple threads. Given that query operations are purely local in-memory lookups ($< 1$ ms per query), true multithreading would introduce concurrency overhead without latency benefits.
- **Strict Query Ceiling:** Any batch that attempts to emit more queries than remain in the 5-query budget will fail closed (`query_budget_exceeded`), resulting in a protocol error. Models that emit large exploratory bursts late in dialogues risk protocol termination if they exceed their budget.

### 6.2 Next Steps for Live Confirmatory Campaign Execution
1. Conduct formal preflight review of this implementation report.
2. Authorize execution of the V3.1 Task 01 confirmatory campaign using the updated agents under Protocol V3.1.
3. Record all new V3.1 Task 01 interactions to designated, separate V3.1 cassette directories (`artifacts/confirmatory_v3_1/task_01/`) without overwriting V3 artifacts.
4. Re-evaluate Condition C Task 01 seeds (42, 123, 456, 789, 101112) under Protocol V3.1 to establish whether parallel read query batching successfully unlocks Condition C's paired-block completeness.

---
*Report compiled autonomously under Experimental Protocol V3.1 Implementation Specification.*

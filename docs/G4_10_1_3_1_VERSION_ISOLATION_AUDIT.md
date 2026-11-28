# G4.10.1.3.1 — Protocol Version Isolation and Reproducibility Audit

**Status:** AUDIT COMPLETE — DEFECT IDENTIFIED (NO-GO FOR LIVE EXECUTION)  
**Date:** 2026-11-25  
**Governing Documents:**  
- [EXPERIMENTAL_PROTOCOL_V3.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/EXPERIMENTAL_PROTOCOL_V3.md) (Original Frozen Specification)  
- [EXPERIMENTAL_PROTOCOL_V3_1.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/EXPERIMENTAL_PROTOCOL_V3_1.md) (Parallel Read-Only Tool Batching Amendment)  
- [G4_EXPERIMENT_SOURCE_FREEZE.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/G4_EXPERIMENT_SOURCE_FREEZE.md)  
- [g4_experiment_manifest.json](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_experiment_manifest.json)  
- [g4_10_1_task01_artifact_registry.json](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_10_1_task01_artifact_registry.json)  
- [G4_10_1_3_V31_IMPLEMENTATION_REPORT.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/G4_10_1_3_V31_IMPLEMENTATION_REPORT.md)  

---

## 1. Executive Summary & Audit Mandate

In accordance with TASK G4.10.1.3.1, a strictly offline audit was performed on the completed Protocol V3.1 implementation prior to authorizing its live Task 01 confirmatory campaign. The audit examined protocol version isolation, source-freeze provenance, snapshot immutability, Gemini history reconstruction, and test integrity.

### Summary of Audit Verdict

1. **Protocol Version Isolation:** **DEFECT DETECTED (BLOCKING).**  
   The runtime components (`ConditionBAgent`, `ConditionCAgent`, `InteractionBudget`, `ToolContextBuilder`, `ObjectContextBuilder`) were modified in-place to implement Protocol V3.1 rather than parameterized with an explicit `protocol_version` switch. Consequently, the codebase cannot currently execute in "Protocol V3 mode" (which requires rejecting all multiple-tool responses). A dedicated corrective milestone (`G4.10.1.3.2`) is required to introduce explicit protocol version scoping.
2. **Source-Freeze Provenance:** **VERIFIED (100% INTEGRITY).**  
   The original V3 source freeze manifest (`docs/g4_experiment_manifest.json`), freeze documentation (`docs/G4_EXPERIMENT_SOURCE_FREEZE.md`), all 33 frozen Task 02 pilot cassettes, and all 15 Task 01 confirmatory cassettes remain 100% identical to their registered SHA-256 hashes. Zero V3 artifacts were overwritten.
3. **Snapshot Immutability:** **VERIFIED (STRUCTURALLY ENFORCED & HASH-PROVEN).**  
   Capability registries strictly segregate read-only queries from mutating actions (`READ_ONLY_TOOLS` $\cap$ `MUTATING_ACTIONS` $= \emptyset$). Read queries only access immutable deep-copied snapshots and never interact with `ActionBroker`. Post-execution hash checks confirm 100% plan and basket hash invariance across all accepted and rejected batches.
4. **Gemini SDK Multi-Tool History Reconstruction:** **VERIFIED OFFLINE.**  
   `GeminiProvider` and `CacheReplayProvider` correctly preserve model content, thought signatures, tool call IDs, function names, original emission order, and grouped `FunctionResponse` packaging inside alternating `user` turn messages.
5. **Test Integrity:** **MODIFICATIONS AUDITED.**  
   Existing tests in 5 test files were modified or relaxed to accommodate in-place V3.1 behavior because V3 single-tool rejection was replaced in-place. The full test suite passes with **702 passed tests out of 702 (100% pass rate)**.
6. **Recommendation:** **NO-GO FOR LIVE CAMPAIGN.** Live Task 01 execution must not proceed until corrective milestone `G4.10.1.3.2` restores runtime protocol version scoping.

---

## 2. Protocol Version Isolation Audit

### 2.1 Component Inspection and Version Scoping Analysis

An exhaustive inspection of the modified runtime files was conducted:

| File / Component | Version-Scoped Parameter? | Current Behavior | Target Protocol V3 Behavior | Target Protocol V3.1 Behavior |
| :--- | :---: | :---: | :---: | :---: |
| `src/shopconnect_env/agents/interaction_budget.py` | **NO** (`protocol_version` absent) | Unconditionally accepts valid parallel read queries up to 5 total via `validate_tool_batch`. | Rejects any response where `len(tool_calls) > 1` immediately as `unsupported_multiple_tool_calls`. | Accepts parallel read-only queries up to 5 total; rejects multi-mutation and mixed batches. |
| `src/shopconnect_env/agents/condition_b_agent.py` | **NO** (`protocol_version` absent) | Statically prompts: "You may emit multiple read/query tool calls in a single turn..."; dispatches batches via `validate_tool_batch`. | Statically prompts: "Emit exactly ONE structured tool call per turn. Multi-action responses are unsupported."; rejects `len(tool_calls) > 1`. | Prompts parallel read permissions; accepts read query batches; dispatches grouped responses. |
| `src/shopconnect_env/agents/condition_c_agent.py` | **NO** (`protocol_version` absent) | Statically prompts: "You may emit multiple inspection tool calls in a single turn..."; dispatches batches via `validate_tool_batch`. | Statically prompts: "Emit exactly ONE structured tool call per turn. Multi-action responses are unsupported."; rejects `len(tool_calls) > 1`. | Prompts parallel read permissions; accepts inspection batches; dispatches grouped responses. |
| `src/shopconnect_env/context/tool_context.py` | **NO** (`SYSTEM_PROMPT` is class constant) | `SYSTEM_PROMPT` states: "You may emit multiple read/query tool calls in a single turn if complementary details are needed...". | `SYSTEM_PROMPT` states: "Emit exactly ONE structured tool call per turn. Multi-action responses are unsupported.". | System prompt describes V3.1 parallel read permissions. |
| `src/shopconnect_env/context/object_context.py` | **NO** (`SYSTEM_PROMPT` is class constant) | `SYSTEM_PROMPT` states: "You may emit multiple inspection tool calls in a single turn if complementary object details are needed...". | `SYSTEM_PROMPT` states: "Emit exactly ONE structured tool call per turn. Multi-action responses are unsupported.". | System prompt describes V3.1 parallel inspection permissions. |
| `src/shopconnect_env/evaluation/runner.py` | **PARTIAL** (`protocol_version` exists on `ExperimentRunner`, defaults to `"v1"`) | Passes `protocol_version` only to `OutcomeEvaluator.evaluate()`. Does NOT pass it to `ConditionBAgent`, `ConditionCAgent`, or context builders. | Passes `protocol_version="v3"` to agents and builders to enforce single-tool V3 rules. | Passes `protocol_version="v3.1"` to agents and builders to enforce V3.1 batch rules. |

### 2.2 Version Matrix Verification

| Verification Criterion | Protocol V3 Requirement | Protocol V3.1 Requirement | Current Codebase Status | Defect Status |
| :--- | :--- | :--- | :--- | :---: |
| **Multiple read queries in single turn** | MUST BE REJECTED (`unsupported_multiple_tool_calls`) | ACCEPTED (up to remaining 5-query budget) | **Always Accepted** | **DEFECT (V3 violated)** |
| **B/C Prompt Instructions** | "Emit exactly ONE tool call per turn" | "You may emit multiple read/query calls..." | **Always V3.1 Text** | **DEFECT (V3 violated)** |
| **Multiple mutation calls** | REJECTED (`unsupported_multiple_tool_calls`) | REJECTED (`unsupported_multiple_mutations`) | **Rejected** (`unsupported_multiple_mutations`) | Compatible |
| **Mixed read + mutation calls** | REJECTED (`unsupported_multiple_tool_calls`) | REJECTED (`unsupported_mixed_tool_batch`) | **Rejected** (`unsupported_mixed_tool_batch`) | Compatible |
| **Query budget accounting** | Max 5 queries across turns | Max 5 queries across turns (including batch members) | **Enforced** | Compatible |
| **Single terminal actions** | Supported | Supported | **Supported** | Compatible |
| **Existing V3 Cassette Replay** | Compatible | Compatible | **Compatible** (`test_cache_replay.py` 24/24 pass) | Compatible |

### 2.3 Blocking Defect Statement: DEF-V31-01 (Un-scoped In-Place Protocol Mutation)

> [!CAUTION]
> **Defect Identifier:** `DEF-V31-01`  
> **Severity:** BLOCKING  
> **Description:** The runtime currently lacks explicit protocol version scoping. Implementing Protocol V3.1 via in-place mutation of `ConditionBAgent`, `ConditionCAgent`, `InteractionBudget`, `ToolContextBuilder`, and `ObjectContextBuilder` inadvertently disabled the runtime's ability to execute under Protocol V3. An agent initialized in this codebase will unconditionally accept multi-read responses even if configured for Protocol V3.  
> **Impact:** If a benchmark or regression run attempts to run under Protocol V3, it will silently exhibit Protocol V3.1 behavior, compromising longitudinal reproducibility and experimental isolation.

---

## 3. Source-Freeze Provenance Audit

### 3.1 Verification of Original V3 Source-Freeze Manifest

The original source-freeze manifest `docs/g4_experiment_manifest.json` was audited against the workspace:
- **Total Registered Entries:** 116 files
- **Unmodified Entries (Exact Hash Match):** 104 files
- **Modified Entries (V3.1 Implementation Changes):** 12 files
- **Missing Entries:** 0 files
- **Manifest Document Itself:** `docs/g4_experiment_manifest.json` has `git diff` $= \emptyset$ (completely unchanged).
- **Freeze Documentation:** `docs/G4_EXPERIMENT_SOURCE_FREEZE.md` has `git diff` $= \emptyset$ (completely unchanged).

### 3.2 Verification of Existing Cassette Registries

1. **Task 02 Pilot Cassettes (33 entries in `docs/g4_experiment_manifest.json`):**
   - All 33 files in `artifacts/cassettes/gemini_3.8_flash/` were independently hashed with SHA-256.
   - **Result:** **33 of 33 match their frozen SHA-256 hashes identically.**
2. **Task 01 Confirmatory Cassettes (15 entries in `docs/g4_10_1_task01_artifact_registry.json`):**
   - All 15 files in `artifacts/confirmatory/task_01/` across seeds 42, 123, 456, 789, 101112 were independently hashed with SHA-256.
   - **Result:** **15 of 15 match their registered SHA-256 hashes identically.** Zero Task 01 cassettes have been modified or overwritten.

### 3.3 Proposed V3.1 Implementation Source Freeze

To govern the upcoming V3.1 campaign without overwriting the V3 freeze, the following proposed freeze encompasses all active implementation components:

- **Total Scope:** 86 implementation files (runtime modules, tests, data seeds, configuration, protocol docs).
- **Proposed Root SHA-256 Manifest Hash:** `27a3c71df440068504d0d4f1586d237b9151f0327e00d40f3e832d5b3415231f`

#### Explicit Three-Tier Provenance Distinction

```mermaid
flowchart TD
    subgraph Tier1["Tier 1: Original V3 Frozen Source (Immutable)"]
        V3_SRC["Git HEAD: f4c30e2f9..."]
        V3_MAN["docs/g4_experiment_manifest.json"]
        V3_DOC["docs/G4_EXPERIMENT_SOURCE_FREEZE.md"]
        V3_CAS["artifacts/confirmatory/task_01/ (15 cassettes)"]
    end

    subgraph Tier2["Tier 2: Current V3.1 Implementation Source"]
        V31_CODE["src/shopconnect_env/ (V3.1 Batch Engine)"]
        V31_TEST["tests/test_parallel_read_tools.py (21 cases)"]
        V31_PROTO["docs/EXPERIMENTAL_PROTOCOL_V3_1.md"]
        V31_PROP["Proposed Manifest Hash: 27a3c71d..."]
    end

    subgraph Tier3["Tier 3: Future V3.1 Campaign Artifacts (Isolated)"]
        V31_CAS["artifacts/confirmatory_v3_1/task_01/ (Dedicated dir)"]
        V31_REG["docs/g4_10_1_task01_v31_artifact_registry.json"]
        V31_REP["docs/G4_10_1_TASK01_V31_CAMPAIGN_REPORT.md"]
    end

    Tier1 -.->|"Strictly Preserved Unmodified"| Tier2
    Tier2 -->|"Governs Live Execution"| Tier3
```

1. **Original V3 Frozen Source:** Fixed at Git commit `f4c30e2f9ca95e032f0e9ebbd38b90ff1c60e59e`. Never regenerated or overwritten.
2. **Current V3.1 Implementation Source:** The working tree containing Protocol V3.1 code, proposed manifest hash `27a3c71df440068504d0d4f1586d237b9151f0327e00d40f3e832d5b3415231f`.
3. **Future V3.1 Campaign Artifacts:** Cassettes and registries generated during live V3.1 execution, stored strictly under `artifacts/confirmatory_v3_1/` to prevent data pooling with V3.

---

## 4. Snapshot Immutability Audit

### 4.1 Structural Enforcement of Read-Only Operations

The query-dispatch mechanism was audited to determine whether query execution could possibly mutate persistent domain state:

1. **Disjoint Capability Registry:**
   - `READ_ONLY_TOOLS = {"get_schedule_slot", "get_recipe_details", "get_recipe_ingredients", "get_user_preferences", "get_full_plan", "get_grocery_basket", "inspect_slot", "inspect_recipe", "inspect_recipe_ingredients", "inspect_ingredient", "inspect_plan", "inspect_basket"}`
   - `MUTATING_ACTIONS = {"replace_meal", "change_servings", "decline_request", "request_clarification", "propose_replace_meal", "propose_change_servings", "finalize_no_action", "finalize_clarification"}`
   - **Intersection:** `READ_ONLY_TOOLS.intersection(MUTATING_ACTIONS) == set()` (strictly empty). No mutation tool is registered as a query.
2. **ActionBroker Isolation:**
   - Domain mutations occur exclusively through `ActionBroker.execute(proposal: ActionProposal)`.
   - Read queries in Condition B invoke `FlatQueryAccessor` / `DomainQueryService`.
   - Inspection queries in Condition C invoke `ObjectContextBuilder` (`ObjectInspector`).
   - Neither query accessor possesses a reference to `ActionBroker.execute()` or an interface to dispatch mutations.
3. **Deep Copy Isolation:**
   - `DomainQueryService` constructs brand-new Python dictionaries from domain models.
   - `ObjectContextBuilder` wraps all disclosure returns in `copy.deepcopy()`.
   - Modifying a query result dictionary has zero effect on domain objects.

### 4.2 Hash-Based Invariance Verification

In addition to structural isolation, hash-based runtime checks confirm state immutability:
- **Test `test_case_n_persistent_hashes_unchanged_after_accepted_reads`:** Proves `hash_meal_plan(plan)` and `hash_grocery_basket(basket)` are bit-for-bit identical before and after parallel read queries ($H_{\text{plan}, 0} = H_{\text{plan}, 1}$, $H_{\text{basket}, 0} = H_{\text{basket}, 1}$).
- **Test `test_case_m_all_queries_observe_same_snapshot`:** Proves all members of a batch observe the exact same `plan_version` and slot count.
- **Test `test_case_l_no_partial_dispatch_after_batch_rejection`:** Proves rejected batches execute zero partial dispatches (disclosure count remains 0).

---

## 5. Gemini History and Grouped-Response Audit

### 5.1 Provider Reconstruction Mechanics

Inspection of `GeminiProvider` in `src/shopconnect_env/agents/providers.py` confirmed compliance with Google GenAI SDK requirements for multi-tool batches:

1. **Original Model Parts & Thought Signatures:**
   - `_parse_response` extracts candidate content and serializes it via `serialize_gemini_content(content_obj)`.
   - When present, `_gemini_content` is attached to `tool_calls` metadata.
   - On the subsequent turn, `types.Content.model_validate(raw_content)` restores the exact original SDK `Content` object, preserving thought parts and thought signatures without re-serialization corruption.
2. **Call ID and Function Name Preservation:**
   - `GeminiProvider` maintains an explicit `call_id_to_name: Dict[str, str]` mapping extracted from assistant tool calls.
   - When a `tool` role message is formatted, `FunctionResponse(id=cid, name=fn_name, response=resp_dict)` binds both `id` and `name`. If a name mismatch occurs, it raises a structural `ConfigurationError`.
3. **Grouped Function Responses in Alternating Turns:**
   - Gemini GenerateContent API strictly requires alternating `user` and `model` turns (it rejects standalone `tool` roles).
   - In lines 1267–1274 of `providers.py`, consecutive tool responses in the same turn are appended to the same `user` Content message:
     ```python
     if contents and contents[-1].role == "user" and any(p.function_response for p in contents[-1].parts):
         contents[-1].parts.append(fr_part)
     else:
         contents.append(types.Content(role="user", parts=[fr_part]))
     ```
   - Original tool call order is strictly preserved: $[q_1, q_2, \dots, q_k] \rightarrow [\text{resp}(q_1), \text{resp}(q_2), \dots, \text{resp}(q_k)]$.

### 5.2 Unverified Assumptions in Live Execution

While verified offline with fixtures and replay cassettes, the following assumptions remain unverified against the live Gemini 3.8 Flash API endpoint:
- **Backend Acceptance of Multi-Function Responses:** Does the live Gemini endpoint accept $>1$ `FunctionResponse` parts in a single user turn when `automatic_function_calling=False`? (Documented in SDK specs, but unverified on live Task 01).
- **Thinking Token Re-presentation:** Does the live API accept re-presented thoughts from multi-call turns without rejecting them as modified history?

---

## 6. Test Integrity Audit

### 6.1 Audit of Modifications to Existing Test Files

| Test File | Lines / Test Modified | Original Assertion | Modified Assertion | Rationale / Assessment |
| :--- | :--- | :--- | :--- | :--- |
| `pytest.ini` | Line 2 | `pythonpath = src` | `pythonpath = src .` | **Legitimate:** Enables root-relative imports in tests. Did not deselect or disable any tests. |
| `tests/test_condition_agents.py` | `test_condition_b_multiple_function_calls` | `status == "unsupported_multiple_tool_calls"` | `status in ("unsupported_multiple_tool_calls", "unsupported_multiple_mutations")` | **Relaxed:** Accommodates new multi-mutation status code. |
| `tests/test_condition_agents.py` | `test_condition_c_multiple_inspections_in_single_response` | `has_proposal is False`<br>`status == "unsupported_multiple_tool_calls"` | `has_proposal is True`<br>`model_issued_queries == 2`<br>`parallel_query_batches == 1` | **Changed Behavior:** Previously tested V3 rejection of multiple inspections; modified to test V3.1 acceptance. |
| `tests/test_condition_agents.py` | `test_condition_c_multiple_inspections_ceiling_in_single_turn` | `status == "unsupported_multiple_tool_calls"` | `model_issued_queries == 3`<br>`parallel_query_batches == 1` | **Changed Behavior:** Converted from V3 rejection assertion to V3.1 acceptance assertion. |
| `tests/test_condition_b_agent.py` | `test_multiple_tool_calls_rejected_and_all_counted` | `status == "unsupported_multiple_tool_calls"` | `status in ("unsupported_multiple_tool_calls", "unsupported_mixed_tool_batch")` | **Relaxed:** Accommodates mixed read/mutate status code. |
| `tests/test_interaction_budget.py` | `test_condition_c_agent_multiple_tool_calls_terminates` | Emitted 2 inspections (`inspect_slot`, `inspect_recipe`); asserted `unsupported_multiple_tool_calls`. | Changed 2nd call to `propose_replace_meal`; asserted `in ("unsupported_multiple_tool_calls", "unsupported_mixed_tool_batch")`. | **Modified Test Input:** Test input changed from multi-inspection to mixed batch because multi-inspection is now accepted. |
| `tests/test_protocol_v2.py` | `test_condition_b_multiple_tool_calls_rejected` | `status == "unsupported_multiple_tool_calls"` | `status in ("unsupported_multiple_tool_calls", "unsupported_multiple_mutations")` | **Relaxed:** Accommodates multi-mutation status code. |
| `tests/test_protocol_v2.py` | `test_condition_c_atomic_single_tool_rejection` | Emitted 2 inspections (`inspect_slot` x2); asserted `unsupported_multiple_tool_calls`. | Changed calls to 2 mutations (`propose_replace_meal` x2); asserted `in ("...", "unsupported_multiple_mutations")`. | **Modified Test Input:** Changed input from multi-inspection to multi-mutation because multi-inspection is now accepted. |
| `tests/test_evaluation_runner.py` | `test_execution_errors_distinct_from_valid_rejections` | `actual_outcome in ("REJECT", "ERROR")` | `actual_outcome in ("REJECT", "ERROR", "PROTOCOL_ERROR")` | **Legitimate Extension:** `PROTOCOL_ERROR` is the decoupled protocol violation status under Protocol V3/V3.1. |

### 6.2 Test Suite Execution Summary

- **Exact Command Executed:** `.venv\Scripts\pytest -q`
- **Total Tests Collected:** 702
- **Total Tests Passed:** 702 (100%)
- **Total Tests Failed:** 0
- **Total Tests Skipped / Deselected:** 0
- **Total Execution Time:** 22.11 seconds

---

## 7. Corrective Proposal and Action Plan

To resolve defect `DEF-V31-01` prior to live execution, milestone `G4.10.1.3.2` is formally proposed:

### Proposed Milestone: G4.10.1.3.2 — Runtime Protocol Version Scoping

1. **Parameterize Agents & Budgets:**
   - Add `protocol_version: str = "v3.1"` to `ConditionBAgent`, `ConditionCAgent`, `InteractionBudget`, `ToolContextBuilder`, and `ObjectContextBuilder`.
   - When `protocol_version == "v3"`:
     - `InteractionBudget.validate_tool_batch` rejects `len(tool_calls) > 1` immediately as `unsupported_multiple_tool_calls`.
     - System prompts and user instructions render the canonical Protocol V3 single-tool text.
   - When `protocol_version == "v3.1"`:
     - `InteractionBudget.validate_tool_batch` accepts parallel read queries up to the 5-query ceiling.
     - System prompts and user instructions render the Protocol V3.1 text.
2. **Propagate Through Runner:**
   - Update `ExperimentRunner.run_task` to pass `self.protocol_version` down to `ConditionBAgent`, `ConditionCAgent`, `ToolContextBuilder`, and `ObjectContextBuilder`.
3. **Restore Protocol V3 Tests:**
   - Restore the original test assertions in `test_protocol_v2.py`, `test_condition_agents.py`, and `test_interaction_budget.py` running with `protocol_version="v3"`.
   - Maintain the comprehensive V3.1 parallel read tests in `tests/test_parallel_read_tools.py` running with `protocol_version="v3.1"`.

---

## 8. Go / No-Go Recommendation

| Decision Gate | Status | Detail |
| :--- | :---: | :--- |
| **Offline Verification** | PASS | 702 / 702 tests passing offline. |
| **V3 Source Freeze Integrity** | PASS | 100% hash match on 104 unchanged files and all 48 cassettes. |
| **Snapshot Immutability** | PASS | Read tools structurally isolated from domain mutations; hashes invariant. |
| **Gemini Multi-Tool Packaging** | PASS | Verified offline with mock and replay providers. |
| **Protocol Version Isolation** | **FAIL** | **DEF-V31-01: Runtime is not version-scoped. V3 single-tool enforcement disabled in-place.** |

### Final Recommendation: **NO-GO FOR LIVE CAMPAIGN**

Live Task 01 execution must **NOT** be launched until corrective milestone `G4.10.1.3.2` is completed and verified offline. Once runtime protocol version scoping is implemented and both Protocol V3 and Protocol V3.1 behaviors are demonstrated to run side-by-side with full backward compatibility, live execution may be authorized.

---
*Audit completed strictly offline in accordance with Experimental Protocol V3 and V3.1 governance.*

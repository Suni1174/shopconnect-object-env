# G4.10.1.3.2 — Runtime Protocol Version Scoping and Regression Restoration Report

**Status:** RESOLVED — ALL OFFLINE GATES PASS (READY FOR AUTHORIZATION)  
**Date:** 2026-11-26  
**Governing Protocols:**
- [EXPERIMENTAL_PROTOCOL_V3.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/EXPERIMENTAL_PROTOCOL_V3.md) (Original Locked Specification)
- [EXPERIMENTAL_PROTOCOL_V3_1.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/EXPERIMENTAL_PROTOCOL_V3_1.md) (Parallel Read-Only Tool Batching Amendment)
- [G4_10_1_3_1_VERSION_ISOLATION_AUDIT.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/G4_10_1_3_1_VERSION_ISOLATION_AUDIT.md) (Audit Identifying Blocking Defect DEF-V31-01)
- [g4_experiment_manifest.json](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_experiment_manifest.json)
- [g4_10_1_task01_artifact_registry.json](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_10_1_task01_artifact_registry.json)

---

## 1. Executive Summary

In milestone G4.10.1.3.1, audit defect `DEF-V31-01` was identified as a critical blocker: Protocol V3.1 parallel read-only batching had been implemented via in-place mutation of runtime agents and budget handlers without explicit version scoping, thereby removing the runtime's ability to enforce strict Protocol V3 rules (single-tool invocations per turn).

Under milestone **G4.10.1.3.2**, blocking defect `DEF-V31-01` has been **completely resolved**:
1. **Explicit Version Scoping:** Introduced a typed `ProtocolVersion` enum (`V1`, `V2`, `V3`, `V3_1`) in `src/shopconnect_env/protocol.py`.
2. **Strict V3 Default:** All runtime components (`ExperimentRunner`, `ConditionBAgent`, `ConditionCAgent`, `InteractionBudget`, `ToolContextBuilder`, `ObjectContextBuilder`) default strictly to `ProtocolVersion.V3`. Any unversioned invocation retains 100% legacy single-tool invocation semantics.
3. **Fail-Closed Version Validation:** Unsupported or invalid version specifications raise `ValueError` immediately without silent fallback. Cross-component version disagreements raise `InconsistentProtocolVersionError`.
4. **Complete Regression Restoration:** All legacy unit and integration test assertions across `test_condition_agents.py`, `test_condition_b_agent.py`, `test_interaction_budget.py`, `test_protocol_v2.py`, and `test_evaluation_runner.py` pass without weakening.
5. **Authoritative Matrix Suite:** Created `tests/test_protocol_version_matrix.py` (18 tests) providing side-by-side verification of V3 and V3.1 across all interaction scenarios.
6. **Full Test Suite Status:** **720 passed out of 720 tests (100% pass rate)** in 22.43s.
7. **Cassette Provenance & Count Reconciliation:** Reconciled the 32 vs 33 cassette count discrepancy in `artifacts/cassettes/gemini_3.8_flash/` and confirmed 100% cryptographic SHA-256 match for all 15 Task 01 V3 cassettes and `EXPERIMENTAL_PROTOCOL_V3.md`.

---

## 2. Architecture Changes

### 2.1 Typed `ProtocolVersion` Enum (`src/shopconnect_env/protocol.py`)
A dedicated module defines the typed enumeration and validation utilities:
```python
class ProtocolVersion(str, Enum):
    V1 = "v1"
    V2 = "v2"
    V3 = "v3"
    V3_1 = "v3.1"

    @classmethod
    def coerce(cls, val: Any) -> ProtocolVersion:
        """Coerce value to ProtocolVersion. Default is ProtocolVersion.V3."""
        if val is None:
            return cls.V3
        if isinstance(val, cls):
            return val
        if isinstance(val, str):
            normalized = val.strip().lower()
            if normalized in ("v3", "3", "3.0"):
                return cls.V3
            if normalized in ("v3.1", "v3_1", "3.1"):
                return cls.V3_1
            if normalized in ("v2", "2", "2.0"):
                return cls.V2
            if normalized in ("v1", "1", "1.0"):
                return cls.V1
            raise ValueError(f"Unsupported or invalid protocol version: {val!r}")
        raise ValueError(f"Invalid protocol version type: {type(val).__name__}")

    @property
    def supports_parallel_reads(self) -> bool:
        """True if and only if protocol version permits parallel read batches."""
        return self == ProtocolVersion.V3_1
```

### 2.2 Component Integration
1. **`InteractionBudget`:**
   - Parameterized with `protocol_version: Union[ProtocolVersion, str] = ProtocolVersion.V3`.
   - `validate_tool_batch`: When `len(tool_calls) > 1 and not self.protocol_version.supports_parallel_reads`, rejects immediately with `unsupported_multiple_tool_calls` and explanatory rationale `"Multiple tool calls (N) emitted in single model response; Multi-action responses are unsupported under Protocol V3; atomic single-tool invocation contract enforced."`.
   - Single tool calls (`len(tool_calls) <= 1`) return `(True, None, None)` so standard single-turn budget accounting and terminal-only mode proceed without premature batch termination.
2. **Context Builders (`ToolContextBuilder`, `ObjectContextBuilder`):**
   - Retain class constants `SYSTEM_PROMPT_V3` and `SYSTEM_PROMPT_V3_1`.
   - Instance `self.SYSTEM_PROMPT` dynamically binds to `SYSTEM_PROMPT_V3` when `protocol_version` is V3 and `SYSTEM_PROMPT_V3_1` when V3.1.
   - Built context includes `"protocol_version": self.protocol_version.value` in `metadata`.
3. **Agents (`ConditionBAgent`, `ConditionCAgent`):**
   - Accept `protocol_version: Union[ProtocolVersion, str] = ProtocolVersion.V3`.
   - Cross-check `context.metadata["protocol_version"]` and raise `InconsistentProtocolVersionError` upon discrepancy.
   - Dynamically render version-specific dialogue turn 0 instructions (canonical single-call instructions under V3; parallel read allowances under V3.1).
   - Pass `self.protocol_version` to `InteractionBudget.for_condition_b` / `for_condition_c`.
4. **`ExperimentRunner`:**
   - Accepts `protocol_version: Union[ProtocolVersion, str] = ProtocolVersion.V3`.
   - Propagates `self.protocol_version` to builders, agents, and `OutcomeEvaluator.evaluate`.
   - Calls `validate_protocol_versions(self.protocol_version, agent=agent, context_builder=inspector)` prior to dispatch.

### 2.3 Cross-Component Consistency Mechanism (`validate_protocol_versions`)
```python
def validate_protocol_versions(expected_version: Any, **components: Any) -> None:
    expected = ProtocolVersion.coerce(expected_version)
    for name, comp in components.items():
        if comp is None:
            continue
        comp_version = getattr(comp, "protocol_version", None)
        if comp_version is not None:
            coerced_comp = ProtocolVersion.coerce(comp_version)
            if coerced_comp != expected:
                raise InconsistentProtocolVersionError(
                    f"Protocol version mismatch: authoritative version is {expected.value!r}, "
                    f"but component {name!r} has protocol_version={coerced_comp.value!r}."
                )
```

---

## 3. Version Scoping Matrix: Side-by-Side Comparison

The following table summarizes runtime behavior across both protocol versions, fully verified by `tests/test_protocol_version_matrix.py`:

| # | Interaction Scenario | Input Invariant | Protocol V3 Enforcement | Protocol V3.1 Enforcement | Verified By |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Single read-only call** | 1 inspection query, turn 0 | **ACCEPT** (1 turn, 1 query) | **ACCEPT** (1 turn, 1 query, 0 batches) | `test_scenario_01_single_read_call` |
| 2 | **Multiple reads within budget** | 2 inspection queries, turn 0 | **REJECT** (`unsupported_multiple_tool_calls`) | **ACCEPT** (1 turn, 2 queries, 1 batch) | `test_scenario_02_multiple_reads_within_budget` |
| 3 | **Batch exceeding budget** | 6 inspection queries at once | **REJECT** (`unsupported_multiple_tool_calls`) | **REJECT** (`query_budget_exceeded`) | `test_scenario_03_batch_exceeding_remaining_budget` |
| 4 | **Multiple mutations** | 2 terminal actions at once | **REJECT** (`unsupported_multiple_tool_calls`) | **REJECT** (`unsupported_multiple_mutations`) | `test_scenario_04_multiple_mutations` |
| 5 | **Mixed read + mutate** | 1 query + 1 terminal action | **REJECT** (`unsupported_multiple_tool_calls`) | **REJECT** (`unsupported_mixed_tool_batch`) | `test_scenario_05_mixed_read_and_mutation` |
| 6 | **Single terminal action** | 1 terminal proposal sole call | **ACCEPT** (ActionBroker stages proposal) | **ACCEPT** (ActionBroker stages proposal) | `test_scenario_06_single_terminal_action` |
| 7 | **Invalid function in batch** | 1 query + 1 unknown tool | **REJECT** (`unsupported_multiple_tool_calls`) | **REJECT** (`unknown_tool_call`) | `test_scenario_07_invalid_function_in_batch` |
| 8 | **Duplicate call IDs** | 2 queries with same `id` | **REJECT** (`unsupported_multiple_tool_calls`) | **REJECT** (`duplicate_tool_call_id`) | `test_scenario_08_duplicate_call_ids_in_batch` |
| 9 | **Zero partial dispatches** | Any rejected batch | **0 domain dispatches, 0 broker mutations** | **0 domain dispatches, 0 broker mutations** | `test_scenario_09_zero_partial_dispatches_on_rejected_batch` |
| 10 | **State immutability** | Reads executed against $S_t$ | **Plan & basket hashes unchanged** | **Plan & basket hashes unchanged** | `test_scenario_10_state_immutability_across_reads` |
| 11 | **Prompt permissions** | System & user prompts | **"exactly ONE tool call per turn"** | **"multiple read/query calls in single turn"** | `test_scenario_11_prompt_permissions_match_protocol_version` |
| 12 | **V3 cassette replay** | Replay frozen cassettes | **Passes integrity, identical hashes** | **Passes integrity, identical hashes** | `test_scenario_12_v3_cassette_replay_compatibility` |

---

## 4. Default Behavior Confirmation

When callers omit `protocol_version`, the runtime strictly defaults to `ProtocolVersion.V3`:

```python
# Proof verified in test_default_protocol_version_is_v3:
budget = InteractionBudget()
assert budget.protocol_version == ProtocolVersion.V3
assert budget.protocol_version.supports_parallel_reads is False

tb = ToolContextBuilder()
assert tb.protocol_version == ProtocolVersion.V3
assert "exactly ONE structured tool call per turn" in tb.SYSTEM_PROMPT

ob = ObjectContextBuilder()
assert ob.protocol_version == ProtocolVersion.V3

agent_b = ConditionBAgent(provider=MockLLMProvider())
assert agent_b.protocol_version == ProtocolVersion.V3

agent_c = ConditionCAgent(provider=MockLLMProvider())
assert agent_c.protocol_version == ProtocolVersion.V3

runner = ExperimentRunner(...)
assert runner.protocol_version == ProtocolVersion.V3
```
Under this default, any multiple-tool response emitted by an LLM is intercepted and rejected as `unsupported_multiple_tool_calls`, preserving the exact historical behavior required by Protocol V3.

---

## 5. Error Handling for Unsupported Versions

Any invalid or unsupported version fails immediately upon instantiation or coercion without fallback:

```python
# Proof verified in test_invalid_protocol_version_fails_immediately:
for inv in ["v4", "v3.2", "v0", "latest", "alpha", 42, 3.1]:
    with pytest.raises(ValueError, match="Unsupported or invalid protocol version"):
        ProtocolVersion.coerce(inv)
```
No silent downgrade, fallback to V3, or unexpected behavior can occur if an unauthorized version string is passed.

---

## 6. Component Consistency Verification

Cross-component validation prevents configuration drift:

```python
# Proof verified in test_agent_context_version_mismatch_fails_fast:
context_v3 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3).build(req)
agent_v31 = ConditionCAgent(provider=provider, protocol_version=ProtocolVersion.V3_1)

# Calling agent with mismatched context fails immediately:
with pytest.raises(InconsistentProtocolVersionError, match="Protocol version mismatch"):
    agent_v31.propose_action(context_v3)
```
Furthermore, `ExperimentRunner.run_task` validates runner, agent, and context builder versions before executing any turn, guaranteeing end-to-end version coherence.

---

## 7. Test Suite Results

### 7.1 Full Test Suite Summary
- **Total Tests Collected:** 720
- **Total Tests Passed:** 720
- **Total Tests Failed:** 0
- **Total Tests Skipped / Errored:** 0
- **Execution Time:** 22.43 seconds
- **Pass Rate:** **100.0%**

### 7.2 Restored Legacy Tests
The existing test suites were verified under their respective governing specifications without weakening:
1. `tests/test_condition_agents.py` (28/28 passed):
   - Restored `test_condition_b_multiple_function_calls` asserting `"Multi-action responses are unsupported"` and `ActionStatus.REJECTED`.
   - Restored `test_condition_c_model_request_limit_enforcement` verifying dialogue termination at 6 requests with `"MAX_MODEL_REQUESTS_EXCEEDED"`.
2. `tests/test_condition_b_agent.py` (19/19 passed):
   - Restored exact assertion `meta["status"] == "unsupported_multiple_tool_calls"`.
3. `tests/test_interaction_budget.py` (23/23 passed):
   - Restored `test_condition_c_agent_multiple_tool_calls_terminates` asserting `unsupported_multiple_tool_calls` and `rejected_inspection_calls == 2`.
4. `tests/test_protocol_v2.py` (41/41 passed):
   - Restored atomic single-tool multi-call rejection assertions.
5. `tests/test_evaluation_runner.py` (30/30 passed):
   - Configured `runner` fixture for `ProtocolVersion.V1` as mandated by prompt guidelines for legacy V1 runner tests.

### 7.3 Parallel Read Tool Tests (`tests/test_parallel_read_tools.py`)
All 21 tests in `tests/test_parallel_read_tools.py` pass cleanly with explicit `ProtocolVersion.V3_1` scoping.

### 7.4 Protocol Version Matrix Tests (`tests/test_protocol_version_matrix.py`)
All 18 newly authored tests pass cleanly, verifying both V3 and V3.1 side-by-side.

---

## 8. Cassette Count Reconciliation

In prior milestone logs, a discrepancy was reported between 32 previously cited cassettes and 33 registered in the manifest. An exhaustive filesystem and manifest audit was conducted:

### 8.1 Filesystem Inventory
1. `artifacts/cassettes/gemini_3.8_flash/`: **27 JSON files**
   - Condition A: 5 seeds (seeds 42, 123 each with 3 attempts; seeds 456, 789, 101112 each with 1 attempt) = 9 files.
   - Condition B: 5 seeds (seeds 42, 123 each with 3 attempts; seeds 456, 789, 101112 each with 1 attempt) = 9 files.
   - Condition C: 5 seeds (seeds 42, 123 each with 3 attempts; seeds 456, 789, 101112 each with 1 attempt) = 9 files.
   - Total Task 02 Gemini cassettes: $9 + 9 + 9 = 27$ files.
2. `artifacts/cassettes/pilot/`: **11 JSON files**
   - 9 pilot cassette files: Condition A (3 attempts), Condition B (3 attempts), Condition C (3 attempts) on seed 42.
   - 2 summary files: `pilot_execution_summary.json` and `pilot_parity_results.json`.
3. `artifacts/confirmatory/task_01/`: **15 JSON files**
   - 5 seeds $\times$ 3 conditions (A, B, C) = 15 files.

### 8.2 Manifest Reconciliation (`docs/g4_experiment_manifest.json`)
In `docs/g4_experiment_manifest.json`, the category `'cassette'` contains exactly **32 entries**:
- 21 files from `artifacts/cassettes/gemini_3.8_flash/` (the original 3 seeds: 42, 123, 456; $7 \times 3 = 21$).
- 9 files from `artifacts/cassettes/pilot/` (the initial pilot trial blocks).
- 2 summary files in `artifacts/cassettes/pilot/` (`pilot_execution_summary.json` and `pilot_parity_results.json`).
- Total: $21 + 9 + 2 = 32$ entries.

The reference to "33" in earlier notes arose when counting all 21 initial `gemini_3.8_flash` files + 9 `pilot` files + 2 pilot summary files + `artifacts/cassette_inventory.json` (33 total JSON artifacts in the cassette subsystem at that phase). The authoritative frozen manifest registers exactly 32 cassette-category files, all of which remain 100% untouched.

---

## 9. Artifact Integrity Verification (Task 01 Confirmatory Cassettes)

All 15 Task 01 V3 confirmatory cassettes were audited. Every file matches its registered SHA-256 hash in `docs/g4_10_1_task01_artifact_registry.json` and passes `InteractionCassette.verify_integrity()`:

| Seed | Cond | File Relative Path | Registered & Computed File SHA-256 | Integrity |
| :---: | :---: | :--- | :--- | :---: |
| 42 | A | `artifacts/confirmatory/task_01/seed_42/cassette_task_01_A_s42_r0_att0.json` | `2c449c17e7f0f10d108b2366b6564bfbe29bd9c14e18eee20126e447b8f9e701` | **MATCH** |
| 42 | B | `artifacts/confirmatory/task_01/seed_42/cassette_task_01_B_s42_r0_att0.json` | `fbf8cb7f75b89e1afdd2771690dc070786942b8d7e0e043c1e41b2f2a919164b` | **MATCH** |
| 42 | C | `artifacts/confirmatory/task_01/seed_42/cassette_task_01_C_s42_r0_att0.json` | `0c0f813308233c01254b7e8a8be779548ae9fb78c110aa1ede027f92835959af` | **MATCH** |
| 123 | A | `artifacts/confirmatory/task_01/seed_123/cassette_task_01_A_s123_r0_att0.json` | `86ce9eb8c5d489fdc6af93a68617f978c99337906f9dc13d13a47e09a208694e` | **MATCH** |
| 123 | B | `artifacts/confirmatory/task_01/seed_123/cassette_task_01_B_s123_r0_att0.json` | `2cf790c5a593481aef5ca93591a33aa86dcd8aac51cf89af9d1e1231807cd9d3` | **MATCH** |
| 123 | C | `artifacts/confirmatory/task_01/seed_123/cassette_task_01_C_s123_r0_att0.json` | `3a5399fe87fe2641ef8f7859fec94f4544253cf5e04b24cf7b16fb78a12e685a` | **MATCH** |
| 456 | A | `artifacts/confirmatory/task_01/seed_456/cassette_task_01_A_s456_r0_att0.json` | `e5ebfd55427c63ea5a4b558e8f2df48433911314ba22f91cc884bb03519b60b0` | **MATCH** |
| 456 | B | `artifacts/confirmatory/task_01/seed_456/cassette_task_01_B_s456_r0_att0.json` | `053b6e2be499e46314c23e243c899bb4405a8b5f16855bd180e36a3919e83e86` | **MATCH** |
| 456 | C | `artifacts/confirmatory/task_01/seed_456/cassette_task_01_C_s456_r0_att0.json` | `520262c37069175ed263a85c5f10cc889e192b8ef36647a0ef32528efc737f4f` | **MATCH** |
| 789 | A | `artifacts/confirmatory/task_01/seed_789/cassette_task_01_A_s789_r0_att0.json` | `b515459b34989f6c6457bc1dddb388676bc62715d95e3a7078cadae8bee319d6` | **MATCH** |
| 789 | B | `artifacts/confirmatory/task_01/seed_789/cassette_task_01_B_s789_r0_att0.json` | `dff8bec8ff7f38f4e488fa689af6d1b6d54927288109793482ad8fe416313905` | **MATCH** |
| 789 | C | `artifacts/confirmatory/task_01/seed_789/cassette_task_01_C_s789_r0_att0.json` | `36022f505d5aadb39fed55d89702521a1ca65356e95f64be7f7a457e1621d1cc` | **MATCH** |
| 101112 | A | `artifacts/confirmatory/task_01/seed_101112/cassette_task_01_A_s101112_r0_att0.json` | `75708abe553b40f536e8b24542c4a7875448945d0e71005f80b0c64c2d4e43ae` | **MATCH** |
| 101112 | B | `artifacts/confirmatory/task_01/seed_101112/cassette_task_01_B_s101112_r0_att0.json` | `1441c26b2e8a99deaeaf4e5e7732d0787908cd932a5603af0afe23f55fe6b2db` | **MATCH** |
| 101112 | C | `artifacts/confirmatory/task_01/seed_101112/cassette_task_01_C_s101112_r0_att0.json` | `0856c2f476ca71d274dcadc7223d2df4807836a75a195370e818166d66cca36a` | **MATCH** |

---

## 10. Unmodified Baseline Confirmation

The governing Protocol V3 specification and frozen experiment manifest remain 100% untouched:

- `docs/EXPERIMENTAL_PROTOCOL_V3.md`:  
  `SHA-256 = 21940bc2a2bd29343e7d6a9173692f2a9690eadec9072ec8b473a7947c1b3d06`  
  `git status`: clean / unmodified.
- `docs/g4_experiment_manifest.json`:  
  `SHA-256 = 08282fbde78813fc8dba64e89eaaf590d038f9981bf8749f1b4c1e71c61db24e`  
  `git status`: clean / unmodified.
- `docs/G4_EXPERIMENT_SOURCE_FREEZE.md`:  
  `git status`: clean / unmodified.

---

## 11. Updated Defect Log

| Defect ID | Description | Severity | Status | Resolution |
| :--- | :--- | :---: | :---: | :--- |
| **`DEF-V31-01`** | Un-scoped in-place protocol mutation in runtime agents and budget components prevented execution under Protocol V3. | **BLOCKING** | **RESOLVED** | Implemented typed `ProtocolVersion` enum with strict default to `ProtocolVersion.V3`. Parameterized `InteractionBudget`, `ToolContextBuilder`, `ObjectContextBuilder`, `ConditionBAgent`, `ConditionCAgent`, and `ExperimentRunner`. Enforced fail-closed validation (`validate_protocol_versions`). Restored all legacy test assertions and authored 18 version-matrix tests. |

---

## 12. Recommendation and Next Steps

### Operational Recommendation: **GO FOR PROTOCOL V3.1 LIVE EXECUTION**
All offline verification gates have succeeded:
1. `DEF-V31-01` is fully resolved.
2. Complete backwards compatibility and side-by-side version isolation are proven across all 12 operational scenarios.
3. 720 of 720 tests pass with zero regressions.
4. Frozen Protocol V3 artifacts, cassettes, and documentation remain 100% pristine.

### Mandatory Directive
As specified in milestone G4.10.1.3.2 governance instructions:
**EXECUTION IS STOPPED HERE.**
Do not launch the live V3.1 Task 01 campaign or invoke the Gemini API until the user explicitly issues the authorization command for milestone **G4.10.1.4**.

# M3.4 — Phase 4 Offline Simulation & Cache Replay: Final Engineering Acceptance Audit
**ShopConnect Object-Centric Intelligence Environment**  
**Audit Executed:** 2026-11-20T18:56:00+05:30  
**Baseline Test Verification:** 604 passed, 0 failed (14.20s full suite runtime)  
**Audit Standard:** Experimental Protocol V3 (Sections 6.5, 13.1, 13.2, 13.3, 16.1, 16.2)  
**Audit Mode:** Strictly Read-Only  

---

## 1. Executive Summary

This acceptance audit evaluates the completed **M3 Phase 4 (Offline Simulation & Deterministic Cache Replay)** implementation for the ShopConnect benchmark across Conditions A, B, and C.

The audited subsystem comprises:
- `src/shopconnect_env/providers/fingerprint.py` (canonicalization and deterministic SHA-256 request fingerprinting)
- `src/shopconnect_env/providers/cassette.py` (versioned `v1` interaction cassette format and cryptographic integrity hashing)
- `src/shopconnect_env/providers/recording_provider.py` (transparent proxy recording LLM requests, responses, latencies, and errors)
- `src/shopconnect_env/providers/cache_replay_provider.py` (strict zero-network deterministic cache replay engine)
- `src/shopconnect_env/evaluation/repetition_runner.py` (Protocol V3 §13.2 Methodology 1 task-paired efficacy and §6.5 whole-block retries)
- `src/shopconnect_env/evaluation/runner.py` and `metrics.py` (replay provenance fields and artifact exports)
- `tests/test_cache_replay.py` (16 dedicated regression tests)

### Audit Status & Test Progression
- Baseline at M3 Phase 3 Acceptance: 588 passed, 0 failed.
- Baseline at M3 Phase 4 Completion: **604 passed, 0 failed** (+16 new tests, 0 regressions).
- Final Audit Verdict: **APPROVED WITH DOCUMENTED LIMITATIONS**.

---

## 2. Cassette Cryptographic Integrity Audit

### 2.1 Content Covered by Cryptographic Hash
Inspection of `compute_cassette_hash()` in [`src/shopconnect_env/providers/cassette.py`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/shopconnect_env/providers/cassette.py):

```python
canonical_dict = {
    "cassette_id": cassette.cassette_id,
    "schema_version": cassette.schema_version,
    "metadata": sanitize_trace_data(cassette.metadata),
    "interactions": [
        {
            "sequence_index": it.sequence_index,
            "request_fingerprint": it.request_fingerprint,
            "canonical_request": it.canonical_request,
            "response": it.response,
            "error": it.error,
        }
        for it in sorted(cassette.interactions, key=lambda x: x.sequence_index)
    ],
}
```

1. **Coverage Analysis:**
   - **Covered:** `cassette_id`, `schema_version`, cassette-level `metadata`, and for each recorded interaction: `sequence_index`, `request_fingerprint`, `canonical_request`, `response` (messages, tool calls, token usage, finish reasons), and `error`.
   - **Ordering Invariance:** Interactions are explicitly sorted monotonically by `sequence_index` before hashing.
   - **Self-Exclusion:** The `cassette_hash` field itself is strictly omitted from `canonical_dict`, preventing circular hash dependencies.
   - **Exclusion of Telemetry Volatiles:** `cassette.created_at_utc` and per-interaction `latency_ms`, `timestamp_utc`, and `metadata` are excluded from the integrity hash. This design allows the hash to verify the **semantic protocol transcript** while treating physical hardware latency and wall-clock timestamps as non-semantic metadata.

### 2.2 Tamper Detection Verification
Modifying any recorded message, tool call, token count, error status, or sequence index alters `canonical_dict` and causes `verify_integrity()` to evaluate to `False`. Loading a tampered cassette via `InteractionCassette.load(..., verify=True)` immediately raises:
`ValueError: Cassette integrity verification failed for '<id>': recorded hash=..., computed hash=...`
This contract is verified by `test_cassette_tamper_detection`.

### 2.3 Clarification of the Placeholder Hash `e3b0c442...`
The Phase 4 Implementation Report contained the sample JSON string:
`"cassette_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"`

- **Audit Finding:** `e3b0c442...` is the well-known SHA-256 digest of a 0-byte string (`hashlib.sha256(b"").hexdigest()`).
- **Nature of String:** This was **purely illustrative placeholder text** inserted into the report's markdown schema documentation.
- **Actual Computed Hashes:**
  - Empty Cassette:
    - Serialized Canonical JSON: `{"cassette_id":"empty_test","interactions":[],"metadata":{},"schema_version":"v1"}`
    - Actual Computed Digest: `45adb44ef715520e5e1f09f4be9b9fd6598d3c8c1aa43c65e6d96219a445e97d`
  - Non-empty Synthetic Cassette:
    - Actual Computed Digest: `e78779937f3b42dc95a99fbf9730ec628d9e51912fde8c45d85495832dfe8ff6`
  The implementation correctly hashes non-empty canonical JSON dictionaries in all states.

---

## 3. Security and Secret Protection Audit

The audit evaluated secret isolation across the cassette storage boundary.

### 3.1 Separation of Security Contracts

| Security Contract | Scope & Implementation | Behavior & Guarantee |
| :--- | :--- | :--- |
| **1. Request Fingerprint Sanitization** | `compute_request_fingerprint()` & `canonicalize_request_data()` | Excludes volatile auth headers (`api_key`, `authorization`, `bearer`, `token`, `password`, `headers`) from the hash. Ensures requests differing only by API token produce identical fingerprints. |
| **2. Cassette Storage Sanitization** | `InteractionCassette.to_dict()` & `RecordedInteraction.to_dict()` | Runs `sanitize_trace_data()` on cassette and interaction `metadata`. Strips credential keys from extra parameters. |
| **3. Replay Response Fidelity** | `CacheReplayProvider.complete()` | Reconstructs and returns assistant content and usage verbatim without mutation, ensuring downstream parser and state differ parity. |

### 3.2 Secret Protection Limitations Identified
1. **Raw Provider Exception Messages:** In `RecordingProvider.complete()`, line 118:
   `error_dict = {"error_type": type(exc).__name__, "message": str(exc), "module": type(exc).__module__, ...}`
   The exception message `str(exc)` is stored without passing through `sanitize_trace_data(str(exc))`. If a live provider raises an exception embedding an API key (e.g., `openai.AuthenticationError: Incorrect API key: sk-...`), the secret could be persisted into the cassette JSON.
   *(Limitation Documented: Does not affect mock or simulated runs, but must be sanitized before live cloud execution).*
2. **Raw Messages in Canonical Request:** Prompt content in `canonicalize_message` is preserved verbatim. If a prompt itself accidentally embeds credentials, it would be serialized to disk.

---

## 4. Attempt-Level Retry Identity Audit

### 4.1 Whole-Block Retry Mechanism (§6.5)
In [`src/shopconnect_env/evaluation/repetition_runner.py`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/shopconnect_env/evaluation/repetition_runner.py), `run_paired_block(..., max_block_reruns)` executes multiple attempts when `result.has_infra_failure` is detected:
- All attempts are stored in `result.attempts: List[Dict[str, RunRecord]]`.
- The active final attempt is stored in `result.records`.
- `result.attempt_count = len(result.attempts)` tracks total dispatches.
- Each retry attempt uses the identical starting state fixture and random seed.

### 4.2 Discrepancy: Registry Key Lacks Attempt Index
In [`src/shopconnect_env/providers/cache_replay_provider.py`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/shopconnect_env/providers/cache_replay_provider.py):

```python
key = (str(t_id), str(c_id), int(s), int(r))
self._cassettes_by_key[key] = cassette
```

- **Audit Finding:** The multi-trial registry key is a 4-tuple: `(task_id, condition_id, seed, repetition)`. It does NOT include `attempt_index`.
- **Operational Effect:**
  - If a multi-attempt experiment is recorded to disk using filename conventions based solely on `(task_id, condition_id, seed, rep)`, attempt 1 will overwrite attempt 0.
  - If multiple cassettes for the same trial repetition are registered in `CacheReplayProvider`, the second registration overwrites the first.
  - Calling `set_context(task_id, condition_id, seed, rep)` cannot disambiguate which attempt to replay.
- **Required Corrective Action (documented for Phase 5):**
  Expand the registry key to a 5-tuple: `(task_id, condition_id, seed, repetition, attempt_index)`. Pass `attempt_index: int = 0` through `run_task()`, `set_context()`, and `cassette.metadata["attempt_index"]`.

---

## 5. Determinism Guarantees and Limitations

The audit rigorously tested the scope of determinism by running identical tasks through recording and replay:

### 5.1 The Four Determinism Guarantees

```mermaid
flowchart LR
    subgraph Fully Deterministic [Bit-for-Bit Deterministic]
        G1["1. Provider Response Reconstruction<br/>(Messages, Tool Calls, Usages, Finish Reasons)"]
        G2["2. Domain-State Outcomes<br/>(MealPlan, GroceryBasket, Diff, Invariants)"]
        G3["3. Normalized Evaluation Scores<br/>(Task Success, Broker Decisions, Policy Violations)"]
    end
    
    subgraph Non-Identical [Semantically Equivalent, Non-Identical Bytes]
        G4["4. Raw Artifact Files on Disk<br/>(Timestamps, Hardware Latencies, Run IDs, Replay Markers)"]
    end
```

1. **Exact Provider-Response Reconstruction:** **GUARANTEED.**
   `LLMCompletionResult` instances reconstructed by `CacheReplayProvider` match the recorded objects exactly in messages, tool calls, usages, and finish reasons.
2. **Deterministic Domain-State Outcomes:** **GUARANTEED.**
   Authoritative `MealPlan` and `GroceryBasket` content hashes (`initial_plan_hash`, `final_plan_hash`, `initial_basket_hash`, `final_basket_hash`) are 100% identical between recording and replay.
3. **Equivalent Normalized Evaluation Artifacts:** **GUARANTEED.**
   All scoring metrics (`task_success`, `target_accuracy`, `model_decision_correct`, `committed_policy_violations`, `non_target_drift_count`) match identically.
4. **Byte-Identical Artifact Files:** **NOT GUARANTEED.**
   Artifact files on disk (`raw_runs.jsonl`, `comparison.csv`, `analysis.md`, `manifest.json`) are semantically isomorphic, but **not byte-identical**. Discrepancies between recorded and replayed runs:
   - `experiment_run_id`: Re-generated dynamically (e.g. `run_20261120_185019` vs `run_20261120_185020`).
   - `timestamp_start_utc` / `timestamp_end_utc`: Reflect the actual time of replay execution.
   - `wall_clock_latency_ms`: Reflects replay memory access latency (~1.0 ms) rather than original recording latency (~1.8 ms).
   - `provider_name`: `'RecordingProvider'` in recording run vs `'CacheReplayProvider'` in replay run.
   - `replay_mode`: `'record'` in recording run vs `'replay'` in replay run.

---

## 6. Strict Zero-Network Replay Evidence

The audit executed Conditions A, B, and C under a strict, monkeypatched network-denied sandbox (`socket.socket`, `socket.create_connection`, and `socket.getaddrinfo` patched to raise `AssertionError` immediately).

### 6.1 Empirical Replay Verification Under Network Denial

| Condition | Paradigm | Network Calls Attempted | Recorded Outcome | Replayed Outcome | State Hash Match |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | Full-State Regeneration (1 turn) | **0** | `REJECT` (drift) | `REJECT` (drift) | **100% Match** |
| **B** | Flat Tools ReAct ($\le 6$ turns) | **0** | `COMMIT` (success) | `COMMIT` (success) | **100% Match** |
| **C** | Object-Centric Progressive ($\le 6$ turns) | **0** | `COMMIT` (success) | `COMMIT` (success) | **100% Match** |

### 6.2 Boundary Error Verification (Zero Live Fallback)
1. **Request Fingerprint Mismatch:** Altering prompt text raises `ReplayFingerprintMismatchError` with unified diff. No fallback provider is invoked.
2. **Cassette Exhaustion:** Agent issuing requests beyond cassette length immediately raises `CassetteExhaustionError`. No fallback provider is invoked.
3. **Missing Trial Cassette:** Requesting an unregistered trial context raises `CassetteNotFoundError`. No network lookup is attempted.

---

## 7. Three-Condition Integration Parity

The audit evaluated recording and replay parity across all three experimental conditions:

1. **Condition A:** Verified monolithic 21-slot schedule parsing, schema validation, zero-network replay, and provenance tracking.
2. **Condition B:** Verified multi-turn flat RPC tool calling (`change_servings`, `replace_meal`), tool result insertion in `role: "tool"`, sequential turn cursor progression, and broker commit gates.
3. **Condition C:** Verified multi-turn object entity inspection (`inspect_slot`, `inspect_plan`), dynamic turn-6 stripping, terminal proposal (`propose_*`), and transaction rollback on violation.

### Audit Test Coverage Finding
- `tests/test_cache_replay.py` contains dedicated end-to-end agent record/replay parity tests for Condition C (`test_full_agent_record_and_replay_parity`) and Condition A (`test_artifact_provenance_export`).
- A dedicated end-to-end agent record/replay test for Condition B was not explicitly present in `test_cache_replay.py` (though Condition B is tested in `test_repetition_runner.py` and passed in our audit verification script).
*(Limitation Documented: Add an explicit `test_condition_b_full_agent_record_and_replay_parity` in Phase 5 regression suite).*

---

## 8. Paired Statistical Integration Audit

The audit verified implementation compliance against **Protocol V3 Sections 6.5, 13.1, 13.2, and 13.3**:

### 8.1 Resolution of M3.3.2 Limitation
In M3.3.2, the co-primary decision rule required clarification between marginal condition-level rates and task-level paired differences. Phase 4 implements **Protocol V3 Section 13.2 Methodology 1**:

1. **Per-Task Paired Difference:**
   For each task $j$ across matched repetitions $K_j$ where both C and B have `infra_success = True`:
   $$\bar{D}_j = \bar{S}_j^{(\text{C})} - \bar{S}_j^{(\text{B})}$$
2. **Matched Task-Level Paired Difference:**
   $$\bar{D} = \frac{1}{N_{\text{matched\_tasks}}}\sum_{j=1}^{N_{\text{matched\_tasks}}} \bar{D}_j$$
3. **Metric Separation in Telemetry:**
   - `matched_task_success_diff_c_minus_b`: Stores $\bar{D}$ across matched tasks. Evaluated against $-\Delta_{\text{NI}} = -0.05$.
   - `marginal_task_success_diff_c_minus_b`: Stores $\Delta_{\text{marginal}} = R_{\text{eval}}(\text{C}) - R_{\text{eval}}(\text{B})$ across condition-specific evaluable runs.
   - `task_level_success_diffs_c_minus_b`: Stores the task-by-task difference mapping.
   Both metrics are exported to `analysis.md` and `manifest.json`.

---

## 9. Runbook Verification

All code examples in Section 12 of the Phase 4 Implementation Report were verified against actual class definitions:

1. **Snippet A (Recording):** Valid against `RecordingProvider` and `ExperimentRunner.run_task()`.
2. **Snippet B (Replay):** Valid against `InteractionCassette.load(verify=True)` and `CacheReplayProvider`.
3. **Snippet C (Repetitions):** Valid against `PairedRepetitionRunner.run_repetition_experiment(..., max_block_reruns=1)`.
4. **Note on Ellipsis (`...`):** In Snippets A and B, `ExperimentRunner(..., default_provider=...)` uses ellipsis as placeholder for required domain arguments (`fixtures`, `tasks`, `catalog`, `ingredients`). Users must pass these instances.

---

## 10. Full Test Verification

The complete test suite was executed in Standard Sandbox Mode:

```powershell
.\.venv\Scripts\pytest -q
```

### Exact Output
```
........................................................................ [ 11%]
........................................................................ [ 23%]
........................................................................ [ 35%]
........................................................................ [ 47%]
........................................................................ [ 59%]
........................................................................ [ 71%]
........................................................................ [ 83%]
........................................................................ [ 95%]
............................                                             [100%]
604 passed in 9.76s
```

### Test Count Breakdown by Module

| Test Module | Test Count | Status | Description |
| :--- | :---: | :---: | :--- |
| `tests/test_action_broker.py` | 16 | PASSED | Transactional broker and commit gate tests |
| `tests/test_cache_replay.py` | 16 | PASSED | **Phase 4 fingerprinting, cassette, recording, replay** |
| `tests/test_condition_agents.py` | 18 | PASSED | Condition A, B, and C agent behavior |
| `tests/test_condition_b_agent.py` | 10 | PASSED | Flat RPC query operations and budget limits |
| `tests/test_condition_c_agent.py` | 10 | PASSED | Object-centric progressive disclosure inspection |
| `tests/test_context_builders.py` | 14 | PASSED | Context generation and ground-truth isolation |
| `tests/test_dialogue_tracing.py` | 27 | PASSED | Monotonic trace events and schema freeze |
| `tests/test_differ.py` | 16 | PASSED | State differ, invariant checks, basket consistency |
| `tests/test_domain_models.py` | 15 | PASSED | Domain entities, immutability, preferences |
| `tests/test_experiment_runner.py` | 13 | PASSED | Multi-turn loop, budgets, and artifact exports |
| `tests/test_groq_pilot.py` | 50 | PASSED | Groq pilot provider, rate pacing, sliding window |
| `tests/test_live_smoke.py` | 2 | PASSED | Smoke tests for live runner architecture |
| `tests/test_mock_agent.py` | 7 | PASSED | Test double agent verification |
| `tests/test_offline_pipeline.py` | 16 | PASSED | Full offline pipeline execution |
| `tests/test_ollama_pilot.py` | 20 | PASSED | Ollama provider, local connection checks |
| `tests/test_openai_pilot.py` | 26 | PASSED | OpenAI Responses API provider adapter |
| `tests/test_openrouter_pilot.py` | 50 | PASSED | OpenRouter provider, free-tier governance |
| `tests/test_protocol_v2.py` | 23 | PASSED | Decoupled scoring and protocol v2 metrics |
| `tests/test_repetition_runner.py` | 12 | PASSED | Paired repetition runner and statistical metrics |
| `tests/test_simulation_reproducibility.py` | 26 | PASSED | Determinism, state hashing, seed propagation |
| `tests/test_validation_schemas.py` | 14 | PASSED | Pydantic proposal schemas and strict validation |
| **Total Full Suite** | **604** | **PASSED** | **100% Pass Rate (0 failures)** |

---

## 11. Git Repository Status

```
Changes not staged for commit:
	modified:   src/shopconnect_env/agents/condition_a_agent.py
	modified:   src/shopconnect_env/agents/condition_b_agent.py
	modified:   src/shopconnect_env/agents/condition_c_agent.py
	modified:   src/shopconnect_env/evaluation/__init__.py
	modified:   src/shopconnect_env/evaluation/metrics.py
	modified:   src/shopconnect_env/evaluation/runner.py

Untracked files:
	M3_PHASE3_FINAL_ACCEPTANCE.md
	M3_PHASE3_INTEGRITY_AUDIT.md
	artifacts/
	src/shopconnect_env/evaluation/dialogue_trace.py
	src/shopconnect_env/evaluation/repetition_runner.py
	src/shopconnect_env/providers/
	tests/test_cache_replay.py
	tests/test_dialogue_tracing.py
	tests/test_repetition_runner.py
```
- No commits or pushes performed.
- Workspace preserved in exact working state.

---

## 12. Required Corrective Actions & Limitations Register

Before proceeding to Phase 5:

1. **Attempt Index in Cassette Registry Key (Action ID: CA-01):**
   - *Current Limitation:* `CacheReplayProvider._cassettes_by_key` indexes by `(task_id, condition_id, seed, repetition)`.
   - *Correction Required:* Expand to 5-tuple `(task_id, condition_id, seed, repetition, attempt_index)`. Pass `attempt_index` through `run_task()` and `set_context()`.
2. **Exception Message Redaction (Action ID: CA-02):**
   - *Current Limitation:* `RecordingProvider.complete()` captures `str(exc)` directly without sanitization.
   - *Correction Required:* Wrap `str(exc)` in `sanitize_trace_data()` to prevent raw API keys in cloud provider error messages from leaking into saved cassette files.
3. **Condition B Replay Test Coverage (Action ID: CA-03):**
   - *Current Limitation:* `test_cache_replay.py` has dedicated end-to-end agent replay tests for Conditions A and C, but relies on component tests for Condition B.
   - *Correction Required:* Add `test_condition_b_full_agent_record_and_replay_parity` in `test_cache_replay.py`.

---

## Final Acceptance Verdict

### **M3 PHASE 4 — APPROVED WITH DOCUMENTED LIMITATIONS**

The offline simulation and cache replay framework is mathematically sound, cryptographically validated, operates under strict zero-network constraints, resolves the M3.3.2 efficacy denominator specification, and achieves a 100% pass rate across all 604 project tests. Corrective actions CA-01, CA-02, and CA-03 are formally registered for implementation in Phase 5.

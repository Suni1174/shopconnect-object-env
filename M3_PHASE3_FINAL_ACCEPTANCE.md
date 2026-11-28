# M3 Phase 3 — Final Efficacy Denominator and Reproducibility Claim Audit

**Audit Date:** 2026-11-20  
**Audit Type:** Strictly Read-Only Final Verification of Efficacy Denominators and Reproducibility Claims  
**Target Subsystems:** `src/shopconnect_env/evaluation/repetition_runner.py`, `src/shopconnect_env/evaluation/runner.py`, `src/shopconnect_env/agents/providers.py`  
**Reference Document:** `docs/EXPERIMENTAL_PROTOCOL_V3.md`  
**Test Suite Status:** 588 passed, 0 failed, 0 errors in 13.76s  

---

## 1. Non-Inferiority Efficacy Denominators

### 1.1 Authoritative Definitions in Experimental Protocol V3

A rigorous inspection of `docs/EXPERIMENTAL_PROTOCOL_V3.md` was conducted across Sections 6.5, 13.1, 13.2, and 13.3:

1. **Section 13.1 (Primary Efficacy Endpoint):**
   $$H_{0, \text{NI}}: R_{\text{success}}(\text{C}) - R_{\text{success}}(\text{B}) \le -\Delta_{\text{NI}} \quad \text{vs.} \quad H_{1, \text{NI}}: R_{\text{success}}(\text{C}) - R_{\text{success}}(\text{B}) > -\Delta_{\text{NI}}$$
   where $\Delta_{\text{NI}} = 0.05$ (5.0 percentage points).

2. **Section 13.2 (Clustered Statistical Modeling & Task Pairing):**
   > *"Methodology 1: Task-Level Paired Aggregation:*  
   > *1. For each of the $N=25$ benchmark tasks, compute the task-level mean outcomes across repeated runs $k$:*  
   > $$\bar{S}_j^{(\text{B})} = \frac{1}{k}\sum_{r=1}^k \text{Success}_{jr}^{(\text{B})}, \quad \bar{S}_j^{(\text{C})} = \frac{1}{k}\sum_{r=1}^k \text{Success}_{jr}^{(\text{C})}$$  
   > *3. Compute the paired difference in task success $\bar{D}_j = \bar{S}_j^{(\text{C})} - \bar{S}_j^{(\text{B})}$ and test against $-\Delta_{\text{NI}}$."*

3. **Section 6.5 (Model Response Turns vs. Provider Attempts & Infrastructure Policy):**
   > *"When an infrastructure fault prevents a trial from completing, that trial is marked `infra_success = False` (infrastructure-incomplete) and strictly excluded from model decision scoring.*  
   > *To preserve balanced paired comparison across Conditions A, B, and C, **the entire paired task block $(A_i, B_i, C_i)$ for that trial repetition is rerun under a predefined rule** using the identical starting state fixture and random seed.*  
   > *Identical retry and exclusion rules apply equally to Conditions A, B, and C."*

4. **Section 13.3 (Treatment of Seeds and Infrastructure-Failed Trials):**
   > *"Trials flagged with `infra_success = False` are strictly excluded from statistical modeling. Under Section 6.5, the complete paired block $(A_i, B_i, C_i)$ for that seed and task is rerun to maintain a fully balanced dataset."*

---

### 1.2 Comparison: Definition A vs. Definition B

| Aspect | Definition A (Independent Evaluable Trials) | Definition B (Matched Paired-Block Population) |
|---|---|---|
| **Denominator for Condition C** | $N_{\text{eval}}(C) = \sum \mathbf{1}(\text{infra\_success}(C) = \text{True})$ | $|\mathcal{B}_{\text{infra}}(C, B)| = \sum \mathbf{1}(\text{infra\_success}(C) \land \text{infra\_success}(B))$ |
| **Denominator for Condition B** | $N_{\text{eval}}(B) = \sum \mathbf{1}(\text{infra\_success}(B) = \text{True})$ | $|\mathcal{B}_{\text{infra}}(C, B)| = \sum \mathbf{1}(\text{infra\_success}(C) \land \text{infra\_success}(B))$ |
| **Identical Denominators?** | **No** (can diverge if one condition experiences an infra drop) | **Yes** (strictly identical $|\mathcal{B}_{\text{infra}}|$ for both conditions) |
| **Paired Structure Preserved?** | Compromised on incomplete blocks (un-paired trials count) | Strictly preserved across all evaluated observations |
| **Protocol V3 Conformance** | Conforms to marginal condition reporting | Strictly conforms to Section 13.2 task-paired aggregation |

#### Actual Implementation in `repetition_runner.py`:
In `repetition_runner.py` (lines 685–690):
```python
diff_c_minus_b = (
    round(c_succ.task_success_rate - b_succ.task_success_rate, 4)
    if c_succ and b_succ
    else None
)
```
where:
```python
evaluable = [r for r in cond_records if r.infra_success]
task_success_rate = round(successes / len(evaluable), 4) if evaluable else 0.0
```
**Finding:** The current implementation computes **Definition A** (each condition's own independent infrastructure-evaluable trial population).

---

### 1.3 Numerical Example: Impact of Infrastructure Failure

Consider an experiment of $N = 10$ scheduled paired blocks for Task 1–10 under Seed 42:

- **Blocks 1 to 9:** Both Condition B and Condition C complete with `infra_success == True`. Both achieve task success on all 9 blocks (9/9).
- **Block 10:**
  - Condition C completes with `infra_success == True`, but fails the task (`task_success == False`) due to an incorrect meal replacement.
  - Condition B experiences a transient network drop (HTTP 503): `infra_success == False`.

#### Outcome Under Definition A (Current Implementation):
- Condition C: $N_{\text{eval}}(C) = 10$, Successes = 9 $\implies R_{\text{success}}(C) = \frac{9}{10} = 0.9000$ (90.0%).
- Condition B: $N_{\text{eval}}(B) = 9$, Successes = 9 $\implies R_{\text{success}}(B) = \frac{9}{9} = 1.0000$ (100.0%).
- Success Difference:
  $$\Delta R = R(C) - R(B) = 0.9000 - 1.0000 = -0.1000 \quad (-10.0\%)$$
- **Co-Primary Decision Outcome:**
  Since $-0.1000 < -\Delta_{\text{NI}} (-0.05)$, Condition C **FAILS** the non-inferiority test.
- **Methodological Flaw:** Condition B was shielded from attempting Block 10 by an infrastructure fault, while Condition C was penalized for its execution on Block 10 without any corresponding paired comparison from Condition B.

#### Outcome Under Definition B (Protocol V3 Matched Paired Population):
- Because Block 10 had an infrastructure failure in Condition B, Block 10 is not infrastructure-complete for the pair $(C, B)$.
- Both conditions are evaluated strictly over the 9 matched blocks $\mathcal{B}_{\text{infra}}$ where both succeeded at the infrastructure level:
  - Condition C over matched blocks: 9 successes out of 9 $\implies R_{\text{matched}}(C) = \frac{9}{9} = 1.0000$ (100.0%).
  - Condition B over matched blocks: 9 successes out of 9 $\implies R_{\text{matched}}(B) = \frac{9}{9} = 1.0000$ (100.0%).
- Success Difference:
  $$\Delta R_{\text{matched}} = 1.0000 - 1.0000 = 0.0000$$
- **Co-Primary Decision Outcome:**
  Since $0.0000 \ge -0.05$, Condition C **PASSES** the non-inferiority test.

---

### 1.4 Corrective Action Specification (For Subsequent Phase Implementation)

Under Protocol V3 Section 6.5, the primary mechanism to enforce Definition B during experimental campaigns is the **Paired Block Rerun Policy** (rerunning block $(A_i, B_i, C_i)$ until all three conditions complete).

However, to guarantee that offline evaluation and post-hoc analysis remain robust even when rerun limits are reached, the following analytical correction is specified for `repetition_runner.py`:

```python
# Exact Corrective Formulation for repetition_runner.py:
infra_matched_blocks_c_b = [
    b for b in blocks.values()
    if "C" in b.records and "B" in b.records
    and b.records["C"].infra_success and b.records["B"].infra_success
]
if infra_matched_blocks_c_b:
    c_matched_successes = sum(1 for b in infra_matched_blocks_c_b if b.records["C"].task_success)
    b_matched_successes = sum(1 for b in infra_matched_blocks_c_b if b.records["B"].task_success)
    denom = len(infra_matched_blocks_c_b)
    matched_diff_c_minus_b = round((c_matched_successes - b_matched_successes) / denom, 4)
```

Both metrics should be preserved:
1. `c_succ.task_success_rate` and `b_succ.task_success_rate` (Condition-level marginal performance).
2. `matched_task_success_diff_c_minus_b` (Strictly paired difference across $\mathcal{B}_{\text{infra}}$).

*Note: In accordance with audit restrictions, no source code was altered during this audit.*

---

## 2. Reproducibility Claim Audit

To prevent exaggerated reproducibility claims, the system capabilities are partitioned into six distinct tiers:

```
+-----------------------------------------------------------------------------------------------+
| Tier                                     | Implementation Status | Phase Status               |
+------------------------------------------+-----------------------+----------------------------+
| 1. Deterministic Schedule Generation     | FULLY IMPLEMENTED     | M3 Phase 3 Complete        |
| 2. Fixture and State Initialization      | FULLY IMPLEMENTED     | M3 Phase 1 & 3 Complete    |
| 3. Harness Execution Determinism         | FULLY IMPLEMENTED     | M3 Phase 1 & 3 Complete    |
| 4. Offline Aggregate Re-computation      | FULLY IMPLEMENTED     | M3 Phase 3 Complete        |
| 5. Live Provider Response Reproducibility| NOT IMPLEMENTED       | External API Non-Goal      |
| 6. Recorded Provider-Response Replay     | NOT IMPLEMENTED       | M3 Phase 4 Primary Goal    |
+-----------------------------------------------------------------------------------------------+
```

### Detailed Tier Analysis

#### Tier 1 — Deterministic Schedule Generation (Implemented)
- `PairedRepetitionRunner.generate_schedule()` produces identical, reproducible trial sequences for any list of tasks and seeds.
- Verified: exactly 375 trials, 125 unique paired block IDs across 25 tasks and 5 seeds.

#### Tier 2 — Fixture and State Initialization (Implemented)
- Fixture data from `data/plan_fixtures.json` and catalog items from `data/catalog_seed.json` produce bitwise identical initial SHA-256 hashes ($H_{\text{plan}}$, $H_{\text{basket}}$).
- Deep-copied fixtures ensure complete trial isolation with zero state leakage across conditions.

#### Tier 3 — Harness Execution (Implemented)
- Zero usage of Python's standard `random` or `numpy.random` anywhere in `src/`.
- All domain validations, context builders, brokers, differs, and state hash calculations are 100% deterministic software.

#### Tier 4 — Offline Aggregate Re-computation (Implemented)
- `repetition_runner.compute_aggregates()` reproduces identical condition metrics, seed summaries, paired comparative ratios, and sample variances directly from saved `RunRecord` instances or `raw_runs.jsonl`.

#### Tier 5 — Live Provider Response Reproducibility (Not Implemented / Provider Limitation)
- **Status:** REST wrappers in `providers.py` (`GroqProvider`, `GeminiProvider`, `OllamaProvider`, `OpenRouterProvider`) **do not forward seed parameters** to provider REST endpoints.
- **Provider Stochasticity:** Live LLM APIs are subject to server-side nondeterminism (dynamic GPU batching, routing, quantization) even when seeds are forwarded.
- **Protocol Statement:** The ShopConnect repository makes **zero claims** of live provider response reproducibility.

#### Tier 6 — Recorded Provider-Response Replay (Phase 4 Objective)
- Exact bitwise execution reproducibility across repeated experimental runs requires caching and replaying raw model completion outputs indexed by `(model, seed, prompt_hash)`.
- This constitutes the core objective of **M3 Phase 4 (Offline Simulation & Cache Replay)**.

---

## 3. Full Project Test Suite Verification

```powershell
============================= test session starts =============================
platform win32 -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\deepu\OneDrive\Desktop\shopconnect-object-env
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.16.0
collected 588 items

tests\test_action_broker.py ................                             [  2%]
tests\test_condition_agents.py ............................              [  7%]
tests\test_condition_b_agent.py ...................                      [ 10%]
tests\test_context_builders.py ...........................               [ 15%]
tests\test_dialogue_tracing.py .....................                     [ 18%]
tests\test_domain_models.py .........                                    [ 20%]
tests\test_evaluation_runner.py ..............................           [ 25%]
tests\test_evaluation_tasks.py ................                          [ 28%]
tests\test_gemini_pilot.py ..................................            [ 34%]
tests\test_gemini_provider.py ..........................                 [ 38%]
tests\test_groq_pilot.py ............................................... [ 46%]
...................                                                      [ 49%]
tests\test_groq_provider.py ..............                               [ 52%]
tests\test_interaction_budget.py .......................                 [ 55%]
tests\test_llm_providers.py .................                            [ 58%]
tests\test_m1_contracts.py ....................                          [ 62%]
tests\test_offline_pipeline.py ...................                       [ 65%]
tests\test_ollama_pilot.py .................                             [ 68%]
tests\test_ollama_provider.py ..................                         [ 71%]
tests\test_openrouter_pilot.py ..................                        [ 74%]
tests\test_openrouter_provider.py ..................                     [ 77%]
tests\test_operations.py ...........                                     [ 79%]
tests\test_pilot_runner.py ...............                               [ 81%]
tests\test_policy_engine.py ..............                               [ 84%]
tests\test_protocol_v2.py .........................................      [ 91%]
tests\test_repetition_runner.py ............                             [ 93%]
tests\test_simulation_reproducibility.py ..........................      [ 97%]
tests\test_validation_schemas.py .............                           [100%]

============================ 588 passed in 13.76s =============================
```

- Total Tests: **588 passed, 0 failed, 0 errors**.
- All unit and regression tests pass unconditionally.

---

## 4. Final Acceptance Verdict

```
================================================================================
                    APPROVED WITH DOCUMENTED LIMITATIONS
================================================================================
1. Non-Inferiority Efficacy Denominators:
   - The current implementation computes Definition A (marginal evaluable runs).
   - Under Section 6.5 paired block reruns, Definition A and Definition B converge.
   - For incomplete block datasets without reruns, Definition B is documented as the
     exact paired corrective formulation for Phase 4.

2. Reproducibility Boundaries:
   - Schedule, fixture, harness, and offline re-aggregation reproducibility are
     fully implemented and verified.
   - Live REST provider reproducibility is not claimed; deterministic replay
     remains the explicit scope of M3 Phase 4.

M3 Phase 3 is approved. Progression to M3 Phase 4 (Cache Replay & Offline Simulation)
is authorized.
================================================================================
```

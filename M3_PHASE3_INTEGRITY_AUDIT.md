# M3 Phase 3 — Paired Repetition Runner: Experimental Integrity & Statistical Acceptance Audit

**Audit Date:** 2026-11-20  
**Audit Type:** Independent Strictly Read-Only Experimental Integrity & Statistical Acceptance Audit  
**Target Subsystem:** `src/shopconnect_env/evaluation/repetition_runner.py`, `src/shopconnect_env/evaluation/runner.py`, `src/shopconnect_env/evaluation/metrics.py`  
**Reference Specification:** `docs/EXPERIMENTAL_PROTOCOL_V3.md`  
**Test Suite Status:** 587 passed, 0 failed, 0 errors  

---

## 1. Executive Summary

This audit evaluates the experimental integrity, statistical validity, and protocol conformance of the newly implemented **Paired Repetition Runner** (M3 Phase 3) for the ShopConnect Object-Centric Intelligence Environment.

The audit was conducted under strictly read-only conditions: no source code was altered, no git commits or pushes were made, and no live-provider API calls were executed.

### Core Audit Findings

1. **Seed Propagation:** The multi-seed runner faithfully propagates integer seeds ($K=5$: `[42, 123, 456, 789, 101112]`) to `RunRecord.trial_seed` and to seed-aware providers (`provider.set_seed()`). The evaluation harness itself (ActionBroker, PolicyEngine, ContextBuilders, StateHasher) is 100% deterministic software with zero unseeded randomness. For external live LLM calls, provider nondeterminism remains an external provider factor unless a seed parameter is forwarded in API kwargs (such as OpenAI/Groq `seed` parameter) or until Phase 4 (Cache Replay Provider) is implemented.
2. **Canonical Task Count Discrepancy Resolved:** The authoritative benchmark dataset in `data/tasks.jsonl` contains **exactly 25 canonical benchmark tasks** across 8 archetypes, adhering to Protocol V3 Section 9.2 and Open Decision OD-04. The reference to "16 benchmark tasks" in the previous Phase 3 summary was a typographical artifact referencing test case number 16 in `tests/test_evaluation_tasks.py`. The schedule generates exactly $25 \times 5 \times 3 = 375$ unique trials across 125 paired blocks.
3. **Paired Execution Invariants:** Initial state equivalence ($H_{\text{plan}}$ and $H_{\text{basket}}$) and complete domain model isolation via deep-copying are verified on every trial. Incomplete blocks (arising from infrastructure failures) are detected and excluded from comparative efficiency ratios.
4. **Statistical Formulas:** The non-inferiority margin ($\Delta_{\text{NI}} = 0.05$), input token efficiency ratio ($T_{\text{in}}(C) / T_{\text{in}}(B) < 1.0000$), missing measurement handling (never zero-imputed), and sample variance across seed summaries ($n-1$ denominator) conform strictly to Protocol V3 Section 13.
5. **Execution Ordering:** Conditions execute sequentially $A \to B \to C$ within each paired block. While this introduces potential order effects for live providers (e.g. rate limit bursts and provider-side prompt caching), it is standard under Protocol V3 paired block execution and is completely neutralized during offline simulation/cache replay.

**Verdict:** **APPROVED WITH DOCUMENTED LIMITATIONS** for progression toward M3 Phase 4 (Offline Simulation & Cache Replay).

---

## 2. Seed Propagation and Reproducibility

### 2.1 Propagation Pipeline
```
PairedRepetitionRunner.run_repetition_experiment()
  └── For rep_idx, seed in enumerate(seeds):
        └── PairedRepetitionRunner.run_paired_block(task, trial_seed=seed, rep_idx)
              └── ExperimentRunner.run_task(task, condition_id, trial_seed=seed)
                    ├── active_provider.set_seed(trial_seed)  [if supported]
                    └── RunRecord(trial_seed=trial_seed, repetition_index=rep_idx)
```

### 2.2 Harness Determinism vs. Stochasticity
- **Software Harness:** Comprehensive inspection of `src/` revealed **zero** imports of Python's standard `random` or `numpy.random`. State management, recipe catalog lookups, slot indexing, diff calculations, and policy validations are entirely deterministic.
- **Fixture Initialization:** Fixtures loaded from `data/plan_fixtures.json` and catalog items from `data/catalog_seed.json` are loaded deterministically; initial SHA-256 hashes ($H_{\text{plan}}$, $H_{\text{basket}}$) are identical across all trials sharing a fixture ID.
- **Provider Stochasticity:** Live LLM providers exhibit stochasticity (temperature, top-p, backend server routing). `runner.run_task` propagates `trial_seed` to the provider via `set_seed()` or `seed` attribute if present. In the current provider wrappers (`GroqProvider`, `GeminiProvider`, etc.), API payloads currently omit explicit provider seed kwargs. This is formally categorized as an external provider limitation that will be closed by the deterministic cache-replay architecture in M3 Phase 4.

---

## 3. Canonical Task Count and Schedule Verification

### 3.1 Resolving the 16 vs. 25 Discrepancy
- Earlier project reports and Protocol V3 Section 9.2, Section 13.2, and Open Decision OD-04 explicitly define **25 canonical benchmark tasks**.
- Inspection of `data/tasks.jsonl` confirmed **exactly 25 lines**, each defining a unique `BenchmarkTask`:
  - 13 COMMIT tasks (Meal Replacement, Serving Size Change, Dietary Compatibility, Budget Constraints).
  - 8 REJECT tasks (Allergen Conflicts, Dietary Mismatches, Budget Overflows, Invalid Recipe IDs, No-Ops).
  - 4 CLARIFY tasks (Ambiguous Requests: missing meal slot, missing day, ambiguous recipe, underspecified change).
- The mention of "16 benchmark tasks" in the Phase 3 report was a typographical transcription error originating from Test 16 in `tests/test_evaluation_tasks.py` (`test_fixture_and_task_loaders_deterministic_and_idempotent`).

### 3.2 Schedule Formulation
Under the canonical protocol configuration:
- $N_{\text{tasks}} = 25$
- $N_{\text{seeds}} = 5$ (`[42, 123, 456, 789, 101112]`)
- $N_{\text{conditions}} = 3$ (`['A', 'B', 'C']`)
- $\text{Repetitions per task/seed} = 1$ (seeds index repetitions $r=0 \dots 4$)

$$\text{Total Paired Blocks} = 25 \times 5 = 125 \text{ blocks}$$
$$\text{Total Executed Trials} = 125 \times 3 = 375 \text{ trials}$$

Empirical execution of `runner.generate_schedule()` over the full 25 tasks confirms:
- **Total schedule trials:** 375
- **Unique paired block IDs:** 125
- **Condition breakdown:** Condition A: 125, Condition B: 125, Condition C: 125
- **Duplication/Omission:** Zero duplicate combinations; zero omitted tasks.

---

## 4. Paired Execution Invariants

### 4.1 State Equivalence & Isolation
For every paired block $b = \text{task\_id} \oplus \text{seed} \oplus \text{rep}$:
1. **Initial Hash Invariant:**
   $$H_{\text{plan}}(A) = H_{\text{plan}}(B) = H_{\text{plan}}(C)$$
   $$H_{\text{basket}}(A) = H_{\text{basket}}(B) = H_{\text{basket}}(C)$$
   Verified by `result.initial_hashes_match = (len(set(plan_hashes)) <= 1 and len(set(basket_hashes)) <= 1)`.
2. **Deep-Copy Isolation:** Each condition execution clones the fixture plan and basket via `copy.deepcopy()`. Mutations executed in Condition A (e.g. committing schedule alterations) do not mutate the in-memory fixture received by Condition B or C.

### 4.2 Incomplete Block Handling
When a trial experiences an infrastructure failure (`infra_success == False`):
- `result.has_infra_failure` is set to `True`.
- `result.is_complete` is set to `False`.
- The block is excluded from `complete_matched_blocks` in paired comparative analysis.
- The comparative token ratio and paired task success differences evaluate strictly over matched, complete blocks, ensuring un-paired runs never bias paired ratios.

---

## 5. Statistical and Metric Integrity

Line-by-line inspection of `src/shopconnect_env/evaluation/metrics.py` and `repetition_runner.py` confirmed:

### 5.1 Primary Efficacy & Task Success
- **Denominator:** Model competence metrics (`task_success_rate`, `model_decision_rate`, `target_accuracy_rate`) evaluate over evaluable runs where `infra_success == True`.
- **Infrastructure Exclusions:** Provider 5xx errors, rate limits (429), timeouts, and network drops are strictly excluded from the competence denominator.
- **Domain Policy Rejections:** ActionBroker pre-commit rejections (e.g. allergen conflict) correctly retain `infra_success = True` and are evaluated as valid model competence outcomes.

### 5.2 Token Efficiency Metrics
- **Token Source:** Extracted strictly from `aggregated_token_usage["input_tokens"]`.
- **Missing Data Handling:** If `usage_provenance == "missing"` or usage is `None`, the trial is excluded from token means. Missing measurements are **never** imputed as `0`.
- **Paired Ratio Formulation:**
  $$\text{Ratio}(C/B) = \frac{\sum_{b \in M} T_{\text{in}, b}(C)}{\sum_{b \in M} T_{\text{in}, b}(B)}$$
  $$\Delta T_{\%}(C/B) = \left(1.0 - \text{Ratio}(C/B)\right) \times 100$$
  Evaluated over complete matched blocks $M$.

### 5.3 Multi-Seed Sample Variance
- **Anti-Pseudoreplication Rule:** Individual trials within a seed are first aggregated into a `SeedSummary` mean. Variance is computed across the $K$ seed summary observations, preventing pooling of individual trials as independent degrees of freedom.
- **Sample Variance Formula:** Uses Python's `statistics.variance` with Bessel's correction ($n-1$ denominator):
  $$s^2 = \frac{1}{K-1}\sum_{k=1}^K (x_k - \bar{x})^2, \quad \sigma = \sqrt{s^2}$$
- **Degrees of Freedom Threshold:** For $K \ge 2$, sample variance is computed; for $K = 1$, variance returns `0.0`. (Mathematically undefined for $n=1$, documented below).

### 5.4 Joint Co-Primary Decision Rule
- **Thresholds:** Non-inferiority margin $\Delta_{\text{NI}} = 0.05$; Token superiority ratio $< 1.0000$.
- **Conjunctive Rule:**
  $$\text{Joint Rule Passed} \iff (R_{\text{success}}(C) - R_{\text{success}}(B) \ge -0.05) \land \left(\frac{T_{\text{in}}(C)}{T_{\text{in}}(B)} < 1.0000\right)$$
  Both requirements must pass simultaneously.

---

## 6. Execution-Order Effects

### 6.1 Deterministic Sequence ($A \to B \to C$)
In `generate_schedule()`, trials within a block are scheduled sequentially: Condition A, then Condition B, then Condition C.

### 6.2 Potential Methodological Effects
1. **Rate Limit Bursts:** Condition A sends large monolithic prompts (~2,500+ tokens) in a single turn. Under tight provider TPM rate limits, Condition A could deplete quota, causing subsequent Condition B or C calls to experience throttling.
2. **Provider-Side KV Caching:** While prompt prefixes differ across conditions due to distinct system prompts and tools, identical recipe texts might be cached provider-side, providing marginal latency advantages to later conditions.
3. **Protocol V3 Conformance:** Protocol V3 Section 6.5 and 13.2 specify paired block structures $(A_i, B_i, C_i)$ without requiring randomized intra-block ordering. For offline cache simulation (Phase 4), provider latency and rate limits are nonexistent.

---

## 7. Infrastructure Failure Classification

The error classification logic in `OutcomeEvaluator.evaluate()` (`src/shopconnect_env/evaluation/runner.py`) was audited:

| Trigger / Condition | Error Text / Category | `infra_success` | `model_decision_correct` | Classification |
|---|---|:---:|:---:|---|
| Model Syntax Error | `invalid arguments`, `badrequest`, `400`, `unknown tool` | **True** | **False** | Model Competence Failure |
| Rate Limit | `429`, `rate limit`, `quota`, `ratelimit` | **False** | **None** | Infrastructure Failure |
| Server Error | `500`, `502`, `503`, `504`, `service unavailable` | **False** | **None** | Infrastructure Failure |
| Network / Timeout | `connection`, `timeout`, `timeouterror` | **False** | **None** | Infrastructure Failure |
| Auth Failure | `authentication`, `api key`, `authenticationerror` | **False** | **None** | Infrastructure Failure |
| Provider Exception | `error_category="provider_exception"`, `agent crashed` | **False** | **None** | Infrastructure Failure |
| Domain Policy Reject | Allergen, budget, or dietary violation caught by broker | **True** | Evaluated vs Ground Truth | Valid Domain Rejection |

**Integrity Guarantee:** Model syntax errors and domain policy violations are never misattributed to infrastructure, and provider outages never penalize model competence metrics.

---

## 8. Artifact and Re-aggregation Integrity

The runner exports four standardized artifacts to `output_dir`:
1. `raw_runs.jsonl`: Comprehensive JSON Lines stream of serialized `RunRecord` objects with dialogue traces.
2. `comparison.csv`: Tabular trial records indexed by `paired_block_id`.
3. `analysis.md`: Markdown report formatted with executive decision rule, condition performance, comparative ratios, and seed variances.
4. `manifest.json`: Configuration manifest tracking input dataset hashes, seeds, conditions, and invariant verification rates.

### Re-aggregation Invariance
Tested offline using synthetic trial records:
- Reloading `raw_runs.jsonl` and calling `runner.compute_aggregates(reloaded_records)` reproduces the exact in-memory `RepetitionExperimentResult`:
  - `reloaded.task_success_rate == original.task_success_rate`
  - `reloaded.mean_input_tokens == original.mean_input_tokens`
  - `reloaded.paired_comparison == original.paired_comparison`

---

## 9. Full Test Results

Execution of the complete test suite across the repository:

```powershell
============================= test session starts =============================
platform win32 -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\deepu\OneDrive\Desktop\shopconnect-object-env
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.16.0
collected 587 items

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
tests\test_interaction_budget.py .......................                 [ 56%]
tests\test_llm_providers.py .................                            [ 58%]
tests\test_m1_contracts.py ....................                          [ 62%]
tests\test_offline_pipeline.py ...................                       [ 65%]
tests\test_ollama_pilot.py .................                             [ 68%]
tests\test_ollama_provider.py ..................                         [ 71%]
tests\test_openrouter_pilot.py ..................                        [ 74%]
tests\test_openrouter_provider.py ..................                     [ 77%]
tests\test_operations.py ...........                                     [ 79%]
tests\test_pilot_runner.py ...............                               [ 82%]
tests\test_policy_engine.py ..............                               [ 84%]
tests\test_protocol_v2.py .........................................      [ 91%]
tests\test_repetition_runner.py ...........                              [ 93%]
tests\test_simulation_reproducibility.py ..........................      [ 97%]
tests\test_validation_schemas.py .............                           [100%]

============================ 587 passed in 11.99s =============================
```

**Result:** 587 passed, 0 failed, 0 errors.

---

## 10. Remaining Methodological Limitations

1. **Provider-Level Seed Forwarding:** Live provider wrappers currently do not pass a `seed` argument to external REST endpoints (e.g. OpenAI/Groq API `seed`). Live calls remain subject to provider-side stochasticity.
2. **Fixed Sequential Condition Order ($A \to B \to C$):** While ideal for offline deterministic replays, live testing could exhibit slight order effects under strict API rate limits.
3. **Single-Observation Variance:** For $K=1$, `_calc_var_and_std` reports `(0.0, 0.0)`. In formal statistics, sample variance with $n=1$ is undefined ($0/0$ degrees of freedom). Experiments must use the canonical $K=5$ seeds to ensure valid sample variance estimates.
4. **Offline Cache Replay Pending:** Full confirmatory execution without live API cost requires the Phase 4 Cache Replay Provider.

---

## Acceptance Verdict

```
+-------------------------------------------------------------------------------+
|                                                                               |
|                   APPROVED WITH DOCUMENTED LIMITATIONS                        |
|                                                                               |
|   The Paired Repetition Runner (M3 Phase 3) satisfies all experimental       |
|   integrity, invariant enforcement, statistical formula, and artifact       |
|   re-aggregation requirements established in Experimental Protocol V3.        |
|                                                                               |
|   Progression to M3 Phase 4 (Offline Simulation & Cache Replay) is approved.  |
|                                                                               |
+-------------------------------------------------------------------------------+
```

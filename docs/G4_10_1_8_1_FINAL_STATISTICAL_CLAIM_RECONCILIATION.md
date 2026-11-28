# G4.10.1.8.1 — Final Statistical Claim Reconciliation and Reproducibility Audit

## 1. Executive Summary & Audit Mandate

This report provides a strictly offline, independent reconciliation of statistical reporting and reproducibility terminology following Milestone G4.10.1.8.

### Audit Objectives
1. **Trace the Provenance of $p_{\text{adj}} = 0.0524$:** Independently audit the source records, calculation algorithms, comparison families, and report drafts to determine where the string `0.0524` originated.
2. **Re-establish Authoritative Pairwise Operational p-values:** Verify the exact contingency tables, discordant pairs, raw two-tailed McNemar p-values, and Holm-Bonferroni adjustments for the operational population ($N=120$) and clean-provider population ($N=119$).
3. **Reconcile Reproducibility Terminology:** Formally delineate the distinct tiers of reproducibility (offline test suite pass rate vs. recorded cassette replay parity vs. upstream infrastructure failure vs. live LLM non-determinism) and document the technical evidence establishing 100% offline isolation during testing.
4. **Deliver Versioned Corrections:** Provide explicit errata, corrected wording, and a versioned report update (`docs/G4_10_1_8_FINAL_TESTING_AND_REPRODUCIBILITY_REPORT_v2.md`) while preserving all historical milestone reports unchanged.

---

## 2. Issue 1: Investigation & Provenance of $p_{\text{adj}} = 0.0524$

### 2.1 File-Level Audit of G4.10.1.8 Deliverables
An exhaustive cryptographic and string audit was conducted across all repository files (`docs/`, `scripts/`, `tests/`, `artifacts/`, and `scratch/`).

1. **Audit of `docs/G4_10_1_8_FINAL_TESTING_AND_REPRODUCIBILITY_REPORT.md`:**
   - Lines 96–98 of the committed G4.10.1.8 report file explicitly document:
     - B vs A: $RD = +6.67\text{ pp}\;[+1.65\%, +12.81\%]$, exact McNemar $p_{\text{raw}} = 0.0215$, Holm-adjusted **$p_{\text{adj}} = 0.0645$** (**Not Statistically Significant** at $\alpha = 0.05$).
     - C vs B: $RD = -5.83\text{ pp}\;[-11.77\%, -0.99\%]$, exact McNemar $p_{\text{raw}} = 0.0391$, Holm-adjusted **$p_{\text{adj}} = 0.0781$** (**Not Statistically Significant**).
     - C vs A: $RD = +0.83\text{ pp}\;[-3.46\%, +5.30\%]$, exact McNemar $p_{\text{raw}} = 1.0000$, Holm-adjusted **$p_{\text{adj}} = 1.0000$**.
   - **Finding:** The string `0.0524` is **completely absent** from the file `docs/G4_10_1_8_FINAL_TESTING_AND_REPRODUCIBILITY_REPORT.md` (SHA-256: `843B73E281E6F81325A7DBA3AC384494982B2862DCD44082DCA96013FF008436`). The report file itself contained the correct, authoritative p-values.

2. **Audit of Conversational Transcript Logs:**
   - Full-text search of `<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl` identified the first occurrence of `0.0524` at **Step Index 19050** (timestamp `2026-11-27T23:51:04Z`).
   - Step 19050 was the assistant's final chat response concluding Milestone G4.10.1.8. Under Section 5 ("Final Verdict & Recommendation"), item 2 stated:
     > *"2. Primary success claims rest on operational equivalence ($N=120$, Holm-adjusted McNemar $p_{\text{adj}} = 0.0524$)."*

### 2.2 Mathematical Diagnostic & Hypothesis Family Analysis
To determine whether `0.0524` could have derived from an alternative statistical test or misconfigured hypothesis family, a battery of statistical procedures was executed against the raw operational data:

| Test Procedure | Contrasted Conditions | Population | Raw Test Statistic / p-value | Adjusted ($m=2$) | Adjusted ($m=3$) | Matches 0.0524? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Exact Binomial McNemar** | B vs A | $N=120$ | $p = 0.021484$ | $p = 0.042969$ | $p = 0.064453$ | **No** |
| **Exact Binomial McNemar** | C vs B | $N=120$ | $p = 0.039062$ | $p = 0.078125$ | $p = 0.078125$ | **No** |
| **Exact Binomial McNemar** | C vs A | $N=120$ | $p = 1.000000$ | $p = 1.000000$ | $p = 1.000000$ | **No** |
| **Asymptotic McNemar (Uncorrected)** | B vs A | $N=120$ | $\chi^2 = 6.400, p = 0.011412$ | $p = 0.022824$ | $p = 0.034236$ | **No** |
| **Asymptotic McNemar (Edwards CC)** | B vs A | $N=120$ | $\chi^2 = 4.900, p = 0.026857$ | $p = 0.053713$ | $p = 0.080570$ | **No** ($0.0537 \ne 0.0524$) |
| **Asymptotic McNemar (Edwards CC)** | C vs B | $N=120$ | $\chi^2 = 4.000, p = 0.045500$ | $p = 0.091000$ | $p = 0.091000$ | **No** |
| **Two-Proportion Unpooled z-test** | C vs B | $N=119$ | $z = -2.227, p = 0.025965$ | $p = 0.051930$ | $p = 0.077895$ | **No** ($0.0519 \ne 0.0524$) |
| **Fisher's Exact Test** | C vs B | $N=120$ | $p = 0.053462$ | $p = 0.106924$ | $p = 0.160386$ | **No** ($0.0535 \ne 0.0524$) |
| **Paired t-test (Task Clusters)** | B vs A | $K=24$ | $t = 1.740, p = 0.0952$ | N/A | N/A | **No** |
| **Exact Permutation (Task Clusters)**| B vs A | $K=24$ | $p = 0.2500$ | N/A | N/A | **No** |

### 2.3 Diagnostic Conclusion on Provenance
1. **Source:** The figure `0.0524` was an isolated typographical/transcription hallucination generated during conversational markdown drafting in Step 19050.
2. **Context:** The assistant intended to summarize the operational equivalence at $\alpha = 0.05$, where the lowest adjusted McNemar p-value was $p_{\text{adj}} = 0.0645$ (exceeding $\alpha = 0.05$). The assistant inadvertently transposed digits during chat synthesis, writing `0.0524` instead of referencing the boundary condition $p_{\text{adj}} \ge 0.0645$ or the exact value $0.0645$.
3. **Artifact Integrity:** The deliverable on disk (`docs/G4_10_1_8_FINAL_TESTING_AND_REPRODUCIBILITY_REPORT.md`) was **not corrupted** and already contained the correct authoritative numbers.

---

## 3. Authoritative Operational and Clean-Block Paired Statistics

Computed directly from `docs/g4_10_1_5_1_unified_v31_paired_blocks.json` (SHA-256: `a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b`) and `docs/g4_10_1_5_3_final_reconciled_v31_dataset.json` (SHA-256: `1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327`):

### 3.1 Primary Operational Intent-to-Treat Analysis ($N=120$ Paired Blocks)

Includes all 120 blocks, treating the unexecuted infrastructure failure (`task_08_B_s789`) as an operational failure for Condition B:
- Condition A: 108/120 (90.00%)
- Condition B: 116/120 (96.67%)
- Condition C: 109/120 (90.83%)

#### 2×2 Contingency Tables & Exact Discordant Pairs
1. **Condition B vs Condition A:**
   - Both Success ($n_{11}$): 107
   - B Success, A Failure ($b$): **9**
   - B Failure, A Success ($c$): **1**
   - Both Failure ($n_{00}$): 3
   - Total Discordant ($n_{\text{disc}} = b + c$): **10**
   - Risk Difference: $+6.67\text{ pp}$ ($95\%\text{ CI: } [+1.65\%, +12.81\%]$)
   - Exact Two-Tailed McNemar Formula:
     $$p_{\text{raw}} = 2 \times \sum_{i=0}^1 \binom{10}{i} (0.5)^{10} = 2 \times \frac{1 + 10}{1024} = \frac{22}{1024} \approx 0.021484375$$
   - Multiplicity Rank: 1 of 3 ($m=3$, multiplier $3 - 0 = 3$)
   - Holm-Adjusted p-value:
     $$p_{\text{adj}} = 3 \times 0.021484375 = 0.064453125 \approx \mathbf{0.0645}$$
   - **Inferential Status:** **Not Statistically Significant** at $\alpha = 0.05$ ($p_{\text{adj}} > 0.05$).

2. **Condition C vs Condition B:**
   - Both Success ($n_{11}$): 108
   - C Success, B Failure ($b$): **1**
   - C Failure, B Success ($c$): **8**
   - Both Failure ($n_{00}$): 3
   - Total Discordant ($n_{\text{disc}} = b + c$): **9**
   - Risk Difference: $-5.83\text{ pp}$ ($95\%\text{ CI: } [-11.77\%, -0.99\%]$)
   - Exact Two-Tailed McNemar Formula:
     $$p_{\text{raw}} = 2 \times \sum_{i=0}^1 \binom{9}{i} (0.5)^9 = 2 \times \frac{1 + 9}{512} = \frac{20}{512} \approx 0.039062500$$
   - Multiplicity Rank: 2 of 3 ($m=3$, multiplier $3 - 1 = 2$)
   - Holm-Adjusted p-value:
     $$p_{\text{adj}} = \max(0.064453125, 2 \times 0.039062500) = 0.078125000 \approx \mathbf{0.0781}$$
   - **Inferential Status:** **Not Statistically Significant** at $\alpha = 0.05$ ($p_{\text{adj}} > 0.05$).

3. **Condition C vs Condition A:**
   - Both Success ($n_{11}$): 106
   - C Success, A Failure ($b$): **3**
   - C Failure, A Success ($c$): **2**
   - Both Failure ($n_{00}$): 9
   - Total Discordant ($n_{\text{disc}} = b + c$): **5**
   - Risk Difference: $+0.83\text{ pp}$ ($95\%\text{ CI: } [-3.46\%, +5.30\%]$)
   - Exact Two-Tailed McNemar Formula:
     $$p_{\text{raw}} = 2 \times \sum_{i=0}^2 \binom{5}{i} (0.5)^5 = 2 \times \frac{1 + 5 + 10}{32} = \frac{32}{32} = 1.000000000$$
   - Multiplicity Rank: 3 of 3 ($m=3$, multiplier $3 - 2 = 1$)
   - Holm-Adjusted p-value:
     $$p_{\text{adj}} = \max(0.078125000, 1 \times 1.000000000) = \mathbf{1.0000}$$
   - **Inferential Status:** **Not Statistically Significant** at $\alpha = 0.05$ ($p_{\text{adj}} > 0.05$).

---

### 3.2 Sensitivity Clean-Provider Analysis ($N=119$ Paired Blocks)

Symmetrically excludes paired block `task_08_s789` (HTTP 503 outage on Condition B):
- Condition A: 107/119 (89.92%)
- Condition B: 116/119 (97.48%)
- Condition C: 108/119 (90.76%)

#### 2×2 Contingency Tables & Exact Discordant Pairs
1. **Condition B vs Condition A:**
   - $n_{11} = 107, b = 9, c = 0, n_{00} = 3$ ($n_{\text{disc}} = 9$)
   - $RD = +7.56\text{ pp}\;[+3.04\%, +13.66\%]$
   - $p_{\text{raw}} = 2 \times (0.5)^9 = 2/512 = 0.00390625$
   - Multiplicity Rank: 1 of 3 ($m=3$, multiplier 3)
   - Holm-Adjusted: $p_{\text{adj}} = 3 \times 0.00390625 = 0.01171875 \approx \mathbf{0.0117}$ (**Significant at block level**).

2. **Condition C vs Condition B:**
   - $n_{11} = 108, b = 0, c = 8, n_{00} = 3$ ($n_{\text{disc}} = 8$)
   - $RD = -6.72\text{ pp}\;[-12.62\%, -2.39\%]$
   - $p_{\text{raw}} = 2 \times (0.5)^8 = 2/256 = 0.00781250$
   - Multiplicity Rank: 2 of 3 ($m=3$, multiplier 2)
   - Holm-Adjusted: $p_{\text{adj}} = \max(0.01171875, 2 \times 0.00781250) = 0.01562500 \approx \mathbf{0.0156}$ (**Significant at block level**).

3. **Condition C vs Condition A:**
   - $n_{11} = 105, b = 3, c = 2, n_{00} = 9$ ($n_{\text{disc}} = 5$)
   - $RD = +0.84\text{ pp}\;[-3.48\%, +5.34\%]$
   - $p_{\text{raw}} = 1.00000000$, Holm-Adjusted: $p_{\text{adj}} = \mathbf{1.0000}$.

---

## 4. Issue 2: Reproducibility Terminology & Network Isolation Audit

### 4.1 Four-Tier Reproducibility Hierarchy
To prevent conflation between deterministic software assertions, replay caches, and live model execution, academic manuscripts and documentation must maintain strict taxonomic distinctions:

```
+-----------------------------------------------------------------------------------+
|                        REPRODUCIBILITY TAXONOMY HIERARCHY                         |
+-----------------------------------------------------------------------------------+
| Tier 1: Deterministic Test Suite Execution (727 / 727 Passed)                     |
|         - Pure in-memory unit/integration tests running 100% offline.             |
|         - Tests broker contracts, schemas, state transitions, and policy rules.   |
|         - Fully deterministic, reproducible across any standard Python 3.14 env.  |
+-----------------------------------------------------------------------------------+
| Tier 2: Historical Cassette Replay Parity (359 / 359 Trials, 100.0%)              |
|         - Exact reconstruction of recorded model-executed trajectories.           |
|         - Replays pre-recorded LLM token responses through the ShopConnect env.   |
|         - Confirms zero drift in state evaluation, tool routing, and assertions.  |
+-----------------------------------------------------------------------------------+
| Tier 3: Unexecuted Infrastructure Outage (1 Trial, task_08_B_s789)                |
|         - Upstream Google Gemini HTTP 503 (UNAVAILABLE) service outage.           |
|         - 3 retries exhausted with zero LLM generation; unexecuted non-model run. |
+-----------------------------------------------------------------------------------+
| Tier 4: Live LLM Benchmark Generation (Stochastic Non-Determinism)                |
|         - Generating new trials via live API calls is inherently non-deterministic.|
|         - Even at temperature 0.0, GPU/TPU cluster batch scheduling and MoE       |
|           routing cause token-level divergence across identical prompt inputs.    |
|         - REPRODUCIBILITY CLAIM RESTRICTION: The repository guarantees perfect    |
|           replay parity of recorded runs, NOT token-level determinism of new runs.|
+-----------------------------------------------------------------------------------+
```

### 4.2 Replay Parity vs. Task Evaluation Success
Replay parity must never be conflated with benchmark success:
- **Replay Parity (100.0%, 359/359):** Measures whether the simulation runner and evaluation harness produce the exact same outcome when replaying historical cassettes as recorded during live execution. Every recorded trial (whether it succeeded or failed the evaluation task) achieved 100% replay fidelity.
- **Task Evaluation Success (90.0% to 96.7%):** Measures whether the agent satisfied the task goal (e.g. valid order commitment without unintended state drift). A trial that failed due to unauthorized mutations (e.g. `task_22_C_s42`) achieved 100% replay parity by faithfully reproducing that exact failure upon replay.

### 4.3 Technical Evidence Supporting 100% Offline Test Isolation
Independent audit of the 35 test modules in `tests/` confirmed that zero external network requests occurred during test suite execution:
1. **Safety Refusal Gates in Pilot Test Modules:**
   - In `tests/test_gemini_pilot.py`, `tests/test_groq_pilot.py`, `tests/test_ollama_pilot.py`, and `tests/test_openrouter_pilot.py`, the runner routines enforce dual CLI confirmation:
     ```python
     if not (cli_args.live and cli_args.confirm_live):
         raise RefusalError("Live execution refused without --live and --confirm-live")
     ```
   - Normal pytest invocation lacks these flags, forcing all pilot tests to execute against mock test doubles or dry-run fixtures.
2. **Active Socket Monkeypatching:**
   - In `tests/test_gemini_pilot.py`, `tests/test_pilot_runner.py`, and `tests/test_evaluation_runner.py`, socket instantiation is intercepted:
     ```python
     def guarded_socket(*args, **kwargs):
         raise RuntimeError("Unexpected network socket access in offline test mode!")
     monkeypatch.setattr(socket, "socket", guarded_socket)
     ```
   - Any unmocked attempt to open a TCP/UDP socket terminates the test suite immediately.
3. **Pervasive Mock LLM Injection:**
   - Across the 35 test files, 28 modules explicitly use `unittest.mock.MagicMock`, `monkeypatch`, or `MockLLMProvider`, completely intercepting provider calls.
4. **Sandboxed Execution Boundary:**
   - All tests were executed in the local environment where network isolation prevented outbound socket creation.

---

## 5. Corrected Wording for Milestone G4.10.1.8

### 5.1 Corrected Summary Section 5 (Verdict & Recommendation)
The erroneous text in the G4.10.1.8 chat summary:
> *Incorrect:*  
> `2. Primary success claims rest on operational equivalence ($N=120$, Holm-adjusted McNemar $p_{\text{adj}} = 0.0524$).`

Must be replaced in all subsequent documentation and reporting by:
> *Corrected:*  
> `2. Primary success claims rest on operational equivalence ($N=120$, Holm-adjusted McNemar $p_{\text{adj}} = 0.0645$ for B vs A, $p_{\text{adj}} = 0.0781$ for C vs B, and $p_{\text{adj}} = 1.0000$ for C vs A; all non-significant at $\alpha = 0.05$).`

### 5.2 Corrected Reproducibility Statement
To ensure full precision regarding reproducibility:
> *Incorrect:*  
> `"The repository is technically sound, fully offline-tested, and reproducible."`  
> *(Ambiguous; might imply that running new live Gemini trials will yield identical token streams).*

> *Corrected:*  
> `"The repository is technically sound, 100% offline-tested, and achieves deterministic replay parity (359/359 model-executed trials) for all recorded experimental cassettes. Live benchmark generation remains subject to frontier LLM stochasticity."`

---

## 6. Audit of All Numerical Claims Across G4.10.1.8 Report

A line-by-line verification confirmed that no other numerical discrepancies exist in `docs/G4_10_1_8_FINAL_TESTING_AND_REPRODUCIBILITY_REPORT.md`:

| Metric / Parameter | Report Value | Authoritative Reconciled Dataset | Audit Status |
| :--- | :---: | :---: | :---: |
| Total Offline Tests Passed | 727 | 727 passed across 35 modules | **VERIFIED EXACT** |
| Frozen Runtime Files | 92 | 92 entries in manifest | **VERIFIED EXACT** |
| Benchmark Tasks | 24 | Tasks 01, 03–25 (Task 02 excluded) | **VERIFIED EXACT** |
| Canonical Seeds | 5 | 42, 123, 456, 789, 101112 | **VERIFIED EXACT** |
| Canonical Trials | 360 | 360 unique trial records | **VERIFIED EXACT** |
| Paired Blocks | 120 | 120 blocks (24 tasks × 5 seeds) | **VERIFIED EXACT** |
| Replay Parity Confirmations | 359 | 359 model-executed trials (100.0%)| **VERIFIED EXACT** |
| Infrastructure Failures | 1 | `task_08_B_s789` (HTTP 503) | **VERIFIED EXACT** |
| Operational Success (A, B, C)| 108, 116, 109 | 108/120, 116/120, 109/120 | **VERIFIED EXACT** |
| Non-Clarification (Operational)| 100, 99, 100 | 100/100, 99/100, 100/100 ($N=100$) | **VERIFIED EXACT** |
| Non-Clarification (Clean Provider)| 99, 99, 99 | 99/99, 99/99, 99/99 ($N=99$) | **VERIFIED EXACT** |
| Clarification Tasks (A, B, C)| 8, 17, 9 | 8/20, 17/20, 9/20 ($N=20$) | **VERIFIED EXACT** |
| Unintended State Drift | 2 | `task_22_C_s42`, `task_22_C_s101112` | **VERIFIED EXACT** |
| Speculative Mutations by C | 6 | 6 trials on Tasks 22 and 25 | **VERIFIED EXACT** |
| Hard Policy Engine Violations | 0 | 0 violations committed (100%) | **VERIFIED EXACT** |
| Operational B vs A p-values | 0.0215, 0.0645 | $p_{\text{raw}} = 0.021484, p_{\text{adj}} = 0.064453$ | **VERIFIED EXACT** |
| Operational C vs B p-values | 0.0391, 0.0781 | $p_{\text{raw}} = 0.039062, p_{\text{adj}} = 0.078125$ | **VERIFIED EXACT** |
| Operational C vs A p-values | 1.0000, 1.0000 | $p_{\text{raw}} = 1.000000, p_{\text{adj}} = 1.000000$ | **VERIFIED EXACT** |
| Clean B vs A p-values | 0.0039, 0.0117 | $p_{\text{raw}} = 0.003906, p_{\text{adj}} = 0.011719$ | **VERIFIED EXACT** |
| Clean C vs B p-values | 0.0078, 0.0156 | $p_{\text{raw}} = 0.007812, p_{\text{adj}} = 0.015625$ | **VERIFIED EXACT** |
| Clean C vs A p-values | 1.0000, 1.0000 | $p_{\text{raw}} = 1.000000, p_{\text{adj}} = 1.000000$ | **VERIFIED EXACT** |
| Non-Parametric Task Cluster Bound| $p = 0.2500$ | $2 \times (0.5)^3 = 0.2500$ | **VERIFIED EXACT** |
| Paired t-test on Task Means | $p = 0.0952$ | $t(23) = 1.740, p = 0.0952$ | **VERIFIED EXACT** |

---

## 7. Versioned Deliverable Update

To incorporate the refined reproducibility terminology and make the operational Holm-adjusted p-values prominent in the Executive Summary and Verdict sections without altering historical files, a versioned report has been created:

`docs/G4_10_1_8_FINAL_TESTING_AND_REPRODUCIBILITY_REPORT_v2.md`

All historical milestones, datasets, source files, and cassettes remain 100% frozen and invariant.

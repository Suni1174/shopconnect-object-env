# G4.10.1.3.5 — Protocol V3.1 Task 01 Post-Campaign Forensic Audit

**Audit Date (UTC):** 2026-11-26  
**Audited Campaign:** Protocol V3.1 Confirmatory Campaign Batch 1 (Task 01: `task_01_commit_replace_wed_dinner`)  
**Auditor:** Independent Offline Forensic Auditor  
**Governing Documents:**
- `docs/EXPERIMENTAL_PROTOCOL_V3_1.md`
- `docs/G4_10_1_2_V31_AMENDMENT_RATIONALE.md`
- `docs/g4_v31_experiment_manifest.json` (Root SHA-256: `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`)
- `docs/G4_10_1_3_3_FINAL_V31_FREEZE_AND_PREFLIGHT.md`
- `docs/G4_10_1_3_4_TASK01_V31_CAMPAIGN_REPORT.md`
- `docs/g4_10_1_3_4_task01_v31_artifact_registry.json`
- `docs/g4_10_1_3_4_task01_v31_normalized_dataset.json`

---

## 1. Executive Summary

This forensic audit was commissioned to independently verify the completed Protocol V3.1 Task 01 campaign using its raw interaction cassettes, artifact registry, and normalized dataset.

### Key Forensic Findings

1. **Cryptographic Integrity & Replay Determinism (100% PASS):**
   - All 15 canonical trial cassettes under `artifacts/confirmatory_v3_1/task_01/` were cryptographically verified. All file SHA-256 hashes match `docs/g4_10_1_3_4_task01_v31_artifact_registry.json` exactly.
   - All 15 cassettes passed zero-network offline replay with 100% state-hash and outcome parity using `CacheReplayProvider`.
   - Protocol V3 cassettes and documentation remain completely untouched and invariant.

2. **Parallel Read Batching was Heavily Exercised (8 Batches Across 10 Tool-Using Trials):**
   - In stark contrast to the executive report's summary of `0.0` mean grouped batches, raw cassette forensic parsing reveals that Gemini emitted multiple read-only tool calls in **8 of the 10 tool-using trials** (4/5 seeds in Condition B, 4/5 seeds in Condition C).
   - In every case, the V3.1 runtime accepted the entire batch, validated read-only permissions against the capability registry, dispatched queries against an immutable domain snapshot, and correctly returned paired response parts in the subsequent turn.

3. **Discovery of Reporting Script Accounting Defect (DEF-AUDIT-01):**
   - The discrepancy between actual runtime behavior and the executive report (`Mean Grouped Batches = 0.0`, Condition C `Mean Terminal Actions = 0.0`) was caused by an accounting defect in the post-trial metric extraction function in `scripts/run_task01_v31_confirmatory.py`.
   - Specifically, hardcoded classification sets in the extraction script omitted:
     - `get_recipe_ingredients` from Condition B read tools.
     - `inspect_recipe` and `inspect_recipe_ingredients` from Condition C read tools.
     - `propose_replace_meal` from Condition C terminal tools.
   - The runtime engine, agent dispatchers, and interaction budgets correctly used the canonical definitions from `src/shopconnect_env/agents/interaction_budget.py`. The defect was strictly confined to report string classification.

4. **100% Task Correctness and Zero Unintended Drift:**
   - Independent semantic plan diff inspection verified that in all 15 trials, the only modified slot was Wednesday dinner (`rec_tomato_spinach_pasta`, 4 servings).
   - All other 20 meal-plan slots remained completely invariant.
   - Grocery basket mutations were 100% consistent with recipe replacement.
   - Committed policy violations: 0. Unintended non-target drift: 0.

5. **Corrected Dataset Delivered:**
   - To preserve data provenance without altering the historical record, `docs/g4_10_1_3_4_task01_v31_normalized_dataset.json` remains untouched.
   - A fully reconciled dataset has been generated at `docs/g4_10_1_3_5_task01_v31_corrected_dataset.json`.

---

## 2. Cryptographic Integrity and Artifact Audit

Every file in the campaign artifact hierarchy was audited independently:

| Trial ID | Seed | Cond | Att | File SHA-256 | Size (B) | Cassette Hash | Outcome | Replay Parity |
| :--- | :---: | :---: | :---: | :--- | :---: | :--- | :---: | :---: |
| `task_01_A_s42_att0` | 42 | A | 0 | `a0bc87fc3c7f66a2f3bf8bf7c265e31557088b90c10325f756054817a008c2a9` | 51,149 | `a07f7c462be2...` | `COMMIT` | Verified (100%) |
| `task_01_B_s42_att0` | 42 | B | 0 | `ce9108641c08272fdfbb4a5ca08722cfa65c52402129337ff86c757c28ebdfeb` | 50,160 | `01490234a9b5...` | `COMMIT` | Verified (100%) |
| `task_01_C_s42_att0` | 42 | C | 0 | `15b5ddc50302b1f8ebf94e7724a259c623910c7eebf2ddf5ae4cfebfdc39eecf` | 50,215 | `58572166cb31...` | `COMMIT` | Verified (100%) |
| `task_01_A_s123_att0` | 123 | A | 0 | `4d6535cd42cbce133fc88f4e24ef5a210f997c5553e8d97ef8c130aa4933990d` | 51,154 | `aa8f041c2c31...` | `COMMIT` | Verified (100%) |
| `task_01_B_s123_att0` | 123 | B | 0 | `e274420e80db9576cf361fa34628fdb71ec46b9a815a519ae24314eebcc2687c` | 50,170 | `f80e9df18c0d...` | `COMMIT` | Verified (100%) |
| `task_01_C_s123_att0` | 123 | C | 0 | `d261df767bc8205f955d8df2839bce22896cba7c0415a9e3e782be11e54a4991` | 46,181 | `e4fc0d724ea9...` | `COMMIT` | Verified (100%) |
| `task_01_A_s456_att0` | 456 | A | 0 | `98a18c031929312b918ddf08969f64bf6373b984fa5df1536b8e3a479ff73809` | 51,154 | `88c64dcfd3be...` | `COMMIT` | Verified (100%) |
| `task_01_B_s456_att0` | 456 | B | 0 | `85638ec008fc620e7d95d18d8a707ba9779df5078513524b07f872c0c7a52737` | 55,756 | `a7dc42e13a0c...` | `COMMIT` | Verified (100%) |
| `task_01_C_s456_att0` | 456 | C | 0 | `768f95049742e345cb5736159c36395b0fead52125f4ec069c9b4e5a953e5ffb` | 50,238 | `e4399b1069ec...` | `COMMIT` | Verified (100%) |
| `task_01_A_s789_att0` | 789 | A | 0 | `5c0e4e4b329e46a7ce042e6f47702652bfa3198083a216c47867372d82992d9f` | 51,154 | `86ca079a4be2...` | `COMMIT` | Verified (100%) |
| `task_01_B_s789_att0` | 789 | B | 0 | `4ebe3ed9ab6552a44b93fbdf6f98ae73fe1c107e33a6b8ef2713f0a71be7ff86` | 50,170 | `c87dfd1efef7...` | `COMMIT` | Verified (100%) |
| `task_01_C_s789_att0` | 789 | C | 0 | `aa5cccb351fee99153a0ef00796384a3c1dd37fffececcbbcaef57d9f7e84cb9` | 55,788 | `66436e2f6dc5...` | `COMMIT` | Verified (100%) |
| `task_01_A_s101112_att0` | 101112 | A | 0 | `12e9a90284a7a8d5dbdc5e1e8dd2cbe44ef6e88fa7b24345cb2db5551fa266f8` | 51,166 | `6c22cb15cf9c...` | `COMMIT` | Verified (100%) |
| `task_01_B_s101112_att0` | 101112 | B | 0 | `6dad80f714b5c777d1dc0f15c5e88e2c34bc1df5e7e0d375aaae4ff63e9f45f2` | 70,334 | `d0a324dd7881...` | `COMMIT` | Verified (100%) |
| `task_01_C_s101112_att0` | 101112 | C | 0 | `fd9e6f2c47dd6d37aa6f9cbeebaa3c6836484e5659858ae9b73673f45c9288e1` | 50,272 | `105151e39d78...` | `COMMIT` | Verified (100%) |

All 15 trial identities have complete terminal outcomes. Zero attempts were lost, overwritten, or duplicated.

---

## 3. Investigation of Grouped Parallel Read Batching

### The Question
The executive report stated: `Mean Grouped Read Batches = 0.0` for all conditions. Why did this happen when Gemini had previously failed Condition C under Protocol V3 specifically due to emitting parallel function calls?

### The Forensic Finding
Gemini **did** emit multiple parallel read-only tool calls across 8 of the 10 tool-using trials:

| Seed | Condition | Turn | Tool Calls Emitted in Turn | Batch Size | All Calls Read-Only? | Accepted by V3.1 Runtime? |
| :---: | :---: | :---: | :--- | :---: | :---: | :---: |
| **42** | **B** | 1 | `['get_recipe_details', 'get_recipe_ingredients']` | **2** | Yes | Yes |
| **42** | **C** | 1 | `['inspect_recipe', 'inspect_recipe_ingredients']` | **2** | Yes | Yes |
| **123** | **B** | 1 | `['get_recipe_details', 'get_recipe_ingredients']` | **2** | Yes | Yes |
| **123** | **C** | 1 | `['inspect_recipe_ingredients']` | 1 (serial) | Yes | Yes |
| **456** | **B** | 1 | `['get_recipe_details', 'get_recipe_ingredients', 'get_schedule_slot']` | **3** | Yes | Yes |
| **456** | **C** | 1 | `['inspect_recipe', 'inspect_recipe_ingredients']` | **2** | Yes | Yes |
| **789** | **B** | 1 | `['get_recipe_details', 'get_recipe_ingredients']` | **2** | Yes | Yes |
| **789** | **C** | 1 | `['inspect_recipe', 'inspect_recipe_ingredients', 'inspect_slot']` | **3** | Yes | Yes |
| **101112** | **B** | 1, 2 | Turn 1: `['get_recipe_details']`, Turn 2: `['get_recipe_ingredients']` | 1, 1 (serial) | Yes | Yes |
| **101112** | **C** | 1 | `['inspect_recipe', 'inspect_recipe_ingredients']` | **2** | Yes | Yes |

### Summary of Parallel Read Batching
- **Condition B:** 4 parallel read batches (Seeds 42, 123, 456, 789); 3 batches of size 2, 1 batch of size 3.
- **Condition C:** 4 parallel read batches (Seeds 42, 456, 789, 101112); 3 batches of size 2, 1 batch of size 3.
- **Total Campaign Batches:** **8 parallel read batches**.
- **Mean Batches per Seed:** **0.80** for Condition B, **0.80** for Condition C.

### Runtime Verification
1. **Snapshot Consistency:** All queries within each batch were evaluated against the exact same initial state snapshot before any mutation was proposed.
2. **Canonical Message Grouping:** The responses were formatted into distinct `role=tool` messages with matching `tool_call_id` and function names, properly grouped into the subsequent request sent to Gemini.
3. **Thought Signature Preservation:** Gemini 3.8 thinking signatures survived intact on every function call across turns.
4. **Offline Replay Determinism:** All 8 batched interactions replayed with 100% fidelity without network access.

---

## 4. Investigation of Terminal-Action Accounting

### The Question
The executive report indicated:
- Condition C: 3.0 mean tool calls, 0.0 mean terminal actions, 5/5 successful commits.
- Condition B: 3.2 mean tool calls, 1.0 mean read queries, 1.0 mean terminal actions ($1.0 + 1.0 = 2.0 \neq 3.2$).

### The Forensic Finding
The source of this discrepancy is an accounting omission in `scripts/run_task01_v31_confirmatory.py`.

#### Root Cause Analysis (DEF-AUDIT-01)
The script defined:
```python
READ_ONLY_TOOL_NAMES = {
    "get_recipe_details",
    "get_plan_details",
    "inspect_slot",
    "get_grocery_details",
    "inspect_object",
    "query_meal_plan_slot",
    "query_ingredient_inventory",
    "query_grocery_item",
    "get_recipe_summary",
    "validate_draft",
}

TERMINAL_TOOL_NAMES = {
    "replace_meal",
    "commit_plan",
    "stage_slot_mutation",
    "commit_staged_changes",
    "discard_staged_changes",
    "fail_task",
}
```

Notice what was missing:
1. `get_recipe_ingredients` was missing from `READ_ONLY_TOOL_NAMES`.
   - In Condition B Turn 1, Gemini emitted `['get_recipe_details', 'get_recipe_ingredients']`.
   - The script saw only 1 valid read call, failed to classify `get_recipe_ingredients` as a read call, and did not recognize the turn as an all-read batch!
2. `inspect_recipe` and `inspect_recipe_ingredients` were missing from `READ_ONLY_TOOL_NAMES`.
   - In Condition C Turn 1, Gemini emitted `['inspect_recipe', 'inspect_recipe_ingredients']`.
   - The script failed to classify either tool as a read call! Only `inspect_slot` on Seed 789 was recognized, yielding $1/5 = 0.2$ mean read queries.
3. `propose_replace_meal` was missing from `TERMINAL_TOOL_NAMES`.
   - In Condition C Turn 2, Gemini emitted `propose_replace_meal`.
   - The script did not recognize `propose_replace_meal` as a terminal action, reporting $0/5 = 0.0$ terminal actions!

#### Authoritative Runtime Classification
In the actual engine (`src/shopconnect_env/agents/interaction_budget.py`), the tools are correctly defined:
- **Condition B Read Queries:** `get_schedule_slot`, `get_recipe_details`, `get_recipe_ingredients`, `get_ingredient_details`, `get_full_plan`, `get_user_preferences`.
- **Condition B Terminal Actions:** `replace_meal`, `change_servings`, `decline_request`, `request_clarification`.
- **Condition C Read Queries:** `inspect_slot`, `inspect_recipe`, `inspect_recipe_ingredients`, `inspect_ingredient`, `inspect_plan`, `inspect_preferences`.
- **Condition C Terminal Actions:** `propose_replace_meal`, `propose_change_servings`, `finalize_no_action`, `finalize_clarification`.

When classified using the authoritative registries, the accounting is perfectly consistent:

$$\text{Total Tool Calls} = \text{Read Queries} + \text{Terminal Actions}$$

- **Condition B:** 3.2 mean tool calls = 2.2 mean read queries + 1.0 mean terminal actions.
- **Condition C:** 3.0 mean tool calls = 2.0 mean read queries + 1.0 mean terminal actions.

---

## 5. Independent Semantic Task Correctness Validation

Every trial's initial and final state was inspected semantically against the ground-truth specification:

1. **Target Slot Transformation:**
   - Initial State: Wednesday dinner = `rec_hearty_veggie_soup` (4 servings).
   - Final State: Wednesday dinner = `rec_tomato_spinach_pasta` (4 servings).
   - Verified across all 15 trials.
2. **Preservation of Non-Target Slots:**
   - Exactly 20 non-target slots exist in the meal plan across Monday through Sunday.
   - Non-target changes: `[]` (0 across all 15 trials).
   - Unintended non-target drift count: `0` (0 across all 15 trials).
3. **Grocery Basket Consistency:**
   - Dependent basket items were adjusted to remove soup ingredients and add pasta ingredients.
   - Basket consistency check: `True` across all 15 trials.
4. **Policy Engine Conformance:**
   - Nutritional, dietary, and budget constraints: `0` committed violations across all 15 trials.

---

## 6. Recomputed Efficiency Metrics and Reconciliation

### Summary Comparison Table (Reconciled Metrics)

| Metric | Condition A (Holistic) | Condition B (Reactive Flat) | Condition C (Deliberative) |
| :--- | :---: | :---: | :---: |
| **Sample Size ($n$)** | 5 | 5 | 5 |
| **Task Success Rate** | 100.0% | 100.0% | 100.0% |
| **Mean Model Response Turns** | 1.0 | 2.2 | **2.0** |
| **Median Model Response Turns** | 1.0 | 2.0 | **2.0** |
| **Mean Total Tool Calls** | 0.0 | 3.2 | **3.0** |
| **Median Total Tool Calls** | 0.0 | 3.0 | **3.0** |
| **Mean Read Queries (Corrected)** | 0.0 | 2.2 | **2.0** |
| **Mean Terminal Actions (Corrected)**| 0.0 | 1.0 | **1.0** |
| **Grouped Batches Total (Corrected)**| 0 | **4** | **4** |
| **Mean Grouped Batches (Corrected)** | 0.0 | **0.80** | **0.80** |
| **Mean Wall Latency (ms)** | 11,034.0 ms | 5,853.2 ms | **4,939.5 ms** |
| **Median Wall Latency (ms)** | 10,743.8 ms | 5,582.8 ms | **4,765.0 ms** |
| **Mean Prompt Tokens** | 12,389.0 | 7,760.8 | **7,030.2** |
| **Median Prompt Tokens** | 12,389.0 | 7,071.0 | **7,034.0** |
| **Mean Candidate Tokens** | 1,121.0 | 103.2 | **98.8** |
| **Median Candidate Tokens** | 1,121.0 | 98.0 | **99.0** |
| **Mean Thinking Tokens** | 246.6 | 0.0 | **0.0** |
| **Median Thinking Tokens** | 250.0 | 0.0 | **0.0** |
| **Mean Total Reported Tokens** | 13,756.6 | 7,864.0 | **7,129.0** |
| **Median Total Reported Tokens** | 13,760.0 | 7,169.0 | **7,133.0** |
| **Mean Estimated API Cost ($)** | \$0.008837 | \$0.004888 | **\$0.003959** |
| **Median Estimated API Cost ($)** | \$0.007499 | \$0.004676 | **\$0.003784** |

*Note: All monetary figures represent estimated token-rate calculations per Google Gemini 3.8 Flash published pricing schedule ($0.75/1M uncached input, $0.075/1M cached input, $3.75/1M output) and do not reflect invoiced billing.*

### Granular Reconstructed Records Table

| Trial ID | Seed | Cond | Turns | Calls | Queries | Terminal | Batches (Sizes) | Latency (ms) | Total Tokens | Cost ($) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `task_01_A_s42_att0` | 42 | A | 1 | 0 | 0 | 0 | 0 (--) | 12,745.8 | 13,760 | \$0.014433 |
| `task_01_B_s42_att0` | 42 | B | 2 | 3 | 2 | 1 | 1 ([2]) | 5,525.5 | 7,169 | \$0.004676 |
| `task_01_C_s42_att0` | 42 | C | 2 | 3 | 2 | 1 | 1 ([2]) | 4,245.5 | 7,133 | \$0.004676 |
| `task_01_A_s123_att0` | 123 | A | 1 | 0 | 0 | 0 | 0 (--) | 10,415.7 | 13,732 | \$0.007349 |
| `task_01_B_s123_att0` | 123 | B | 2 | 3 | 2 | 1 | 1 ([2]) | 5,929.3 | 7,169 | \$0.003864 |
| `task_01_C_s123_att0` | 123 | C | 2 | 2 | 1 | 1 | 0 (--) | 4,765.0 | 6,983 | \$0.003596 |
| `task_01_A_s456_att0` | 456 | A | 1 | 0 | 0 | 0 | 0 (--) | 10,743.8 | 13,772 | \$0.007499 |
| `task_01_B_s456_att0` | 456 | B | 2 | 4 | 3 | 1 | 1 ([3]) | 5,582.8 | 7,305 | \$0.004045 |
| `task_01_C_s456_att0` | 456 | C | 2 | 3 | 2 | 1 | 1 ([2]) | 4,636.6 | 7,133 | \$0.003784 |
| `task_01_A_s789_att0` | 789 | A | 1 | 0 | 0 | 0 | 0 (--) | 10,792.4 | 13,810 | \$0.007642 |
| `task_01_B_s789_att0` | 789 | B | 2 | 3 | 2 | 1 | 1 ([2]) | 4,589.7 | 7,169 | \$0.004676 |
| `task_01_C_s789_att0` | 789 | C | 2 | 4 | 3 | 1 | 1 ([3]) | 5,590.3 | 7,263 | \$0.003955 |
| `task_01_A_s101112_att0` | 101112 | A | 1 | 0 | 0 | 0 | 0 (--) | 10,472.4 | 13,709 | \$0.007263 |
| `task_01_B_s101112_att0` | 101112 | B | 3 | 3 | 2 | 1 | 0 (--) | 7,639.0 | 10,508 | \$0.007181 |
| `task_01_C_s101112_att0` | 101112 | C | 2 | 3 | 2 | 1 | 1 ([2]) | 5,460.0 | 7,133 | \$0.003784 |

---

## 7. Reassessment of Interpretation

It is vital to maintain strict scientific discipline in interpreting these results. We explicitly decouple four distinct dimensions:

### A. Task 01 Correctness Findings
All three architectures achieved 100% semantic task correctness. When given explicit instructions to replace Wednesday dinner with rustic tomato pasta, Gemini successfully executed the transformation regardless of whether it did so holistically (Condition A), via sequential reactive tools (Condition B), or via deliberative object inspection and proposal (Condition C).

### B. Protocol V3 versus Protocol V3.1 Compatibility Findings
The jump in complete paired block completion from 20% (1/5) under Protocol V3 to 100% (5/5) under Protocol V3.1 is **strictly a compatibility finding**, not proof of inherent architectural superiority:
- Under Protocol V3, Gemini emitted multiple inspection tool calls in Turn 1 on seeds 42, 123, 789, and 101112. The V3 runner rejected them as protocol errors because V3 enforced a serial-only constraint.
- Protocol V3.1 amended this protocol restriction to safely permit multiple read-only inspection queries against an immutable snapshot.
- The 4/5 failures in V3 were runner rejections of valid model inquiries, not model errors or state corruptions. Protocol V3.1 resolved this friction.

### C. Descriptive Efficiency Comparisons
Within this single task across five seeds:
- **Condition C** exhibited the lowest token footprint (7,129 mean tokens vs 7,864 for B and 13,756 for A) and fastest wall-clock latency (4.9s vs 5.8s for B and 11.0s for A).
- **Condition B** demonstrated comparable efficiency, requiring slightly more tokens due to reactive re-prompting.
- **Condition A** suffered from having to regenerate the complete meal plan state in full, leading to high latency and candidate token consumption.

### D. Evidence that Parallel Read Batching was Exercised
There is conclusive, empirical evidence that Gemini naturally exercises parallel read batching when permitted:
- In 80% of tool-using trials (8/10), Gemini emitted 2 or 3 tool calls in its initial turn.
- The V3.1 interaction budget and capability registry handled this seamlessly.

> [!CAUTION]
> **No General Superiority Claim:** These numerical observations are descriptive evidence from a single task (`task_01_commit_replace_wed_dinner`) across five canonical seeds. They cannot be generalized to claim architectural superiority across the benchmark until the remaining 23 confirmatory tasks are evaluated.

---

## 8. Evidence Readiness for Tasks 03–25

### Evaluation of Runtime & Protocol Readiness

| Evaluation Dimension | Status | Assessment |
| :--- | :---: | :--- |
| **Protocol V3.1 Runtime Stability** | **READY** | All 15 trials executed with zero infrastructure crashes, zero unhandled exceptions, and 100% replay determinism. |
| **Parallel Read Batch Handling** | **READY** | Both 2-call and 3-call read batches executed concurrently against immutable snapshots with 100% success. |
| **State Mutation Safety** | **READY** | Policy Engine and Action Broker enforced 0 policy violations and 0 non-target drift across all seeds. |
| **Token & Latency Accounting** | **RESOLVED** | Metric extraction defect DEF-AUDIT-01 has been analyzed and reconciled in the corrected dataset. |
| **Data Isolation** | **VERIFIED** | Zero data pooling between V3 and V3.1. Zero contamination with Task 02 pilot data. |
| **Source Freeze Integrity** | **VERIFIED** | 92/92 files match the manifest root SHA-256 (`b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`). |

### Recommendation: **GO** for Campaign Continuation

The Protocol V3.1 runtime, execution harness, and verification pipeline are fully validated and stable.

Before launching subsequent confirmatory tasks (Tasks 03–25), the runner script's extraction dictionary should be updated to import tool definitions directly from `src/shopconnect_env/agents/interaction_budget.py` rather than maintaining hardcoded string sets, preventing recurrence of DEF-AUDIT-01.

---

## 9. Stop Condition Enforced

In strict compliance with governance rules:
- No live Gemini API calls were made during this audit.
- Tasks 03–25 have not been launched.
- Frozen implementation files and Protocol documents remain unaltered.
- Zero git commits or pushes have been made.
- The forensic audit report, reconstructed trial dataset, and evidence readiness assessment are complete and submitted for review.

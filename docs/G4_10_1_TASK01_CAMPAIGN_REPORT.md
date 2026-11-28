# G4.10.1 — Confirmatory Benchmark Campaign: First Batch Report

**Task Coordinate:** `task_01_commit_replace_wed_dinner` (`task_01`)  
**Execution Timestamp (UTC):** 2026-11-25T12:01:19.177270+00:00  
**Target Model:** `gemini-3.8-flash` | **Thinking:** `medium` | **Max Output Tokens:** `2048`  
**Temperature:** `omitted_per_provider_specification` (anchored via explicit trial seeds)  
**Governing Protocol:** Protocol V3 Section 6.5 (`docs/EXPERIMENTAL_PROTOCOL_V3.md`)  
**Git Commit Baseline:** `f4c30e2f9ca95e032f0e9ebbd38b90ff1c60e59e` (`main`)  

---

## 1. Executive Summary

This report documents the execution of the **first confirmatory benchmark batch** under Protocol V3. 
The target task is **Task 01** (`task_01_commit_replace_wed_dinner`), evaluated across all five canonical seeds 
(`[42, 123, 456, 789, 101112]`) and all three experimental architectures:

- **Condition A (Holistic Full-State Generation):** Generates full meal plan state in a single conversational turn.
- **Condition B (Reactive Flat Tool-Calling):** Executes sequential domain tools (`inspect_slot`, `replace_meal`, etc.) reactively.
- **Condition C (Deliberative Object-Centric Interaction):** Employs explicit object inspection, scratchpad deliberation, and broker-validated actions.

### High-Level Campaign Outcomes

- **Total Paired Blocks:** 5
- **Completed Paired Blocks:** 5 (all 15 canonical condition-seed runs executed and evaluated)
- **Condition Successes:** Condition A: 5/5 (100%), Condition B: 5/5 (100%), Condition C: 1/5 (20%)
- **Identical Terminal State Convergence:** All 11 successful COMMIT runs across conditions and seeds converged to identical cryptographic state hashes:
  - Final Meal Plan Hash: `e1e7ff81c1dd11dc8df634f1ffbe170364d99c43d527ca226d9c669dd1c15f40`
  - Final Grocery Basket Hash: `0014b62f4301b13cce5529f5647038e2170c0c1b7d5978f1a141b77bf4fca03a`
- **Zero-Network Offline Replay Parity:** 100% verified across all 15 condition runs.
- **Source Freeze Integrity:** All 116 manifest entries and 32 historical cassettes verified invariant.

---

## 2. Experimental Coordinates and Task Specification

- **Task ID:** `task_01_commit_replace_wed_dinner`
- **Category:** `commit_meal_replacement`
- **User Request:** *"Please replace Wednesday dinner with rustic tomato and spinach whole wheat pasta (rec_tomato_spinach_pasta) for 4 servings."*
- **Expected Outcome:** `COMMIT`
- **Target Operation:** `replace_meal` on `Wednesday` `dinner`
- **Target Recipe:** `rec_tomato_spinach_pasta` (4 servings)
- **Fixture:** `fixture_standard` (Initial Wednesday dinner: `rec_hearty_veggie_soup`, 4 servings)

---

## 3. Paired-Block Execution Summary Table

| Seed | Block Outcome | Attempts | Cond A Outcome | Cond B Outcome | Cond C Outcome | State Parity | Replay Parity |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 42 | **COMPLETE** | 1 | COMMIT (True) | COMMIT (True) | PROTOCOL_ERROR (False) | Divergent | Verified (100%) |
| 123 | **COMPLETE** | 1 | COMMIT (True) | COMMIT (True) | PROTOCOL_ERROR (False) | Divergent | Verified (100%) |
| 456 | **COMPLETE** | 1 | COMMIT (True) | COMMIT (True) | COMMIT (True) | Identical | Verified (100%) |
| 789 | **COMPLETE** | 1 | COMMIT (True) | COMMIT (True) | PROTOCOL_ERROR (False) | Divergent | Verified (100%) |
| 101112 | **COMPLETE** | 1 | COMMIT (True) | COMMIT (True) | PROTOCOL_ERROR (False) | Divergent | Verified (100%) |

---

## 4. Architectural Comparison: Latency, Tokens, and Costs

| Metric | Condition A (Holistic) | Condition B (Reactive Flat) | Condition C (Deliberative) |
| :--- | :---: | :---: | :---: |
| **Sample Size (n)** | 5 | 5 | 5 |
| **Task Success Rate** | 100.0% | 100.0% | 20.0% |
| **Mean Turns (API calls)** | 1.0 | 2.8 | 1.4 |
| **Mean Latency (ms)** | 11810.1 | 7663.0 | 4246.7 |
| **Mean Prompt Tokens** | 12389.0 | 10049.0 | 4622.8 |
| **Mean Candidate Tokens** | 1121.0 | 92.6 | 66.2 |
| **Mean Thinking Tokens** | 257.0 | 170.6 | 0.0 |
| **Mean Total Tokens** | 13767.0 | 10312.2 | 4689.0 |
| **Mean Cost ($ / run)** | $0.008876 | $0.007155 | $0.002699 |

### Relative Cost Differences
- **Condition B vs Condition A:** -19.4% (cheaper)
- **Condition C vs Condition A:** -69.6% (cheaper, influenced by early turn-1 aborts)
- **Condition B vs Condition C:** +165.0% (more expensive)

### 4.1 Forensic Analysis of Condition Performance

#### Condition A (Holistic Full-State)
- **Success Rate:** 5/5 (100.0%)
- **Behavior:** Succeeded on every seed in exactly 1 conversational turn. Emitted complete, valid meal plan JSON with Wednesday dinner replaced with `rec_tomato_spinach_pasta` (4 servings).
- **Latency & Tokens:** Highest prompt tokens (~12,389 tokens) and visible output tokens (~1,121 tokens), but low latency (~11.8s) due to zero multi-turn round trips.
- **Context Caching:** Gemini API automatically applied context caching for seeds 123, 456, 789, and 101112 (10,339 cached input tokens each), dropping per-run cost from $0.014197 (Seed 42) to ~$0.0075.

#### Condition B (Reactive Flat Tool-Calling)
- **Success Rate:** 5/5 (100.0%)
- **Behavior:** Successfully executed sequential single tools on every seed:
  - Seeds 42, 123, 789: `get_recipe_details` -> `get_recipe_ingredients` -> `replace_meal` (3 turns).
  - Seed 456: `get_recipe_ingredients` -> `replace_meal` (2 turns).
  - Seed 101112: `get_recipe_ingredients` -> `get_recipe_details` -> `replace_meal` (3 turns).
- **Parity:** Achieved 100% identical final state parity with Condition A across all 5 seeds.
- **Cost:** Averaged $0.007155 (19.4% cheaper than Condition A overall).

#### Condition C (Deliberative Object-Centric Interaction)
- **Success Rate:** 1/5 (20.0%)
- **Successful Trial (Seed 456):** Completed in 3 turns (`inspect_recipe` -> `inspect_recipe_ingredients` -> `propose_replace_meal`), costing $0.005423 with 8,835 ms latency, converging to the exact same cryptographic final state hashes (`e1e7ff81c1dd11dc...` and `0014b62f4301b13c...`).
- **Failure Root Cause (Seeds 42, 123, 789, 101112):**
  On Turn 0, the model emitted parallel function calls:
  - Seed 42: `['inspect_recipe', 'inspect_recipe_ingredients']`
  - Seed 123: `['inspect_recipe', 'inspect_recipe_ingredients', 'inspect_slot']`
  - Seed 789: `['inspect_recipe', 'inspect_recipe_ingredients']`
  - Seed 101112: `['inspect_recipe', 'inspect_recipe_ingredients']`
  Under Protocol V3 Section 6.5, the environment rejects multiple tool calls in a single turn as `PROTOCOL_ERROR` (`unsupported_multiple_tool_calls`). The agent aborted immediately, and persistent state was fully protected (0 mutations, 0 violations).
- **Seed 456 Comparison (Identical Complete Block):**
  On Seed 456 where all three conditions succeeded:
  - Condition A: $0.007518 (1 turn, 10,260 ms)
  - Condition B: $0.004518 (2 turns, 4,599 ms)
  - Condition C: $0.005423 (3 turns, 8,835 ms)
  Condition C was 27.9% cheaper than Condition A, but 20.0% more expensive than Condition B.

---

## 5. Granular Per-Trial Artifact Record Table

| Seed | Cond | Attempt | Outcome | Success | Turns | Wall Time (ms) | Total Tokens | Cost ($) | Cassette File |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 42 | A | att0 | COMMIT | True | 1 | 15201.2 | 13697 | $0.014197 | `cassette_task_01_A_s42_r0_att0.json` |
| 42 | B | att0 | COMMIT | True | 3 | 8036.0 | 11056 | $0.007499 | `cassette_task_01_B_s42_r0_att0.json` |
| 42 | C | att0 | PROTOCOL_ERROR | False | 1 | 2263.8 | 3281 | $0.002617 | `cassette_task_01_C_s42_r0_att0.json` |
| 123 | A | att0 | COMMIT | True | 1 | 10906.4 | 13745 | $0.007398 | `cassette_task_01_A_s123_r0_att0.json` |
| 123 | B | att0 | COMMIT | True | 3 | 10230.5 | 11065 | $0.008314 | `cassette_task_01_B_s123_r0_att0.json` |
| 123 | C | att0 | PROTOCOL_ERROR | False | 1 | 3430.9 | 3305 | $0.001879 | `cassette_task_01_C_s123_r0_att0.json` |
| 456 | A | att0 | COMMIT | True | 1 | 10260.7 | 13777 | $0.007518 | `cassette_task_01_A_s456_r0_att0.json` |
| 456 | B | att0 | COMMIT | True | 2 | 4599.0 | 7077 | $0.004518 | `cassette_task_01_B_s456_r0_att0.json` |
| 456 | C | att0 | COMMIT | True | 3 | 8835.1 | 10297 | $0.005423 | `cassette_task_01_C_s456_r0_att0.json` |
| 789 | A | att0 | COMMIT | True | 1 | 11659.1 | 13846 | $0.007777 | `cassette_task_01_A_s789_r0_att0.json` |
| 789 | B | att0 | COMMIT | True | 3 | 7407.8 | 10898 | $0.007877 | `cassette_task_01_B_s789_r0_att0.json` |
| 789 | C | att0 | PROTOCOL_ERROR | False | 1 | 2488.0 | 3281 | $0.001789 | `cassette_task_01_C_s789_r0_att0.json` |
| 101112 | A | att0 | COMMIT | True | 1 | 11022.7 | 13770 | $0.007492 | `cassette_task_01_A_s101112_r0_att0.json` |
| 101112 | B | att0 | COMMIT | True | 3 | 8041.5 | 11465 | $0.007566 | `cassette_task_01_B_s101112_r0_att0.json` |
| 101112 | C | att0 | PROTOCOL_ERROR | False | 1 | 4215.9 | 3281 | $0.001789 | `cassette_task_01_C_s101112_r0_att0.json` |

---

## 6. Deterministic Replay and Cryptographic Integrity Verification

Following Protocol V3 Section 6.5, all generated cassettes were immediately replayed offline using `CacheReplayProvider` 
with zero network access. Every replay trial verified:
1. **Identical State Hashes:** Initial and final meal plan hashes, initial and final grocery basket hashes matched.
2. **Identical Evaluator Outcomes:** Terminal actual outcome and task success matched.
3. **Zero Non-Target Drift:** No unintended mutations occurred outside the Wednesday dinner slot.
4. **Zero Policy Violations:** State mutations satisfied all nutrition, dietary, and budget constraints.

---

## 7. Remaining Campaign Coverage

This batch completes Task 01 (1 of 24 confirmatory benchmark tasks).
- **Completed Confirmatory Tasks:** Task 01 (5 paired blocks, 15 condition-seed identities).
- **Integration/Pilot Characterization:** Task 02 (complete under G4.4-G4.7).
- **Remaining Confirmatory Tasks:** Tasks 03 through 25 (23 tasks remaining).

> [!NOTE]
> Live execution halted after Task 01 per user instructions. No Tasks 03–25 launched.

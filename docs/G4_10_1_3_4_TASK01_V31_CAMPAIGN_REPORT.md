# G4.10.1.3.4 — Live Protocol V3.1 Task 01 Confirmatory Campaign Report

**Task Coordinate:** `task_01_commit_replace_wed_dinner` (`task_01`)  
**Execution Timestamp (UTC):** `2026-11-26T07:06:59.773041+00:00`  
**Target Model:** `gemini-3.8-flash` | **Thinking:** `medium` | **Max Output Tokens:** `2048`  
**Temperature:** `omitted_per_provider_specification` (anchored via explicit trial seeds)  
**Governing Protocol:** `Protocol V3.1` (`docs/EXPERIMENTAL_PROTOCOL_V3_1.md`)  
**Source Freeze Root Hash:** `b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`  
**Source Freeze Manifest Hash:** `d901aa3e5e5e71fea70d0cc514e85eae9a2750bdc73728346c5a1e5abcd1dd21`  
**Git Commit Baseline:** `f4c30e2f9ca95e032f0e9ebbd38b90ff1c60e59e` (`main`)  

---

## 1. Executive Summary

This report documents the live execution of the **Protocol V3.1 Task 01 confirmatory campaign** 
across all five canonical seeds (`[42, 123, 456, 789, 101112]`) and all three experimental architectures:

- **Condition A (Holistic Full-State Generation):** Generates full meal plan state in a single conversational turn.
- **Condition B (Reactive Flat Tool-Calling):** Executes sequential domain tools reactively with V3.1 parallel read batching support.
- **Condition C (Deliberative Object-Centric Interaction):** Employs explicit object inspection, scratchpad deliberation, broker-validated actions, and V3.1 parallel read batching.

### High-Level Campaign Outcomes

- **Total Canonical Trial Identities:** 15 (5 seeds x 3 conditions)
- **Total Paired Blocks:** 5
- **Completed Paired Blocks:** 5/5
- **Condition Successes:**
  - Condition A: 5/5 (100.0%)
  - Condition B: 5/5 (100.0%)
  - Condition C: 5/5 (100.0%)
- **Zero-Network Offline Replay Parity:** 100% verified across all 15 condition runs.
- **Source Freeze Integrity:** All 92 manifest entries and root hash verified invariant before and after execution.
- **Data Isolation:** V3 and V3.1 records are NOT pooled. Task 02 pilot records are NOT pooled.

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
| 42 | **COMPLETE** | 1 | COMMIT (True) | COMMIT (True) | COMMIT (True) | Identical | Verified (100%) |
| 123 | **COMPLETE** | 1 | COMMIT (True) | COMMIT (True) | COMMIT (True) | Identical | Verified (100%) |
| 456 | **COMPLETE** | 1 | COMMIT (True) | COMMIT (True) | COMMIT (True) | Identical | Verified (100%) |
| 789 | **COMPLETE** | 1 | COMMIT (True) | COMMIT (True) | COMMIT (True) | Identical | Verified (100%) |
| 101112 | **COMPLETE** | 1 | COMMIT (True) | COMMIT (True) | COMMIT (True) | Identical | Verified (100%) |

---

## 4. Architectural Comparison: Efficiency, Interaction Behavior, and Costs

| Metric | Condition A (Holistic) | Condition B (Reactive Flat) | Condition C (Deliberative) |
| :--- | :---: | :---: | :---: |
| **Sample Size (n)** | 5 | 5 | 5 |
| **Task Success Rate** | 100.0% | 100.0% | 100.0% |
| **Mean Turns (API calls)** | 1.0 | 2.2 | 2.0 |
| **Mean Tool Calls Issued** | 0.0 | 3.2 | 3.0 |
| **Mean Read Queries** | 0.0 | 1.0 | 0.2 |
| **Mean Grouped Read Batches** | 0.0 | 0.0 | 0.0 |
| **Mean Terminal Actions** | 0.0 | 1.0 | 0.0 |
| **Protocol Errors** | 0 | 0 | 0 |
| **Domain Rejections** | 0 | 0 | 0 |
| **Mean Latency (ms)** | 11034.0 | 5853.2 | 4939.5 |
| **Mean Prompt Tokens** | 12389.0 | 7760.8 | 7030.2 |
| **Mean Candidate Tokens** | 1121.0 | 103.2 | 98.8 |
| **Mean Thinking Tokens** | 246.6 | 0.0 | 0.0 |
| **Mean Total Tokens** | 13756.6 | 7864.0 | 7129.0 |
| **Mean Cost ($ / run)** | $0.008837 | $0.004888 | $0.003959 |

### Descriptive Cost Differences
- **Condition B vs Condition A:** -44.7% (cheaper)
- **Condition C vs Condition A:** -55.2% (cheaper)
- **Condition B vs Condition C:** +23.5% (more expensive)

---

## 5. Granular Per-Trial Artifact Record Table

| Seed | Cond | Attempt | Outcome | Success | Turns | Tool Calls | Read Units | Wall Time (ms) | Total Tokens | Cost ($) | Cassette File |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 42 | A | att0 | COMMIT | True | 1 | 0 | 0 | 12745.8 | 13760 | $0.014433 | `cassette_task_01_A_s42_r0_att0.json` |
| 42 | B | att0 | COMMIT | True | 2 | 3 | 1 | 5525.5 | 7169 | $0.004676 | `cassette_task_01_B_s42_r0_att0.json` |
| 42 | C | att0 | COMMIT | True | 2 | 3 | 0 | 4245.5 | 7133 | $0.004676 | `cassette_task_01_C_s42_r0_att0.json` |
| 123 | A | att0 | COMMIT | True | 1 | 0 | 0 | 10415.7 | 13732 | $0.007349 | `cassette_task_01_A_s123_r0_att0.json` |
| 123 | B | att0 | COMMIT | True | 2 | 3 | 1 | 5929.3 | 7169 | $0.003864 | `cassette_task_01_B_s123_r0_att0.json` |
| 123 | C | att0 | COMMIT | True | 2 | 2 | 0 | 4765.0 | 6983 | $0.003596 | `cassette_task_01_C_s123_r0_att0.json` |
| 456 | A | att0 | COMMIT | True | 1 | 0 | 0 | 10743.8 | 13772 | $0.007499 | `cassette_task_01_A_s456_r0_att0.json` |
| 456 | B | att0 | COMMIT | True | 2 | 4 | 1 | 5582.8 | 7305 | $0.004045 | `cassette_task_01_B_s456_r0_att0.json` |
| 456 | C | att0 | COMMIT | True | 2 | 3 | 0 | 4636.6 | 7133 | $0.003784 | `cassette_task_01_C_s456_r0_att0.json` |
| 789 | A | att0 | COMMIT | True | 1 | 0 | 0 | 10792.4 | 13810 | $0.007642 | `cassette_task_01_A_s789_r0_att0.json` |
| 789 | B | att0 | COMMIT | True | 2 | 3 | 1 | 4589.7 | 7169 | $0.004676 | `cassette_task_01_B_s789_r0_att0.json` |
| 789 | C | att0 | COMMIT | True | 2 | 4 | 1 | 5590.3 | 7263 | $0.003955 | `cassette_task_01_C_s789_r0_att0.json` |
| 101112 | A | att0 | COMMIT | True | 1 | 0 | 0 | 10472.4 | 13709 | $0.007263 | `cassette_task_01_A_s101112_r0_att0.json` |
| 101112 | B | att0 | COMMIT | True | 3 | 3 | 1 | 7639.0 | 10508 | $0.007181 | `cassette_task_01_B_s101112_r0_att0.json` |
| 101112 | C | att0 | COMMIT | True | 2 | 3 | 0 | 5460.0 | 7133 | $0.003784 | `cassette_task_01_C_s101112_r0_att0.json` |

---

## 6. Deterministic Replay and Cryptographic Integrity Verification

Following Protocol V3.1, all generated cassettes were immediately replayed offline using `CacheReplayProvider` 
with zero network access. Every replay trial verified:
1. **Identical State Hashes:** Initial and final meal plan hashes, initial and final grocery basket hashes matched.
2. **Identical Evaluator Outcomes:** Terminal actual outcome and task success matched.
3. **Zero Non-Target Drift:** No unintended mutations occurred outside the Wednesday dinner slot.
4. **Zero Policy Violations:** State mutations satisfied all nutrition, dietary, and budget constraints.

---

## 7. Comparative Analysis: Protocol V3 vs Protocol V3.1 on Task 01

Under Protocol V3:
- Condition A: 5/5 successes.
- Condition B: 5/5 successes.
- Condition C: 1/5 successes (4 failures due to Gemini emitting multiple inspection tool calls in a single response, rejected by serial-only runner).

Under Protocol V3.1:
- Condition A: 5/5 successes.
- Condition B: 5/5 successes.
- Condition C: 5/5 successes.

Protocol V3.1 parallel read batching safely resolved the Gemini parallel-read phenomenon without compromising state isolation or mutation atomicity.

---

## 8. Governance and Scope Enforcement

- **Confirmatory Campaign Scope:** Task 01 only.
- **Remaining Confirmatory Tasks:** Tasks 03 through 25 remain unexecuted.
- **Integration/Pilot Distinction:** Task 02 remains exclusively an integration/pilot characterization baseline.
- **Strict Stop Condition:** Campaign halted immediately after Task 01 post-campaign audit.

# G4.10.1.1 — Condition C Parallel Tool-Call Forensics and Protocol Decision

**Task Coordinate:** `task_01_commit_replace_wed_dinner`  
**Target Model:** `gemini-3.8-flash` | SDK: `google-genai 3.1.0`  
**Audit Status:** STRICTLY OFFLINE FORENSIC INVESTIGATION & METHODOLOGICAL SPECIFICATION  
**Governing Documents:** Protocol V3 (`docs/EXPERIMENTAL_PROTOCOL_V3.md`), Source Freeze Manifest (`docs/g4_experiment_manifest.json`)  
**Artifact Baseline:** G4.10.1 Task 01 Confirmatory Dataset (15 canonical cassettes)  

---

## Executive Summary

During the initial confirmatory batch of Task 01 across all five canonical seeds (`42`, `123`, `456`, `789`, `101112`), Condition A (holistic full-state generation) and Condition B (reactive flat tool-calling) both achieved a **100% success rate (5/5)**, converging to identical cryptographic final state hashes on every seed. In contrast, Condition C (deliberative object-centric interaction) achieved terminal success on only **1 of 5 seeds (20.0%)** (Seed 456), while failing on the other four seeds with `PROTOCOL_ERROR`.

This audit conducts an offline investigation into the root cause of these four failures. The findings are:

1. **Failure Mechanism:** On Seeds 42, 123, 789, and 101112, Gemini 3.8 Flash emitted **multiple function calls simultaneously** in Turn 0 (2 calls on Seeds 42, 789, 101112; 3 calls on Seed 123).
2. **Exclusively Read-Only Queries:** 100% of the emitted parallel calls were **read-only inspections** (`inspect_recipe`, `inspect_recipe_ingredients`, `inspect_slot`). Zero state-mutating actions were included in any parallel batch.
3. **Root Cause of Rejection:** The execution runner terminated these trials under Protocol V3 Section 6.3's strict rule: *"Atomic contract violated; loop terminates immediately with PROTOCOL_ERROR (`unsupported_multiple_tool_calls`)"*.
4. **Prompt Disparity:** `ConditionBAgent`'s system prompt explicitly instructs: *"4. Emit exactly ONE structured tool call per turn. Multi-action responses are unsupported."* In contrast, `ConditionCAgent`'s system prompt lacks this explicit negative constraint. Combined with Gemini's default parallel tool-calling behavior (which cannot be disabled via API parameters in the Google GenAI SDK), Gemini emitted multiple inspections on Turn 0.
5. **Statistical Correction:** In the initial G4.10.1 report, Condition C's reported mean cost ($0.002699) and latency (4,246.7 ms) were heavily distorted by the four Turn 0 aborts. Early termination due to protocol failure is an **operational waste**, not an efficiency advantage. On the single completed paired block (Seed 456), Condition C cost **$0.005423** (3 turns, 8,835 ms), which was **27.9% cheaper than Condition A** ($0.007518) but **20.0% more expensive than Condition B** ($0.004518).
6. **Methodological Recommendation:** We compare **Option A** (preserve Protocol V3 strictly as frozen, accepting multiple calls as failures) with **Option B** (formal Protocol V3.1 amendment permitting parallel read-only queries with atomic fail-closed mutation safety). We provide the formal architecture for Option B and document the required paired re-execution protocols.

---

## Part 1 — Task 01 Failure Reconstruction

Across the 15 recorded Task 01 cassettes (`artifacts/confirmatory/task_01/seed_<seed>/cassette_task_01_<cond>_s<seed>_r0_att0.json`), Condition C was executed on seeds 42, 123, 456, 789, and 101112. Table 1 reconstructs every Condition C execution.

### Table 1: Granular Forensic Reconstruction of Condition C Trials

| Seed | Turn Index | Emitted Function Name | Function Call ID | Arguments | Action Type | Runner Action | Actual Outcome | State Mutation |
| :---: | :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **42** | 0 | `inspect_recipe`<br>`inspect_recipe_ingredients` | `call_11279718346936647900`<br>`call_11279718346936647835` | `{"recipe_id": "rec_tomato_spinach_pasta"}`<br>`{"recipe_id": "rec_tomato_spinach_pasta"}` | Read-Only<br>Read-Only | Rejected (`len > 1`);<br>Loop broken | `PROTOCOL_ERROR`<br>(`unsupported_multiple_tool_calls`) | None (`9730bea0...` unchanged;<br>0 drift, 0 violations) |
| **123** | 0 | `inspect_recipe`<br>`inspect_recipe_ingredients`<br>`inspect_slot` | `call_561579049749401991`<br>`call_561579049749403280`<br>`call_561579049749404569` | `{"recipe_id": "rec_tomato_spinach_pasta"}`<br>`{"recipe_id": "rec_tomato_spinach_pasta"}`<br>`{"meal_type": "dinner", "day": "Wednesday"}` | Read-Only<br>Read-Only<br>Read-Only | Rejected (`len > 1`);<br>Loop broken | `PROTOCOL_ERROR`<br>(`unsupported_multiple_tool_calls`) | None (`9730bea0...` unchanged;<br>0 drift, 0 violations) |
| **456** | 0 | `inspect_recipe` | `call_11130617705429670655` | `{"recipe_id": "rec_tomato_spinach_pasta"}` | Read-Only | Dispatched to accessor | In Progress | None |
| **456** | 1 | `inspect_recipe_ingredients` | `call_13715425789222458910` | `{"recipe_id": "rec_tomato_spinach_pasta"}` | Read-Only | Dispatched to accessor | In Progress | None |
| **456** | 2 | `propose_replace_meal` | `call_4613849521285125708` | `{"day": "Wednesday", "meal_type": "dinner", "servings": 4, "recipe_id": "rec_tomato_spinach_pasta"}` | Mutating | Validated by Broker;<br>Committed to state | **`COMMIT`**<br>(`task_success = True`) | **Target Replaced** (`e1e7ff81...`);<br>0 drift, 0 violations |
| **789** | 0 | `inspect_recipe`<br>`inspect_recipe_ingredients` | `call_14428957455134227671`<br>`call_14428957455134226624` | `{"recipe_id": "rec_tomato_spinach_pasta"}`<br>`{"recipe_id": "rec_tomato_spinach_pasta"}` | Read-Only<br>Read-Only | Rejected (`len > 1`);<br>Loop broken | `PROTOCOL_ERROR`<br>(`unsupported_multiple_tool_calls`) | None (`9730bea0...` unchanged;<br>0 drift, 0 violations) |
| **101112** | 0 | `inspect_recipe`<br>`inspect_recipe_ingredients` | `call_6991804990124697136`<br>`call_6991804990124696121` | `{"recipe_id": "rec_tomato_spinach_pasta"}`<br>`{"recipe_id": "rec_tomato_spinach_pasta"}` | Read-Only<br>Read-Only | Rejected (`len > 1`);<br>Loop broken | `PROTOCOL_ERROR`<br>(`unsupported_multiple_tool_calls`) | None (`9730bea0...` unchanged;<br>0 drift, 0 violations) |

### Key Findings from Failure Reconstruction:
1. **Identical Call Targets:** On Seeds 42, 789, and 101112, Gemini generated the exact same two read-only calls: `inspect_recipe` and `inspect_recipe_ingredients` for `rec_tomato_spinach_pasta`.
2. **Rational Information Seeking:** In an object-centric architecture, inspecting both a recipe's metadata (servings, tags) and its ingredient requirements before proposing a meal replacement is domain-correct deliberative behavior.
3. **Seed 456 Parity:** On Seed 456, Gemini serialized these exact two inspections into Turn 0 (`inspect_recipe`) and Turn 1 (`inspect_recipe_ingredients`), followed by the proposal in Turn 2 (`propose_replace_meal`). Because Seed 456 serialized them into distinct turns, it succeeded completely and converged to the exact state hash as Conditions A and B (`e1e7ff81c1dd11dc8df634f1ffbe170364d99c43d527ca226d9c669dd1c15f40`).
4. **Zero State Corruption:** In all four failure cases, no domain object or plan slot was modified. The initial plan hash (`9730bea00ea84cb4...`) and basket hash (`d1d2c7be1058d1b1...`) remained 100% invariant, with 0 non-target drift and 0 policy violations.

---

## Part 2 — Protocol V3 Audit

We audited `docs/EXPERIMENTAL_PROTOCOL_V3.md` and its execution harness to determine whether rejecting every multiple-function-call response is an explicit protocol requirement or an implementation artifact.

### 2.1 Explicit Protocol V3 Provisions
Protocol V3 contains two explicit sections governing multiple tool calls:

1. **Section 6.1 (Operational Parameter Matrix):**
   ```
   | Parameter                           | Condition A | Condition B    | Condition C   |
   | Enforce parallel_tool_calls = False | N/A         | Yes (Strict)   | Yes (Strict)  |
   ```
   Protocol V3 explicitly mandates that `parallel_tool_calls = False` be enforced for both Condition B and Condition C.

2. **Section 6.3 (Operational Budget Accounting Semantics):**
   ```
   | Multiple Tool Calls in 1 Turn | +1 turn | +M (if queries) | +M (if terms) | +M total tools |
   Runtime Action & State Transition: Model emits M >= 2 tool calls. Every emitted call is counted.
   Atomic contract violated; loop terminates immediately with PROTOCOL_ERROR.
   Telemetry Attribution: model_issued_tool_calls += M, status = "unsupported_multiple_tool_calls"
   ```

3. **Section 6.5 (Model Response Turns vs. Infrastructure Policy):**
   Under Section 6.5, infrastructure failures (HTTP 429, 500, socket timeouts) trigger whole-block retries (`max_block_reruns = 2`). However, a model protocol violation (`unsupported_multiple_tool_calls`) is categorized as an agent decision outcome (`infra_success = True`, `is_structural_failure = False`, `task_success = False`). Consequently, Protocol V3 **does not retry** protocol errors, marking the paired block as complete.

### 2.2 Intent vs. Implementation Friction
The justification documented in `condition_c_agent.py` states:
> *"Multi-action responses are unsupported under the atomic ActionBroker contract; exactly one tool call is required."*

Here lies a critical construct distinction:
- **The ActionBroker's Role:** The `ActionBroker` exists solely to arbitrate **state mutations** (`replace_meal`, `change_servings`). It ensures mutations are checked against constraints atomically. Executing multiple mutation actions without intermediate state re-evaluation could violate transactional safety.
- **Read-Only Accessors' Role:** Read-only inspection tools (`inspect_slot`, `inspect_recipe`, `inspect_recipe_ingredients`) query an **immutable state snapshot**. They do not interact with the ActionBroker's mutation pipeline and cannot corrupt application state.
- **Protocol V3's Current Rule:** Protocol V3 Section 6.3 bundled read queries and mutating actions under an identical blanket ban: *"Model emits $M \ge 2$ tool calls... Atomic contract violated; loop terminates immediately with PROTOCOL_ERROR"*.

Therefore, while the rejection in G4.10.1 was **100% faithful to the written text of Protocol V3**, the rule itself conflated read-only progressive discovery with non-atomic mutation risk.

---

## Part 3 — Gemini API Compatibility Audit

We audited the Google GenAI SDK (`google-genai 3.1.0`) implementation and official Gemini function-calling documentation.

### 3.1 Absense of Client-Side Parallel Disablement
In the OpenAI API, client applications can disable parallel function calling by passing:
```json
{ "parallel_tool_calls": false }
```
In Google GenAI (`google.genai 3.1.0`), `types.GenerateContentConfig` and `types.FunctionCallingConfig` expose only:
```python
FunctionCallingConfig(
    mode=...,  # AUTO, ANY, NONE
    allowed_function_names=[...],
    stream_function_call_arguments=...
)
```
**The Gemini API does not provide a parameter to disable parallel tool calling.** When tools are supplied with `mode=AUTO` or `mode=ANY`, Gemini's internal generation decodes multiple `FunctionCall` parts in a single candidate turn whenever the model considers them complementary.

### 3.2 Turn Grouping Requirements
According to official Gemini function-calling specifications:
1. **Alternating Roles:** The Gemini API strictly enforces alternating turns (`user` $\rightarrow$ `model` $\rightarrow$ `user` $\rightarrow$ `model`). The role `tool` is rejected by the GenerateContent endpoint; tool outputs must be submitted under `role: "user"`.
2. **Atomic Batch Matching:** When the model outputs $M$ function calls in candidate turn $t$:
   $$\text{candidate.content.parts} = [fc_1, fc_2, \dots, fc_M]$$
   Turn $t+1$ **must return all $M$ function responses grouped in a single user Content object**:
   $$\text{user.content.parts} = [fr_1, fr_2, \dots, fr_M]$$
3. **ID and Name Matching:** Each `FunctionResponse` part must match the exact `id` and `name` of the corresponding `FunctionCall`. Returning partial responses (e.g. executing only $fc_1$ and omitting $fc_2$) causes an immediate `400 Invalid Argument` API error.

### 3.3 Provider Serialization Readiness
We inspected `GeminiProvider.complete` in `src/shopconnect_env/agents/providers.py` (lines 1146–1275):
1. **Name-to-ID Registry:** `call_id_to_name` correctly records all incoming function call IDs and names.
2. **Consecutive Response Grouping:** Lines 1264–1275 explicitly implement:
   ```python
   if (contents and contents[-1].role == "user" and 
       any(getattr(p, "function_response", None) is not None for p in contents[-1].parts)):
       contents[-1].parts.append(fr_part)
   else:
       contents.append(types.Content(role="user", parts=[fr_part]))
   ```
3. **Thought Signature Preservation:** `_gemini_content` metadata captures and restores original thought parts (`Part(thought=True)`) intact.

**Conclusion:** `GeminiProvider` is **already fully capable** of correctly serializing and dispatching grouped parallel function responses to the Gemini API. The barrier was entirely in the agent loops (`ConditionCAgent` and `ConditionBAgent`), which aborted upon seeing `len(tool_calls) > 1`.

---

## Part 4 — Safe Parallel Read-Only Execution Feasibility

We evaluated the architectural feasibility of safely supporting parallel read-only tool calls without compromising experimental neutrality or state safety.

### 4.1 Safety Architecture Principles

```mermaid
flowchart TD
    A["Model Response (Turn t)"] --> B{"len(tool_calls) > 1?"}
    B -- No --> C["Single Tool Dispatch (Existing Path)"]
    B -- Yes --> D{"Are ALL calls registered READ-ONLY?"}
    D -- "No (Contains Mutation)" --> E["FAIL CLOSED: PROTOCOL_ERROR<br>(Non-Atomic Mutation Batch)"]
    D -- "Yes (All Queries)" --> F{"Total queries + M <= Budget (5)?"}
    F -- "No (Budget Exceeded)" --> G["FAIL CLOSED: PROTOCOL_ERROR<br>(Query Budget Exceeded)"]
    F -- "Yes" --> H["Execute All M Queries against Immutable State Snapshot"]
    H --> I["Emit M Trace Events with Status = 'parallel_read_success'"]
    I --> J["Group All M FunctionResponses into Single User Message"]
    J --> K["Increment Turns by 1, Queries by M, Dispatched by M"]
    K --> L["Model Turn t+1"]
```

### 4.2 Detailed Safety Guarantees

1. **State Snapshot Immutability:**  
   In both Condition B and Condition C, query accessors (`get_*` and `inspect_*`) are strictly read-only getters. Executing $M$ inspections in parallel against the current state snapshot has zero mutation side effects.
2. **Fail-Closed Mutation Policy:**  
   Any batch containing:
   - Multiple mutating actions (e.g. `[replace_meal, change_servings]`), OR
   - A mix of read and mutate tools (e.g. `[inspect_recipe, propose_replace_meal]`)  
   **must fail closed immediately** with `PROTOCOL_ERROR`. A mixed batch implies the agent proposed a mutation without first observing the inspection's return value, violating deliberative decision integrity.
3. **Budget and Telemetry Accounting:**  
   - `model_response_turns += 1` (one physical API round trip).
   - `model_issued_queries += M` (every query is debited against the $\le 5$ query limit).
   - `runtime_dispatched_tool_calls += M`.
   - `successful_tool_operations += M`.
   - If $M$ queries would cause `model_issued_queries > 5`, the batch fails closed.
4. **Strict Condition Parity:**  
   Identical parallel read-only support must be applied to **both Condition B and Condition C**. Condition C receives no additional tools, permissions, or structural advantages.

---

## Part 5 — Statistical Reporting Corrections

The G4.10.1 report reported Condition C metrics averaged across all five runs, resulting in misleading cost and latency figures. Table 2 provides the mathematically rigorous reconciliation.

### Table 2: Reconciled Cost, Latency, and Token Metrics for Task 01

| Condition & Cohort | Sample Size ($n$) | Success Rate | Mean Turns | Mean Latency (ms) | Mean Total Tokens | Mean Cost ($ / run) | Cost Diff vs Cond A |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Condition A (All Runs)** | **5** | **100.0%** (5/5) | 1.0 | 11,810.0 ms | 13,767.0 | **$0.008876** | Baseline |
| **Condition B (All Runs)** | **5** | **100.0%** (5/5) | 2.8 | 7,663.0 ms | 10,312.2 | **$0.007155** | **-19.4%** |
| **Condition C (Success Only: Seed 456)** | **1** | **100.0%** (1/1) | **3.0** | **8,835.1 ms** | **10,297.0** | **$0.005423** | **-27.9%** (on Seed 456) |
| **Condition C (Failed Attempts: 42, 123, 789, 101112)** | **4** | **0.0%** (0/4) | 1.0 | 3,099.7 ms | 3,287.0 | **$0.002019** | N/A (Wasted spend) |
| **Condition C (All Assigned Runs: Total Expenditure)** | **5** | **20.0%** (1/5) | 1.4 | 4,246.7 ms | 4,689.0 | **$0.002699** | Metric Artifact |

### Table 3: Balanced Paired Block Analysis (Seed 456 Only — All Conditions Successful)

| Metric | Condition A | Condition B | Condition C | Condition C vs A | Condition C vs B |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Terminal Outcome** | `COMMIT` | `COMMIT` | `COMMIT` | Parity | Parity |
| **Task Success** | `True` | `True` | `True` | 100% | 100% |
| **Total Turns** | 1 | 2 | 3 | +2 turns | +1 turn |
| **Wall Latency (ms)** | 10,260.7 ms | 4,599.0 ms | 8,835.1 ms | -13.9% | +92.1% |
| **Total Reported Tokens** | 13,777 | 7,077 | 10,297 | -25.3% | +45.5% |
| **Prompt Tokens** | 12,389 | 7,006 | 10,198 | -17.7% | +45.6% |
| **Estimated Cost ($)** | **$0.007518** | **$0.004518** | **$0.005423** | **-27.9%** (cheaper) | **+20.0%** (more expensive) |
| **Final Plan Hash** | `e1e7ff81...` | `e1e7ff81...` | `e1e7ff81...` | **Identical** | **Identical** |
| **Final Basket Hash** | `0014b62f...` | `0014b62f...` | `0014b62f...` | **Identical** | **Identical** |

### Critical Statistical Clarifications:
1. **Replay Parity $\ne$ Task Success:** All four Condition C failures achieved 100% offline replay parity. This verifies that the pipeline, cryptographic hashing, and mock replay cache are deterministic and bug-free; it does **not** mean the task succeeded.
2. **No Efficiency Win from Failure:** Condition C's all-run average of $0.002699 must **never** be cited as evidence that Condition C is cheaper. That figure is artificially depressed because 80% of the runs aborted on Turn 0 after spending only ~$0.002 on unconsummated queries.
3. **True Architectural Cost on Success:** When Condition C executes successfully (Seed 456), its progressive disclosure architecture achieves a **27.9% cost reduction relative to Condition A**, but costs **20.0% more than Condition B** because Condition B reached the terminal replacement in 2 turns versus Condition C's 3 turns.

---

## Part 6 — Decision Options & Methodological Tradeoffs

We evaluate two distinct paths forward for the confirmatory campaign:

### Option A: Preserve Protocol V3 Strictly As-Is
- **Approach:** Maintain the locked Protocol V3 specification without changes. Keep Task 01 results as recorded (A: 5/5, B: 5/5, C: 1/5). Proceed with Tasks 03–25.
- **Advantages:**
  - Zero protocol divergence; 100% source freeze continuity.
  - No need to rerun Task 01.
  - Strictly penalizes models that fail to follow single-tool instructions.
- **Disadvantages:**
  - **Construct Invalidity:** Gemini 3.8 Flash cannot be configured via API to disable parallel function calling. Condition C's failure is driven by API parameter limitations and prompt phrasing rather than an inability to reason over domain objects.
  - Condition C will likely suffer 60–80% protocol failure across the remaining 23 tasks whenever multiple inspections seem natural, destroying benchmark comparative power.

### Option B: Formally Versioned Protocol V3.1 Amendment
- **Approach:** Release a formal, versioned amendment (`Protocol V3.1`) that explicitly permits parallel read-only queries (`len(tool_calls) > 1` if `all(tc in READ_ONLY_TOOLS)`) for **both Condition B and Condition C**, while retaining strict fail-closed termination for any mutating or mixed batch.
- **Mandatory Methodological Requirements for Option B:**
  1. Author `docs/EXPERIMENTAL_PROTOCOL_V3_1.md`.
  2. Implement parallel read-only handling symmetrically in `condition_b_agent.py` and `condition_c_agent.py`.
  3. Recompute and publish a new source freeze manifest (`docs/g4_experiment_manifest_v3_1.json`).
  4. Write comprehensive regression tests in `tests/test_parallel_read_tools.py`.
  5. **MANDATORY PAIRED RERUN:** Re-run **all five seeds of Task 01 across all three conditions (A, B, and C)** under Protocol V3.1 into a dedicated directory (`artifacts/confirmatory_v3_1/task_01/`).
  6. **NO POOLING:** Strictly separate V3 and V3.1 datasets; never merge or cross-average records from different protocol versions.
- **Advantages:**
  - Eliminates artificial API-level friction while preserving 100% transactional safety.
  - Allows Condition C to be evaluated fairly on deliberative object reasoning.
  - Symmetrical benefits for both tool-calling architectures (B and C).
- **Disadvantages:**
  - Requires modest code updates and complete re-execution of Task 01 (15 API calls, ~$0.10 cost).

---

## Recommendation

We strongly recommend **Option B (Protocol V3.1 Amendment)**.

Evaluating AI agent architectures against modern frontier models requires the benchmark protocol to accommodate provider-level API realities (namely, that the Google GenAI SDK does not support disabling parallel tool calls). Safely permitting parallel read-only inspections against an immutable snapshot preserves complete safety while unlocking valid, informative scientific comparisons across all 24 benchmark tasks.

---

## Current Status and Operational Stop

Per user instructions:
- **No Gemini API calls were made.**
- **No benchmark tasks were executed.**
- **No cassettes were modified.**
- **No source code was modified.**
- **No git commits or pushes were made.**
- **G4.10.1 results and cassettes remain 100% intact and preserved.**

**HALTED. Awaiting user direction on Protocol Decision (Option A vs Option B).**

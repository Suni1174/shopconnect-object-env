# Experimental Protocol V3.1: Parallel Read-Only Query Support and Atomic Mutation Safety

**Protocol Version:** V3.1 (Formally Versioned Protocol Amendment)  
**Supersedes:** Protocol V3 (`docs/EXPERIMENTAL_PROTOCOL_V3.md`) for Confirmatory Benchmark Series V3.1  
**Project:** ShopConnect Object-Centric Intelligence Architecture  
**Governing Milestone:** G4.10.1.2.1 (Design Review Corrections Applied)  
**Baseline Commit:** `f4c30e2f9ca95e032f0e9ebbd38b90ff1c60e59e`  
**Experimental Isolation:** Strict Separation from Protocol V3 Artifacts (`artifacts/confirmatory_v3_1/`)  

---

## 1. Amendment Scope and Executive Rationale

### 1.1 Purpose of Protocol V3.1
Protocol V3.1 is an explicit, backward-incompatible amendment to Experimental Protocol V3. It resolves an empirical validity barrier discovered during the G4.10.1 Task 01 confirmatory campaign, wherein frontier models (specifically Google Gemini 3.8 Flash via `google-genai 3.1.0`) natively emit multiple complementary read-only inspection tools within a single model response turn.

Under Protocol V3 Section 6.3, all model responses containing two or more tool calls were categorically rejected with `PROTOCOL_ERROR` (`unsupported_multiple_tool_calls`), regardless of whether the calls were idempotent read queries or state-mutating actions. Because the Google GenAI SDK does not provide a client-side API configuration to disable parallel tool calling, Protocol V3 inadvertently penalized deliberative architectures when models executed standard read-only information gathering.

Protocol V3.1 establishes a decoupled, operationally symmetrical contract:
1. **Parallel Read-Only Querying:** Symmetrically permits models in Conditions B and C to emit multiple independent read-only inspection queries in a single response turn against an immutable state snapshot, bounded strictly by the remaining interaction query budget.
2. **Strict Fail-Closed Mutation Safety:** Maintains an uncompromising transactional barrier where state mutations must execute as the sole, unbatched action in a turn. Batches containing multiple mutations or mixed read-and-mutate calls are immediately terminated with `PROTOCOL_ERROR`.
3. **Decoupled Operational Accounting:** Clarifies that a parallel query batch consumes exactly **one model decision turn** while debiting **$M$ query units** against the interaction query budget ($\le 5$).

---

## 2. Capability Registry and Tool Classification

Every tool exposed to Conditions B and C is formally classified into exactly one of two operational categories: **Read-Only Inspection Accessor** or **Terminal State Mutation Action**.

### Table 2.1: Symmetrical Capability Registry

| Condition B Tool Name | Condition C Tool Name | Operational Category | Idempotent | Mutates State | ActionBroker Invalidation Risk |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `get_schedule_slot` | `inspect_slot` | Read-Only Accessor | Yes | No | None (Snapshot Query) |
| `get_recipe_details` | `inspect_recipe` | Read-Only Accessor | Yes | No | None (Snapshot Query) |
| `get_recipe_ingredients` | `inspect_recipe_ingredients` | Read-Only Accessor | Yes | No | None (Snapshot Query) |
| `get_ingredient_details` | `inspect_ingredient` | Read-Only Accessor | Yes | No | None (Snapshot Query) |
| `get_full_plan` | `inspect_plan` | Read-Only Accessor | Yes | No | None (Snapshot Query) |
| `get_user_preferences` | `inspect_preferences` | Read-Only Accessor | Yes | No | None (Snapshot Query) |
| `replace_meal` | `propose_replace_meal` | Terminal State Mutation | No | Yes | High (Requires Policy & Broker) |
| `change_servings` | `propose_change_servings` | Terminal State Mutation | No | Yes | High (Requires Policy & Broker) |
| `decline_request` | `finalize_no_action` | Terminal Action | Yes | No | State Protected (Rejection) |
| `request_clarification` | `finalize_clarification` | Terminal Action | Yes | No | State Protected (Clarification) |

---

## 3. Read-Only Snapshot Contract and Execution Architecture

### 3.1 Immutable State Snapshot Consistency
When an agent initiates a task turn $t$, the execution harness freezes an immutable domain snapshot:
$$\mathcal{S}_t = \langle \text{Plan}_t, \text{Basket}_t, \text{Preferences}, \text{Catalog} \rangle$$
An explicit cryptographic snapshot identity is established:
$$\text{SnapshotID}_t = \text{SHA256}(\text{Canonicalize}(\mathcal{S}_t))$$
All read-only queries emitted within turn $t$ evaluate strictly against $\mathcal{S}_t$. The harness verifies persistent-state invariance across the batch:
$$\text{SnapshotID}_{\text{post-batch}} \equiv \text{SnapshotID}_{\text{pre-batch}}$$

### 3.2 Parallel Batch Acceptance vs. Concurrency Execution Model
Protocol V3.1 explicitly distinguishes **parallel tool-call batch acceptance** from **concurrent tool execution**:
1. **Batch Acceptance Semantics:** The agent loop accepts up to the remaining query budget of read-only function calls in a single model turn ($M \le 5 - \text{queries\_used}$).
2. **Execution Concurrency Model:** Because in-memory Python domain objects (`DomainQueryService`, `MealPlan`, `RecipeCatalog`) are sequential data structures, tool implementations are evaluated sequentially or with bounded workers against the identical immutable snapshot $\mathcal{S}_t$.
3. **Equivalence Guarantee:** Because all tools in the capability registry are pure read-only accessors, sequential evaluation against an immutable snapshot produces identical return values to theoretical concurrent evaluation, while eliminating multithreading race hazards, thread-contention overhead, and mutable state leakage.
4. **Grouped Response Delivery:** All $M$ generated tool outputs are packaged together and delivered back to the provider in a single user message turn, faithfully honoring the model's parallel request/response contract.

### 3.3 Call Ordering, Call-ID Pairing, and Response Grouping
When a model emits $M \ge 2$ tool calls in a single turn:
1. **Pre-Dispatch Validation:** The runner validates all $M$ function calls:
   $$\mathcal{T} = [tc_1, tc_2, \dots, tc_M]$$
   If any call $tc_k \notin \text{Read-Only Accessors}$, or if the batch contains any mutation tool, dispatch is aborted immediately (Section 4).
2. **Preservation of Original Part Order:** The queries are evaluated in the exact order emitted by the model.
3. **Exact Call-ID and Function-Name Association:** For each $tc_k$, the runner constructs a structured tool response part matching the exact `id` and `name`:
   $$\text{resp}_k = \langle \text{id} = tc_k.\text{id}, \, \text{name} = tc_k.\text{name}, \, \text{content} = \text{payload}_k \rangle$$
4. **Grouped User Message:** To satisfy provider API requirements (such as Gemini's GenerateContent alternating turn structure), all $M$ function responses are grouped into a single user message container:
   $$\text{Message}_{t+1} = \text{UserMessage}(\text{parts} = [\text{resp}_1, \text{resp}_2, \dots, \text{resp}_M])$$
5. **Thought Signature Preservation:** The original model candidate's reasoning metadata (`thought` parts and `_gemini_content`) are preserved and restored in turn $t+1$ history.

### 3.4 Error Handling for Parallel Query Batches
- **Unknown Tool Name:** If any $tc_k.\text{name}$ is not registered in the capability registry, the batch fails closed with `status = "unknown_tool_call"`.
- **Duplicate Call IDs:** If the model emits duplicate tool-call IDs within the same response, the batch fails closed with `status = "duplicate_tool_call_id"`.
- **Malformed Arguments / Validation Failure:** If a specific $tc_k.\text{arguments}$ fails JSON parsing or schema validation, a domain error payload is returned in $\text{resp}_k$. Valid sibling queries in the batch are executed and returned normally. The invalid call increments `invalid_tool_calls += 1`.
- **Budget Exceeded:** If $M > (5 - \text{model\_issued\_queries})$, the batch fails closed with `status = "query_budget_exceeded"` (Section 5).

---

## 4. Mutation Safety: Strict Fail-Closed Policy

To guarantee transactional integrity, atomic mutation safety remains non-negotiable.

### 4.1 Strict Disallowance of Batched Mutations
The ShopConnect `ActionBroker` evaluates single atomic transactions against domain constraints. The environment does not support unvalidated composite or multi-action transactions. Therefore:
1. **Multi-Mutation Batch Ban:** If a model response contains two or more mutating tools (e.g., `[replace_meal, change_servings]` or `[propose_replace_meal, propose_change_servings]`), the execution terminates immediately:
   $$\text{status} = \text{"unsupported_multiple_mutations"}$$
   $$\text{actual\_outcome} = \text{"PROTOCOL\_ERROR"}$$
   Zero mutation calls are dispatched to the ActionBroker.
2. **Mixed Read/Mutate Batch Ban:** If a model response contains both a read query and a mutating action (e.g., `[inspect_recipe, propose_replace_meal]`), the execution terminates immediately:
   $$\text{status} = \text{"unsupported_mixed_tool_batch"}$$
   $$\text{actual\_outcome} = \text{"PROTOCOL\_ERROR"}$$
   **Rationale:** Proposing a mutation simultaneously with a read query indicates the agent formulated the mutation proposal without observing the query's return data, violating deliberative reasoning.
3. **Sole Call Requirement for Terminal Actions:** Any proposal to modify plan state, decline a request, or ask for clarification must be the sole tool call in the model response ($M = 1$).

### 4.2 Broker Authority and State Invariance
All valid terminal actions submitted as a sole tool call must pass the complete Policy Engine evaluation pipeline:
$$\mathcal{S}_t \xrightarrow{\text{ActionProposal}} \text{PolicyEngine} \xrightarrow{\text{Validate}} \text{ActionBroker} \xrightarrow{\text{Commit/Reject}} \mathcal{S}_{t+1}$$
If validation fails, the ActionBroker rejects the proposal, and the persistent meal plan and grocery basket hashes remain 100% invariant:
$$\text{Hash}(\text{Plan}_{t+1}) \equiv \text{Hash}(\text{Plan}_t), \quad \text{Hash}(\text{Basket}_{t+1}) \equiv \text{Hash}(\text{Basket}_t)$$

---

## 5. Interaction Budget and Accounting Semantics

Protocol V3.1 replaces arbitrary per-turn batch caps with a principled remaining-budget limit.

### 5.1 Query Budget Principles
1. **Total Query Ceiling:** Across an entire task execution, an agent may execute at most **5 query units** total (`model_issued_queries` $\le 5$).
2. **Dynamic Batch Acceptance:** In any given turn $t$, the maximum accepted parallel batch size is bounded strictly by the remaining query budget:
   $$M_{\text{max}}(t) = 5 - \text{model\_issued\_queries}_{t-1}$$
   - On Turn 0, an agent may emit up to 5 parallel read-only queries.
   - If an agent previously executed 2 queries, it may emit up to 3 queries in the next turn.
   - A batch of 4 valid independent read-only queries emitted on Turn 0 is fully valid ($M = 4 \le 5$) and will **not** be rejected.
3. **Budget Exhaustion Rule:** If a model emits $M > M_{\text{max}}(t)$, the batch exceeds the remaining query budget. The runner fails closed immediately with `status = "query_budget_exceeded"`, terminating the trial with `PROTOCOL_ERROR`.

### Table 5.1: Protocol V3.1 Operational Budget Ceilings

| Parameter | Condition A | Condition B | Condition C |
| :--- | :---: | :---: | :---: |
| Maximum Model Response Turns | 1 | 6 | 6 |
| Maximum Attempted Read / Query Units | 0 | 5 | 5 |
| Maximum Parallel Queries in a Turn | N/A | Remaining Query Budget ($M \le 5 - \text{queries\_used}$) | Remaining Query Budget ($M \le 5 - \text{queries\_used}$) |
| Maximum Attempted Terminal Actions | 1 (JSON) | 1 (Sole Tool Call) | 1 (Sole Tool Call) |
| Dynamic Turn-6 Schema Stripping | N/A | Yes (Terminal Only) | Yes (Terminal Only) |
| Dynamic Query-Limit Schema Stripping | N/A | Yes ($\ge 5$ queries used) | Yes ($\ge 5$ queries used) |
| Output Token Ceiling per Request | 2,048 | 2,048 | 2,048 |
| Aggregate Task Output Ceiling | 16,384 | 16,384 | 16,384 |

### Table 5.2: Protocol V3.1 Telemetry Accounting Semantics

| Interaction Event | Turns Consumed ($\le 6$) | Queries Debited ($\le 5$) | Terminal Actions ($\le 1$) | Tool Calls Consumed ($\le 6$) | Telemetry Attribution | State Transition |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **Single Read Query** | +1 | +1 | 0 | +1 | `model_issued_queries += 1`<br>`runtime_dispatched_tool_calls += 1`<br>`successful_tool_operations += 1` | Dispatches query; returns 1 response part. Loop continues. |
| **Parallel Read Queries ($M \le \text{Remaining}$)** | **+1** | **+M** | **0** | **+M** | `model_issued_queries += M`<br>`runtime_dispatched_tool_calls += M`<br>`successful_tool_operations += M`<br>`parallel_query_batches += 1` | Evaluates $M$ queries against snapshot; groups $M$ response parts. Loop continues. |
| **Budget-Exceeding Query Batch ($M > \text{Remaining}$)** | +1 | +M | 0 | +M | `invalid_tool_calls += M`<br>`status = "query_budget_exceeded"` | Emitted $M > (5 - \text{queries})$. Terminates with `PROTOCOL_ERROR`. |
| **Multiple Mutations ($M \ge 2$)** | +1 | 0 | +M | +M | `invalid_tool_calls += M`<br>`status = "unsupported_multiple_mutations"` | Atomic broker violation. Terminates immediately with `PROTOCOL_ERROR`. |
| **Mixed Read & Mutate Batch** | +1 | $+M_{\text{read}}$ | $+M_{\text{mut}}$ | +M | `invalid_tool_calls += M`<br>`status = "unsupported_mixed_tool_batch"` | Non-atomic mixed invocation. Terminates immediately with `PROTOCOL_ERROR`. |
| **Valid Terminal Action (Sole Call)** | +1 | 0 | +1 | +1 | `terminal_action_attempts += 1`<br>`runtime_dispatched_tool_calls += 1` | Submits proposal to ActionBroker. Loop terminates. |

---

## 6. Experimental Fairness & Symmetrical Prompt Parity

### 6.1 Strict Operational Equivalence
Conditions B and C operate under identical capabilities:
- **Equivalent Read Capabilities:** Condition B tools (`get_*`) and Condition C tools (`inspect_*`) map 1:1.
- **Equivalent Query Budgets:** Both conditions receive exactly 5 total query units and identical batch acceptance rules.
- **Equivalent Mutation Policy:** Both conditions must formulate terminal mutations as sole calls.
- **No Mandatory Inspections:** The execution harness does **not** force Condition C to execute inspections; the agent autonomously determines whether, when, and what to inspect.

### 6.2 Symmetrical System Prompt Specifications

#### Condition B System Prompt Specification (Amendment):
```text
Instructions:
1. Inspect the provided state snapshot or use read tools to retrieve needed schedule, recipe, ingredient, or preference details.
2. You may emit multiple read/query tool calls in a single turn if complementary details are needed (up to your remaining query budget of 5 total).
3. Do NOT combine read queries with terminal action tools in the same turn.
4. When you have sufficient information, emit exactly ONE terminal action tool call (replace_meal, change_servings, decline_request, or request_clarification) as the sole tool call in your response. Multi-action responses are unsupported.
5. Do NOT attempt to rewrite the entire meal plan.
```

#### Condition C System Prompt Specification (Amendment):
```text
Instructions:
1. Application state is maintained in persistent domain objects. Query details on demand using inspection tools.
2. You may emit multiple inspection tool calls in a single turn if complementary object details are needed (up to your remaining query budget of 5 total).
3. Do NOT combine inspection queries with action proposals in the same turn.
4. When ready to commit or decline, emit exactly ONE terminal proposal tool call (propose_replace_meal, propose_change_servings, finalize_no_action, or finalize_clarification) as the sole tool call in your response. Multi-action responses are unsupported.
```

---

## 7. Provider Transport and API Packaging Specification

`RecordingProvider`, `CacheReplayProvider`, and backend model adapters must handle parallel query packaging deterministically:
1. **Canonical Request Fingerprinting:** When a parallel tool response is formatted, the canonical request fingerprint is computed from the sorted list of tool-call dictionaries:
   $$\text{Fingerprint} = \text{SHA256}(\text{Canonicalize}(\text{messages}, \text{tools}, \text{config}))$$
2. **Gemini SDK Role Translation:**
   - Model messages containing $M$ function calls are stored with all $M$ calls under `tool_calls`.
   - Tool responses are presented to `GeminiProvider` as $M$ consecutive `LLMMessage(role="tool", tool_call_id=..., name=..., content=...)`.
   - `GeminiProvider` groups these consecutive tool messages into a single `types.Content(role="user", parts=[types.Part(function_response=...)])`.
3. **Deterministic Replay Guarantee:** `CacheReplayProvider` indexes multi-tool responses by their exact composite request fingerprint. A multi-query turn replays deterministically with zero network calls.

---

## 8. Regression and Acceptance Testing Specification

Before Protocol V3.1 can be approved for live benchmark execution, the test suite `tests/test_parallel_read_tools.py` must achieve a 100% pass rate across the following 13 verification cases:

### Table 8.1: Protocol V3.1 Mandatory Regression Test Cases

| Test Case ID | Test Description | Condition | Expected Behavior | Pass Criteria |
| :--- | :--- | :---: | :--- | :--- |
| `TC-P31-01` | Two parallel read-only calls | C | Dispatches both queries; returns 2 responses in 1 turn | `model_issued_queries == 2`, `turns == 1`, loop continues |
| `TC-P31-02` | Three parallel read-only calls | B | Dispatches all 3 queries; returns 3 responses in 1 turn | `model_issued_queries == 3`, `turns == 1`, loop continues |
| `TC-P31-03` | Four parallel read-only calls ($M = 4 \le 5$) | C | Dispatches all 4 queries within budget in 1 turn | `model_issued_queries == 4`, `turns == 1`, loop continues |
| `TC-P31-04` | Budget exhaustion batch ($M = 4$ when 3 remain) | B | Rejects batch exceeding remaining query budget | `PROTOCOL_ERROR`, `status == "query_budget_exceeded"` |
| `TC-P31-05` | Call-ID and function-name matching | B & C | Verifies exact pairing of response `id` and `name` | Client receives 1:1 ID match on every response part |
| `TC-P31-06` | Response ordering preservation | C | Verifies function responses match candidate part order | Exact sequence index match in interaction trace |
| `TC-P31-07` | Thought-signature preservation | C | Verifies `_gemini_content` preserves reasoning parts | Reasoning parts present in subsequent turn history |
| `TC-P31-08` | Snapshot immutability verification | B & C | Re-computes plan & basket hash across parallel reads | Initial, intermediate, and final hashes identical |
| `TC-P31-09` | Unknown tool call in batch | C | Rejects batch containing unregistered function name | `PROTOCOL_ERROR`, `status == "unknown_tool_call"` |
| `TC-P31-10` | Duplicate call IDs in batch | B | Rejects batch containing identical `call_id` values | `PROTOCOL_ERROR`, `status == "duplicate_tool_call_id"` |
| `TC-P31-11` | Invalid query argument in batch | C | Returns error in specific part; executes valid sibling | Valid sibling succeeds; invalid increments `invalid_tool_calls` |
| `TC-P31-12` | Multiple mutation rejection | B & C | Rejects `[replace_meal, change_servings]` | `PROTOCOL_ERROR`, state untouched, 0 broker mutations |
| `TC-P31-13` | Mixed read and mutate rejection | B & C | Rejects `[inspect_recipe, propose_replace_meal]` | `PROTOCOL_ERROR`, state untouched, 0 broker mutations |

---

## 9. Migration, Isolation, and Re-Execution Rules

### 9.1 Absolute Experimental Isolation
Protocol V3 and Protocol V3.1 represent distinct, non-interchangeable experimental treatments:
1. **Zero Overwrite of V3 Records:** All G4.10.1 artifacts (`artifacts/confirmatory/task_01/`), reports (`docs/G4_10_1_TASK01_CAMPAIGN_REPORT.md`), and registries (`docs/g4_10_1_task01_artifact_registry.json`) remain strictly preserved and frozen.
2. **Dedicated V3.1 Namespace:** All Protocol V3.1 confirmatory runs must write exclusively to:
   `artifacts/confirmatory_v3_1/task_<task_id>/seed_<seed>/`
3. **Strict No-Pooling Constraint:** Data from Protocol V3 trials and Protocol V3.1 trials must **never be pooled, merged, or averaged together**. Any statistical analysis must evaluate Protocol V3.1 as an independent, complete confirmatory series.

### 9.2 Mandatory Complete Paired Task 01 Rerun
Prior to launching any subsequent confirmatory tasks (Tasks 03–25):
1. **Full Paired Re-Execution:** Task 01 must be re-executed in full across **all five canonical seeds** (`[42, 123, 456, 789, 101112]`) and **all three experimental conditions** (`A`, `B`, `C`) under Protocol V3.1.
2. **Condition A and B Invariance Verification:** Condition A and Condition B must be re-run alongside Condition C to establish true contemporary paired blocks and confirm baseline stability.
3. **Independent Deliverables:** A new artifact registry (`docs/g4_10_1_2_task01_v3_1_artifact_registry.json`) and campaign report (`docs/G4_10_1_2_TASK01_V3_1_CAMPAIGN_REPORT.md`) must be published and validated.

---

## 10. Protocol Acceptance and Implementation Gate

Protocol V3.1 is formally adopted as an experimental design document upon researcher review.

**Implementation Gate:**  
No runtime source code modifications (`src/`), manifest updates, or live Gemini API executions may occur until this specification and its companion amendment rationale (`docs/G4_10_1_2_V31_AMENDMENT_RATIONALE.md`) receive explicit user approval.

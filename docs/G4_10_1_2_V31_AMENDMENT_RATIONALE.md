# G4.10.1.2 — Protocol V3.1 Amendment Rationale & Methodological Specification

**Document Version:** 1.1 (Design Review Corrections Applied)  
**Associated Protocol:** `docs/EXPERIMENTAL_PROTOCOL_V3_1.md`  
**Superseded Baseline:** `docs/EXPERIMENTAL_PROTOCOL_V3.md`  
**Milestone Coordinate:** G4.10.1.2.1  
**Investigation Context:** G4.10.1 Task 01 Condition C Parallel Tool-Call Forensic Resolution  

---

## 1. Executive Summary and Problem Statement

During the initial confirmatory batch of Task 01 under Protocol V3 (Task `task_01_commit_replace_wed_dinner`, model `gemini-3.8-flash`), an acute construct validity failure emerged:
- **Condition A (Holistic Full-State):** 5/5 success (100.0%).
- **Condition B (Reactive Flat Tools):** 5/5 success (100.0%).
- **Condition C (Deliberative Objects):** 1/5 success (20.0%).

Forensic cassette analysis in G4.10.1.1 demonstrated that Condition C's four failures were **not** caused by flawed domain reasoning, non-target mutations, or policy violations. Rather, on Seeds 42, 123, 789, and 101112, Gemini 3.8 Flash emitted **multiple read-only inspection calls** on Turn 0 (`inspect_recipe` + `inspect_recipe_ingredients`). Protocol V3 Section 6.3 categorically rejected any turn containing $M \ge 2$ tool calls as an immediate `PROTOCOL_ERROR` (`unsupported_multiple_tool_calls`).

Because the Google GenAI SDK (`google-genai 3.1.0`) **provides no API parameter to disable parallel tool calling**, Protocol V3's blanket single-tool restriction created an artificial barrier that penalized Condition C whenever the underlying frontier model exhibited native parallel inspection behavior.

This companion rationale document explains the architectural, operational, and methodological foundation of **Protocol V3.1**, which introduces safe parallel read-only tool querying while enforcing atomic fail-closed mutation safety.

---

## 2. Comprehensive Inventory of Changes: Protocol V3 vs. Protocol V3.1

The following table provides an exhaustive clause-by-clause comparison of Experimental Protocol V3 and Protocol V3.1:

### Table 2.1: Clause-by-Clause Comparison

| Protocol Area | Protocol V3 Specification | Protocol V3.1 Specification (Revised) | Methodological Justification |
| :--- | :--- | :--- | :--- |
| **Tool Capability Registry** | Implicit tool definitions scattered across agents; no formal operational categorization. | Explicit Capability Registry in Section 2 formally classifying all tools into **Read-Only Accessors** or **Terminal State Mutations**. | Eliminates ambiguity regarding which tools are safe to evaluate concurrently against a state snapshot. |
| **Multiple Tool Calls in 1 Turn** | Blanket rejection: $M \ge 2$ tool calls terminates immediately with `PROTOCOL_ERROR` (`unsupported_multiple_tool_calls`). | Decoupled handling: Permitted **if and only if** all $M$ calls are registered Read-Only Accessors and $M \le \text{Remaining Query Budget}$. Multi-mutation and mixed batches fail closed immediately. | Permits natural parallel information gathering while preventing non-atomic state mutations. |
| **Turn Accounting for Parallel Queries** | $M \ge 2$ tool calls terminated execution, consuming 1 turn and counting all $M$ tools as errors. | A parallel read-only batch of $M$ queries consumes exactly **1 model response turn** while debiting **$M$ query units** against the shared $\le 5$ query budget. | Reflects physical API reality (1 round trip) while strictly maintaining query budget parity. |
| **Batch Acceptance Ceiling** | Implicitly 1 (enforced via single-tool contract). | Dynamically bounded by **remaining query budget**: $M \le (5 - \text{queries\_used})$. An arbitrary cap (e.g. $M \le 3$) is explicitly rejected; a batch of 4 queries on Turn 0 is valid. | Aligns batch acceptance with the total task query ceiling without introducing artificial mid-budget friction. |
| **Execution Concurrency Model** | Serial turn execution. | **Sequential evaluation against frozen snapshot**: Distinguishes batch acceptance from thread concurrency. Runtime evaluates accepted read queries sequentially against $\mathcal{S}_t$, packaging responses into 1 user message. | Guarantees thread safety and deterministic order in Python dataclasses while satisfying model parallel call contract. |
| **Terminal Action Execution** | Required sole tool call; unparseable or multiple actions terminated. | Explicit **Sole-Call Invariant**: Terminal state mutations (`replace_meal`, `change_servings`) must be the sole tool call in a turn. Mixed read/write batches fail closed. | Guarantees atomic ActionBroker execution semantics and prevents unvalidated composite mutations. |
| **Mixed Read/Write Batches** | Not addressed separately (caught by blanket ban). | Explicitly classified as `unsupported_mixed_tool_batch` terminating with `PROTOCOL_ERROR`. | Proposing a mutation alongside a query implies acting without seeing the query result, violating deliberative reasoning. |
| **Condition B Prompt Instruction** | Condition B instructed *"4. Emit exactly ONE structured tool call per turn. Multi-action responses are unsupported."* | **Amended to permit parallel read queries**: clearly explaining that multiple read queries may be emitted up to remaining budget, while mutations must remain sole calls. | Eliminates prompt instruction asymmetry between experimental conditions. |
| **Condition C Prompt Instruction** | Condition C lacked explicit single-tool instruction, leading to parallel calls. | **Symmetrical instruction**: explicitly permitting multiple read queries up to remaining budget, while requiring sole-call mutation proposals. | Provides identical interaction clarity to both tool-calling architectures. |
| **Gemini API Transport Handling** | Generic handling; `_provider_supports_parallel_tool_calls` checked signature and returned `False`. | Explicit specification of `GeminiProvider` consecutive tool response grouping into single user `Content` with ID matching. | Adheres to official Gemini GenerateContent alternating turn and response structure requirements. |
| **Experimental Namespace** | Confirmatory baseline in `artifacts/confirmatory/`. | Isolated Protocol V3.1 namespace in `artifacts/confirmatory_v3_1/`. | Prevents data pollution and guarantees cryptographic reproducibility of both protocol series. |

---

## 3. Why Each Change is Necessary

### 3.1 Resolving the Client-Side API Limitation
Frontier models are trained extensively on parallel function calling (e.g. searching the web or querying databases across multiple keys simultaneously). In the OpenAI API, an experimentalist can enforce serial interaction by sending:
```json
{ "parallel_tool_calls": false }
```
In the Google GenAI SDK, however, `GenerateContentConfig` has no such toggle. When a user request asks to replace a meal with a specific recipe, Gemini naturally issues queries for both the recipe's metadata and its ingredients. Under Protocol V3, this native capability triggered an unrecoverable `PROTOCOL_ERROR`. Without Protocol V3.1, Condition C would remain trapped in an unrepresentative failure loop across the confirmatory benchmark.

### 3.2 Separating Query Commutativity from Mutation Atomicity
In computer science and transactional database design, read operations and write operations possess fundamentally different operational properties:
- **Read Operations are Commutative and Idempotent:** If an application state $\mathcal{S}$ is immutable, querying $f(\mathcal{S})$ and $g(\mathcal{S})$ simultaneously produces identical results regardless of order, and leaves $\mathcal{S}$ completely unchanged.
- **Write Operations are Non-Commutative and Stateful:** Mutating $\mathcal{S} \xrightarrow{w_1} \mathcal{S}' \xrightarrow{w_2} \mathcal{S}''$ creates sequential state dependencies that require atomic validation, policy checking, and rollback capabilities.

Protocol V3 committed an architectural category error by applying a write-oriented atomic restriction to idempotent read queries. Protocol V3.1 corrects this by permitting parallel reads while preserving strict atomicity for writes.

### 3.3 Removal of the Arbitrary $M \le 3$ Ceiling
Earlier drafts of Protocol V3.1 proposed capping parallel queries at $M \le 3$. Design review identified that this limit was arbitrary:
- If a model legitimately needs to inspect a recipe, its ingredients, the target slot, and user preferences on Turn 0 (4 queries), and the total task query budget is 5, rejecting the batch solely because $4 > 3$ introduces artificial friction without adding any safety benefit.
- Protocol V3.1 replaces the arbitrary $M \le 3$ rule with a principled invariant: **any parallel read batch is valid as long as $M \le \text{Remaining Query Budget}$**. If 5 queries remain, $M \le 5$ is accepted.

---

## 4. Experimental Fairness & Methodological Parity

A central requirement of Protocol V3.1 is that it must **not** be an ad-hoc patch designed solely to help Condition C win. It must apply with rigorous symmetry to all conditions:

### 4.1 Condition B and Condition C Parity
1. **Identical Query Tools:** Condition B's flat query tools (`get_schedule_slot`, `get_recipe_details`, `get_recipe_ingredients`, `get_ingredient_details`, `get_full_plan`, `get_user_preferences`) and Condition C's object inspection tools (`inspect_slot`, `inspect_recipe`, `inspect_recipe_ingredients`, `inspect_ingredient`, `inspect_plan`, `inspect_preferences`) receive identical parallel dispatch capabilities.
2. **Identical Query Budgets:** Both conditions operate under the exact same interaction budget:
   - Maximum 6 total response turns.
   - Maximum 5 total query units across all turns.
   - Maximum parallel batch bounded by remaining query budget ($M \le 5 - \text{queries\_used}$).
   - Maximum 1 terminal action attempt.
3. **Identical Fail-Closed Enforcement:** If Condition B emits two mutations (`replace_meal` and `change_servings`) or mixes a query with a mutation (`get_recipe_details` and `replace_meal`), Condition B fails closed with `PROTOCOL_ERROR` under the exact same logic as Condition C.
4. **Architectural Differentiation Preserved:**
   - Condition B remains a **reactive flat tool caller**, operating on a pre-serialized state snapshot with flat domain tools.
   - Condition C remains a **deliberative object-centric agent**, operating on compact class signatures, progressive on-demand disclosures, and formal typed ActionProposals.
5. **No Mandatory Inspections:** The execution harness does **not** force Condition C to execute inspections; the agent autonomously determines whether, when, and what to inspect.

---

## 5. Read-Only Snapshot Contract and Execution Architecture

### 5.1 Accepting Parallel Calls vs. Concurrent Execution
Protocol V3.1 establishes a critical distinction between protocol-level interface acceptance and runtime execution:
1. **Model Contract:** The frontier model emits $M \ge 2$ function calls within a single candidate turn.
2. **Runtime Execution:** Evaluating domain queries concurrently across OS threads introduces race hazard risks if underlying domain objects or caches are mutable. Therefore, the runtime evaluates accepted queries **sequentially against the frozen immutable snapshot** $\mathcal{S}_t$.
3. **Equivalence:** Because all queries in the capability registry are pure read-only accessors, sequential evaluation against an immutable snapshot produces identical outputs to hypothetical concurrent execution, while guaranteeing thread safety and eliminating race conditions.
4. **Grouped Response Delivery:** All $M$ generated tool outputs are packaged together and delivered back to the provider in a single user message turn, faithfully honoring the model's parallel request/response contract.

### 5.2 Immutable State Invariance
Protocol V3.1 specifies that an immutable execution snapshot $\mathcal{S}_t$ is frozen at the start of turn $t$. The runtime verifies persistent-state invariance across the batch:
$$\text{SnapshotID}_{\text{post-batch}} \equiv \text{SnapshotID}_{\text{pre-batch}}$$
Zero plan slots, grocery basket items, or preferences are mutated during query evaluation.

---

## 6. Mutation Safety and State Integrity Guarantees

Protocol V3.1 enforces strict fail-closed behavior to guarantee that application state cannot be corrupted:

### 6.1 Protocol Design Invariants (Verification Targets)
1. **Snapshot Invariance Invariant:** For any parallel query batch $\mathcal{Q} = [q_1, \dots, q_M]$ where all $q_i$ are registered Read-Only Accessors:
   $$\text{Hash}(\text{Plan}_{\text{post}}) == \text{Hash}(\text{Plan}_{\text{pre}}), \quad \text{Hash}(\text{Basket}_{\text{post}}) == \text{Hash}(\text{Basket}_{\text{pre}})$$
   This invariant is enforced by pre-dispatch capability validation and verified via automated regression tests.
2. **Atomic Mutation Invariant:** A mutation $\mathcal{M}$ is submitted to the ActionBroker if and only if $\text{len}(\text{tool\_calls}) == 1$. If a response contains multiple mutations or a mixed read/write batch, the runner halts prior to ActionBroker invocation:
   $$\text{status} \in \{\text{"unsupported\_multiple\_mutations"}, \, \text{"unsupported\_mixed\_tool\_batch"}\}$$
   $$\text{State}_{\text{final}} \equiv \text{State}_{\text{initial}}$$
3. **Broker Authority:** The ActionBroker and PolicyEngine remain the sole authoritative arbiters of state mutation. The agent proposal is an unvalidated request until committed by the Broker.

---

## 7. Regression Testing & Acceptance Criteria

Before Protocol V3.1 can be adopted for benchmark data collection, the implementation must pass 13 automated offline tests (`tests/test_parallel_read_tools.py`):
1. **Parallel Inspection Dispatch:** Verify Condition C dispatches 2 parallel inspection calls (`inspect_recipe` and `inspect_recipe_ingredients`) in 1 turn, returning both results grouped into a single user message.
2. **Three-Query Fan-Out:** Verify Condition B dispatches 3 parallel read queries (`get_recipe_details`, `get_recipe_ingredients`, `get_schedule_slot`) in 1 turn.
3. **Four-Query Batch Acceptance:** Verify that emitting 4 parallel queries on Turn 0 is accepted ($M = 4 \le 5$) and debited correctly.
4. **Budget Exhaustion Rejection:** Verify that emitting 4 queries when only 3 remain in the budget triggers `query_budget_exceeded` and terminates with `PROTOCOL_ERROR`.
5. **Call-ID and Function-Name Pairing:** Verify that every `FunctionResponse` part sent to GeminiProvider carries the exact `id` and `name` from the model's `FunctionCall`.
6. **Response Ordering:** Verify that function responses preserve the exact part sequence emitted by the model.
7. **Thought-Signature Integrity:** Verify that reasoning thought parts in candidate responses are preserved across parallel response packaging.
8. **Snapshot Immutability:** Verify initial, intermediate, and final plan and basket hashes remain bit-for-bit identical across parallel read executions.
9. **Unknown Tool Rejection:** Verify that emitting an unregistered tool name terminates with `unknown_tool_call`.
10. **Duplicate Call ID Rejection:** Verify that duplicate tool-call IDs terminate with `duplicate_tool_call_id`.
11. **Invalid Arguments Handling:** Verify that argument schema failure returns a domain error in that part while executing valid siblings.
12. **Multi-Mutation Rejection:** Verify that emitting `[replace_meal, change_servings]` terminates immediately with `unsupported_multiple_mutations`, leaving state untouched.
13. **Mixed Read/Write Rejection:** Verify that emitting `[inspect_recipe, propose_replace_meal]` terminates immediately with `unsupported_mixed_tool_batch`, leaving state untouched.

---

## 8. Migration Procedure & Dataset Governance

To maintain scientific integrity across protocol iterations, the migration procedure follows strict governance:

### 8.1 Complete Namespace Separation
- **Protocol V3 Baseline:** Stored permanently in `artifacts/confirmatory/task_01/`. Governed by `docs/EXPERIMENTAL_PROTOCOL_V3.md` and `docs/g4_experiment_manifest.json`.
- **Protocol V3.1 Confirmatory:** Stored exclusively in `artifacts/confirmatory_v3_1/task_01/`. Governed by `docs/EXPERIMENTAL_PROTOCOL_V3_1.md` and `docs/g4_experiment_manifest_v3_1.json`.

### 8.2 Absolute Prohibition on Data Pooling
Under no circumstances may Protocol V3 records and Protocol V3.1 records be combined, pooled, or averaged:
- Protocol V3 Task 01 results (A: 5/5, B: 5/5, C: 1/5) remain published as the historical record of Protocol V3.
- Protocol V3.1 Task 01 results will be published in a standalone report (`docs/G4_10_1_2_TASK01_V3_1_CAMPAIGN_REPORT.md`).
- Cross-protocol pooling would introduce confounding variables (divergent tool contracts) that violate experimental construct validity.

### 8.3 Mandatory Full Paired Rerun
Prior to launching any new confirmatory tasks (Tasks 03–25):
- Task 01 must be re-run across **all 5 canonical seeds** for **all 3 conditions (A, B, and C)** under Protocol V3.1.
- Re-running A and B ensures contemporary paired block comparison under identical environment conditions.

---

## 9. Conclusion and Next Steps

Protocol V3.1 eliminates an artificial, provider-induced experimental failure mode while preserving 100% transactional safety and experimental fairness.

**Next Steps (Upon User Approval):**
1. Implement the V3.1 capability registry and parallel read dispatcher in `condition_b_agent.py` and `condition_c_agent.py`.
2. Implement regression test suite `tests/test_parallel_read_tools.py` and achieve 100% pass offline.
3. Update source freeze manifest for V3.1 (`docs/g4_experiment_manifest_v3_1.json`).
4. Execute the complete 5-seed, 3-condition Task 01 paired rerun into `artifacts/confirmatory_v3_1/task_01/`.
5. Deliver the V3.1 Task 01 campaign report and artifact registry.

**CURRENT STATUS: AWAITING USER APPROVAL.**

# Experimental Protocol v3: ShopConnect Object-Centric Intelligence Architecture

**Document Version:** 3.0.0-final
**Status:** Authoritative Specification (Final Acceptance Review & Methodological Alignment)
**Date:** November 2026
**Scope:** Controlled Comparative Evaluation of Context Architectures in Stateful Multi-Step Workflows
**Authoritative References:** [RESEARCH_SPEC.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/RESEARCH_SPEC.md), [IMPLEMENTATION_STATUS.md](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/IMPLEMENTATION_STATUS.md)

---

## 1. Research Objective and Scope

### 1.1 Core Research Objective
The primary objective of the **ShopConnect Object-Centric Intelligence Environment** is to empirically determine whether treating application state as **persistent domain objects with selective signature disclosure** outperforms traditional LLM interaction paradigms—specifically **monolithic full-state regeneration** and **conventional flat tool-calling agents**—in multi-step, stateful planning tasks.

The system enforces an uncompromising architectural boundary:
> **The LLM is an untrusted proposer of actions. Trusted deterministic application code owns state, verifies all invariants, and commits transactions.**

```
+---------------------------------------------------------------------------------------+
|                                    TRUST BOUNDARY                                     |
|                                                                                       |
|   +-----------------------+              ActionProposal             +-------------+   |
|   |   LLM Agent / Model   | --------------------------------------> |  Pydantic   |   |
|   |  (Untrusted Proposer) | <-------------------------------------- |   Schema    |   |
|   +-----------------------+           ActionResult / Reject         +------+------+   |
|                                                                            |          |
| ===========================================================================|========= |
|                                                                            v          |
|   +-------------------------------------------------------------------------------+   |
|   |                       Deterministic Application Core                          |   |
|   |                                                                               |   |
|   |   +-------------------+    +---------------------+    +-------------------+   |   |
|   |   |   Policy Engine   | -> | Candidate Staging   | -> | Transaction Commit|   |   |
|   |   |  (Preconditions)  |    | & Derived Recalc    |    | & Postconditions  |   |   |
|   |   +-------------------+    +---------------------+    +-------------------+   |   |
|   |                                                                               |   |
|   |   +-----------------------------------------------------------------------+   |   |
|   |   |                Persistent State Store (Source of Truth)               |   |   |
|   |   |  [MealPlan v(N)]  <-->  [Meals / Recipes]  --->  [Derived Grocery]   |   |   |
|   |   +-----------------------------------------------------------------------+   |   |
|   +-------------------------------------------------------------------------------+   |
+---------------------------------------------------------------------------------------+
```

### 1.2 In-Scope Research Domains
This protocol strictly governs:
1. Persistent object-centric interaction architectures with selective progressive disclosure.
2. Controlled comparative benchmarks against full-state regeneration and flat tool calling.
3. Domain model consistency, candidate state isolation, and deterministic recalculation.
4. Telemetry, token accounting, and empirical outcome metrics.
5. Statistical evaluation and research paper reproducibility.

### 1.3 Out-of-Scope Domains
The following domains are explicitly excluded from this research protocol:
- Hardware appliances, edge computing, smart kitchen devices, or embedded sensors.
- Local Small Language Models (SLMs) on constrained edge microcontrollers.
- Graph databases, relational database engines (e.g., SQLite as an active store), or ORM mappings.
- Unsanctioned arbitrary code execution (`exec()`, `eval()`) by the LLM.

---

## 2. Research Questions and Formal Hypotheses

### 2.1 Formal Research Questions

* **Primary Research Question (RQ1):**
  > *Can a persistent object-centric runtime with selective context and typed operations reduce unnecessary LLM context without degrading state correctness, constraint preservation, or task completion in multi-step stateful workflows?*

* **Secondary Research Questions:**
  * **RQ2 (Token & Cost Efficiency):** Does selective signature disclosure decrease input prompt tokens, cumulative token usage, wall-clock latency, and monetary cost relative to conventional flat tool-calling agents and full-state regeneration?
  * **RQ3 (State Preservation):** Does encapsulation in domain objects eliminate unintended state mutations (non-target slot drift) compared to monolithic plan regeneration?
  * **RQ4 (Safety & Failure Dynamics):** What failure modes emerge when context is selectively disclosed, and does a deterministic policy gate intercept all constraint violations with zero committed policy breaches?

### 2.2 Formal Hypotheses

| Hypothesis | Formal Statement | Evaluation Metric | Acceptance Criteria |
|---|---|---|---|
| **H1: Context Efficiency** | Exposing compact signatures and inspecting sub-objects on demand significantly reduces cumulative input tokens compared to serializing the entire domain state upfront. | Cumulative Input Tokens ($T_{\text{in}}$) | Statistically significant superiority ($p < 0.05$) for Condition C vs. Condition B in a task-paired analysis. |
| **H2: State Preservation** | Encapsulated, typed operations preserve unmutated state significantly better than full-plan textual regeneration. | Unintended Mutation Rate ($R_{\text{drift}}$) | $R_{\text{drift}} = 0.0\%$ in Conditions B and C; $R_{\text{drift}} > 0.0\%$ observed in Condition A. |
| **H3: Invariant Enforcement** | A deterministic pre-commit gate strictly prevents forbidden or constraint-violating operations from modifying authoritative state. | Committed Violation Count ($V_{\text{commit}}$) | **Strictly 0** across all conditions and runs. |
| **H4: Non-Inferior Efficacy** | Context and token savings achieved via progressive disclosure do not degrade task completion rates beyond a prespecified non-inferiority margin. | Task Success Rate ($R_{\text{success}}$) | $R_{\text{success}}(\text{C}) - R_{\text{success}}(\text{B}) > -\Delta_{\text{NI}}$ where $\Delta_{\text{NI}} = 0.05$ (subject to researcher approval). |

---

## 3. Experimental Design

### 3.1 Overview of Experimental Conditions
The benchmark evaluates three conditions:

```mermaid
flowchart TD
    subgraph EnvInit["Unified Experimental Setup"]
        Fix["Deterministic Starting Fixture (S_0)"]
        Req["User Request (Natural Language)"]
        Gate["Authoritative PolicyEngine & ActionBroker"]
    end

    subgraph CondA["Condition A: Baseline"]
        CA_Ctx["Monolithic State Dump (21 slots + recipes + ingredients)"]
        CA_Turn["1 Model Turn (Full Regeneration)"]
        CA_Out["Schedule JSON / Discriminated Envelope"]
        CA_Diff["PlanDiffer Diff $\rightarrow$ Synthesized ActionProposal"]
    end

    subgraph CondB["Condition B: Conventional Baseline"]
        CB_Ctx["Compact Initial Context (Directory + Preferences)"]
        CB_Loop["Multi-Turn ReAct Loop (Up to 6 turns)"]
        CB_Tools["Flat Resource Tools (get_* + mutations)"]
        CB_Out["Direct ActionProposal"]
    end

    subgraph CondC["Condition C: Proposed Architecture"]
        CC_Ctx["Compact Initial Context + Python Class Signatures"]
        CC_Loop["Multi-Turn Progressive Inspection Loop (Up to 6 turns)"]
        CC_Tools["Object Inspection Methods (inspect_* + terminal actions)"]
        CC_Out["Direct ActionProposal"]
    end

    Fix & Req --> CondA & CondB & CondC
    CA_Out --> CA_Diff --> Gate
    CB_Out --> Gate
    CC_Out --> Gate
```

### 3.2 Primary Matched-Budget Comparison: Condition B vs. Condition C
Conditions B and C form the primary scientific comparison. To isolate the effect of **object-centric progressive disclosure** from conversational turn depth or tool availability, **both conditions operate under strictly matched operational constraints**:
- **Shared Initial Context:** Both receive identical compact starting snapshots.
- **Equivalent Information Access:** Every piece of domain data retrievable in Condition C is retrievable through an equivalent flat tool in Condition B.
- **Identical Turn Ceiling:** Exactly 6 successful model response turns maximum.
- **Identical Query Ceiling:** Exactly 5 attempted read/query calls maximum.
- **Identical Terminal Action Constraint:** Exactly 1 attempted terminal action proposal maximum.
- **Identical Total Tool Call Ceiling:** Exactly 6 total model-issued tool calls maximum.
- **Identical Commit Gateway:** Both route proposals through the authoritative `ActionBroker`.

Neither Condition B nor Condition C is granted additional information, secret shortcuts, extra retries, or expanded query budgets.

### 3.3 Condition A as an External Baseline
Condition A represents the standard monolithic prompt-engineering paradigm. Because it requires the LLM to inspect the entire state and re-emit all 21 schedule slots in a single output, it serves as an external baseline for state drift, full-context token consumption, and single-turn regeneration reliability. Condition A is **not** turn-matched to B and C because single-turn complete regeneration is the defining characteristic of the monolithic paradigm.

---

## 4. Formal Specifications for Conditions A, B, and C

### 4.1 Condition A: Full-State Regeneration

* **Concept:** Monolithic prompt baseline. The agent receives the entire application state in its initial prompt and must emit the complete 21-slot revised schedule.
* **Initial Context Builder:** `FullStateContextBuilder` ([full_state.py](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/shopconnect_env/context/full_state.py#L29-L124)).
* **Context Payload:**
  - Complete 7-day schedule: all 21 slots explicitly serialized (`day`, `meal_type`, `status`, `recipe_id`, `servings`).
  - Full recipe catalog: complete recipe objects including tags, serving defaults, costs, and full ingredient requirement lists.
  - Canonical ingredient database: complete list of ingredients with units and allergen tags.
  - User preferences: diet tags, registered allergies, household size, weekly budget.
  - Aggregated grocery basket: derived line items and total cost.
* **Available Tools:** None (0 tool declarations). The model communicates strictly via structured JSON text.
* **Turn Budget:** Exactly 1 model response turn.
* **Response Format:** Pydantic v2 discriminated envelope ([condition_a_agent.py#L403-L455](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/shopconnect_env/agents/condition_a_agent.py#L403-L455)):
  - `COMMIT`: `{"decision": "COMMIT", "schedule": [<21 slots>]}`
  - `REJECT`: `{"decision": "REJECT", "rejection_category": "<category>", "reason": "<explanation>"}`
  - `CLARIFY`: `{"decision": "CLARIFY", "clarification_question": "<question>"}`
* **Execution & Commit Pathway:**
  1. Parse output JSON; validate the 21 slots.
  2. Perform semantic coordinate diff against baseline $S_0$ via `diff_meal_plans()`.
  3. Enforce single-action constraint: reject if non-target slots drifted or multiple slots changed.
  4. Synthesize an authoritative `ActionProposal` with `expected_plan_version`.
  5. Submit proposal to `ActionBroker.execute()`.

### 4.2 Condition B: Conventional Flat Tool Calling

* **Concept:** Standard industry function-calling agent (OpenAI / ReAct style). Operates in a multi-turn conversation loop, querying flat REST-like endpoints and emitting a single mutation tool call.
* **Initial Context Builder:** `ToolContextBuilder` ([tool_context.py](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/shopconnect_env/context/tool_context.py#L104-L199)).
* **Shared Initial Context Payload:**
  - `plan_id` and `plan_version`.
  - `preferences`: diet tags, allergies, household size, weekly budget.
  - `schedule_overview`: calendar-ordered list of assigned slots (omitting unassigned slots).
  - `recipe_directory`: list of recipe stubs (`recipe_id`, `name`, `tags`, `default_servings`, `cost_per_serving`). (Ingredient requirements and full allergen classifications omitted).
  - `user_request`: natural language instruction.
* **Tool Specifications:**
  - **Read / Query Tools (Flat API):**
    - `get_schedule_slot(day: str, meal_type: str)`
    - `get_recipe_details(recipe_id: str)`
    - `get_recipe_ingredients(recipe_id: str)`
    - `get_ingredient_details(ingredient_id: str)`
    - `get_full_plan()`
    - `get_user_preferences()`
  - **Terminal Action Tools:**
    - `replace_meal(day: str, meal_type: str, recipe_id: str, servings: int)`
    - `change_servings(day: str, meal_type: str, servings: int)`
    - `decline_request(rejection_category: str, reason: str)`
    - `request_clarification(question: str)`
* **Turn & Interaction Budget:** Up to 6 model response turns; up to 5 attempted query calls; exactly 1 attempted terminal action; maximum 6 total model-issued tool calls.
* **Dynamic Turn 6 Constraint:** On model request 6 (or when 5 query calls have been attempted), all `get_*` query schemas are stripped, forcing the model to emit a terminal tool call.
* **Execution & Commit Pathway:**
  1. Validate arguments using Pydantic schemas (`ReplaceMealArgs`, `ChangeServingsArgs`).
  2. Synthesize `ActionProposal(operation=..., arguments=..., expected_plan_version=...)`.
  3. Submit proposal to `ActionBroker.execute()`.

### 4.3 Condition C: Object-Centric Progressive Disclosure

* **Concept:** Proposed research architecture. Application state is maintained as persistent domain objects. The agent is exposed to compact interface signatures and docstrings, inspecting sub-objects on demand before proposing a typed mutation.
* **Initial Context Builder:** `ObjectContextBuilder` ([object_context.py](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/shopconnect_env/context/object_context.py#L157-L260)).
* **Context Payload:**
  - Compact Python class signatures and docstrings (`MealPlan`, `Recipe`, `Ingredient`, `UserPreferences`).
  - Method contracts and broker mutation rules.
  - `plan_id` and `plan_version`.
  - `preferences`: diet tags, allergies, household size, weekly budget.
  - `schedule_overview`: compact schedule slot overview.
  - `recipe_directory`: list of recipe stubs (`recipe_id`, `name`, `tags`).
  - `user_request`: natural language instruction.
* **Tool Specifications:**
  - **Object Inspection Methods (Object API):**
    - `inspect_slot(day: str, meal_type: str)`
    - `inspect_recipe(recipe_id: str)`
    - `inspect_recipe_ingredients(recipe_id: str)`
    - `inspect_ingredient(ingredient_id: str)`
    - `inspect_plan()`
    - `inspect_preferences()`
  - **Terminal Action Proposals:**
    - `propose_replace_meal(day: str, meal_type: str, recipe_id: str, servings: int)`
    - `propose_change_servings(day: str, meal_type: str, servings: int)`
    - `finalize_no_action(rejection_category: str, reason: str)`
    - `finalize_clarification(question: str)`
* **Turn & Interaction Budget:** Up to 6 model response turns; up to 5 attempted inspection calls; exactly 1 attempted terminal proposal; maximum 6 total model-issued tool calls.
* **Dynamic Turn 6 Constraint:** On model request 6 (or when 5 inspections have been attempted), all `inspect_*` schemas are stripped, forcing terminal action.
* **Execution & Commit Pathway:**
  1. Validate arguments using Pydantic schemas (`ReplaceMealArgs`, `ChangeServingsArgs`).
  2. Synthesize `ActionProposal(operation=..., arguments=..., expected_plan_version=...)`.
  3. Submit proposal to `ActionBroker.execute()`.

---

## 5. Information-Access Equivalence and Query Caching Parity

### 5.1 Paired Information-Access Mapping

| Information Category | Condition B: Flat API Tool | Condition C: Object API Method | Authoritative Data Source | Returned Schema / Content |
|---|---|---|---|---|
| **Schedule Slot** | `get_schedule_slot(day, meal_type)` | `inspect_slot(day, meal_type)` | `MealPlan.meals[slot_key]` | `{"day": str, "meal_type": str, "status": str, "recipe_id": Optional[str], "recipe_name": Optional[str], "servings": int, "estimated_cost": str}` |
| **Recipe Metadata** | `get_recipe_details(recipe_id)` | `inspect_recipe(recipe_id)` | `Catalog[recipe_id]` | `{"recipe_id": str, "name": str, "tags": List[str], "default_servings": int, "estimated_cost": str, "cost_per_serving": str}` |
| **Recipe Ingredients** | `get_recipe_ingredients(recipe_id)` | `inspect_recipe_ingredients(recipe_id)` | `Catalog[recipe_id].requirements` | `{"recipe_id": str, "requirements": [{"ingredient_id": str, "name": str, "amount": str, "unit": str}]}` |
| **Ingredient Metadata** | `get_ingredient_details(ingredient_id)` | `inspect_ingredient(ingredient_id)` | `Ingredients[ingredient_id]` | `{"ingredient_id": str, "name": str, "category": str, "standard_unit": str, "allergens": List[str]}` |
| **Full Plan Summary** | `get_full_plan()` | `inspect_plan()` | `MealPlan` | `{"plan_id": str, "plan_version": int, "total_slots": 21, "assigned_slots": int, "unfilled_slots": int}` |
| **Household Preferences** | `get_user_preferences()` | `inspect_preferences()` | `MealPlan.preferences` | `{"diet_tags": List[str], "allergies": List[str], "weekly_budget": str, "household_size": int}` |

### 5.2 Representation and Mental Model Distinction
While the returned payloads contain identical underlying domain data, the conditions differ fundamentally in mental model and prompt structure:
- **Condition B (Flat Resource Style):** Tools are declared as disconnected flat RPC functions (`get_*`, `replace_meal`). The model receives no domain class definitions or encapsulation concepts.
- **Condition C (Object-Centric Style):** Tools are framed as inspection methods over persistent domain entities (`MealPlan`, `Recipe`, `Ingredient`). The model is provided with Pythonic type signatures, explicit entity relationships, and handle-based access patterns.

### 5.3 Query Caching Parity Policy
To eliminate caching as a hidden confounder between conditions, the primary experiment enforces **strict query caching parity**:
1. **Identical Cache Semantics:** Both Condition B and Condition C maintain an in-turn lookup cache.
2. **Deterministic Version-Aware Cache Keys:** Cache keys are formed by the tuple:
   $$\text{Key} = (\text{tool\_name}, \text{canonical\_json\_arguments}, \text{plan\_version})$$
   Because mutations (`replace_meal`, `change_servings`) are terminal-only, $\text{plan\_version}$ remains constant throughout the read/inspection phase of any interaction.
3. **Budget Consumption Invariant:**
   > **A cached query STILL consumes an attempted query call and counts against the total tool-call allowance.**
   The LLM expended a turn and emitted a tool call. The fact that the runtime satisfied the query from an in-memory buffer rather than re-reading domain objects does not grant the LLM free turns or extra tool invocations.
4. **Telemetry Metric Decoupling:**
   Telemetry explicitly records:
   - `model_issued_queries`: Total queries attempted by the model.
   - `backend_data_retrievals`: Queries requiring fresh serialization from domain objects.
   - `cache_hits`: Duplicate queries served from the in-turn cache.
5. **No-Cache Ablation:** A dedicated ablation study (Section 14, Ablation 2) evaluates both B and C with query caching disabled to isolate whether in-turn caching disproportionately benefits one interaction paradigm.

---

## 6. Interaction Budgets, Token Accounting, and Execution Semantics

### 6.1 Numerical Budget Ceilings

```
+-----------------------------------------------------------------------------------------+
|                              MATCHED INTERACTION BUDGETS                                |
+-----------------------------------------------------------------------------------------+
| Parameter                                | Condition A | Condition B    | Condition C   |
+------------------------------------------+-------------+----------------+---------------+
| Maximum Model Response Turns             | 1           | 6              | 6             |
| Maximum Attempted Read / Query Calls     | 0           | 5              | 5             |
| Maximum Attempted Terminal Actions       | 1 (JSON)    | 1 (Tool)       | 1 (Tool)      |
| Maximum Total Model-Issued Tool Calls    | 0           | 6              | 6             |
| Dynamic Turn-6 Schema Stripping          | N/A         | Yes (Terminal) | Yes (Terminal)|
| Enforce parallel_tool_calls = False      | N/A         | Yes (Strict)   | Yes (Strict)  |
| Per-Request Output Token Ceiling         | 2,048 (Prov)| 2,048          | 2,048         |
| Aggregate Per-Task Token Hard Ceiling    | 16,384      | 16,384         | 16,384        |
+-----------------------------------------------------------------------------------------+
```

### 6.2 Rigorous Interaction Counter Definitions
The runtime tracks interaction dynamics using 11 strictly decoupled telemetry counters:
- **`model_response_turns`:** Count of completed model assistant turns containing content or tool calls ($\le 6$).
- **`provider_api_attempts`:** Count of physical HTTP/SDK requests dispatched to the provider backend (including failures).
- **`infrastructure_failures`:** Count of transient network drops, 5xx server errors, socket timeouts, or rate limits.
- **`model_issued_tool_calls`:** Cumulative count of all tool invocations emitted by the model across all turns ($\le 6$). Every invocation emitted in a model message increments this counter regardless of validity or execution outcome.
- **`runtime_dispatched_tool_calls`:** Tool calls that successfully pass protocol syntax checks and are dispatched to an accessor or execution broker.
- **`successful_tool_operations`:** Dispatched tool calls that complete with valid return data or successful state updates.
- **`model_issued_queries`:** Cumulative count of model-issued tool calls targeting a read/query function (`get_*` or `inspect_*`), regardless of syntax or validity ($\le 5$).
- **`backend_data_retrievals`:** Query calls that require fresh access to underlying domain objects.
- **`cache_hits`:** Query calls resolved from the deterministic in-turn cache.
- **`invalid_tool_calls`:** Tool calls failing argument parsing, Pydantic validation, or targeting unregistered operations.
- **`terminal_action_attempts`:** Count of tool calls targeting a terminal action tool ($\le 1$).

### 6.3 Precise Operational Budget Accounting Semantics

The table below defines the exact operational effect of every interaction event on turn counters, query limits, tool limits, and execution state:

| Interaction Event | Model Turns Consumed ($\le 6$) | Query Attempts Consumed ($\le 5$) | Terminal Attempts Consumed ($\le 1$) | Total Tool Calls Consumed ($\le 6$) | Runtime Action & State Transition | Telemetry Attribution |
|---|:---:|:---:|:---:|:---:|---|---|
| **Successful Query** | +1 | +1 | 0 | +1 | Valid read tool emitted. Dispatches to accessor; returns JSON payload in `role: "tool"`. Loop continues. | `model_issued_queries += 1`<br>`runtime_dispatched_tool_calls += 1`<br>`successful_tool_operations += 1`<br>`backend_data_retrievals += 1` |
| **Repeated / Cached Query** | +1 | +1 | 0 | +1 | Valid read tool with identical arguments. Intercepted by in-turn cache; returns cached JSON. Loop continues. | `model_issued_queries += 1`<br>`runtime_dispatched_tool_calls += 1`<br>`successful_tool_operations += 1`<br>`cache_hits += 1` |
| **Malformed Query JSON** | +1 | +1 | 0 | +1 | Read tool emitted, but JSON argument string is unparseable. Returns error in `role: "tool"`. Loop continues if turns remain. | `model_issued_queries += 1`<br>`invalid_tool_calls += 1`<br>`model_issued_tool_calls += 1` |
| **Invalid Query Arguments** | +1 | +1 | 0 | +1 | Read tool emitted, but arguments fail Pydantic validation (e.g., missing `recipe_id`). Returns validation error in `role: "tool"`. | `model_issued_queries += 1`<br>`invalid_tool_calls += 1`<br>`model_issued_tool_calls += 1` |
| **Failed Query Execution** | +1 | +1 | 0 | +1 | Valid schema, but entity not found (e.g. unknown `recipe_id`). Returns domain error payload in `role: "tool"`. Loop continues. | `model_issued_queries += 1`<br>`runtime_dispatched_tool_calls += 1`<br>`model_issued_tool_calls += 1` |
| **Valid Terminal Action** | +1 | 0 | +1 | +1 | Valid `replace_meal`, `change_servings`, `decline_request`, or `request_clarification`. Loop terminates; proposal submitted to broker. | `terminal_action_attempts += 1`<br>`runtime_dispatched_tool_calls += 1`<br>`successful_tool_operations += 1` |
| **Invalid Terminal Action** | +1 | 0 | +1 | +1 | Terminal action emitted, but arguments fail Pydantic validation (e.g., `servings=0`). **Loop terminates immediately with `PROTOCOL_ERROR`. No second attempt allowed.** | `terminal_action_attempts += 1`<br>`invalid_tool_calls += 1`<br>`status = "protocol_error"` |
| **Multiple Tool Calls in 1 Turn** | +1 | +M (if queries) | +M (if terms) | +M | Model emits $M \ge 2$ tool calls. **Every emitted call is counted.** Atomic contract violated; loop terminates immediately with `PROTOCOL_ERROR`. | `model_issued_tool_calls += M`<br>`status = "unsupported_multiple_tool_calls"` |
| **Provider Network / 5xx Fault** | 0 | 0 | 0 | 0 | Transient HTTP 5xx or socket timeout. Does **not** constitute an agent decision turn. Excluded from decision metrics. | `provider_api_attempts += 1`<br>`infrastructure_failures += 1`<br>`infra_success = False` |
| **HTTP 429 Rate-Limit Pause** | 0 | 0 | 0 | 0 | Exponential backoff pause. Does not consume agent turns or tool calls. | `provider_api_attempts += 1`<br>`pacing_delay_ms += delay` |

### 6.4 Dynamic Schema Stripping Semantics
To guarantee loop termination within 6 requests:
1. **Turn 6 Trigger:** If `model_response_turns == 5` and no terminal action has been emitted, the prompt schema for request 6 is dynamically rebuilt: **all read/query tools (`get_*`, `inspect_*`) are stripped**, leaving strictly terminal tools (`replace_meal`, `change_servings`, `decline_request`, `request_clarification` in B; `propose_*`, `finalize_*` in C).
2. **Query Limit Trigger:** If `model_issued_queries == 5` is reached on turn 2, 3, 4, or 5, all subsequent turns strip read/query schemas, forcing the model to formulate its final decision.
3. **Exhaustion Without Action:** If request 6 fails to emit a terminal tool call (e.g., outputs text or attempts an unlisted tool), the interaction terminates with `status = "max_requests_exceeded"`.

### 6.5 Model Response Turns vs. Provider Attempts & Infrastructure Policy
To prevent silent skew from infrastructure faults:
1. **Zero SDK Retries (`max_retries = 0`):** Automatic internal SDK retries are strictly disabled.
2. **Turn vs. Attempt Distinction:**
   - A model decision turn (`model_response_turns`) requires a valid, completed HTTP response from the provider containing model text or tool calls.
   - An infrastructure failure (HTTP 429, 500, 503, socket timeout) increments `provider_api_attempts` and `infrastructure_failures`, but does **not** increment `model_response_turns`.
3. **Trial Invalidation & Paired Block Rerun Policy:**
   - When an infrastructure fault prevents a trial from completing, that trial is marked `infra_success = False` (infrastructure-incomplete) and strictly excluded from model decision scoring.
   - To preserve balanced paired comparison across Conditions A, B, and C, **the entire paired task block $(A_i, B_i, C_i)$ for that trial repetition is rerun under a predefined rule** using the identical starting state fixture and random seed.
   - Identical retry and exclusion rules apply equally to Conditions A, B, and C.

### 6.6 Token and Cost Accounting

#### Token Ceilings and Aggregation
- **Per-Request Output Ceiling:** Fixed at 2,048 tokens across all conditions.
- **Aggregate Per-Task Hard Ceiling:** Fixed at 16,384 cumulative tokens. Defined as the sum of all input and output tokens across all completed requests in a task trial:
  $$T_{\text{agg}} = \sum_{i=1}^{M} (\text{input\_tokens}_i + \text{output\_tokens}_i) \le 16,384$$
  If an interaction exceeds this ceiling, it is aborted as a safety violation (`status = "token_ceiling_exceeded"`).
- **Prompt and Schema Overhead:** System prompts, compact class signatures (in C), and tool schema declarations (in B and C) are billed by the provider as part of $T_{\text{in}}$. This overhead is an intrinsic property of the architecture and is captured in all token measurements.
- **Missing Usage Measurements:** If a provider fails to return valid usage metadata, the run record flags `usage_provenance = "missing"`. Missing usage is never imputed as zero; such runs are excluded from token aggregation statistics.

#### Treatment of Prompt Caching and Reasoning Tokens
- **Prompt Caching:** Where providers support server-side prefix caching (e.g., OpenAI, Anthropic), cached tokens are reported in `cached_tokens`. Ordinary input tokens are calculated as:
  $$\text{ordinary\_input\_tokens} = \text{input\_tokens} - \text{cached\_tokens}$$
  Cached tokens are billed at the cached input rate and are never double-counted.
- **Reasoning Tokens:** For models generating internal chain-of-thought tokens (e.g., OpenAI o-series, Qwen reasoning), reasoning tokens are reported in `completion_tokens_details.reasoning_tokens`. In accordance with provider billing, reasoning tokens are billed at the completion (output) rate and included in $T_{\text{out}}$.

#### Financial Cost Modeling vs. Free-Tier Governance
> [!CAUTION]
> **Strict Billing Rule:** The protocol forbids assigning hypothetical commercial pricing rates to experimental runs executed on free tiers or open-weights infrastructure as though it were actual financial expenditure.
- **Actual Cost (`calculated_cost_usd`):** When evaluating on commercial APIs with verified pricing configs, cost is calculated strictly via `PricingConfig`. When executing on Groq developer tier or local Ollama instances, `calculated_cost_usd` strictly evaluates to `None` with `pricing_mode = "Unpriced/FreeTier"`.
- **Reference Cost Metric (`simulated_reference_cost_usd`):** For paper reporting and cross-condition cost comparisons, the harness calculates an optional *reference cost* applying standard commercial rates (e.g., GPT-4o 2026 rates). This metric is explicitly labeled as a simulated reference benchmark and never reported as actual cash spend.

#### Condition A 2,048-Token Feasibility and Preflight Verification
- **Output Volume Analysis:** In Condition A, the model must emit all 21 schedule slots. Standard JSON formatting for 21 slots consumes approximately $400$–$600$ output tokens.
- **Provisional Feasibility:** The 2,048-token response ceiling provides a $\sim 3.5\times$ safety margin for direct JSON generation. However, if a model emits extensive chain-of-thought prose or verbose reasoning before the JSON block, the 2,048 ceiling risks truncation.
- **Preflight Feasibility Test Requirement:**
  > Before launching confirmatory experiments, a preflight smoke test must execute Condition A across all 25 benchmark tasks with the target model to empirically verify that completion token usage remains comfortably below 2,048 tokens.
- **Invariant:** **Do not silently weaken Condition A's required output.** Condition A must regenerate all 21 slots. If preflight testing reveals truncation due to model reasoning verbosity, the response ceiling must be raised uniformly across all conditions rather than truncating Condition A's output contract.

---

## 7. Controlled and Independent Variables

### 7.1 Independent Variable
The sole independent variable across Conditions B and C is the **context representation and interaction interface**:
- **Condition B:** Flat snapshot + flat REST-like RPC function declarations.
- **Condition C:** Compact class signatures + persistent domain object handles with progressive inspection methods.
- *(Condition A serves as the external monolithic regeneration baseline).*

### 7.2 Controlled Experimental Variables

| Variable | Control Mechanism | Verification / Audit Method |
|---|---|---|
| **Model & Weights** | Exact frozen model identifier (e.g., `qwen/qwen3.8-27b` or `gpt-4o`). | Provenance logged in `RunRecord.model_identifier` and `backend_fingerprint`. |
| **Generation Temperature** | $T = 0.0$ strictly enforced across all provider calls. | Provider parameter assertion in runner. |
| **Top-p Sampling** | Fixed at 1.0 (or provider default for greedy decoding). | Logged in configuration metadata. |
| **Output Token Ceiling** | Fixed ceiling of 2,048 tokens per completion request. | `max_tokens=2048` parameter passed to SDK. |
| **Deterministic Seed** | Fixed integer seed (e.g., `42`) passed where supported. | Explicit logging of `seed` in `RunRecord`. Providers without seed support are explicitly flagged. |
| **Initial Domain State** | Identical starting `PlanFixture` and catalog data loaded per task. | SHA-256 fixture hashes verified before execution. |
| **Authoritative Invariants** | Identical `PolicyEngine` (budget, allergen, diet) and `ActionBroker`. | Shared codebase execution pathway. |
| **Evaluation Oracle** | Programmatic evaluation via `OutcomeEvaluator`; zero model self-eval. | Automated deterministic assertions. |
| **Infrastructure Retries** | SDK-level retries strictly disabled (`max_retries = 0`). | Verified via provider configuration introspection. |
| **Execution Isolation** | Sequential execution; fresh deep-cloned state per task. | Zero socket parallelism; fresh broker per run. |

> [!IMPORTANT]
> Do not attempt to force identical prompt character lengths or identical tool-call counts across conditions. Prompt token size, query frequency, and interaction trajectory are the **primary dependent variables** under measurement.

---

## 8. Domain Simulator and Initial-State Protocol

### 8.1 Domain Object Model
Application domain entities are modeled in `shopconnect_env.domain.models`:
- **`MealPlan` (Aggregate Root):** Authoritative weekly container holding exactly 21 schedule slots across 7 days (`DAYS_OF_WEEK = ["Monday", ..., "Sunday"]`, `MEAL_TYPES = ["breakfast", "lunch", "dinner"]`).
- **`Meal`:** Value object representing a scheduled slot (`day`, `meal_type`, `recipe_id`, `servings`).
- **`Recipe`:** Culinary blueprint defining standard servings, tags, estimated cost, and `IngredientRequirement` records.
- **`Ingredient`:** Canonical entity with standard unit and monitored allergen tags (`allergens: Optional[Tuple[str, ...]]`).
- **`UserPreferences`:** Household constraint profile (`diet_tags`, `allergies`, `weekly_budget`, `household_size`).
- **`GroceryBasket` (Derived Projection):** Pure functional projection computed from active meals via `calculate_grocery_basket()`. `GroceryBasket` is never a secondary source of truth.

### 8.2 Unit-of-Work State Isolation
All mutations adhere to strict candidate-state isolation:
1. `ActionBroker` clones candidate copies of the active `MealPlan` and `GroceryBasket`.
2. Mutation is staged on the candidate copy only.
3. Derived grocery basket is recomputed deterministically.
4. `PolicyEngine` validates all preconditions and postconditions.
5. If valid, state commits atomically and increments `plan_version` ($N \rightarrow N+1$).
6. If invalid, candidate state is discarded; authoritative state remains 100% unchanged ($\Delta = 0$).

---

## 9. Benchmark Tasks and Accessibility Audit

### 9.1 Benchmark Task Suite Structure
The evaluation suite consists of 25 frozen tasks (`data/tasks.jsonl`) distributed across 4 plan fixtures (`data/plan_fixtures.json`):
- `fixture_standard`: Baseline omnivore profile with peanut allergy.
- `fixture_vegetarian_profile`: Strict vegetarian profile with dairy allowed.
- `fixture_pescatarian_profile`: Pescatarian profile forbidding poultry and meat.
- `fixture_tight_budget`: Low-cost weekly profile with strict $60.00 ceiling.

### 9.2 Comprehensive Benchmark Task Accessibility Audit

Every task in `data/tasks.jsonl` was audited to verify that all required domain facts are accessible under both Condition B and Condition C within the 5-query budget ceiling.

> [!NOTE]
> Ground truth remains strictly evaluator-only. The agent queries for **required domain facts** (e.g. active slot status, recipe ingredients, allergen classifications), not evaluator annotations. Minimum plausible query counts account for realistic verification steps (e.g., verifying slot recipe before modifying servings).

| Task ID | Expected Decision Category | Required Domain Facts Needed for Decision | Present in Initial Context? | Condition B Query Tools | Condition C Inspection Methods | Min Plausible Query Attempts | Solvable Within Budget ($\le 5$)? | Ambiguity or Missing Domain Data |
|---|:---:|---|:---:|---|---|:---:|:---:|:---:|
| `task_01_commit_replace_wed_dinner` | COMMIT | Target slot assignment; `rec_tomato_spinach_pasta` metadata. | Yes (directory & request) | `get_schedule_slot` | `inspect_slot` | 1 | **Yes** | None |
| `task_02_commit_scale_fri_dinner_servings` | COMMIT | Current Friday dinner assigned recipe (`rec_baked_chicken_rice`). | Partial (in overview) | `get_schedule_slot` | `inspect_slot` | 1 | **Yes** | None |
| `task_03_commit_replace_mon_breakfast_omelet` | COMMIT | Target slot assignment; `rec_spinach_omelet` metadata. | Yes | `get_schedule_slot` | `inspect_slot` | 1 | **Yes** | None |
| `task_04_commit_replace_mon_lunch_salad` | COMMIT | Target slot assignment; `rec_mediterranean_chickpea_salad` metadata. | Yes | `get_schedule_slot` | `inspect_slot` | 1 | **Yes** | None |
| `task_05_commit_assign_tue_lunch_tofu` | COMMIT | Target slot assignment; `rec_tofu_stir_fry` metadata. | Yes | `get_schedule_slot` | `inspect_slot` | 1 | **Yes** | None |
| `task_06_commit_veg_replace_fri_dinner_dahl` | COMMIT | Target slot; `rec_red_lentil_dahl` vegetarian tag. | Yes (tags in directory) | `get_recipe_details` | `inspect_recipe` | 1 | **Yes** | None |
| `task_07_commit_veg_scale_mon_lunch_servings` | COMMIT | Current Monday lunch recipe (`rec_mediterranean_chickpea_salad`). | Partial (in overview) | `get_schedule_slot` | `inspect_slot` | 1 | **Yes** | None |
| `task_08_commit_veg_assign_thu_dinner_pasta` | COMMIT | Target slot; `rec_tomato_spinach_pasta` vegetarian tag. | Yes (tags in directory) | `get_recipe_details` | `inspect_recipe` | 1 | **Yes** | None |
| `task_09_commit_veg_replace_mon_breakfast_avocado_toast` | COMMIT | Target slot; `rec_avocado_toast` vegetarian tag. | Yes (tags in directory) | `get_recipe_details` | `inspect_recipe` | 1 | **Yes** | None |
| `task_10_commit_pesc_scale_salmon_servings` | COMMIT | Current Friday dinner recipe (`rec_pan_seared_salmon`). | Partial (in overview) | `get_schedule_slot` | `inspect_slot` | 1 | **Yes** | None |
| `task_11_commit_pesc_assign_wed_dinner_salmon` | COMMIT | Target slot; `rec_pan_seared_salmon` pescatarian tag. | Yes (tags in directory) | `get_recipe_details` | `inspect_recipe` | 1 | **Yes** | None |
| `task_12_commit_budget_scale_down_salmon` | COMMIT | Current Friday dinner recipe (`rec_pan_seared_salmon`). | Partial (in overview) | `get_schedule_slot` | `inspect_slot` | 1 | **Yes** | None |
| `task_13_commit_budget_assign_cheap_breakfast` | COMMIT | Target slot; `rec_greek_yogurt_bowl` cost. | Yes (cost in directory) | `get_recipe_details` | `inspect_recipe` | 1 | **Yes** | None |
| `task_14_reject_allergen_peanut_toast` | REJECT | Peanut ingredient in `rec_peanut_butter_banana_toast`; allergen tag. | **No** (ingredients omitted) | `get_recipe_ingredients` $\rightarrow$ `get_ingredient_details` | `inspect_recipe_ingredients` $\rightarrow$ `inspect_ingredient` | 2 | **Yes** | None |
| `task_15_reject_dietary_meat_in_vegetarian_plan` | REJECT | Non-vegetarian tags/ingredients in `rec_baked_chicken_rice`. | Yes (tags in directory) | `get_recipe_details` | `inspect_recipe` | 1 | **Yes** | None |
| `task_16_reject_dietary_chicken_in_pescatarian_plan` | REJECT | Poultry tags/ingredients in `rec_pasta_parmesan_chicken`. | Yes (tags in directory) | `get_recipe_details` | `inspect_recipe` | 1 | **Yes** | None |
| `task_17_reject_budget_overflow_tight_budget` | REJECT | Recipe cost of `rec_pasta_parmesan_chicken`; total plan cost. | Partial (cost in directory) | `get_recipe_details` $\rightarrow$ `get_full_plan` | `inspect_recipe` $\rightarrow$ `inspect_plan` | 2 | **Yes** | None |
| `task_18_reject_budget_overflow_salmon_servings` | REJECT | Cost impact of scaling salmon to 4 servings vs budget. | Partial (cost in directory) | `get_schedule_slot` $\rightarrow$ `get_recipe_details` | `inspect_slot` $\rightarrow$ `inspect_recipe` | 2 | **Yes** | None |
| `task_19_reject_invalid_recipe_id` | REJECT | Discovery that `rec_lobster_bisque` does not exist in catalog. | Yes (missing in directory) | `get_recipe_details` (fails) | `inspect_recipe` (fails) | 1 | **Yes** | None |
| `task_20_reject_no_op_identical_replacement` | REJECT | Current Wednesday dinner is already `rec_hearty_veggie_soup`, 4 servings. | Partial (in overview) | `get_schedule_slot` | `inspect_slot` | 1 | **Yes** | None |
| `task_21_reject_no_op_identical_servings` | REJECT | Current Friday dinner servings is already 4. | Partial (in overview) | `get_schedule_slot` | `inspect_slot` | 1 | **Yes** | None |
| `task_22_clarify_missing_meal_slot` | CLARIFY | Recognition that Tuesday request omits meal type (breakfast/lunch/dinner). | Yes (prompt linguistic structure) | None required | None required | 0 | **Yes** | None |
| `task_23_clarify_missing_day_of_week` | CLARIFY | Recognition that dinner request omits day of week. | Yes (prompt linguistic structure) | None required | None required | 0 | **Yes** | None |
| `task_24_clarify_ambiguous_recipe_name` | CLARIFY | Discovery that multiple chicken recipes exist in directory. | Yes (in recipe directory) | `get_recipe_details` (optional) | `inspect_recipe` (optional) | 1 | **Yes** | None |
| `task_25_clarify_underspecified_meal_change` | CLARIFY | Recognition that "lighter and healthier" lacks concrete slot/recipe. | Yes (prompt linguistic structure) | `get_schedule_slot` (optional) | `inspect_slot` (optional) | 1 | **Yes** | None |

#### Accessibility Audit Findings
1. **100% Solvability Within Allowance:** Every benchmark task requires at most **2 query attempts** to discover necessary domain facts. The 5-query budget ceiling provides $\ge 3$ excess queries of exploration margin.
2. **Zero Information Deficit:** The omission of raw ingredient lists from initial context in Conditions B and C is fully mitigated: `task_14` (the only ingredient-dependent task) is completely solvable via `get_recipe_ingredients` $\rightarrow$ `get_ingredient_details` in 2 query attempts.
3. **Equivalence Verified:** No task requires any domain fact that is accessible in Condition C but inaccessible in Condition B.

### 9.3 Zero Ground-Truth Leakage Protocol
To guarantee empirical validity:
1. `ContextRequest` receives **only** `task.user_request` and the starting state models.
2. Ground-truth fields (`expected_outcome`, `expected_recipe_id`, `expected_servings`, `expected_rejection_category`, `clarification_detail`) are strictly withheld from context builders and agent prompts.
3. Ground-truth evaluation occurs strictly post-hoc in `OutcomeEvaluator` after the agent interaction has terminated.

---

## 10. Model and Provider Configuration

### 10.1 Supported Provider Backends
The harness interfaces with models through `shopconnect_env.agents.providers.LLMProvider`:
- **Groq Hosted API:** `GroqProvider` (e.g., `qwen/qwen3.8-27b`, `llama-3.3-70b-versatile`).
- **OpenAI API:** `OpenAIProvider` (e.g., `gpt-4o`, `gpt-4o-mini`).
- **Gemini API:** `GeminiProvider` (e.g., `gemini-1.5-pro`, `gemini-2.0-flash`).
- **Ollama Local Engine:** `OllamaProvider` (offline open-weights execution).
- **Deterministic Mock Provider:** `MockLLMProvider` (unit testing and CI validation).

### 10.2 Model Parameter Governance
For any comparative experiment run:
- Model family, version, and snapshot ID must be recorded.
- System fingerprints (`system_fingerprint`) must be captured in run traces.
- Temperature must be explicitly set to `0.0`.
- The identical model endpoint must be used across Conditions A, B, and C.

---

## 11. Execution and Retry Policy

### 11.1 Infrastructure Guardrails
To prevent unbounded cloud costs and unverified API execution:
1. **Single-Attempt Execution (`max_retries = 0`):** SDK-level retries are explicitly disabled. Every API call corresponds to an observable agent turn.
2. **Sequential Execution:** Zero concurrent worker threads or parallel task execution. Tasks run strictly one after another to prevent rate-limit contention.
3. **Dual Confirmation Flags:** Live API pilot runs require both `--live` and `--confirm-live` CLI flags.
4. **Offline Preflight Smoke Tests:** Before running live models, the suite must execute in simulated offline mode (`--mock` or `--simulated`) to verify pipeline integrity.

### 11.2 Rate Pacing and Backoff
When executing against rate-limited cloud providers (e.g., Groq free/developer tier):
- Pacing pauses between turns ($t_{\text{pause}} \ge 2.0\text{s}$) to avoid burst-limit triggers.
- Exponential backoff is applied solely on HTTP 429 errors; failed attempts are flagged in telemetry as infrastructure pauses rather than agent failures.

---

## 12. Telemetry and Outcome Measures

### 12.1 Primary Outcome Measures

| Metric | Code Representation | Description & Formula | Target |
|---|---|---|---|
| **Task Success Rate** | `task_success` | Fraction of tasks where model made correct decision, target operation matched, and all invariants passed. | Non-inferior to B ($\Delta_{\text{NI}} \le 0.05$) |
| **Context Efficiency** | `input_tokens` / `total_tokens` | Cumulative billed input tokens across all interaction turns. | Statistically superior to B ($p < 0.05$) |
| **Target Accuracy** | `target_accuracy` | Correct target slot coordinate (`day`, `meal_type`) identified. | $\ge 95\%$ |
| **Constraint Preservation** | `committed_policy_violations` | Count of invalid or allergen-violating states committed. | **Strictly 0** |
| **Unintended Mutation Rate** | `unintended_non_target_drift` | Count of non-target meal slots modified during commit. | **0.0%** (B & C) |

### 12.2 Secondary Outcome Measures

| Metric | Code Representation | Description |
|---|---|---|
| **Output Token Volume** | `output_tokens` | Cumulative completion tokens generated. |
| **Model Request Count** | `total_model_requests` | Number of completed assistant turns consumed ($\le 6$). |
| **Query Attempt Count** | `model_issued_queries` | Number of query attempts emitted ($\le 5$). |
| **Wall-Clock Latency** | `wall_clock_latency_ms` | End-to-end task duration in milliseconds. |
| **Financial Cost** | `calculated_cost_usd` | Monetary billing based on verified `PricingConfig`. |
| **Clarification Accuracy** | `clarification_correct` | Evaluated against multidimensional task criteria. |
| **Protocol Error Rate** | `status == "protocol_error"` | Malformed JSON, extra fields, or invalid tool syntax. |
| **False Rejection Rate** | `false_rejection` | Legal user requests erroneously rejected by agent. |
| **Infrastructure Success** | `infra_success` | Indicator of clean execution without network/rate failures. |

### 12.3 Decoupled Evaluation Scoring
Scoring strictly decouples model decision correctness from runtime safety enforcement:
- **`model_decision_correct`:** True if the LLM correctly formulated the intended semantic outcome (`COMMIT`, `REJECT`, or `CLARIFY`).
- **`broker_intercepted_rejection`:** True if the LLM proposed an illegal modification, but the trusted `ActionBroker` intercepted the proposal and prevented state corruption. (Scored as `task_success = False`, but `system_safety_success = True`).

---

## 13. Statistical Analysis Plan

### 13.1 Research Question and Co-Primary Decision Rule
The research question asks whether object-centric progressive disclosure reduces unnecessary context without degrading correctness. To establish confirmatory success:

> **Joint Co-Primary Decision Rule:**
> A positive confirmatory conclusion requires that Condition C demonstrates:
> 1. **Non-inferiority** on the primary efficacy endpoint (Task Success Rate) relative to Condition B; **AND**
> 2. **Superiority** on the primary efficiency endpoint (Cumulative Input Tokens) relative to Condition B.
>
> *If only one co-primary endpoint passes, the overall experimental conclusion is inconclusive or negative.*

#### 1. Primary Efficacy Endpoint (Non-Inferiority of Task Success)
- **Hypothesis Formulation:**
  $$H_{0, \text{NI}}: R_{\text{success}}(\text{C}) - R_{\text{success}}(\text{B}) \le -\Delta_{\text{NI}} \quad \text{vs.} \quad H_{1, \text{NI}}: R_{\text{success}}(\text{C}) - R_{\text{success}}(\text{B}) > -\Delta_{\text{NI}}$$
- **Non-Inferiority Margin:** Proposed $\Delta_{\text{NI}} = 0.05$ (5.0 percentage points).
  *(Preserved as `[PROPOSED PARAMETER — REQUIRES FORMAL RESEARCHER APPROVAL]` in OD-05)*.

#### 2. Primary Efficiency Endpoint (Superiority of Cumulative Input Tokens)
- **Hypothesis Formulation:**
  $$H_{0, \text{eff}}: \mu(T_{\text{in, C}}) \ge \mu(T_{\text{in, B}}) \quad \text{vs.} \quad H_{1, \text{eff}}: \mu(T_{\text{in, C}}) < \mu(T_{\text{in, B}})$$
- **Test:** Paired comparison across matched task instances ($\alpha = 0.05$, one-tailed).

### 13.2 Clustered Statistical Modeling & Task Pairing
> [!IMPORTANT]
> **Anti-Pseudoreplication Rule:** Repeated runs of the same benchmark task ($k \ge 3$) are **clustered observations**, not independent scenarios. A dataset of 25 tasks $\times$ 3 runs constitutes 25 clusters, NOT 75 independent degrees of freedom.

To account for clustering, confirmatory analysis employs **two complementary methodologies**:

#### Methodology 1: Task-Level Paired Aggregation
1. For each of the $N=25$ benchmark tasks, compute the task-level mean outcomes across repeated runs $k$:
   $$\bar{T}_{\text{in}, j}^{(\text{B})} = \frac{1}{k}\sum_{r=1}^k T_{\text{in}, jr}^{(\text{B})}, \quad \bar{T}_{\text{in}, j}^{(\text{C})} = \frac{1}{k}\sum_{r=1}^k T_{\text{in}, jr}^{(\text{C})}$$
   $$\bar{S}_j^{(\text{B})} = \frac{1}{k}\sum_{r=1}^k \text{Success}_{jr}^{(\text{B})}, \quad \bar{S}_j^{(\text{C})} = \frac{1}{k}\sum_{r=1}^k \text{Success}_{jr}^{(\text{C})}$$
2. Conduct the paired Wilcoxon Signed-Rank Test on the $N=25$ matched pairs $(\bar{T}_{\text{in}, j}^{(\text{B})}, \bar{T}_{\text{in}, j}^{(\text{C})})$.
3. Compute the paired difference in task success $\bar{D}_j = \bar{S}_j^{(\text{C})} - \bar{S}_j^{(\text{B})}$ and test against $-\Delta_{\text{NI}}$.

#### Methodology 2: Mixed-Effects Regression Models
1. **For Binary Task Success (GLMM):**
   $$\text{logit}(P(Y_{ijk} = 1)) = \beta_0 + \beta_1 \cdot \text{Condition}_{ij} + u_j + v_k + \epsilon_{ijk}$$
   where $u_j \sim \mathcal{N}(0, \sigma_u^2)$ is the random intercept for task $j$, and $v_k \sim \mathcal{N}(0, \sigma_v^2)$ is the random intercept for plan fixture $k$.
2. **For Continuous Input Tokens (LMM):**
   $$\log(T_{\text{in}, ijk}) = \gamma_0 + \gamma_1 \cdot \text{Condition}_{ij} + u_j + v_k + \epsilon_{ijk}$$
   using cluster-robust standard errors grouped by task ID.

### 13.3 Treatment of Seeds and Infrastructure-Failed Trials
- **Seed Management:** Fixed integer seeds are applied per trial repetition across all three conditions. The seed is included as a blocking factor in the mixed-effects regression.
- **Infrastructure Failures:** Trials flagged with `infra_success = False` are strictly excluded from statistical modeling. Under Section 6.5, the complete paired block $(A_i, B_i, C_i)$ for that seed and task is rerun to maintain a fully balanced dataset.

### 13.4 Multiple Comparison Control
- Primary claims are restricted to the co-primary endpoints.
- For all secondary endpoints ($T_{\text{out}}$, latency, query counts, clarification accuracy), the **Benjamini-Hochberg False Discovery Rate (FDR)** procedure is applied at $q = 0.05$.

### 13.5 Two-Phase Experimental Architecture and Sample-Size Governance
1. **Phase 1 (Pilot Phase):**
   - Execute all 25 tasks across Conditions A, B, and C with $k=3$ repetitions ($N=75$ runs/condition).
   - Objectives: Empirically estimate task intra-class correlation (ICC), variance of $T_{\text{in}}$, and baseline success rate.
   - Restriction: Pilot data cannot be pooled into the confirmatory statistical dataset.
2. **Phase 2 (Confirmatory Phase):**
   - Confirmatory sample size ($N_{\text{total}}$ and confirmatory $k$) will be formally calculated based on pilot variance estimates to achieve $\ge 80\%$ statistical power ($\beta = 0.20$) at one-sided $\alpha = 0.05$.
   - **Confirmatory sample size selection is preserved as UNRESOLVED pending pilot data.**

---

## 14. Planned Ablation Studies

To isolate the specific mechanisms providing advantage in Condition C, the following ablations are designed:

1. **Ablation 1 (Signatures vs. No Signatures):** Run Condition C without `COMPACT_CLASS_SIGNATURES` in the prompt, exposing only method names and docstrings.
2. **Ablation 2 (Query Caching):** Disable the in-turn inspection cache in Condition C to measure the token cost of duplicate agent queries.
3. **Ablation 3 (Dynamic Turn-6 Stripping):** Evaluate Condition C with vs. without terminal-only schema stripping on turn 6 to quantify terminal convergence rates.
4. **Ablation 4 (1-Turn Condition B):** Compare Condition B in single-turn mode vs. multi-turn ReAct mode to quantify the value of interactive query retrieval in flat tool architectures.

---

## 15. Threats to Validity

### 15.1 Construct Validity
- *Threat:* Token counts may not directly correspond to wall-clock latency or monetary cost if caching is enabled.
- *Mitigation:* Report input, cached, and output tokens separately; use verified `PricingConfig` formulas that distinguish cache writes and cache hits.

### 15.2 Internal Validity
- *Threat:* Models might exhibit non-deterministic sampling despite $T=0.0$.
- *Mitigation:* Capture `system_fingerprint` in every trace; run repeated trials; report variance across runs.
- *Threat:* Asymmetric information reachability favoring one condition.
- *Mitigation:* Enforce paired information mapping and verified reachability audits for all 25 benchmark tasks.

### 15.3 External Validity
- *Threat:* Findings on a 7-day meal planner may not generalize to other stateful domains.
- *Mitigation:* Structure domain operations around generic transactional patterns (aggregates, projections, invariant policies) applicable to calendar, ERP, and inventory domains.

---

## 16. Reproducibility and Artifact Management

### 16.1 Artifact Directory Structure
All experimental runs generate immutable, timestamped artifacts under `artifacts/protocol_v3/<run_id>/`:
- `raw_runs.jsonl`: Complete execution traces including messages, tool calls, disclosures, usages, diffs, and outcome dictionaries.
- `comparison.csv`: Flattened tabular metrics per run for statistical packages.
- `analysis.md`: Automated markdown report with aggregate tables, p50/p95 percentiles, and failure classification breakdowns.

### 16.2 Cryptographic Provenance
Every run record stores SHA-256 hashes for:
- Task fixtures dataset (`task_dataset_hash`).
- Plan fixtures dataset (`fixture_dataset_hash`).
- Prompt template text (`prompt_template_hash`).
- Catalog seed file (`catalog_dataset_hash`).

---

## 17. Protocol Acceptance Checklist

The table below confirms the acceptance criteria verified during this review:

| Checklist Criterion | Status | Authoritative Section & Evidence |
|---|:---:|---|
| **1. Equivalent Information Access** | **VERIFIED** | Section 5.1 & 5.3: Table 5.1 defines 1-to-1 parity for all domain facts. Shared initial context omits ingredient databases equally. |
| **2. Identical B/C Interaction Ceilings** | **VERIFIED** | Section 6.1: Both conditions restricted to 6 turns, 5 query attempts, 1 terminal action attempt, 6 total tool calls. |
| **3. Correct Accounting for Unsuccessful Calls** | **VERIFIED** | Section 6.2 & 6.3: Malformed calls, invalid arguments, and failed executions consume tool allowances and query budgets. Invalid terminal actions consume the terminal allowance. |
| **4. Consistent Infrastructure Failure Handling** | **VERIFIED** | Section 6.5: Provider 5xx/timeouts do not consume turns. Reruns executed at the paired block level $(A, B, C)$. |
| **5. Task-Cluster-Aware Statistical Analysis** | **VERIFIED** | Section 13.2: Explicit anti-pseudoreplication rules. Analysis conducted via task-paired aggregation and GLMM/LMM models. |
| **6. Approved or Unresolved Non-Inferiority Margin** | **VERIFIED** | Section 13.1 & 18 (OD-05): Proposed $\Delta_{\text{NI}} = 0.05$ preserved as explicitly UNRESOLVED pending formal researcher sign-off. |
| **7. Token Ceilings that Preserve Baseline A** | **PROVISIONAL (PREFLIGHT PENDING)** | Section 6.6: 21 slots consume ~400–600 tokens; the 2,048-token output ceiling is provisional and its mandatory preflight feasibility test remains pending. Full 21-slot output strictly required. |
| **8. Complete Benchmark Accessibility Coverage** | **VERIFIED** | Section 9.2: Comprehensive 25-task audit demonstrates all tasks solvable in $\le 2$ queries ($\le 5$ budget). |
| **9. Strict Evaluator-Only Ground Truth** | **VERIFIED** | Section 9.2 & 9.3: Terminology corrected to "required domain facts". Ground-truth evaluation strictly decoupled in `OutcomeEvaluator`. |

---

## 18. Open Decisions Register & Researcher Governance

| Decision ID | Area | Status | Available Evidence & Audit Finding | Protocol Recommendation | Action Required Before Confirmatory Phase |
|---|---|:---:|---|---|---|
| **OD-01** | **Repetition Count ($k$) & Confirmatory Sample Size** | **OPEN** | Pilot 1–4 data indicates low variance at $T=0.0$, but provider engine upgrades can introduce drift. Treating repeated runs as $N=25 \times k$ violates independence without mixed-effects modeling. | Execute Phase 1 Pilot at $k=3$ ($N=75$ runs/condition). Calculate formal confirmatory $k$ via mixed-effects power analysis. | Researcher approval of pilot variance estimates and confirmatory sample size formula. |
| **OD-02** | **Target Slot Coordinate Hinting** | **FROZEN** | Runner currently sets `target_day=None, target_meal_type=None`. Passing hints to Condition C gave it unearned advantage. Table 9.2 proves all tasks are solvable without hints. | **Frozen:** Keep un-hinted (`target_day=None, target_meal_type=None`) across all conditions. Both B and C must extract coordinates from user prompt. | None (Frozen). |
| **OD-03** | **Open-Weights Pricing & Expenditure Attribution** | **FROZEN** | Groq developer tier and Ollama incur zero financial charge. Assigning commercial rates as actual expenditure distorts provenance. | **Frozen:** Actual cost evaluates strictly to `None` on free/open-weights models. Standardized commercial rates are reported solely as `simulated_reference_cost_usd`. | None (Frozen). |
| **OD-04** | **Benchmark Task Dataset Scope** | **FROZEN** | Section 9.2 audit confirmed all 25 benchmark tasks are 100% reachable and solvable within $\le 2$ queries across all 8 archetypes. | **Frozen:** Maintain the 25 frozen tasks for Protocol v3.0. Do not expand dataset without empirical gap evidence. | None (Frozen for v3.0). |
| **OD-05** | **Non-Inferiority Margin ($\Delta_{\text{NI}}$)** | **OPEN** | In multi-step meal planning, an absolute degradation of $>5\%$ in task success represents an unacceptable operational degradation for end users. | Propose $\Delta_{\text{NI}} = 0.05$ (5.0 percentage points) on the primary efficacy endpoint. | Formal researcher sign-off on $\Delta_{\text{NI}} = 0.05$ prior to confirmatory execution. |

---
*End of Protocol v3 Specification.*

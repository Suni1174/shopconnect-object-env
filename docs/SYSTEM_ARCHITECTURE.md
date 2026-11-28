# System Architecture: ShopConnect Object-Centric Environment

> **Document Type:** Technical Architecture & Component Specification  
> **Source Code Freeze Manifest:** `docs/g4_v31_experiment_manifest.json` (SHA-256 Root: `b0966da8...`)  
> **Repository:** [ShopConnect Object-Centric Agent Environment](https://github.com/Suni1174/shopconnect-object-env)

---

## 1. Architectural Philosophy: The Trust Boundary

The core design principle of ShopConnect is an uncompromising separation of concerns:
> **The LLM is an untrusted proposer; trusted application code owns state, enforces business rules, and performs atomic commits.**

```
+--------------------------------------------------------------------------------------------------+
|                                         TRUST BOUNDARY                                           |
|                                                                                                  |
|   +-----------------------+              ActionProposal                +---------------------+   |
|   |   LLM Agent / Model   | -----------------------------------------> |  Pydantic Schemas   |   |
|   |  (Untrusted Proposer) | <----------------------------------------- | (Strict Validation) |   |
|   +-----------------------+          ActionResult / Rejection          +----------+----------+   |
|                                                                                   |              |
| ==================================================================================|============= |
|                                                                                   v              |
|   +------------------------------------------------------------------------------------------+   |
|   |                              Deterministic Application Core                              |   |
|   |                                                                                          |   |
|   |   +-------------------+       +-----------------------+       +----------------------+   |   |
|   |   |   Policy Engine   | ----> |   Candidate Staging   | ----> |  Transaction Commit  |   |   |
|   |   | (Invariants Check)|       | & Derived Basket Calc |       |  (Atomic Replacement)|   |   |
|   |   +-------------------+       +-----------------------+       +----------------------+   |   |
|   |                                                                                          |   |
|   |   +----------------------------------------------------------------------------------+   |   |
|   |   |                     Persistent State Store (Source of Truth)                     |   |   |
|   |   |       [MealPlan v(N)]  <-->  [Meals / Recipes]  --->  [Derived GroceryBasket]    |   |   |
|   |   +----------------------------------------------------------------------------------+   |   |
|   +------------------------------------------------------------------------------------------+   |
+--------------------------------------------------------------------------------------------------+
```

---

## 2. Core Domain Layer (`src/shopconnect_env/domain/`)

Implemented in pure Python with `@dataclass` structures and zero external dependencies:

### 2.1 Domain Models ([`src/shopconnect_env/domain/models.py`](../src/shopconnect_env/domain/models.py))
- **`Ingredient` (Frozen Dataclass):** Represents a canonical raw ingredient:
  - `ingredient_id`: Canonical unique identifier (e.g. `'ing_rolled_oats'`).
  - `name`: Human-readable display string (e.g. `'Rolled Oats'`).
  - `category`: Grocery aisle categorization (e.g. `'Grains'`).
  - `unit`: Standardized measurement unit (`'g'`, `'ml'`, `'unit'`, `'slice'`).
  - `allergens`: Immutable tuple of verified allergens (e.g. `('gluten',)`).
- **`IngredientRequirement` (Frozen Dataclass):** Recipe ingredient specification:
  - `quantity`: Exact measurement represented as a `Decimal`.
  - `scale(factor: Decimal) -> IngredientRequirement`: Pure scaling method.
- **`Recipe` (Dataclass):** Blueprint for meals:
  - `recipe_id`, `name`, `tags` (dietary/meal classifications).
  - `default_servings`: Base portion count.
  - `estimated_cost`: Cost in USD as `Decimal`.
  - `cost_per_serving`: Computed property `estimated_cost / Decimal(default_servings)`.
  - `requirements`: List of `IngredientRequirement`.
- **`Meal` (Dataclass):** Scheduled meal slot:
  - `day`: Calendar day (`'Monday'`–`'Sunday'`).
  - `meal_type`: Slot type (`'breakfast'`, `'lunch'`, `'dinner'`).
  - `recipe_id`: Reference to catalog recipe.
  - `servings`: Positive integer portion size.
  - `slot_key`: Composite key (e.g. `'Monday_breakfast'`).
- **`UserPreferences` (Dataclass):** Household constraints:
  - `diet_tags`: Required tags (e.g. `['vegetarian']`).
  - `allergies`: Prohibited allergens (e.g. `['peanuts']`).
  - `weekly_budget`: Maximum spend ceiling as `Decimal`.
  - `household_size`: Baseline occupant count.
- **`MealPlan` (Dataclass):** Authoritative 7-day schedule (21 slots):
  - `plan_version`: Monotonically increasing version integer.
  - `meals`: Dictionary mapping `slot_key -> Meal`.
  - `preferences`: Active `UserPreferences`.
  - `set_meal(day, meal_type, recipe_id, servings)`: Direct slot updater.
  - `is_complete()`: Confirms all 21 slots are populated.
- **`GroceryItem` & `GroceryBasket` (Frozen Dataclasses):**
  - An immutable derived projection of ingredients required by all active meals.
  - **Critical Rule:** The grocery basket is strictly derived and cannot be directly modified by any agent.

### 2.2 Seed Catalog ([`data/catalog_seed.json`](../data/catalog_seed.json))
- 31 canonical ingredients covering produce, grains, legumes, dairy, plant proteins, meats, seafood, oils, and seasonings.
- 18 realistic recipes spanning breakfast, lunch, and dinner with validated referential integrity.

---

## 3. Deterministic Operations & Derived Basket Math (`src/shopconnect_env/operations/`)

### 3.1 State Mutations ([`src/shopconnect_env/operations/mutations.py`](../src/shopconnect_env/operations/mutations.py))
- **`apply_replace_meal(plan, catalog, day, meal_type, recipe_id, servings)`:**
  1. Clones the plan using `copy.deepcopy()` to isolate candidate modifications.
  2. Verifies `recipe_id` exists in the catalog.
  3. Validates that `servings` is a positive integer.
  4. Updates the target slot, increments `plan_version += 1`, and leaves all other 20 slots byte-identical.
- **`apply_change_servings(plan, day, meal_type, servings)`:**
  - Updates portion count on an isolated candidate clone without mutating the active plan.

### 3.2 Derived Basket Calculator ([`src/shopconnect_env/operations/basket_calculator.py`](../src/shopconnect_env/operations/basket_calculator.py))
- Computes exact scaled requirements: $\text{scale\_factor} = \frac{\text{meal.servings}}{\text{recipe.default\_servings}}$.
- Aggregates shared ingredients across recipes using exact `Decimal` math.
- Verifies unit consistency and returns a frozen `GroceryBasket`.

---

## 4. Validation, Policy Engine & Action Broker (`src/shopconnect_env/validation/`)

```mermaid
sequenceDiagram
    autonumber
    actor Agent as LLM Agent
    participant Broker as ActionBroker
    participant Schema as Pydantic Schemas
    participant Policy as PolicyEngine
    participant Basket as BasketCalculator
    participant State as RuntimeState Store

    Agent->>Broker: propose_action(proposal_dict)
    Broker->>Schema: ActionProposal.model_validate(proposal_dict)
    alt Schema Invalid
        Schema-->>Broker: ValidationError
        Broker-->>Agent: ActionResult(success=False, rejection="SCHEMA_VIOLATION")
    else Schema Valid
        Schema-->>Broker: Valid ActionProposal
        Broker->>Broker: Create deepcopy candidate state
        Broker->>Broker: Apply mutation to candidate
        Broker->>Basket: calculate_grocery_basket(candidate_plan)
        Basket-->>Broker: candidate_basket
        Broker->>Policy: evaluate_proposal(candidate_plan, candidate_basket)
        alt Policy Precondition Failed
            Policy-->>Broker: PolicyDecision(allowed=False, violation=...)
            Broker-->>Agent: ActionResult(success=False, rejection="POLICY_VIOLATION")
        else Policy Approved
            Policy-->>Broker: PolicyDecision(allowed=True)
            Broker->>State: Atomic swap (self._state = candidate_state)
            Broker-->>Agent: ActionResult(success=True, state=updated_summary)
        end
    end
```

### 4.1 Strict Pydantic Schemas ([`src/shopconnect_env/validation/schemas.py`](../src/shopconnect_env/validation/schemas.py))
- Rejection of unexpected parameters via `model_config = ConfigDict(extra="forbid")`.
- `ReplaceMealArgs`, `ChangeServingsArgs`, `InspectObjectArgs`, and `ClarifyIntentArgs`.
- Rejection of floating-point or boolean servings.

### 4.2 Policy Engine ([`src/shopconnect_env/validation/policy_engine.py`](../src/shopconnect_env/validation/policy_engine.py))
Enforces four categories of hard domain rules:
1. **Dietary Compliance:** Rejects proposals introducing recipes conflicting with user `diet_tags` (e.g. meat recipes for vegetarian households).
2. **Allergen Safety:** Rejects recipes containing prohibited allergens, applying conservative rejection when ingredient allergen metadata is unknown.
3. **Weekly Budget Enforcement:** Rejects proposals that cause total weekly planned cost to exceed `weekly_budget`.
4. **State Invariant Protection:** Verifies that unmentioned meal slots remain identical between candidate and parent states.

### 4.3 Action Broker ([`src/shopconnect_env/validation/broker.py`](../src/shopconnect_env/validation/broker.py))
- Acts as transaction coordinator.
- Checks monotonic `plan_version` to prevent race conditions or stale writes.
- Manages candidate staging on an isolated clone: if validation fails, candidate memory is discarded without side effects.
- Executes atomic state replacement upon commit.

---

## 5. Agent Implementations & Context Builders (`src/shopconnect_env/agents/`, `src/shopconnect_env/context/`)

```mermaid
flowchart TD
    subgraph ContextBuilders["Context Generation Strategies"]
        CA_Ctx["Condition A: FullStateContextBuilder<br>Dumps all 21 slots + catalog + preferences"]
        CB_Ctx["Condition B: ToolContextBuilder<br>Monolithic state summary + flat tool signatures"]
        CC_Ctx["Condition C: ObjectContextBuilder<br>Compact summary outline + inspection accessors"]
    end

    subgraph Agents["Agent Implementations"]
        CA_Agent["ConditionAAgent<br>(Holistic Full-State)"]
        CB_Agent["ConditionBAgent<br>(Reactive Flat Tools)"]
        CC_Agent["ConditionCAgent<br>(Deliberative Object-Centric)"]
    end

    CA_Ctx --> CA_Agent
    CB_Ctx --> CB_Agent
    CC_Ctx --> CC_Agent

    CA_Agent --> Broker["ActionBroker"]
    CB_Agent --> Broker
    CC_Agent --> Broker
```

### 5.1 Condition A: Holistic Full-State (`agents/condition_a_agent.py`, `context/full_state.py`)
- Injects the entire 7-day schedule (all 21 slots), recipe database, preferences, and budget into the prompt on every turn.
- Emits a monolithic patch replacing the entire plan at once.

### 5.2 Condition B: Reactive Flat Tool Calling (`agents/condition_b_agent.py`, `context/tool_context.py`)
- Provides monolithic state summaries alongside flat functional tool definitions: `replace_meal`, `change_servings`, `clarify_intent`.
- Relies on standard function calling without structured attribute inspection.

### 5.3 Condition C: Deliberative Object-Centric (`agents/condition_c_agent.py`, `context/object_context.py`)
- **Progressive Signature Disclosure:** The system prompt presents only a compact overview of the plan and exposes read-only accessors:
  - `get_active_meal_plan(detail_level)`: Queries slot occupancy.
  - `inspect_recipe(recipe_id)`: Fetches recipe requirements on demand.
  - `inspect_ingredient(ingredient_id)`: Inspects allergen and unit metadata.
  - `search_catalog(query, category, max_cost)`: Queries catalog.
  - `get_current_budget()`: Checks budget expenditure.
  - `clarify_intent(question)`: Emits clarification questions when user intent is ambiguous.
- Emits typed mutation proposals (`replace_meal`, `change_servings`) executed via the Action Broker.

---

## 6. Execution, Telemetry, and Replay Infrastructure

### 6.1 Dialogue Tracing (`src/shopconnect_env/evaluation/dialogue_trace.py`)
- Captures full structured interaction traces across all turns:
  - Turn index, timestamp, role, message text, tool calls, and tool outputs.
  - Automated redaction of sensitive credentials, Bearer tokens, and private keys.
  - Cumulative token and latency metrics.

### 6.2 Recording Provider & Cassettes (`src/shopconnect_env/providers/`)
- **`RecordingProvider` ([`providers/recording_provider.py`](../src/shopconnect_env/providers/recording_provider.py)):** Intercepts live model completions, calculates cryptographic SHA-256 state fingerprints, records token usage, and serializes the complete interaction into an `InteractionCassette`.
- **`InteractionCassette` ([`providers/cassette.py`](../src/shopconnect_env/providers/cassette.py)):** Immutable JSON record of prompts, parameters, and model outputs with cryptographic verification.
- **`CacheReplayProvider` ([`providers/cache_replay_provider.py`](../src/shopconnect_env/providers/cache_replay_provider.py)):** Replays interaction cassettes during offline evaluation, guaranteeing 100% deterministic test execution.

---

## 7. The Observatory Visualizer (`observatory/`)

A standalone web application for visualizing trial traces:
- **Backend ([`observatory/server.py`](../observatory/server.py), [`observatory/data_loader.py`](../observatory/data_loader.py)):** Lightweight Python HTTP server reading canonical datasets and cassettes.
- **Frontend ([`observatory/static/`](../observatory/static/)):** Interactive browser UI displaying:
  - Condition comparison metrics (A vs B vs C).
  - Turn-by-turn dialogue progression and tool call timelines.
  - State diff inspector showing pre- and post-mutation meal plan slots.
  - Token consumption breakdowns (prompt, candidate, thinking, cached).

---

## 8. Implemented System vs. Future Roadmap

| Architecture Dimension | Implemented in Current Release (V3.1 Frozen) | Proposed Future Architecture (Post-G4) |
| :--- | :--- | :--- |
| **Domain State** | Single-plan in-memory Python dataclass store. | Distributed persistent state store with relational/graph backend. |
| **Agent Paradigm** | Single-agent turn-based execution (A, B, C). | Multi-agent collaboration (Planner, Nutritionist, Budget Auditor). |
| **Disclosure Strategy** | C0 progressive signature disclosure. | C2 adaptive progressive disclosure with ambiguity heuristics. |
| **Context Optimization** | Ephemeral per-turn prompting. | H1 hybrid hierarchical context caching across sessions. |
| **Safety Gate** | Deterministic PolicyEngine + ActionBroker. | Dynamic LLM-assisted policy arbitration with formal proof verification. |

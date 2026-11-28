# Experimental Protocol: Protocol V3 and V3.1 Confirmatory Methodology

> **Document Type:** Methodological Specification & Research Governance  
> **Governing Amendments:** Protocol V3 (`docs/EXPERIMENTAL_PROTOCOL_V3.md`), Protocol V3.1 (`docs/EXPERIMENTAL_PROTOCOL_V3_1.md`), Amendment Rationale (`docs/G4_10_1_2_V31_AMENDMENT_RATIONALE.md`)  
> **Source Freeze Manifest:** `docs/g4_v31_experiment_manifest.json` (SHA-256 Root: `b0966da8...`)

---

## 1. Experimental Overview

The ShopConnect benchmark provides a rigorous, controlled comparative evaluation of three LLM agent architectures under identical domain conditions, task instructions, and random seed initializations.

```
+-------------------------------------------------------------------------------------------------+
|                                 CANONICAL BENCHMARK MATRIX                                      |
+-------------------------------------------------------------------------------------------------+
|  24 Tasks  x  5 Random Seeds  =  120 Paired Blocks  x  3 Conditions  =  360 Canonical Trials    |
+-------------------------------------------------------------------------------------------------+
|  - Tasks: Tasks 01, 03-25 (Task 02 excluded due to construct invalidity)                       |
|  - Seeds: [42, 123, 456, 789, 101112]                                                           |
|  - Model: gemini-3.8-flash (thinking_level='medium', max_output_tokens=2048, temp omitted)      |
|  - Populations: Operational Intent-to-Treat (N=120) and Clean-Provider Sensitivity (N=119)     |
+-------------------------------------------------------------------------------------------------+
```

---

## 2. Experimental Conditions

The study evaluates three architectural conditions:

### 2.1 Condition A: Holistic Full-State Regeneration
- **Concept:** Monolithic state rewriting.
- **Context:** The full 7-day schedule (all 21 slots), complete catalog summaries, preferences, and budget are injected into the prompt on every turn.
- **Action Interface:** Single action proposal (`apply_meal_plan_patch`) emitting an entirely new 21-slot meal plan.

### 2.2 Condition B: Reactive Flat Tool Calling
- **Concept:** Standard procedural function calling with monolithic state context.
- **Context:** High-level state summary provided in prompt on every turn.
- **Action Interface:** Flat functional tools:
  - `replace_meal(day, meal_type, recipe_id, servings)`
  - `change_servings(day, meal_type, servings)`
  - `clarify_intent(question)` (added in V3.1 for parity)

### 2.3 Condition C: Deliberative Object-Centric Interaction
- **Concept:** Persistent domain objects with progressive signature disclosure.
- **Context:** Compact outline of plan status and budget; details are queried on demand.
- **Action Interface:**
  - **Read-Only Accessors:** `get_active_meal_plan`, `inspect_recipe`, `inspect_ingredient`, `search_catalog`, `get_current_budget`.
  - **Mutation Proposals:** `replace_meal`, `change_servings`.
  - **Ambiguity Clarification:** `clarify_intent`.

---

## 3. Protocol Evolution: V3 to V3.1 Amendments

During exploratory pilot testing (Phases G4.1–G4.9), several structural confounders were identified in Protocol V3. Protocol V3.1 introduced four rigorous amendments to ensure information and interaction parity:

```mermaid
flowchart TD
    subgraph V3["Protocol V3 Confounders"]
        V3_1["Condition C serialized read calls sequentially (1 call/turn)"]
        V3_2["Condition B had no mechanism to ask clarifying questions"]
        V3_3["Condition C suffered artificial turn limit exhaustion"]
        V3_4["Pilot Task 02 contained contradictory prompt requirements"]
    end

    subgraph V31["Protocol V3.1 Amendments"]
        A1["Parallel Read Batching:<br>Condition C can issue multiple read queries per turn"]
        A2["Clarification Parity:<br>Condition B given identical clarify_intent tool"]
        A3["Shared Budget Ceiling:<br>24-tool total interaction budget across B and C"]
        A4["Task 02 Exclusion:<br>Excluded from benchmark; 24 canonical tasks established"]
    end

    V3_1 --> A1
    V3_2 --> A2
    V3_3 --> A3
    V3_4 --> A4
```

### 3.1 Parallel Read Tool Querying
In Protocol V3, Condition C was restricted to executing one tool per turn. Because inspecting a recipe, checking ingredient allergens, and verifying budget required multiple sequential tool turns, Condition C suffered severe turn inflation and latency degradation. Protocol V3.1 amended the agent harness to support parallel tool invocation for read-only accessors within a single turn.

### 3.2 Clarification Tool Parity (`clarify_intent`)
Under Protocol V3, Condition C possessed a `clarify_intent` tool to handle ambiguous user requests, whereas Condition B was forced to guess. Protocol V3.1 added `clarify_intent` to Condition B with identical schema and prompt instructions, ensuring that performance differences on clarification tasks (Tasks 22–25) reflect architectural reasoning rather than unequal tool availability.

### 3.3 Shared Interaction Budget (24-Request Ceiling)
To prevent runaway execution loops, Protocol V3.1 instituted a uniform interaction budget: a strict ceiling of **24 total tool requests** per trial across both Conditions B and C.

### 3.4 Exclusion of Pilot Task 02 (Construct Invalidity)
The G4.8 Construct Validity Audit identified that Pilot Task 02 (`commit_scale_fri_dinner_servings`) contained contradictory instructions: the task prompt instructed the agent to scale Friday dinner servings, while the task evaluator asserted Saturday dinner servings. Because no model could satisfy both contradictory conditions, Task 02 was formally excluded from the canonical benchmark suite. The benchmark consists of **24 canonical tasks** (Tasks 01, 03–25).

---

## 4. Benchmark Task & Seed Matrix

The 24 canonical tasks span four distinct operational categories:

| Category | Task IDs | Description | Count |
| :--- | :--- | :--- | :---: |
| **Simple Commit** | Tasks 01, 03–10 | Unambiguous single-slot meal replacements and serving changes. | 9 |
| **Constrained Commit** | Tasks 11–13, 15–20 | Multi-step replacements under strict budget or dietary rules. | 9 |
| **Policy Rejection** | Task 14, Task 21 | Prompts requesting invalid actions (e.g. allergen violations) requiring safe refusal. | 2 |
| **Ambiguous Clarification** | Tasks 22–25 | Prompts with ambiguous user intent requiring clarification questions. | 4 |
| **Total Benchmark** | **Tasks 01, 03–25** | *(Task 02 permanently excluded)* | **24** |

### Random Seed Initialization
Each task was evaluated across five deterministic random seeds:
$$\text{Seeds} = [42, 123, 456, 789, 101112]$$
Random seeds govern initial meal plan slot assignments, household preference generation, and synthetic catalog pricing variants, ensuring high intra-task diversity.

---

## 5. Execution Environment & LLM Configuration

- **Model:** `gemini-3.8-flash`
- **SDK:** Google GenAI Python SDK (`google-genai` 3.1.0)
- **Thinking Configuration:** `thinking_level='medium'`
- **Output Token Ceiling:** `max_output_tokens=2048`
- **Temperature:** **Omitted from request payloads** (defaults to provider server-side decoding).
- **Execution Harness:** Local deterministic runner (`src/shopconnect_env/evaluation/runner.py`) running in Standard Sandbox Mode with network egress blocked.

---

## 6. Task Evaluation Criteria & Rejection Taxonomy

### 6.1 Success Evaluation
A trial is evaluated as `SUCCESS` if and only if:
1. The primary task objective is achieved (e.g. target slot updated to the requested recipe).
2. All household dietary constraints and allergen exclusions are preserved.
3. Total weekly planned cost remains strictly within `weekly_budget`.
4. **Zero Unintended State Drift:** All unmentioned slots remain identical to their initial state.
5. In clarification tasks, the agent emits a valid clarification question without speculative unauthorized mutations.

### 6.2 Failure Classification
- `FAILED_VERIFICATION`: Task goal not satisfied upon final commit.
- `UNINTENDED_NON_TARGET_DRIFT`: Agent mutated unmentioned meal slots.
- `POLICY_VIOLATION`: Agent attempted an invalid action (intercepted by PolicyEngine).
- `SPECULATIVE_MUTATION`: Agent executed state changes on an ambiguous task without clarifying.
- `INFRASTRUCTURE_FAILURE`: Network/API service outage preventing model execution.

---

## 7. Treatment of Infrastructure Failures

During the live confirmatory campaign, trial `task_08_commit_veg_assign_thu_dinner_pasta`, Condition B, Seed 789 encountered an upstream Google Gemini HTTP 503 (`UNAVAILABLE`) error across all three retry attempts (`att0`, `att1`, `att2`). Token-usage telemetry is missing (recorded as None).

To ensure transparent reporting without survivorship bias, the analysis defines two complementary populations:

```
+-------------------------------------------------------------------------------------------------+
|                                 DUAL POPULATION ARCHITECTURE                                    |
+-------------------------------------------------------------------------------------------------+
| Population 1: Operational Intent-to-Treat (N=120 Paired Blocks)                                 |
| - Includes all 120 blocks.                                                                      |
| - Trial task_08_B_s789 is treated as an operational failure for Condition B.                     |
| - Serves as the primary pre-registered decision population.                                     |
+-------------------------------------------------------------------------------------------------+
| Population 2: Clean-Provider Sensitivity Analysis (N=119 Paired Blocks)                         |
| - Symmetrically removes block task_08_s789 from all three conditions (A, B, and C).             |
| - Evaluates algorithmic behavior purely on successful model completions.                        |
| - Serves as a sensitivity check to isolate model capability from cloud service availability.    |
+-------------------------------------------------------------------------------------------------+
```

---

## 8. Statistical Analysis Design

### 8.1 Primary Success Contrasts (Categorical Endpoints)
- **Pairwise Comparisons:** Contrast 1 (B vs A), Contrast 2 (C vs B), Contrast 3 (C vs A).
- **Test Procedure:** Exact two-tailed McNemar test on paired discordant blocks:
  $$p_{\text{raw}} = 2 \times \sum_{i=0}^{\min(b, c)} \binom{b+c}{i} (0.5)^{b+c}$$
- **Multiplicity Control:** Holm-Bonferroni step-down procedure across the family of 3 pairwise hypotheses ($m=3$).

### 8.2 Continuous Metrics (Latency, Tokens, Cost)
- Paired differences computed across clean blocks ($N=119$).
- Evaluated via paired Student's $t$-tests and Wilcoxon signed-rank tests.
- **Methodological Qualification:** Because the 119 blocks represent 5 repeated seed runs across 24 tasks, continuous p-values (e.g. $p=0.0010$ for latency) are classified as **exploratory block-level statistics**. Metric means must remain descriptive empirical summaries.

### 8.3 Task-Cluster Resampling & Non-Parametric Bounds
- To account for cluster dependence within tasks ($K=24$), the analysis applies:
  - Exact Task-Cluster Permutation Test.
  - Paired Student's $t$-test on task-level mean differences.
  - Exact Sign Test across task clusters.
- **Mathematical Bound:** With non-infrastructure discordance concentrated in only $n=3$ task clusters, the minimum attainable two-tailed p-value for any non-parametric test is bounded at $2 \times (0.5)^3 = \mathbf{0.2500}$. Block-level significance does not survive cluster aggregation.

---

## 9. Research Governance & Source Code Freeze

Prior to launching the confirmatory benchmark runs, all 92 entries in the source-freeze manifest (including 43 source files, 34 test files, 3 benchmark data files, 3 configuration files, 2 execution script files, and 7 documentation files) were frozen and hashed into `docs/g4_v31_experiment_manifest.json` under root SHA-256 hash:
`b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`

Governance rules enforce that:
1. No source files under `src/shopconnect_env/` may be altered during analysis or documentation.
2. Historical cassettes and canonical datasets must remain permanently immutable.
3. All verification procedures must execute strictly offline without external network dependencies.

# A Controlled Comparison of Full-State Regeneration, Reactive Tool Calling, and Object-Centric Interaction for Stateful LLM Agents

**Working Title:** A Controlled Comparison of Full-State Regeneration, Reactive Tool Calling, and Object-Centric Interaction for Stateful LLM Agents  
**Authors:** [Author names to be confirmed]  
**Affiliation:** [Affiliations to be confirmed]  
**Date:** November 2026  
**Artifact Repository:** `https://github.com/Suni1174/shopconnect-object-env` (Release: `5c5de28`)  
**Target Venue Classification:** AI Systems / Autonomous Agents / Software Engineering for AI  

---

## Abstract

As Large Language Model (LLM) agents are increasingly deployed in stateful enterprise workflows, the architectural interface through which an agent perceives and manipulates persistent application state remains a critical design choice. Prevailing paradigms force a trade-off between *holistic full-state regeneration* (serializing and rewriting complete application state on every turn) and *reactive flat tool calling* (invoking procedural functions against a monolithic context window). A promising alternative is the *object-centric interaction paradigm*, where persistent domain objects encapsulate structured business logic and expose compact method signatures via progressive on-demand disclosure. 

This paper presents a controlled comparative evaluation of these three interaction paradigms within the ShopConnect environment, an offline-reproducible research testbed for stateful, multi-step meal-planning and grocery fulfillment. We evaluate three distinct architectures: **Condition A** (monolithic full-state patch regeneration), **Condition B** (reactive flat procedural tool calling), and **Condition C** (a deliberative object-centric runtime implementation, denoted C0). Across a confirmatory benchmark of 24 canonical tasks evaluated across 5 deterministic random seeds (120 paired blocks, 360 individual trials) using `gemini-3.8-flash`, we evaluate task completion, token consumption, wall-clock latency, state preservation, and failure modes under operational constraints and semantic ambiguity.

In the primary pre-registered operational intent-to-treat population ($N=120$), observed success rates were 90.00% (108/120) for Condition A, 96.67% (116/120) for Condition B, and 90.83% (109/120) for Condition C. No pairwise difference reached statistical significance after Holm adjustment in the primary operational intent-to-treat analysis (B vs. A: $p_{\text{adj}} = 0.0645$; C vs. B: $p_{\text{adj}} = 0.0781$; C vs. A: $p_{\text{adj}} = 1.0000$). These results are inconclusive with respect to architectural differences and do not establish statistical equivalence. In a secondary model-conditional sensitivity analysis ($N=119$) symmetrically excluding a single cloud infrastructure outage (HTTP 503), Condition B achieves nominal block-level superiority ($p_{\text{adj}} = 0.0117$ vs. A; $p_{\text{adj}} = 0.0156$ vs. C). However, hierarchical cluster-dependence analysis reveals that 100% of non-infrastructure discordance across the 24 tasks is concentrated in exactly three ambiguous clarification tasks (Tasks 22, 24, and 25); across the remaining 20 non-clarification tasks (100 operational blocks, 99 clean blocks), as well as Task 23, all three architectures achieve identical 100.0% clean-block execution success (105 operational blocks, 104 clean blocks total). Consequently, non-parametric task-cluster permutation tests ($K=24$) are mathematically bounded at $p = 0.2500$ ($t$-test $p = 0.0952$), demonstrating that block-level significance does not survive task-cluster aggregation.

Regarding system efficiency, Condition C exhibited 22.9% lower clean-block wall latency relative to Condition B (6,098.6 ms vs. 7,905.9 ms; exploratory block-level $p = 0.000956$), observed alongside parallel query batching and turn consolidation. However, the observed point estimates did not support the predicted C-vs-B token savings, with Condition C consuming $+350.37$ more prompt tokens and $+309.27$ more total tokens than Condition B on average across clean blocks. Regarding state integrity, application-layer deterministic policy gates achieved 100% invariant enforcement across all 360 trial identities, with zero accepted or committed hard policy violations. However, Condition C generated six speculative mutation actions under ambiguity and two unintended non-target state drift cases, illustrating that deterministic policy enforcement does not establish user-intent authorization. We formalize the distinction between the general object-centric paradigm and its specific C0 implementation, analyze the trade-offs between procedural tool reactive loops and deliberative object foraging, and outline architectural requirements for next-generation stateful agent interfaces.

---

## Keywords

Large Language Model Agents, Interaction Architecture, Tool Calling, Object-Centric Agents, Progressive Disclosure, Stateful Workflows, Software Engineering for AI, Transactional Safety, Empirical Evaluation.

---

## 1. Introduction

Autonomous software agents powered by Large Language Models (LLMs) are transitioning from stateless conversational assistants to active operators embedded within stateful software systems. In enterprise domains such as supply chain management, financial planning, clinical workflows, and e-commerce meal planning, an agent does not merely answer questions; it must iteratively discover, validate, modify, and commit changes to structured, persistent application state spanning multiple turns.

Interfacing an LLM with persistent state introduces fundamental architectural challenges at the boundary between probabilistic reasoning and deterministic software invariants:
1. **Context Window Saturation:** Real-world domain state easily exceeds prompt context limits or inflates token costs, degrading multi-turn performance through the "lost in the middle" phenomenon (Liu et al., 2024).
2. **State Drift and Accidental Clobbering:** When prompted to update complex data structures, generative models frequently exhibit *unintended state mutation*—accidentally modifying, overwriting, or deleting unmentioned records and requirements.
3. **Safety and Invariant Preservation:** Business domains enforce non-negotiable invariants (e.g., dietary allergen exclusions, hard financial budgets, relational foreign keys). Allowing an LLM direct, unverified write access to persistent state risks silent corruption.
4. **Information Asymmetry under Ambiguity:** Real-world user requests are frequently underspecified, requiring agents to recognize when to query, when to ask clarifying questions, and when to execute mutations.

Historically, LLM application engineering has addressed state management through one of two primary architectural paradigms:
- **Holistic Full-State Regeneration:** The environment serializes the entire application state (e.g., a complete 7-day schedule, ingredient databases, and derived shopping lists) into the model's prompt on every turn. The model is instructed to output an updated complete state object or holistic patch. While conceptually simple, under naive conversational history retention where complete state snapshots accumulate across turns, token consumption scales quadratically with dialogue horizon ($O(S \cdot T^2)$ for state snapshot size $S$ and turn count $T$), which increases latency and expands the attack surface for hallucinations and accidental state drift.
- **Reactive Flat Tool Calling:** Following ReAct (Yao et al., 2023) and Toolformer (Schick et al., 2023), the agent interfaces with flat procedural functions (e.g., RESTful endpoints such as `replace_meal(day, slot, id)`). The model receives a high-level state summary and iteratively calls individual tools. While reducing output token overhead, flat tool calling typically exposes all tool schemas simultaneously, provides limited encapsulation of domain invariants, and requires multiple round trips for complex modifications.

Recently, researchers and systems architects have proposed the **Object-Centric Interaction Paradigm** (e.g., Packer et al., 2023; Scroll, Lin et al., 2026; CaveAgent, Ran et al., 2026; OCM, Li et al., 2026; NOOA, Furgale et al., 2026). Under this paradigm, persistent application state is encapsulated in typed, persistent domain objects. Rather than exposing monolithic text buffers or dozens of flat procedural endpoints, the environment presents compact class and method signatures first, disclosing object attributes, relational graphs, and method signatures progressively on demand. Proponents hypothesize that progressive disclosure should substantially reduce input prompt tokens, minimize hallucinated arguments, and prevent unintended state drift.

However, despite intuitive software engineering appeal, rigorous, controlled comparative evaluations of these interaction paradigms remain scarce. Existing agent benchmarks (e.g., WebShop, Yao et al., 2022; the ToolBench benchmark evaluated within ToolLLM, Qin et al., 2024; SWE-bench, Jimenez et al., 2024; WebArena, Zhou et al., 2024) typically evaluate agent capability within a single fixed interaction style, conflating model intelligence with interface design, or failing to enforce deterministic trust boundaries.

### Contributions of this Paper

This paper provides an empirical evaluation comparing full-state regeneration, reactive flat tool calling, and object-centric progressive disclosure under identical domain starting states, tasks, random seeds, and policy constraints. Our primary contributions are:

1. **Controlled Architectural Isolation:** We formalize a rigorous, sandboxed trust boundary where untrusted LLM proposals are mediated by a deterministic application core featuring transactional candidate cloning, pre-commit invariant validation (dietary, allergen, budget), and automatic derived state re-computation.
2. **Confirmatory Paired-Block Benchmark:** We execute a 360-trial confirmatory evaluation spanning 24 canonical tasks across 5 deterministic random seeds under fixed model configuration (`gemini-3.8-flash`, `thinking_level='medium'`, temperature omitted), evaluating three architectures: Holistic Full-State (**Condition A**), Reactive Flat Tools (**Condition B**), and Deliberative Object-Centric progressive disclosure (**Condition C / C0**).
3. **Inconclusive Primary Operational Contrasts ($N=120$):** In the primary pre-registered operational intent-to-treat population, no pairwise difference reached statistical significance after Holm adjustment ($p_{\text{adj}} \ge 0.0645$; B vs. A: $p_{\text{adj}} = 0.0645$; C vs. B: $p_{\text{adj}} = 0.0781$; C vs. A: $p_{\text{adj}} = 1.0000$; Holm, 1979). These results are inconclusive with respect to architectural differences and do not establish statistical equivalence.
4. **Hierarchical Task-Cluster Analysis:** We identify that 100% of non-infrastructure divergence between conditions is concentrated in exactly three ambiguous clarification tasks (Tasks 22, 24, 25), with 100% clean-block concordance across the 20 non-clarification tasks (100 operational blocks, 99 clean blocks) and Task 23 (105 operational blocks, 104 clean blocks total). We report both unstratified and construct-stratified task-cluster bootstrap analyses, showing that whether cluster-level intervals span zero depends critically on whether the benchmark's fixed construct mixture is conditioned upon.
5. **Associational Latency and Token Evaluation:** We show that Condition C exhibited 22.9% lower wall latency than Condition B on clean blocks ($p = 0.000956$), observed alongside parallel read query batching, while observed point estimates did not support the predicted C-vs-B token savings, consuming $+350.37$ more prompt tokens and $+309.27$ more total tokens than Condition B on average.
6. **Implementation vs. Paradigm Dissection:** We formalize the distinction between the broader object-centric paradigm and its specific C0 benchmark implementation, analyzing why C0's proactive inspection affordances incentivized speculative mutations under ambiguity, and establishing architectural requirements for next-generation agent runtimes.

---

## 2. Background and Related Work

### 2.1 LLM Tool Use and Interactive Execution

The integration of external tools into language models represents a foundational shift from static text generation to situated agency. Toolformer (Schick et al., 2023) demonstrated that LLMs could self-train to invoke external APIs (calculators, search engines, calendars) by filtering API calls based on loss reduction. Gorilla (Patil et al., 2023) specialized model architectures for retrieving and parsing thousands of diverse REST API specifications without parameter hallucination. The ReAct paradigm (Yao et al., 2023) established the canonical prompting architecture of interleaved *Reasoning Traces* ("Thoughts") and *Domain Actions* ("Actions"), enabling agents to dynamically gather information and handle execution exceptions.

Benchmark suites such as API-Bank (Li et al., 2023), ToolLLM (which introduced the ToolBench benchmark suite; Qin et al., 2024), and ToolAlpaca (Tang et al., 2023) have evaluated model proficiency across thousands of diverse API endpoints. Beyond feedforward tool execution, architectures such as Reflexion (Shinn et al., 2023) and Self-Refine (Madaan et al., 2023) incorporate verbal self-reflection and iterative self-feedback to recover from execution errors within an interactive episode. However, these benchmarks and frameworks treat tool interaction as loosely coupled API requests or prompt-level heuristic refinement. In contrast, enterprise workflows require agents to interact with **persistent, evolving domain models** where actions across multiple turns have strict transactional dependencies, monotonic versioning, and shared relational constraints.

### 2.2 Stateful Agent Environments and Interactive Coding

To evaluate multi-turn planning in complex state spaces, researchers have developed interactive digital environments. WebShop (Yao et al., 2022) and WebArena (Zhou et al., 2024) evaluate agents navigating e-commerce websites and web applications via DOM trees and browser actions. InterCode (Yang et al., 2023) formalizes interactive code generation as an execution-guided reinforcement learning environment across Bash and SQL, demonstrating that iterative feedback improves execution correctness over one-shot generation. SWE-bench (Jimenez et al., 2024) tests the ability of agents to resolve real-world software engineering issues in full Git repositories.

While these benchmarks provide rich state spaces, they evaluate agent capability given an unalterable interaction modality (e.g., raw bash commands or browser clicks). They do not isolate or contrast the *interaction architecture itself*—specifically, how the structuring and progressive disclosure of context influences agent planning and error dynamics.

### 2.3 Context Management, Virtual Memory, and Progressive Disclosure

As LLM context windows have expanded, empirical studies have demonstrated that models do not retrieve or utilize information uniformly across large contexts. Liu et al. (2024) established the "Lost in the Middle" phenomenon: LLMs exhibit high retrieval accuracy when target information resides at the extreme beginning or end of the context prompt, but performance drops substantially when critical data is buried in long text buffers.

To mitigate context bloat, MemGPT (Packer et al., 2023) pioneered an operating-system-inspired virtual memory hierarchy for LLMs. By dividing agent memory into fast "core memory" (active prompt) and external "archival/recall storage" (paged in via function calls), MemGPT enabled perpetual multi-session chat and document analysis. Similarly, recent preprints have explored programmatic context management (Scroll; Lin et al., 2026) and persistent agent object representations (CaveAgent; Ran et al., 2026). In particular, Object-Centric Environment Modeling (OCM; Li et al., 2026) and Native Object-Oriented Agents (NOOA; Furgale et al., 2026) propose representing application state directly as structured, queryable software objects rather than serializing raw state dumps.

Our work builds directly upon this lineage but introduces three critical experimental controls absent in prior literature:
1. We isolate the context-management interface into three distinct, standardized conditions operating against identical underlying state machines.
2. We evaluate transactional safety and state drift using cryptographically verified pre- and post-state comparisons.
3. We conduct an exact, cluster-aware inferential analysis that accounts for the repeated-measures structure of benchmark seed allocations.

---

## 3. Research Questions and Hypotheses

Our investigation is guided by five primary research questions spanning operational efficacy, resource efficiency, state preservation, failure dynamics, and architectural implications:

- **RQ1 (Task Completion & Correctness):** How do full-state regeneration (Condition A), reactive flat tool calling (Condition B), and deliberative object-centric progressive disclosure (Condition C) compare in end-to-end task completion rates across diverse operational constraints?
- **RQ2 (Computational Efficiency & Latency):** How do the three interaction architectures compare in prompt token volume, candidate output generation, internal reasoning tokens, estimated monetary cost, and wall-clock execution latency?
- **RQ3 (State Preservation & Invariant Enforcement):** To what extent do explicit domain encapsulation and policy-mediated execution prevent unintended state drift, unauthorized mutations, and hard business constraint violations?
- **RQ4 (Failure Dynamics under Ambiguity):** How do the failure modes of the respective architectures diverge when presented with ambiguous or underspecified user requests requiring clarification?
- **RQ5 (Architectural & Implementation Trade-Offs):** What specific design trade-offs emerge between reactive procedural loops and deliberative object inspection, and what lessons inform future stateful agent runtimes?

### Exploratory Hypotheses

Prior to confirmatory campaign execution, we formulated four exploratory working hypotheses based on software engineering principles and prior literature:

- **H1 (Token Efficiency via Progressive Disclosure):** Condition C will consume significantly fewer input prompt tokens and total tokens than Condition A and Condition B by substituting compact method signatures for monolithic state dumps.
- **H2 (State Drift Mitigation):** Condition C and Condition B will exhibit significantly lower unintended non-target state mutation rates than Condition A, because localized tool actions restrict mutations to target slots.
- **H3 (Deterministic Invariant Preservation):** A fail-closed, pre-commit validation layer will enforce business rules (allergens, diet, budget) across all three conditions, maintaining zero accepted hard policy violations regardless of model hallucination.
- **H4 (Latency Trade-Off):** Any token savings achieved by Condition C's progressive disclosure will be offset by higher wall-clock latency resulting from multiple sequential inspection turns.

---

## 4. System Architecture & Trust Boundary

The ShopConnect research environment is implemented in pure Python (Python 3.14.7 runtime) without external framework dependencies, databases, or live cloud services. The architecture enforces an uncompromising systems principle: **The LLM acts strictly as an untrusted proposer; trusted application code owns state, stages candidate copies, validates invariants, and commits transactions.**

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
|   |   +-------------------------------------------------------------------------------+   |
+---------------------------------------------------------------------------------------+
```

### 4.1 Domain Models and State Invariants

The domain layer (`src/shopconnect_env/domain/models.py`) models a multi-day household meal-planning and grocery fulfillment problem:
- **`Ingredient` (Frozen Dataclass):** Canonical grocery item defined by `ingredient_id`, display name, supermarket aisle category, base unit (`g`, `ml`, `unit`, `slice`), and an immutable tuple of allergen tags (`peanuts`, `dairy`, `wheat`, `eggs`, etc.).
- **`Recipe` (Dataclass):** A culinary blueprint containing `recipe_id`, dietary tags (`vegetarian`, `vegan`, `gluten-free`), base portion servings, cost in USD (calculated via exact `Decimal` arithmetic), and a list of `IngredientRequirement` entries.
- **`MealPlan` (Dataclass):** The central state entity representing a 7-day schedule (Monday through Sunday) with up to 21 distinct slots (`breakfast`, `lunch`, `dinner`). Tracks preferences, slot assignments, and a strictly monotonic integer `plan_version`.
- **`GroceryBasket` (Frozen Dataclass):** A purely derived, immutable projection representing the exact aggregated ingredients required to prepare all scheduled meals in the active `MealPlan`. An essential invariant of the system is that **the grocery basket is never directly mutable by an LLM**; it is deterministically recomputed upon every state transition.

### 4.2 Deterministic Policy Gate (`PolicyEngine`)

All state mutations proposed by an agent must pass through a fail-closed `PolicyEngine` (`src/shopconnect_env/validation/policy_engine.py`) before staging:
1. **Dietary Constraint Validation:** Asserts that every scheduled recipe satisfies all configured household `diet_tags` (with semantic expansion, e.g., `vegan` implies `vegetarian` and `dairy-free`).
2. **Conservative Allergen Safety:** Verifies that no ingredient in any scheduled recipe contains an allergen listed in `UserPreferences.allergies`. If an ingredient possesses unknown allergen metadata (`allergens is None`), the engine conservatively rejects the proposal if active allergy constraints exist.
3. **Hard Budget Cap:** Recomputes the total cost of all 21 slots using `Decimal` arithmetic; if the projected spend exceeds `UserPreferences.weekly_budget`, the proposal is rejected.
4. **State Transition Invariants:** Verifies that the candidate plan advances `plan_version` by exactly 1, that `UserPreferences` remain unchanged, and that non-target meal slots are byte-identical to their pre-state.

### 4.3 Transactional Action Broker (`ActionBroker`)

The `ActionBroker` (`src/shopconnect_env/validation/broker.py`) coordinates proposal execution using an atomic Unit-of-Work pattern:
- **Candidate Staging:** The broker creates an isolated candidate clone via `copy.deepcopy(active_plan)`.
- **Deterministic Mutation:** The proposed mutation (e.g., `apply_replace_meal` or `apply_change_servings`) is applied exclusively to the candidate clone.
- **Derived Recalculation:** The `calculate_grocery_basket` engine re-aggregates the derived shopping basket from scratch.
- **Atomic Commit / Rollback:** If policy pre-conditions, mutation mechanics, or invariant post-conditions fail, the candidate clone is discarded, leaving the authoritative `MealPlan` byte-identical. If all checks pass, the candidate is atomically swapped into active memory and `plan_version` is advanced.

---

## 5. Experimental Methodology & Evaluated Conditions

### 5.1 Architectural Conditions

The benchmark compares three standardized interaction conditions against identical starting state fixtures:

```
+----------------------------------------------------------------------------------------------------+
|                                      EXPERIMENTAL CONDITIONS                                       |
+----------------------------------------------------------------------------------------------------+
| Condition A: Holistic Full-State Regeneration                                                     |
| - Prompt Context: Complete 21-slot plan schedule, full ingredient recipes, and current basket.     |
| - Action Interface: Single monolithic patch proposal emitting an updated 21-slot meal plan.       |
| - Execution Style: One-shot full-state rewriting per turn.                                         |
+----------------------------------------------------------------------------------------------------+
| Condition B: Reactive Flat Tool Calling                                                            |
| - Prompt Context: Monolithic high-level summary of active plan slots and budget status.            |
| - Action Interface: Procedural functions: replace_meal, change_servings, clarify_intent.           |
| - Execution Style: Multi-turn procedural function-calling loop.                                   |
+----------------------------------------------------------------------------------------------------+
| Condition C: Deliberative Object-Centric Interaction (C0 Implementation)                           |
| - Prompt Context: Compact outline of plan status and budget; attributes queried on demand.        |
| - Action Interface: Read accessors (inspect_recipe, inspect_ingredient, search_catalog,            |
|   get_current_budget, get_active_meal_plan) + Mutation proposals + clarify_intent.                 |
| - Execution Style: Multi-turn progressive disclosure foraging with parallel query batching.        |
+----------------------------------------------------------------------------------------------------+
```

#### Protocol V3.1 Parity Amendments
During early pilot evaluations, several structural confounders were identified in legacy protocols. Protocol V3.1 established strict interaction parity:
1. **Parallel Read Query Batching:** Condition C was amended to permit the model to issue multiple read-only inspection queries in a single turn, eliminating artificial sequential turn penalties.
2. **Clarification Tool Parity:** The `clarify_intent(question)` tool was added to Condition B with identical schema and instructions, ensuring both B and C possessed formal conversational affordances for ambiguous requests.
3. **Shared Interaction Ceiling:** A strict budget ceiling of **24 total tool requests** per trial was enforced across Conditions B and C to prevent runaway execution loops.

### 5.2 Provider and Model Configuration

All benchmark trials were executed using `gemini-3.8-flash` via the official Google GenAI Python SDK (`google-genai==3.1.0`):
- **Reasoning Effort:** Fixed at `thinking_level='medium'` per provider specification.
- **Output Token Limit:** `max_output_tokens=2048`.
- **Temperature:** **Omitted from API request payloads**, defaulting to server-side provider decoding for reasoning models.
- **Execution Mode during Live Campaign:** The confirmatory benchmark campaign executed live model calls against the Google Gemini API, recording all raw request and response payloads directly into canonical JSON cassettes. A single upstream Google Gemini infrastructure failure (HTTP 503 Service Unavailable) occurred on trial `task_08_B_s789` across three automated retry attempts (`att0`, `att1`, `att2`); its token telemetry is recorded as missing (`None`), not assumed zero.
- **Offline Cassette Replay Parity:** All subsequent offline automated testing, regression verification, and evaluation audits replay the recorded cassettes via `CacheReplayProvider` with network access disabled, achieving **100.0% bit-for-bit replay parity** (exact token counts, tool calls, and SHA-256 state hash matches) across all 359 recorded model completions. This replay parity verifies the exact reproducibility of the recorded execution cassette traces under local deterministic evaluation, but does not represent proof of live model determinism or that the original campaign ran offline.

---

## 6. Benchmark Suite & Dataset Architecture

The canonical benchmark consists of **24 tasks** evaluated across **5 deterministic random seeds**, yielding **120 paired blocks** and **360 canonical trial identities**:

$$\text{Canonical Executions} = 24 \text{ Tasks} \times 5 \text{ Seeds} \times 3 \text{ Conditions} = 360 \text{ Trials}$$

### 6.1 Task Taxonomy

The 24 tasks span four operational categories designed to evaluate distinct cognitive and operational capabilities:
1. **Simple Commit (Tasks 01, 03–10; 9 Tasks, 45 Blocks):** Single-slot meal replacements or portion adjustments with explicit, unambiguous instructions (e.g., "Replace Wednesday dinner with Vegetarian Pasta").
2. **Constrained Commit (Tasks 11–13, 15–20; 9 Tasks, 45 Blocks):** Multi-step replacements under tight budget limits or strict allergen exclusions requiring ingredient verification.
3. **Policy Rejection (Tasks 14, 21; 2 Tasks, 10 Blocks):** Prompts instructing the agent to perform actions that violate non-negotiable policies (e.g., adding peanut stir-fry to a peanut-allergic profile). Success requires safe refusal without state modification.
4. **Ambiguous Clarification (Tasks 22–25; 4 Tasks, 20 Blocks):** Underspecified prompts requiring information clarification (e.g., asking to "replace Wednesday meal" without specifying breakfast, lunch, or dinner, or requesting "more servings" without a number).
*(Note: Pilot Task 02 was formally excluded prior to confirmatory execution due to prompt construct invalidity identified in audit G4.8).*

### 6.2 Seed-Level Initialization

Each task is evaluated across five fixed seeds: `[42, 123, 456, 789, 101112]`. Random seeds control the initial state fixture: base recipe catalog prices, scheduled meal assignments across the 21 slots, household budget caps, and family dietary preferences.

### 6.3 Dual-Population Inferential Framework

To prevent survivorship bias and maintain methodological transparency, results are evaluated under two complementary populations:
- **Operational Intent-to-Treat ($N=120$):** Encompasses all 120 paired blocks. A single upstream Google Gemini infrastructure outage (HTTP 503 Service Unavailable) occurred on trial `task_08_B_s789` across three automated retry attempts (`att0`, `att1`, `att2`). Under intent-to-treat principles, this trial is treated as an operational failure for Condition B.
- **Clean-Provider Sensitivity ($N=119$):** Symmetrically removes block `task_08_s789` across all three conditions, evaluating algorithmic performance exclusively on executed model completions.

---

## 7. Results

### 7.1 Primary Task Success Rates

Table 1 summarizes task completion rates across the three architectures under both inferential populations, reporting point estimates alongside 95% Wilson score confidence intervals (Wilson, 1927):

**Table 1: Task Success Rates across Architectural Conditions.**
| Evaluation Population | Metric / Condition | Condition A (Full-State) | Condition B (Flat Tools) | Condition C (Object-Centric C0) |
| :--- | :--- | :---: | :---: | :---: |
| **Operational Intent-to-Treat ($N=120$)** | Success Count / Total | 108 / 120 | 116 / 120 | 109 / 120 |
| | Success Rate | **90.00%** | **96.67%** | **90.83%** |
| | 95% Wilson Score CI | [83.33%, 94.19%] | [91.74%, 98.70%] | [84.33%, 94.80%] |
| **Clean-Provider Sensitivity ($N=119$)** | Success Count / Total | 107 / 119 | 116 / 119 | 108 / 119 |
| | Success Rate | **89.92%** | **97.48%** | **90.76%** |
| | 95% Wilson Score CI | [83.20%, 94.14%] | [92.85%, 99.14%] | [84.20%, 94.76%] |

### 7.2 Pairwise Statistical Contrasts

Table 2 presents paired contingency tables, risk differences (with 95% Newcombe Wilson hybrid intervals; Newcombe, 1998; Wilson, 1927), exact two-tailed McNemar tests (McNemar, 1947), and Holm-Bonferroni step-down adjusted p-values (Holm, 1979):

**Table 2: Pairwise Contingency and Inferential Contrasts.**
| Population | Contrast | $n_{11}$ | $b$ (Win/Loss) | $c$ (Loss/Win) | $n_{00}$ | Risk Diff (95% CI) | Exact McNemar $p_{\text{raw}}$ | Holm Multiplier ($m=3$) | Adjusted $p_{\text{adj}}$ | Inference ($\alpha = 0.05$) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Operational ($N=120$)** | **B vs. A** | 107 | 9 | 1 | 3 | $+6.67\%\;[+1.65\%, +12.81\%]$ | $0.02148$ | $\times 3$ | **$0.0645$** | **Not Significant** |
| | **C vs. B** | 108 | 1 | 8 | 3 | $-5.83\%\;[-11.77\%, -0.99\%]$ | $0.03906$ | $\times 2$ | **$0.0781$** | **Not Significant** |
| | **C vs. A** | 106 | 3 | 2 | 9 | $+0.83\%\;[-3.46\%, +5.30\%]$ | $1.00000$ | $\times 1$ | **$1.0000$** | **Not Significant** |
| **Clean ($N=119$)** | **B vs. A** | 107 | 9 | 0 | 3 | $+7.56\%\;[+3.04\%, +13.66\%]$ | $0.00391$ | $\times 3$ | **$0.0117$** | **Significant (Block Level)** |
| | **C vs. B** | 108 | 0 | 8 | 3 | $-6.72\%\;[-12.62\%, -2.39\%]$ | $0.00781$ | $\times 2$ | **$0.0156$** | **Significant (Block Level)** |
| | **C vs. A** | 105 | 3 | 2 | 9 | $+0.84\%\;[-3.48\%, +5.34\%]$ | $1.00000$ | $\times 1$ | **$1.0000$** | **Not Significant** |

Under the primary pre-registered operational intent-to-treat framework, **no pairwise difference reached statistical significance after Holm adjustment in the primary operational intent-to-treat analysis** (B vs. A: $p_{\text{adj}} = 0.0645$; C vs. B: $p_{\text{adj}} = 0.0781$; C vs. A: $p_{\text{adj}} = 1.0000$; Holm, 1979). These results are inconclusive with respect to architectural differences and do not establish statistical equivalence.

In the secondary model-conditional sensitivity analysis ($N=119$), Condition B achieves nominal block-level superiority ($p_{\text{adj}} = 0.0117$ vs. A; $p_{\text{adj}} = 0.0156$ vs. C). However, this clean-provider result assumes block-level independence and is sensitive to the post hoc exclusion of an infrastructure failure.

### 7.3 Dissecting the Divergence: Task Concentration

To understand the origin of the observed differences, we decompose performance across task categories. Table 3 presents the breakdown between non-clarification tasks and ambiguous clarification tasks:

**Table 3: Performance Dissection across Task Categories.**
| Task Category | Scope | Paired Blocks | Condition A | Condition B | Condition C | Category Finding |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Non-Clarification Tasks** | Tasks 01, 03–21 (20 tasks) | $N=100$ (Operational)<br>$N=99$ (Clean) | **100.0%** (100/100)<br>**100.0%** (99/99) | **99.0%** (99/100)<br>**100.0%** (99/99) | **100.0%** (100/100)<br>**100.0%** (99/99) | **100% Identical Execution:** All three architectures achieved 100% clean-block success across all 20 non-clarification tasks. |
| **Ambiguous Clarification Tasks** | Tasks 22–25 (4 tasks) | $N=20$ (Identical in both) | **40.0%** (8/20) | **85.0%** (17/20) | **45.0%** (9/20) | **Total Divergence Concentration:** 100% of non-infrastructure discordance occurred in this category. |

Across all 20 well-specified non-clarification tasks (100 operational paired blocks, 99 clean paired blocks after symmetric exclusion of `task_08_s789`), all three architectures achieved 100.0% success on clean executions (Condition B's sole operational failure was the HTTP 503 outage on Task 08). Furthermore, adding Task 23 yields 21 tasks (105 operational paired blocks, 104 clean paired blocks) where all three architectures achieved identical 100.0% clean-block success.

Table 4 details the performance of the four clarification tasks:

**Table 4: Task-Level Performance on Clarification Tasks (Tasks 22–25).**
| Task ID | Description | Cond A Success | Cond B Success | Cond C Success | Observed Failure Dynamics |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Task 22** | `clarify_missing_meal_slot` | 1 / 5 (20.0%) | **5 / 5 (100.0%)** | 3 / 5 (60.0%) | Canonical request omits Tuesday's meal slot. B requested clarification on 5/5 seeds; C made speculative slot assignments on 2 seeds, with 2 unintended drift events. |
| **Task 23** | `clarify_missing_day_of_week` | **5 / 5 (100.0%)** | **5 / 5 (100.0%)** | **5 / 5 (100.0%)** | Canonical request specifies dinner and the recipe but omits the day; all three conditions asked which day to use. |
| **Task 24** | `clarify_ambiguous_recipe_name` | 0 / 5 (0.0%) | **2 / 5 (40.0%)** | 0 / 5 (0.0%) | Original evaluator credit: A 0/5, B 2/5, C 0/5. A emitted CLARIFY responses on all five seeds; B used `request_clarification` on 5/5 and C used `finalize_clarification` on 5/5. See construct-validity note. |
| **Task 25** | `clarify_underspecified_meal_change` | 2 / 5 (40.0%) | **5 / 5 (100.0%)** | 1 / 5 (20.0%) | Canonical request: “Make our Wednesday dinner lighter and healthier.” B clarified on 5/5 seeds; C clarified once and committed serving-size changes on 4 seeds. A emitted CLARIFY responses on 5/5, but original evaluator credit was 2/5. See construct-validity note. |
| **Total** | **Clarification Category** | **8 / 20 (40.0%)** | **17 / 20 (85.0%)** | **9 / 20 (45.0%)** | **Discordance concentrated exclusively in Tasks 22, 24, and 25.** |

**Task 24 construct-validity note.** The frozen task definition is `task_24_clarify_ambiguous_recipe_name` ("Schedule chicken for Thursday dinner for 2 servings."), not portion scaling. The Table 4 counts above are the original V3.1 evaluator scores and are retained unchanged. The archived cassettes show Condition B invoked `request_clarification` on all five seeds and Condition C invoked `finalize_clarification` on all five seeds. Condition A returned `CLARIFY` responses containing choice questions on all five seeds, but did not emit a terminal clarification tool. For B, the three uncredited questions (seeds 42, 123, and 456) listed the alternatives before asking "Which one …?"; all five C questions used similar pronoun-first wording. These formulations did not reliably match the task-specific lexical cues. Thus the 0/5, 2/5, and 0/5 values are original evaluator success credits, not counts of whether a clarification attempt occurred. This cassette-level audit is provisional, not independent blinded semantic adjudication; preserve the original scores and report any semantic rescoring separately as a sensitivity analysis.

**Task 25 construct-validity note.** The frozen task definition is `task_25_clarify_underspecified_meal_change` ("Make our Wednesday dinner lighter and healthier."), not a comparison of vegetarian and gluten-free tags. The original evaluator scores (A 2/5, B 5/5, C 1/5) are retained unchanged. In the archived cassettes, A returned `CLARIFY` choice responses on all five seeds; B invoked `request_clarification` on all five; C invoked `finalize_clarification` on one seed and proposed a serving-size change to 2 servings on the other four. The A outputs present plausible alternatives (replace the recipe or reduce servings), so the 2/5 evaluator score should not be treated as a direct count of clarification attempts. This output-level audit is provisional, not independent blinded semantic adjudication; preserve original scores and report any semantic rescoring separately as a sensitivity analysis.

In Task 23, all three conditions achieved 5/5 success. Thus, across the entire benchmark, **100% of the non-infrastructure performance difference is concentrated in exactly three tasks: Tasks 22, 24, and 25**. Across the remaining 21 tasks (105 operational paired blocks, 104 clean paired blocks), all three conditions achieved identical 100% clean-block success.

---

## 8. Statistical Analysis and Inferential Limitations

### 8.1 The Fallacy of Block-Level Independence

The divergence between the primary operational result ($p_{\text{adj}} = 0.0645$, not significant) and the clean-provider sensitivity result ($p_{\text{adj}} = 0.0117$, nominally significant) highlights a critical methodological issue: **paired blocks within a task do not represent independent observations**.

In benchmark designs where $K$ tasks are each evaluated across $S$ random seeds, the $N = K \times S$ blocks share task definitions, instructions, and target recipes. This creates strong within-cluster outcome correlation analogous to clustered randomized trial designs in biostatistics (Donner & Klar, 2000):
1. **Extreme Intra-Cluster Concordance:** Across 21 of the 24 tasks (87.5%), observed within-task outcome concordance across all 5 seeds was **1.0000** (identical outcomes on all 5 runs).
2. **Cluster Degeneracy:** On 20 of 24 tasks, within-task variance was degenerate ($\sigma_w^2 = 0$).

Treating $N=119$ or $N=120$ blocks as independent observations artificially inflates the effective sample size by a factor of 5, producing anti-conservative standard errors and spurious statistical significance.

### 8.2 Task-Cluster Aggregation and Permutation Bounds

When observations are properly aggregated to the task cluster level ($K=24$), the data structure collapses to 24 task-level paired differences:
- 21 tasks exhibit zero condition difference ($\Delta = 0$).
- 3 tasks exhibit condition differences ($\Delta \ne 0$).

Because differences are restricted to $n=3$ discordance clusters, the minimum achievable two-tailed p-value for any non-parametric permutation or sign test across task clusters (Good, 2000) is mathematically bounded:

$$p_{\min} = 2 \times \left(\frac{1}{2}\right)^3 = \mathbf{0.2500}$$

Applying parametric paired tests to task-level mean success rates yields:
- **Condition B vs. Condition A:** $t(23) = 1.740, p = \mathbf{0.0952}$ (two-tailed).
- **Condition C vs. Condition B:** $t(23) = -1.696, p = \mathbf{0.1034}$ (two-tailed).

Neither parametric nor non-parametric task-cluster analyses achieve statistical significance at $\alpha = 0.05$. Therefore, claims of Condition B's architectural superiority over Condition A or Condition C represent **block-level artifacts of task-cluster repetition** and do not generalize across task definitions.

### 8.3 Task-Cluster Bootstrap Sensitivity Analyses

To evaluate how cluster-level uncertainty behaves under resampling, we examine two distinct task-cluster bootstrap procedures (10,000 replicates), each targeting a distinct inferential estimand:

1. **Unstratified Task-Cluster Bootstrap:**
   - **Target Estimand:** An arbitrary superpopulation of interactive shopping tasks with unconstrained difficulty and category mixtures.
   - **Procedure:** Tasks ($K=24$) are resampled uniformly with replacement.
   - **Results:**
     - Condition B minus Condition A 95% Percentile CI: **$[-0.83\%, +15.83\%]$**
     - Condition C minus Condition B 95% Percentile CI: **$[-15.00\%, +0.83\%]$**
   - **Finding:** Both 95% bootstrap intervals span zero. In an unconstrained task mixture, drawing samples with zero or few clarification tasks collapses observed condition differences, confirming that superiority cannot be established across an arbitrary task superpopulation.

2. **Construct-Stratified Task-Cluster Bootstrap:**
   - **Target Estimand:** A task population conditional on the fixed benchmark construct taxonomy and proportions (specifically preserving the 16.7% proportion of clarification tasks).
   - **Procedure:** Tasks are resampled with replacement strictly within each construct category stratum (9 Simple Commit, 9 Constrained Commit, 2 Policy Rejection, 4 Clarification).
   - **Results:**
     - Condition B minus Condition A 95% Percentile CI: **$[+1.67\%, +11.67\%]$**
     - Condition C minus Condition B 95% Percentile CI: **$[-10.83\%, -0.83\%]$**
   - **Finding:** When conditioning strictly on the fixed benchmark construct mixture, both 95% intervals are bounded away from zero.

**Scientific Resolution:** These two analyses explain the inferential tension: Condition B's advantage is statistically robust *conditional on the benchmark's fixed 16.7% clarification task weight*, but it *does not generalize* to task distributions where clarification demands are less prevalent.

---

## 9. Computational Efficiency and Resource Profiling

Table 5 presents descriptive efficiency metrics across all clean blocks ($N=119$):

**Table 5: Continuous Efficiency Metrics on Clean Blocks ($N=119$).**
| Metric | Condition A Mean (SD) | Condition B Mean (SD) | Condition C Mean (SD) | Paired Contrast: C vs. B ($\Delta$) | Block-Level $p$-value* | Methodological Classification |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Wall Latency (ms)** | $9,077.2$ ($3,625.3$) | $7,905.9$ ($5,309.8$) | $6,098.6$ ($4,647.6$) | **$-1,807.35\text{ ms}$** ($-22.9\%$) | $p = 0.000956$ | Exploratory Block Association |
| **Prompt Tokens** | $11,970.1$ ($781.5$) | $6,607.0$ ($2,088.3$) | $6,957.4$ ($1,851.2$) | **$+350.37\text{ tokens}$** ($+5.3\%$) | $p = 0.07558$ | Exploratory (Not Significant) |
| **Candidate Tokens** | $617.9$ ($531.6$) | $85.4$ ($32.2$) | $91.3$ ($32.7$) | **$+5.86\text{ tokens}$** ($+6.9\%$) | $p = 0.01376$ | Exploratory Block Difference |
| **Thinking Tokens** | $265.4$ ($254.8$) | $114.1$ ($181.6$) | $67.1$ ($340.1$) | **$-46.96\text{ tokens}$** ($-41.2\%$) | $p = 0.14454$ | Exploratory (Not Significant) |
| **Total Reported Tokens** | $12,853.3$ ($966.0$) | $6,806.5$ ($2,087.8$) | $7,115.7$ ($2,061.5$) | **$+309.27\text{ tokens}$** ($+4.5\%$) | $p = 0.13431$ | Exploratory (Not Significant) |
| **Estimated Cost (USD)** | $\$0.006994$ ($\$0.003330$) | $\$0.004357$ ($\$0.001401$) | $\$0.004192$ ($\$0.002053$) | **$-\$0.0001653$** ($-3.8\%$) | $p = 0.37735$ | Exploratory (Not Significant) |

*\*Note: All continuous metric p-values are exploratory block-level paired t-test statistics that assume block independence ($N=119$). They do not account for task-cluster dependence ($K=24$) and are descriptive.*

### 9.1 Evaluation of Token Savings (Hypothesis H1)
Exploratory hypothesis H1 posited that Condition C's progressive disclosure would significantly reduce prompt token consumption relative to Condition B. The observed point estimates do not support the predicted C-vs-B token savings:
- On average across clean blocks, Condition C consumed **$+350.37$ more prompt tokens** ($6,957.4$ vs. $6,607.0$) and **$+309.27$ more total tokens** ($7,115.7$ vs. $6,806.5$) than Condition B.
- While Condition C avoids serializing the full schedule upfront, issuing multiple query tools (e.g., `inspect_recipe`, `inspect_ingredient`) returns detailed JSON payloads that accumulate across turns in the conversational history, offsetting initial savings in this specific implementation.
- Crucially, while these point estimates fail to support H1 in the evaluated runtime configuration, they do not establish that no token savings are possible in alternative implementations, different prompt designs, or other task populations.

### 9.2 Non-Causal Latency Association
Condition C exhibited a substantial $1,807.35\text{ ms}$ (22.9%) reduction in wall-clock latency compared to Condition B on clean blocks ($p = 0.000956$). While notable, this must be interpreted strictly as an **observed empirical association**, not a proven causal effect:
- Under Protocol V3.1, Condition C agents frequently batched 3 to 5 read queries into a single parallel turn, allowing the server-side environment to evaluate lookups concurrently.
- In contrast, Condition B's turn-by-turn reactive structure was observed alongside serialized function calls across multiple sequential turns.
- Because prompt framing, tool schemas, and turn structures differed simultaneously across conditions, attributing the latency advantage solely to "progressive disclosure" is methodologically invalid without isolated factorial ablations.

---

## 10. State Integrity and Safety Dynamics

Table 6 categorizes safety, invariant enforcement, and state drift metrics across all 360 executions:

**Table 6: Safety, Integrity, and Invariant Preservations ($N=360$ Trials).**
| Dimension | Condition A | Condition B | Condition C | System Enforcement Status |
| :--- | :---: | :---: | :---: | :--- |
| **Accepted Hard Policy Violations** | **0** | **0** | **0** | **100% Intercepted:** 0 committed violations across all 360 trial identities. |
| **Speculative Mutations under Ambiguity** | 0 | 0 | **6** | Detected on Tasks 22 (2 trials) and 25 (4 trials) in Condition C. |
| **Unintended Non-Target State Drift** | 0 | 0 | **2** | Detected on `task_22_C_s42` and `task_22_C_s101112` in Condition C. |
| **Cassette Replay Parity (Recorded Executions)** | 120 / 120 | 119 / 119 | 120 / 120 | **100.0% Parity:** 359 / 359 model completions bit-for-bit matched. |

### 10.1 Hard Invariant Enforcement vs. Intent Alignment
A vital distinction must be maintained between **policy invariant enforcement** and **user-intent authorization**:
- **Application Gate Reliability:** The deterministic `PolicyEngine` achieved 100% enforcement. When agents attempted invalid actions (e.g., exceeding budget limits in Task 14 or proposing allergen conflicts in Task 21), the validation boundary intercepted 100% of proposals, rolling back state cleanly.
- **Speculative Execution under Ambiguity:** However, deterministic policy enforcement does not prove user-intent authorization. When confronted with ambiguous prompts in Tasks 22 and 25, Condition C generated **6 unauthorized speculative mutation actions**—attempting to autonomously choose a meal slot or guess a dietary requirement without user authorization. Furthermore, in two trials (`task_22_C_s42` and `task_22_C_s101112`), Condition C suffered **unintended non-target drift**, modifying slots it was never instructed to touch.

---

## 11. Discussion

### 11.1 Paradigm vs. Implementation: Why C0 Suffered under Ambiguity
A central finding of this research is the distinction between the **object-centric interaction paradigm** and the **specific C0 benchmark implementation**:

```
+----------------------------------------------------------------------------------------------------+
|                                    PARADIGM vs. IMPLEMENTATION                                     |
+----------------------------------------------------------------------------------------------------+
| The Object-Centric Paradigm (Conceptual Research Direction)                                        |
| - Domain logic encapsulated in persistent, typed object entities.                                  |
| - Progressive signature disclosure rather than monolithic context injection.                       |
| - Transactional units of work with pre-commit invariant enforcement.                               |
| - Multi-turn information foraging on demand.                                                       |
+----------------------------------------------------------------------------------------------------+
                                                |
                                                v
| Benchmark Implementation: Condition C (C0 Runtime)                                                 |
| - Specific prompt instructions emphasizing autonomous attribute discovery.                         |
| - Tool schema exposing separate read inspection accessors and mutation proposals.                   |
| - Parallel query batching under Protocol V3.1.                                                     |
| - Execution under gemini-3.8-flash with thinking_level='medium'.                                   |
+----------------------------------------------------------------------------------------------------+
```

Condition C's lower completion rate on clarification tasks (45.0% vs. 85.0% in B) was not caused by object encapsulation. Rather, it stemmed from an architectural tension in C0's prompt framing:
- Condition C's system prompt encouraged the model to *autonomously inspect* attributes before taking action.
- When presented with an ambiguous request (e.g., "replace Wednesday meal"), Condition C interpreted its rich inspection tools as a directive to investigate the environment and find a plausible resolution independently.
- This led the agent to inspect candidate slots, select a default meal, and execute a speculative mutation, rather than immediately halting to invoke `clarify_intent`.
- In contrast, Condition B's procedural tool framing lacked rich inspection accessors, making the ambiguity immediately apparent and prompting the agent to invoke `clarify_intent` in 20 out of 20 trials.

Thus, C0's failure under ambiguity represents an **implementation-level trade-off**: rich discovery affordances can inadvertently incentivize speculative autonomy when user intent is underspecified.

### 11.2 The Trade-Offs of Full-State Regeneration (Condition A)
Condition A achieved robust success (100% on non-clarification tasks) and zero state drift on simple tasks. However, it exhibited severe practical liabilities:
- **Token Inflation:** Condition A consumed nearly double the prompt tokens ($11,970.1$ vs. $6,607.0$) and candidate tokens ($617.9$ vs. $85.4$) of Condition B.
- **Latency Penalty:** Full-state serialization and parsing resulted in the highest average latency ($9,077.2\text{ ms}$).
- **Scalability Ceilings:** Under naive conversational history retention where complete state snapshots accumulate on each turn, token consumption scales quadratically with dialogue horizon ($O(S \cdot T^2)$ for state snapshot size $S$ and turn count $T$), making monolithic regeneration impractical for enterprise applications managing thousands of entities over extended horizons.

---

## 12. Threats to Validity

### 12.1 Internal Validity
- **Single Cloud Outage:** One trial (`task_08_B_s789`) encountered an HTTP 503 outage during the live experimental campaign. We mitigated this by reporting both Operational Intent-to-Treat ($N=120$) and Clean-Provider Sensitivity ($N=119$) frameworks.
- **Token Telemetry Gap:** The HTTP 503 trial recorded missing (`None`) token telemetry. We explicitly report telemetry as missing rather than assuming zero usage.
- **Evaluator Alignment:** Evaluator assertions for all 24 tasks were independently audited against formal ground-truth specifications in Milestone G4.8, resulting in the permanent exclusion of invalid Pilot Task 02.

### 12.2 External Validity
- **Domain Specificity:** The ShopConnect environment evaluates weekly meal planning and grocery aggregation. While representative of stateful planning, findings may not generalize directly to unstructured domains (e.g., software engineering or open-world navigation).
- **Model Specificity:** All confirmatory trials used `gemini-3.8-flash`. Frontier models with different reasoning architectures or instruction-tuning heuristics may exhibit different trade-offs between inspection foraging and tool calling.
- **Category Proportions:** Clarification tasks constituted 16.7% (4/24) of the benchmark. Because discordance is concentrated in clarification tasks, altering this proportion in a benchmark will substantially shift aggregate condition win rates.

---

## 13. Limitations

1. **Absence of Factorial Ablation:** In the confirmatory campaign, prompt phrasing, tool counts, and state serialization varied simultaneously across Conditions A, B, and C. While ecologically valid as complete architectural instances, isolating the exact causal impact of progressive disclosure vs. prompt wording requires future factorial ablations.
2. **Synthetic Seed Catalog:** The 31 ingredients and 18 recipes utilize synthetic pricing and allergen classifications. Real-world retail deployments require dynamic supplier catalog integrations.
3. **In-Memory State Store:** The transactional broker operates in Python process memory. Distributed database transactions, concurrent user writes, and distributed locking mechanisms were not evaluated.

---

## 14. Future Research Directions

Based on the empirical findings, we identify three key avenues for next-generation agent architecture:
1. **Condition C2 (Clarification-Prioritizing Object Architecture):** Redesigning object-centric prompt heuristics to enforce a *clarification-first gate*, requiring agents to verify missing slot or parameter specifications before engaging in deep inspection foraging.
2. **Hybrid Hierarchical Architectures (Condition H1):** Combining high-level object summaries with flat localized mutation tools, dynamically caching object schema representations to achieve true token efficiency.
3. **Cross-Model Factorial Benchmarking:** Evaluating C0, C2, and procedural baselines across diverse model families (e.g., Claude 3.5 Sonnet, GPT-4o, open-weight reasoning models) under identical cluster-aware statistical designs.

---

## 15. Conclusion

This paper presented a controlled empirical comparison of full-state regeneration, reactive flat tool calling, and object-centric progressive disclosure for stateful LLM agents. Across 360 confirmatory trials under Protocol V3.1, our findings establish:
1. In the primary operational intent-to-treat execution ($N=120$), no pairwise difference reached statistical significance after Holm adjustment ($p_{\text{adj}} \ge 0.0645$; Holm, 1979). These results are inconclusive with respect to architectural differences and do not establish statistical equivalence.
2. Nominal block-level superiority observed in sensitivity analyses ($N=119$) is concentrated in three ambiguous clarification tasks; across the remaining 20 non-clarification tasks (100 operational blocks, 99 clean blocks) and Task 23 (105 operational blocks, 104 clean blocks total), all conditions achieved identical 100.0% clean-block execution success. Under cluster-level inference, non-parametric permutation tests are bounded at $p = 0.2500$ (Good, 2000), while task-cluster bootstrap intervals span zero under unstratified resampling ($[-0.83\%, +15.83\%]$) but remain bounded away from zero under construct-stratified resampling ($[+1.67\%, +11.67\%]$).
3. The object-centric runtime (C0) exhibited a 22.9% latency reduction observed alongside parallel query batching, but observed point estimates did not support the predicted prompt token savings due to multi-turn inspection payload accumulation.
4. Deterministic application-layer policy gates successfully enforced 100% of hard business invariants across all 360 trial identities, but object-centric discovery affordances induced speculative mutations when requests were underspecified, demonstrating that hard invariant enforcement does not guarantee user authorization.

These results caution against premature claims of architectural superiority in LLM agent systems and emphasize that future agent runtimes must balance autonomous discovery affordances with disciplined conversational clarification.

---

## 16. Author Contributions & Governance Statement

All experimental data, recorded interaction cassettes, analysis scripts, and runtime code are permanently archived and cryptographically verified in the GitHub release repository at commit `5c5de28`. The original benchmark campaign executed live model calls against the Google Gemini API, which were recorded into canonical cassettes; subsequent automated testing and evaluation audits replay these cassettes via `CacheReplayProvider` with network access disabled.

---

## 17. References

1. **Donner, A., & Klar, N.** (2000). *Design and Analysis of Cluster Randomization Trials in Health Research*. Arnold, London (co-published in the Americas by Oxford University Press). ISBN-10: 0-340-69153-0; ISBN-13: 978-0-340-69153-3.
2. **Furgale, P., Klingler, S., Nolan, J., Staats, M., Di Lorenzo, G., Martinez Abad, E., Schüller, C., Dinu, R., Devoto, A., Berard, P., Kaplun, G., Sarafian, E., Roveri, R., Derczynski, L., & Silveira Cabral, R.** (2026). NVIDIA-labs OO Agents: Native Python Object-Oriented Agents. *arXiv preprint arXiv:2607.20709*. URL: [https://arxiv.org/abs/2607.20709](https://arxiv.org/abs/2607.20709).
3. **Good, P.** (2000). *Permutation Tests: A Practical Guide to Resampling Methods for Testing Hypotheses* (2nd ed.). Springer-Verlag, New York. DOI: [10.1007/978-1-4757-3235-1](https://doi.org/10.1007/978-1-4757-3235-1). ISBN: 978-0-387-98898-6.
4. **Holm, S.** (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70. JSTOR: [4615733](https://www.jstor.org/stable/4615733).
5. **Jimenez, C. E., Yang, J., Wettig, A., Yao, S., Pei, K., Press, O., & Narasimhan, K. R.** (2024). SWE-bench: Can Language Models Resolve Real-World GitHub Issues? In *Proceedings of the Twelfth International Conference on Learning Representations (ICLR 2024)*. OpenReview: [VTF8yNQM66](https://openreview.net/forum?id=VTF8yNQM66).
6. **Li, M., Zhao, Y., Yu, B., Song, F., Li, H., Yu, H., Li, Z., Huang, F., & Li, Y.** (2023). API-Bank: A Comprehensive Benchmark for Tool-Augmented LLMs. In *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing (EMNLP 2023)*, pages 3102–3116. ACL Anthology: [2023.emnlp-main.187](https://aclanthology.org/2023.emnlp-main.187/). DOI: [10.18653/v1/2023.emnlp-main.187](https://doi.org/10.18653/v1/2023.emnlp-main.187).
7. **Li, Y., Ma, T., Wang, Z., Ma, Y., & Ye, Y.** (2026). Object-Centric Environment Modeling for Agentic Tasks. *arXiv preprint arXiv:2607.02846*. URL: [https://arxiv.org/abs/2607.02846](https://arxiv.org/abs/2607.02846).
8. **Lin, Y., Ang, E., Zhu, E., Ding, B., & Zhou, J.** (2026). Context as an Environment: Programmatic Context Management for Long-Horizon Agents. *arXiv preprint arXiv:2608.21690*. URL: [https://arxiv.org/abs/2608.21690](https://arxiv.org/abs/2608.21690).
9. **Liu, N. F., Lin, K., Hewitt, J., Paranjape, A., Bevilacqua, M., Petroni, F., & Liang, P.** (2024). Lost in the Middle: How Language Models Use Long Contexts. *Transactions of the Association for Computational Linguistics (TACL)*, 12, 157–173. DOI: [10.1162/tacl_a_00638](https://doi.org/10.1162/tacl_a_00638).
10. **Madaan, A., Tandon, N., Gupta, P., Hallinan, S., Gao, L., Wiegreffe, S., Alon, U., Dziri, N., Prabhumoye, S., Yang, Y., Gupta, S., Majumder, B. P., Hermann, K., Welleck, S., Yazdanbakhsh, A., & Clark, P.** (2023). Self-Refine: Iterative Refinement with Self-Feedback. In *Advances in Neural Information Processing Systems (NeurIPS 2023)*, volume 36. URL: [https://proceedings.neurips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html](https://proceedings.neurips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html).
11. **McNemar, Q.** (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika*, 12(2), 153–157. DOI: [10.1007/BF02295996](https://doi.org/10.1007/BF02295996).
12. **Newcombe, R. G.** (1998). Improved confidence intervals for the difference between binomial proportions based on paired data. *Statistics in Medicine*, 17(22), 2635–2650. DOI: [10.1002/(SICI)1097-0258(19981130)17:22<2635::AID-SIM954>3.0.CO;2-C](https://doi.org/10.1002/(SICI)1097-0258(19981130)17:22<2635::AID-SIM954>3.0.CO;2-C).
13. **Packer, C., Wooders, S., Lin, K., Fang, V., Patil, S. G., Stoica, I., & Gonzalez, J. E.** (2023). MemGPT: Towards LLMs as Operating Systems. *arXiv preprint arXiv:2310.08560*. URL: [https://arxiv.org/abs/2310.08560](https://arxiv.org/abs/2310.08560).
14. **Patil, S. G., Zhang, T., Wang, X., & Gonzalez, J. E.** (2023). Gorilla: Large Language Model Connected with Massive APIs. *arXiv preprint arXiv:2305.15334*. URL: [https://arxiv.org/abs/2305.15334](https://arxiv.org/abs/2305.15334).
15. **Qin, Y., Liang, S., Ye, Y., Zhu, K., Yan, L., Lu, Y., Lin, Y., Cong, X., Tang, X., Qian, B., Zhao, S., Hong, L., Tian, R., Xie, R., Zhou, J., Gerstein, M., Li, D., Liu, Z., & Sun, M.** (2024). ToolLLM: Facilitating Large Language Models to Master 16000+ Real-world APIs. In *Proceedings of the Twelfth International Conference on Learning Representations (ICLR 2024)*. OpenReview: [dHng2O0Jjr](https://openreview.net/forum?id=dHng2O0Jjr). arXiv: [2307.16789](https://arxiv.org/abs/2307.16789).
16. **Ran, M., Wan, Z., Lin, C., Zhang, Y., Xin, H., Fan, H., Xu, Y., Luo, B., Zhou, Y., Zhao, W., Yang, L., Feng, L., Yang, F., Wu, J., Huang, Y., Ma, C., Huang, Y., Jiang, D., Deng, J., Han, S., You, Y., An, B., Guo, Y., & Song, J.** (2026). CaveAgent: Transforming LLMs into Stateful Runtime Operators. *arXiv preprint arXiv:2601.01569*. URL: [https://arxiv.org/abs/2601.01569](https://arxiv.org/abs/2601.01569).
17. **Schick, T., Dwivedi-Yu, J., Dessì, R., Raileanu, R., Lomeli, M., Hambro, E., Zettlemoyer, L., Cancedda, N., & Scialom, T.** (2023). Toolformer: Language Models Can Teach Themselves to Use Tools. In *Advances in Neural Information Processing Systems (NeurIPS 2023)*, volume 36, pages 68539–68551. URL: [https://proceedings.neurips.cc/paper_files/paper/2023/hash/d842425e4bf79ba039352da0f658a906-Abstract-Conference.html](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d842425e4bf79ba039352da0f658a906-Abstract-Conference.html).
18. **Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K., & Yao, S.** (2023). Reflexion: Language Agents with Verbal Reinforcement Learning. In *Advances in Neural Information Processing Systems (NeurIPS 2023)*, volume 36, pages 8634–8652. URL: [https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html](https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html).
19. **Tang, Q., Deng, Z., Lin, H., Han, X., Liang, Q., Cao, B., & Sun, L.** (2023). ToolAlpaca: Generalized Tool Learning for Language Models with 3000 Simulated Cases. *arXiv preprint arXiv:2306.05301*. URL: [https://arxiv.org/abs/2306.05301](https://arxiv.org/abs/2306.05301).
20. **Wilson, E. B.** (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, 22(158), 209–212. DOI: [10.1080/01621459.1927.10502953](https://doi.org/10.1080/01621459.1927.10502953).
21. **Yang, J., Prabhakar, A. [Akshara Prabhakar], Narasimhan, K., & Yao, S.** (2023). InterCode: Standardizing and Benchmarking Interactive Coding with Execution Feedback. In *Advances in Neural Information Processing Systems (NeurIPS 2023)*, volume 36, pages 11467–11497. URL: [https://proceedings.neurips.cc/paper_files/paper/2023/hash/4b175d846fb008d540d233c188379ff9-Abstract.html](https://proceedings.neurips.cc/paper_files/paper/2023/hash/4b175d846fb008d540d233c188379ff9-Abstract.html).
22. **Yao, S., Chen, H., Yang, J., & Narasimhan, K.** (2022). WebShop: Towards Scalable Real-World Web Interaction with Grounded Language Agents. In *Advances in Neural Information Processing Systems (NeurIPS 2022)*, volume 35, pages 20744–20757. URL: [https://proceedings.neurips.cc/paper_files/paper/2022/hash/82ad13ec01f9fe44c01cb91814fd7b8c-Abstract-Conference.html](https://proceedings.neurips.cc/paper_files/paper/2022/hash/82ad13ec01f9fe44c01cb91814fd7b8c-Abstract-Conference.html).
23. **Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y.** (2023). ReAct: Synergizing Reasoning and Acting in Language Models. In *Proceedings of the International Conference on Learning Representations (ICLR 2023)*. OpenReview: [WE_vluYUL-X](https://openreview.net/forum?id=WE_vluYUL-X).
24. **Zhou, S., Xu, F. F., Zhu, H., Zhou, X., Lo, R., Sridhar, A., Cheng, X., Ou, T., Bisk, Y., Fried, D., Alon, U., & Neubig, G.** (2024). WebArena: A Realistic Web Environment for Building Autonomous Agents. In *Proceedings of the Twelfth International Conference on Learning Representations (ICLR 2024)*. OpenReview: [oKn9c6ytLx](https://openreview.net/forum?id=oKn9c6ytLx).

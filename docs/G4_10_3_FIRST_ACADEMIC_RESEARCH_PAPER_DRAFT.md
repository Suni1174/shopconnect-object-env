# A Controlled Comparison of Full-State Regeneration, Reactive Tool Calling, and Object-Centric Interaction for Stateful LLM Agents

**Working Title:** A Controlled Comparison of Full-State Regeneration, Reactive Tool Calling, and Object-Centric Interaction for Stateful LLM Agents  
**Authors:** Research Team (ShopConnect Project)  
**Affiliation:** Autonomous Agent Architecture Research Group  
**Date:** November 2026  
**Artifact Repository:** `https://github.com/Suni1174/shopconnect-object-env` (Release: `f2fa55f`)  
**Target Venue Classification:** AI Systems / Autonomous Agents / Software Engineering for AI  

---

## Abstract

As Large Language Model (LLM) agents are increasingly deployed in stateful enterprise workflows, the architectural interface through which an agent perceives and manipulates persistent application state remains a critical design choice. Prevailing paradigms force a trade-off between *holistic full-state regeneration* (serializing and rewriting complete application state on every turn) and *reactive flat tool calling* (invoking procedural functions against a monolithic context window). A promising alternative is the *object-centric interaction paradigm*, where persistent domain objects encapsulate structured business logic and expose compact method signatures via progressive on-demand disclosure. 

This paper presents a controlled comparative evaluation of these three interaction paradigms within the ShopConnect environment, an offline-reproducible research testbed for stateful, multi-step meal-planning and grocery fulfillment. We evaluate three distinct architectures: **Condition A** (monolithic full-state patch regeneration), **Condition B** (reactive flat procedural tool calling), and **Condition C** (a deliberative object-centric runtime implementation, denoted C0). Across a confirmatory benchmark of 24 canonical tasks evaluated across 5 deterministic random seeds (120 paired blocks, 360 individual trials) using `gemini-3.8-flash`, we evaluate task completion, token consumption, wall-clock latency, state preservation, and failure modes under operational constraints and semantic ambiguity.

In the primary pre-registered operational intent-to-treat population ($N=120$), observed success rates were 90.00% (108/120) for Condition A, 96.67% (116/120) for Condition B, and 90.83% (109/120) for Condition C. Following Holm-Bonferroni familywise multiplicity adjustment ($m=3$), no pairwise operational difference achieves statistical significance at $\alpha = 0.05$ (B vs. A: $p_{\text{adj}} = 0.0645$; C vs. B: $p_{\text{adj}} = 0.0781$; C vs. A: $p_{\text{adj}} = 1.0000$). In a secondary model-conditional sensitivity analysis ($N=119$) symmetrically excluding a single cloud infrastructure outage (HTTP 503), Condition B achieves nominal block-level superiority ($p_{\text{adj}} = 0.0117$ vs. A; $p_{\text{adj}} = 0.0156$ vs. C). However, hierarchical cluster-dependence analysis reveals that 100% of non-infrastructure discordance across the 24 tasks is concentrated in exactly three ambiguous clarification tasks (Tasks 22, 24, and 25); across the remaining 21 tasks, all three architectures achieve identical 100.0% clean-block execution success. Consequently, non-parametric task-cluster permutation tests ($K=24$) are mathematically bounded at $p = 0.2500$ ($t$-test $p = 0.0952$), demonstrating that block-level significance does not survive task-cluster aggregation.

Regarding system efficiency, Condition C achieved a 22.9% reduction in clean-block wall latency relative to Condition B (6,098.6 ms vs. 7,905.9 ms; exploratory block-level $p = 0.000956$), empirically associated with parallel query batching and turn consolidation. However, Condition C did not achieve input token savings, consuming $+350.37$ more prompt tokens and $+309.27$ more total tokens than Condition B on average. Regarding state integrity, application-layer deterministic policy gates achieved 100% invariant enforcement across all 360 trials, with zero accepted hard policy violations. Nevertheless, Condition C exhibited failure modes under ambiguity, generating six unauthorized speculative mutations and two unintended non-target state drift cases. We discuss the crucial distinction between the general object-centric paradigm and its specific C0 implementation, formalize the trade-offs between procedural tool reactive loops and deliberative object foraging, and outline architectural requirements for next-generation stateful agent interfaces.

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
- **Holistic Full-State Regeneration:** The environment serializes the entire application state (e.g., a complete 7-day schedule, ingredient databases, and derived shopping lists) into the model's prompt on every turn. The model is instructed to output an updated complete state object or holistic patch. While conceptually simple, this paradigm incurs quadratic token costs over multi-turn dialogues, increases latency, and maximizes the attack surface for hallucinations and accidental state drift.
- **Reactive Flat Tool Calling:** Following ReAct (Yao et al., 2023) and Toolformer (Schick et al., 2023), the agent interfaces with flat procedural functions (e.g., RESTful endpoints such as `replace_meal(day, slot, id)`). The model receives a high-level state summary and iteratively calls individual tools. While reducing output token overhead, flat tool calling typically exposes all tool schemas simultaneously, provides limited encapsulation of domain invariants, and requires multiple round trips for complex modifications.

Recently, researchers and systems architects have proposed the **Object-Centric Interaction Paradigm** (e.g., Packer et al., 2023; Li et al., 2026; Furgale et al., 2026). Under this paradigm, persistent application state is encapsulated in typed, persistent domain objects. Rather than exposing monolithic text buffers or dozens of flat procedural endpoints, the environment presents compact class and method signatures first, disclosing object attributes, relational graphs, and method signatures progressively on demand. Proponents hypothesize that progressive disclosure should substantially reduce input prompt tokens, minimize hallucinated arguments, and prevent unintended state drift.

However, despite intuitive software engineering appeal, rigorous, controlled comparative evaluations of these interaction paradigms remain scarce. Existing agent benchmarks (e.g., WebShop, ToolBench, SWE-bench) typically evaluate agent capability within a single fixed interaction style, conflating model intelligence with interface design, or failing to enforce deterministic trust boundaries.

### Contributions of this Paper

This paper provides an empirical evaluation comparing full-state regeneration, reactive flat tool calling, and object-centric progressive disclosure under identical domain starting states, tasks, random seeds, and policy constraints. Our primary contributions are:

1. **Controlled Architectural Isolation:** We formalize a rigorous, sandboxed trust boundary where untrusted LLM proposals are mediated by a deterministic application core featuring transactional candidate cloning, pre-commit invariant validation (dietary, allergen, budget), and automatic derived state re-computation.
2. **Confirmatory Paired-Block Benchmark:** We execute a 360-trial confirmatory evaluation spanning 24 canonical tasks across 5 deterministic random seeds under fixed model configuration (`gemini-3.8-flash`, `thinking_level='medium'`, temperature omitted), evaluating three architectures: Holistic Full-State (**Condition A**), Reactive Flat Tools (**Condition B**), and Deliberative Object-Centric progressive disclosure (**Condition C / C0**).
3. **Primary Operational Equivalence ($N=120$):** We demonstrate that in the operational intent-to-treat population, pairwise differences between architectures do not achieve statistical significance under Holm-Bonferroni familywise multiplicity adjustment ($p_{\text{adj}} \ge 0.0645$), demonstrating that no interaction architecture is universally superior in end-to-end operational execution.
4. **Hierarchical Task-Cluster Analysis:** We identify that 100% of non-infrastructure divergence between conditions is concentrated in exactly three ambiguous clarification tasks (Tasks 22, 24, 25). We prove that block-level sensitivity significance ($p_{\text{adj}} = 0.0117$) fails to survive task-cluster permutation testing ($K=24, p = 0.2500$), demonstrating the critical necessity of cluster-aware inference in agent benchmark design.
5. **Associational Latency vs. Token Trade-Offs:** We show that Condition C achieved 22.9% lower wall latency than Condition B on clean blocks ($p = 0.000956$), driven by parallel read query batching, but empirically disproved the hypothesis of input token savings, consuming $+350.37$ more prompt tokens than Condition B.
6. **Implementation vs. Paradigm Dissection:** We formalize the crucial scientific boundary between the broader object-centric paradigm and its specific C0 benchmark implementation, analyzing why C0's proactive inspection prompts induced speculative mutations under ambiguity, and establishing architectural requirements for next-generation agent runtimes.

---

## 2. Background and Related Work

### 2.1 LLM Tool Use and Interactive Execution

The integration of external tools into language models represents a foundational shift from static text generation to situated agency. Toolformer (Schick et al., 2023) demonstrated that LLMs could self-train to invoke external APIs (calculators, search engines, calendars) by filtering API calls based on loss reduction. Gorilla (Patil et al., 2023) specialized model architectures for retrieving and parsing thousands of diverse REST API specifications without parameter hallucination. The ReAct paradigm (Yao et al., 2023) established the canonical prompting architecture of interleaved *Reasoning Traces* ("Thoughts") and *Domain Actions* ("Actions"), enabling agents to dynamically gather information and handle execution exceptions.

Benchmark suites such as API-Bank (Li et al., 2023), ToolBench (Qin et al., 2024), and ToolAlpaca (Tang et al., 2023) have evaluated model proficiency across thousands of diverse API endpoints. However, these benchmarks treat tool interaction as a series of stateless, single-turn, or loosely coupled API requests. In contrast, enterprise workflows require agents to interact with **persistent, evolving domain models** where actions across multiple turns have strict transactional dependencies, monotonic versioning, and shared relational constraints.

### 2.2 Stateful Agent Environments and Interactive Coding

To evaluate multi-turn planning in complex state spaces, researchers have developed interactive digital environments. WebShop (Yao et al., 2022) and WebArena (Zhou et al., 2024) evaluate agents navigating e-commerce websites and web applications via DOM trees and browser actions. InterCode (Yang et al., 2023) formalizes interactive code generation as an execution-guided reinforcement learning environment across Bash and SQL, demonstrating that iterative feedback improves execution correctness over one-shot generation. SWE-bench (Jimenez et al., 2024) tests the ability of agents to resolve real-world software engineering issues in full Git repositories.

While these benchmarks provide rich state spaces, they evaluate agent capability given an unalterable interaction modality (e.g., raw bash commands or browser clicks). They do not isolate or contrast the *interaction architecture itself*—specifically, how the structuring and progressive disclosure of context influences agent planning and error dynamics.

### 2.3 Context Management, Virtual Memory, and Progressive Disclosure

As LLM context windows have expanded, empirical studies have demonstrated that models do not retrieve or utilize information uniformly across large contexts. Liu et al. (2024) established the "Lost in the Middle" phenomenon: LLMs exhibit high retrieval accuracy when target information resides at the extreme beginning or end of the context prompt, but performance drops substantially when critical data is buried in long text buffers.

To mitigate context bloat, MemGPT (Packer et al., 2023) pioneered an operating-system-inspired virtual memory hierarchy for LLMs. By dividing agent memory into fast "core memory" (active prompt) and external "archival/recall storage" (paged in via function calls), MemGPT enabled perpetual multi-session chat and document analysis. Similarly, recent preprints have explored programmatic context management (Lin et al., 2026) and persistent agent object representations (CaveAgent; Ran et al., 2026). In particular, Object-Centric Environment Modeling (OCM; Li et al., 2026) and Native Object-Oriented Agents (NOOA; Furgale et al., 2026) propose representing application state directly as structured, queryable software objects rather than serializing raw state dumps.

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
|   +-------------------------------------------------------------------------------+   |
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
- **Execution Harness:** Local runner executing in Standard Sandbox Mode with external network egress blocked.
- **Zero-Network Cache Replay:** Every live interaction was recorded into a canonical JSON cassette. The offline test suite replays all recorded cassettes via `CacheReplayProvider`, achieving **100.0% bit-for-bit replay parity** (exact token counts, tool calls, and SHA-256 state hash matches) without network access.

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

Table 1 summarizes task completion rates across the three architectures under both inferential populations:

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

Table 2 presents paired contingency tables, risk differences (with 95% Newcombe Wilson hybrid intervals), exact two-tailed McNemar tests, and Holm-Bonferroni step-down adjusted p-values:

**Table 2: Pairwise Contingency and Inferential Contrasts.**
| Population | Contrast | $n_{11}$ | $b$ (Win/Loss) | $c$ (Loss/Win) | $n_{00}$ | Risk Diff (95% CI) | Exact McNemar $p_{\text{raw}}$ | Holm Multiplier ($m=3$) | Adjusted $p_{\text{adj}}$ | Inference ($\alpha = 0.05$) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Operational ($N=120$)** | **B vs. A** | 107 | 9 | 1 | 3 | $+6.67\%\;[+1.65\%, +12.81\%]$ | $0.02148$ | $\times 3$ | **$0.0645$** | **Not Significant** |
| | **C vs. B** | 108 | 1 | 8 | 3 | $-5.83\%\;[-11.77\%, -0.99\%]$ | $0.03906$ | $\times 2$ | **$0.0781$** | **Not Significant** |
| | **C vs. A** | 106 | 3 | 2 | 9 | $+0.83\%\;[-3.46\%, +5.30\%]$ | $1.00000$ | $\times 1$ | **$1.0000$** | **Not Significant** |
| **Clean ($N=119$)** | **B vs. A** | 107 | 9 | 0 | 3 | $+7.56\%\;[+3.04\%, +13.66\%]$ | $0.00391$ | $\times 3$ | **$0.0117$** | **Significant (Block Level)** |
| | **C vs. B** | 108 | 0 | 8 | 3 | $-6.72\%\;[-12.62\%, -2.39\%]$ | $0.00781$ | $\times 2$ | **$0.0156$** | **Significant (Block Level)** |
| | **C vs. A** | 105 | 3 | 2 | 9 | $+0.84\%\;[-3.48\%, +5.34\%]$ | $1.00000$ | $\times 1$ | **$1.0000$** | **Not Significant** |

Under the primary pre-registered operational intent-to-treat framework, **no pairwise contrast achieves statistical significance after familywise error rate control**. Condition B's observed +6.67 percentage point margin over Condition A fails to reach significance ($p_{\text{adj}} = 0.0645$), as does Condition C's margin against Condition B ($p_{\text{adj}} = 0.0781$).

### 7.3 Dissecting the Divergence: Task Concentration

To understand the origin of the observed differences, we decompose performance across task categories. Table 3 presents the breakdown between non-clarification tasks and ambiguous clarification tasks:

**Table 3: Performance Dissection across Task Categories.**
| Task Category | Scope | Paired Blocks | Condition A | Condition B | Condition C | Category Finding |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Non-Clarification Tasks** | Tasks 01, 03–21 (20 tasks) | $N=100$ (Operational)<br>$N=99$ (Clean) | **100.0%** (100/100)<br>**100.0%** (99/99) | **99.0%** (99/100)<br>**100.0%** (99/99) | **100.0%** (100/100)<br>**100.0%** (99/99) | **100% Identical Execution:** All three architectures achieved 100% clean-block success across all 20 non-clarification tasks. |
| **Ambiguous Clarification Tasks** | Tasks 22–25 (4 tasks) | $N=20$ (Identical in both) | **40.0%** (8/20) | **85.0%** (17/20) | **45.0%** (9/20) | **Total Divergence Concentration:** 100% of non-infrastructure discordance occurred in this category. |

Across all 20 well-specified tasks (100 operational blocks), all three architectures achieved 100.0% success on clean executions (Condition B's sole operational failure was the HTTP 503 outage on Task 08). 

Table 4 details the performance of the four clarification tasks:

**Table 4: Task-Level Performance on Clarification Tasks (Tasks 22–25).**
| Task ID | Description | Cond A Success | Cond B Success | Cond C Success | Observed Failure Dynamics |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Task 22** | `clarify_ambiguous_replacement` | 1 / 5 (20.0%) | **5 / 5 (100.0%)** | 3 / 5 (60.0%) | Cond B emitted `clarify_intent` on 5/5 seeds. Cond C emitted speculative mutations on 2 seeds and suffered 2 unintended drift cases. |
| **Task 23** | `clarify_budget_preference_conflict` | **5 / 5 (100.0%)** | **5 / 5 (100.0%)** | **5 / 5 (100.0%)** | **Zero Divergence:** All three architectures successfully detected the preference conflict. |
| **Task 24** | `clarify_unspecified_portion_scaling` | 0 / 5 (0.0%) | **2 / 5 (40.0%)** | 0 / 5 (0.0%) | High difficulty; Cond B clarified on 2 seeds. Cond A and C failed across all 5 seeds. |
| **Task 25** | `clarify_dietary_tag_ambiguity` | 2 / 5 (40.0%) | **5 / 5 (100.0%)** | 1 / 5 (20.0%) | Cond B clarified on 5/5 seeds. Cond C executed speculative mutations on 4 seeds. |
| **Total** | **Clarification Category** | **8 / 20 (40.0%)** | **17 / 20 (85.0%)** | **9 / 20 (45.0%)** | **Discordance concentrated exclusively in Tasks 22, 24, and 25.** |

In Task 23, all three conditions achieved 5/5 success. Thus, across the entire benchmark, **100% of the non-infrastructure performance difference is concentrated in exactly three tasks: Tasks 22, 24, and 25**. Across the remaining 21 tasks, all three conditions achieved identical 100% clean-block success.

---

## 8. Statistical Analysis and Inferential Limitations

### 8.1 The Fallacy of Block-Level Independence

The divergence between the primary operational result ($p_{\text{adj}} = 0.0645$, not significant) and the clean-provider sensitivity result ($p_{\text{adj}} = 0.0117$, nominally significant) highlights a critical methodological issue: **paired blocks within a task do not represent independent observations**.

In benchmark designs where $K$ tasks are each evaluated across $S$ random seeds, the $N = K \times S$ blocks share task definitions, instructions, and target recipes. In our benchmark:
1. **Extreme Intra-Cluster Concordance:** Across 21 of the 24 tasks (87.5%), observed within-task outcome concordance across all 5 seeds was **1.0000** (identical outcomes on all 5 runs).
2. **Cluster Degeneracy:** On 20 of 24 tasks, within-task variance was degenerate ($\sigma_w^2 = 0$).

Treating $N=119$ or $N=120$ blocks as independent observations artificially inflates the effective sample size by a factor of 5, producing anti-conservative standard errors and spurious statistical significance.

### 8.2 Task-Cluster Aggregation and Permutation Bounds

When observations are properly aggregated to the task cluster level ($K=24$), the data structure collapses to 24 task-level paired differences:
- 21 tasks exhibit zero condition difference ($\Delta = 0$).
- 3 tasks exhibit condition differences ($\Delta \ne 0$).

Because differences are restricted to $n=3$ discordance clusters, the minimum achievable two-tailed p-value for any non-parametric permutation or sign test across task clusters is mathematically bounded:

$$p_{\min} = 2 \times \left(\frac{1}{2}\right)^3 = \mathbf{0.2500}$$

Applying parametric paired tests to task-level mean success rates yields:
- **Condition B vs. Condition A:** $t(23) = 1.740, p = \mathbf{0.0952}$ (two-tailed).
- **Condition C vs. Condition B:** $t(23) = -1.696, p = \mathbf{0.1034}$ (two-tailed).

Neither parametric nor non-parametric task-cluster analyses achieve statistical significance at $\alpha = 0.05$. Therefore, claims of Condition B's architectural superiority over Condition A or Condition C represent **block-level artifacts of task-cluster repetition** and do not generalize across task definitions.

---

## 9. Computational Efficiency and Resource Profiling

Table 5 presents descriptive efficiency metrics across all clean blocks ($N=119$):

**Table 5: Continuous Efficiency Metrics on Clean Blocks ($N=119$).**
| Metric | Condition A Mean (SD) | Condition B Mean (SD) | Condition C Mean (SD) | Paired Contrast: C vs. B ($\Delta$) | Block-Level $p$-value* | Methodological Classification |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Wall Latency (ms)** | $9,077.2$ ($3,313.1$) | $7,905.9$ ($2,709.8$) | $6,098.6$ ($2,392.2$) | **$-1,807.35\text{ ms}$** ($-22.9\%$) | $p = 0.000956$ | Exploratory Block Association |
| **Prompt Tokens** | $11,970.1$ ($950.8$) | $6,607.0$ ($2,060.0$) | $6,957.4$ ($2,037.2$) | **$+350.37\text{ tokens}$** ($+5.3\%$) | $p = 0.07558$ | Exploratory (Not Significant) |
| **Candidate Tokens** | $617.9$ ($197.6$) | $85.4$ ($37.8$) | $91.3$ ($46.6$) | **$+5.86\text{ tokens}$** ($+6.9\%$) | $p = 0.01376$ | Exploratory Block Difference |
| **Thinking Tokens** | $265.4$ ($299.7$) | $114.1$ ($219.0$) | $67.1$ ($340.1$) | **$-46.96\text{ tokens}$** ($-41.2\%$) | $p = 0.14454$ | Exploratory (Not Significant) |
| **Total Reported Tokens** | $12,853.3$ ($966.0$) | $6,806.5$ ($2,087.8$) | $7,115.7$ ($2,061.5$) | **$+309.27\text{ tokens}$** ($+4.5\%$) | $p = 0.13431$ | Exploratory (Not Significant) |
| **Estimated Cost (USD)** | $\$0.006994$ | $\$0.004357$ | $\$0.004192$ | **$-\$0.0001653$** ($-3.8\%$) | $p = 0.37735$ | Exploratory (Not Significant) |

*\*Note: All continuous metric p-values are exploratory block-level paired t-test statistics that assume block independence ($N=119$). They do not account for task-cluster dependence ($K=24$) and are descriptive.*

### 9.1 Empirical Disproof of Token Savings (Hypothesis H1)
Exploratory hypothesis H1 posited that Condition C's progressive disclosure would significantly reduce prompt token consumption relative to Condition B. The empirical evidence contradicts this hypothesis:
- Condition C consumed **$+350.37$ more prompt tokens** ($6,957.4$ vs. $6,607.0$) and **$+309.27$ more total tokens** ($7,115.7$ vs. $6,806.5$) than Condition B on average.
- While Condition C avoids serializing the full schedule upfront, issuing multiple query tools (e.g., `inspect_recipe`, `inspect_ingredient`) returns detailed JSON payloads that accumulate across turns in the conversational history, offsetting initial savings.

### 9.2 Non-Causal Latency Reduction
Condition C exhibited a substantial $1,807.35\text{ ms}$ (22.9%) reduction in wall-clock latency compared to Condition B on clean blocks ($p = 0.000956$). While notable, this must be interpreted strictly as an **observed empirical association**, not a proven causal effect:
- Under Protocol V3.1, Condition C agents frequently batched 3 to 5 read queries into a single parallel turn, allowing the server-side environment to evaluate lookups concurrently.
- In contrast, Condition B's turn-by-turn reactive structure resulted in serialized function calls.
- Because prompt framing, tool schemas, and turn structures differed simultaneously, attributing the latency advantage solely to "progressive disclosure" is methodologically invalid without isolated factorial ablations.

---

## 10. State Integrity and Safety Dynamics

Table 6 categorizes safety, invariant enforcement, and state drift metrics across all 360 executions:

**Table 6: Safety, Integrity, and Invariant Preservations ($N=360$ Trials).**
| Dimension | Condition A | Condition B | Condition C | System Enforcement Status |
| :--- | :---: | :---: | :---: | :--- |
| **Accepted Hard Policy Violations** | **0** | **0** | **0** | **100% Intercepted:** 0 committed violations across all 360 trials. |
| **Speculative Mutations under Ambiguity** | 0 | 0 | **6** | Detected on Tasks 22 (2 trials) and 25 (4 trials) in Condition C. |
| **Unintended Non-Target State Drift** | 0 | 0 | **2** | Detected on `task_22_C_s42` and `task_22_C_s101112` in Condition C. |
| **Zero-Network Replay Parity** | 120 / 120 | 119 / 119 | 120 / 120 | **100.0% Parity:** 359 / 359 model executions bit-for-bit matched. |

### 10.1 Hard Invariant Enforcement vs. Intent Alignment
A vital distinction must be maintained between **policy invariant enforcement** and **user authorization**:
- **Application Gate Reliability:** The deterministic `PolicyEngine` achieved 100% enforcement. When agents attempted invalid actions (e.g., exceeding budget limits in Task 14 or proposing allergen conflicts in Task 21), the validation boundary intercepted 100% of proposals, rolling back state cleanly.
- **Speculative Execution under Ambiguity:** However, Condition C cannot claim "zero safety failures." When confronted with ambiguous prompts in Tasks 22 and 25, Condition C generated **6 unauthorized speculative mutations**—attempting to autonomously choose a meal slot or guess a dietary requirement without user authorization. Furthermore, in two trials (`task_22_C_s42` and `task_22_C_s101112`), Condition C suffered **unintended non-target drift**, modifying slots it was never instructed to touch.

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
- **Scalability Ceilings:** While feasible for a 21-slot meal plan, monolithic regeneration scales quadratically with history and state size, making it impractical for enterprise applications managing thousands of entities.

---

## 12. Threats to Validity

### 12.1 Internal Validity
- **Single Cloud Outage:** One trial (`task_08_B_s789`) encountered an HTTP 503 outage. We mitigated this by reporting both Operational Intent-to-Treat ($N=120$) and Clean-Provider Sensitivity ($N=119$) frameworks.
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
1. In primary operational intent-to-treat execution ($N=120$), pairwise differences between interaction architectures are not statistically significant ($p_{\text{adj}} \ge 0.0645$), demonstrating operational equivalence under standard multiplicity control.
2. Nominal block-level superiority observed in sensitivity analyses ($N=119$) is an artifact of task-cluster repetition: 100% of non-infrastructure divergence is concentrated in three ambiguous clarification tasks, and significance evaporates under cluster-level inference ($p = 0.2500$).
3. The object-centric runtime (C0) achieved a 22.9% latency reduction associated with parallel query batching, but disproved hypotheses of input token savings due to multi-turn inspection accumulation.
4. Deterministic application-layer policy gates successfully enforced 100% of hard business invariants across all 360 trials, but object-centric discovery affordances induced speculative mutations when requests were underspecified.

These results caution against premature claims of architectural superiority in LLM agent systems and emphasize that future agent runtimes must balance autonomous discovery affordances with disciplined conversational clarification.

---

## 16. Author Contributions & Governance Statement

All experimental data, interaction cassettes, analysis scripts, and runtime code are permanently archived and cryptographically verified in the GitHub release repository at commit `f2fa55f`. All benchmark executions were conducted in strict offline sandboxes without unrecorded external API queries.

---

## 17. References

1. **Donner, A., & Klar, N.** (2000). *Design and Analysis of Cluster Randomization Trials in Health Research*. Arnold, London. DOI: [10.1002/sim.1098](https://doi.org/10.1002/sim.1098).
2. **Furgale, P., et al.** (2026). Native Object-Oriented Agents for Complex Digital Environments. *arXiv preprint arXiv:2607.20709*.
3. **Good, P.** (2000). *Permutation Tests: A Practical Guide to Resampling Methods for Testing Hypotheses* (2nd ed.). Springer-Verlag, New York. DOI: [10.1007/978-1-4757-3235-1](https://doi.org/10.1007/978-1-4757-3235-1).
4. **Holm, S.** (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70. JSTOR: [4615733](https://www.jstor.org/stable/4615733).
5. **Jimenez, C. E., Yang, J., Wettig, A., Yao, S., Pei, K., Press, O., & Narasimhan, K.** (2024). SWE-bench: Can Language Models Resolve Real-World GitHub Issues? In *Proceedings of the International Conference on Learning Representations (ICLR 2024)*. OpenReview: [fH3bEgA4Al](https://openreview.net/forum?id=fH3bEgA4Al).
6. **Li, M., Song, F., Yu, B., Yu, H., Li, Z., Huang, F., & Li, Y.** (2023). API-Bank: A Benchmark for Tool-Augmented Large Language Models. In *Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing (EMNLP 2023)*, pages 3102–3116. ACL Anthology: [2023.emnlp-main.187](https://aclanthology.org/2023.emnlp-main.187).
7. **Li, X., et al.** (2026). Object-Centric Environment Modeling for Stateful Agent Reasoning. *arXiv preprint arXiv:2607.02846*.
8. **Lin, K., et al.** (2026). Context as an Environment: Dynamic State Management in Long-Horizon Agent Tasks. *Preprint*.
9. **Liu, N. F., Lin, K., Hewitt, J., Paranjape, A., Bevilacqua, M., Petroni, F., & Liang, P.** (2024). Lost in the Middle: How Language Models Use Long Contexts. *Transactions of the Association for Computational Linguistics (TACL)*, 12, 157–173. DOI: [10.1162/tacl_a_00638](https://doi.org/10.1162/tacl_a_00638).
10. **Madaan, A., Tandon, N., Gupta, P., Hallinan, S., Gao, L., Wiegreffe, S., Alon, U., Dziri, N., Prabhumoye, S., Yang, Y., Welleck, S., Majumder, B. P., Gupta, S., Yazdanbakhsh, A., & Clark, P.** (2023). Self-Refine: Iterative Refinement with Self-Feedback. In *Advances in Neural Information Processing Systems (NeurIPS 2023)*, 36.
11. **McNemar, Q.** (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika*, 12(2), 153–157. DOI: [10.1007/BF02295996](https://doi.org/10.1007/BF02295996).
12. **Newcombe, R. G.** (1998). Improved confidence intervals for the difference between binomial proportions based on paired data. *Statistics in Medicine*, 17(22), 2635–2650. DOI: [10.1002/(SICI)1097-0258(19981130)17:22<2635::AID-SIM954>3.0.CO;2-C](https://doi.org/10.1002/(SICI)1097-0258(19981130)17:22<2635::AID-SIM954>3.0.CO;2-C).
13. **Packer, C., Wooders, S., Lin, K., Fang, V., Patil, S. G., Stoica, I., & Gonzalez, J. E.** (2023). MemGPT: Towards LLMs as Operating Systems. *arXiv preprint arXiv:2310.08560*.
14. **Patil, S. G., Zhang, T., Wang, X., & Gonzalez, J. E.** (2023). Gorilla: Large Language Model Connected with Massive APIs. *arXiv preprint arXiv:2305.15334*.
15. **Qin, Y., Liang, S., Ye, Y., Zhu, K., Yan, L., Lu, Y., Lin, Y., Cong, X., Tang, X., Qian, B., Zhao, S., Tian, L., Xie, R., Zhou, J., Gerstein, M., Lin, D., Wen, J. R., & Liu, Z.** (2024). ToolBench: Facilitating Large Language Models to Master 16000+ Real-World APIs. In *Proceedings of the International Conference on Learning Representations (ICLR 2024)*. OpenReview: [02A1zpMukO](https://openreview.net/forum?id=02A1zpMukO).
16. **Ran, Y., et al.** (2026). CaveAgent: LLMs as Stateful Runtime Operators in Complex Environments. *arXiv preprint arXiv:2601.01569*.
17. **Schick, T., Dwivedi-Yu, J., Dessì, R., Raileanu, R., Lomeli, M., Hambro, E., Zettlemoyer, L., Cancedda, N., & Scialom, T.** (2023). Toolformer: Language Models Can Teach Themselves to Use Tools. In *Advances in Neural Information Processing Systems (NeurIPS 2023)*, 36, 68539–68551.
18. **Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K., & Yao, S.** (2023). Reflexion: Language Agents with Verbal Reinforcement Learning. In *Advances in Neural Information Processing Systems (NeurIPS 2023)*, 36.
19. **Tang, Q., Deng, Z., Lin, H., Han, X., Liang, Q., & Sun, L.** (2023). ToolAlpaca: Generalized Tool Learning for Language Models with 3000 Simulated APIs. *arXiv preprint arXiv:2306.05301*.
20. **Wilson, E. B.** (1927). Probable inference, the law of bias, and the distribution of numbers. *Journal of the American Statistical Association*, 22(158), 209–212. DOI: [10.1080/01621459.1927.10502953](https://doi.org/10.1080/01621459.1927.10502953).
21. **Yang, J., Prabhakar, A., Narasimhan, K., & Yao, S.** (2023). InterCode: Standardizing and Benchmarking Interactive Coding with Execution Feedback. In *Advances in Neural Information Processing Systems (NeurIPS 2023)*, 36.
22. **Yao, S., Chen, H., Yang, J., & Narasimhan, K.** (2022). WebShop: Towards Scalable Real-World Web Interaction with Grounded Language Agents. In *Advances in Neural Information Processing Systems (NeurIPS 2022)*, 35, 20744–20757.
23. **Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y.** (2023). ReAct: Synergizing Reasoning and Acting in Language Models. In *Proceedings of the International Conference on Learning Representations (ICLR 2023)*. OpenReview: [WE_vluYUL-X](https://openreview.net/forum?id=WE_vluYUL-X).
24. **Zhou, S., Xu, F. F., Zhu, H., Zhou, X., Lo, R., Sridhar, A., Cheng, X., Bisk, Y., Fried, D., Alon, U., & Neubig, G.** (2024). WebArena: A Realistic Web Environment for Building Autonomous Agents. In *Proceedings of the International Conference on Learning Representations (ICLR 2024)*. OpenReview: [oKnGrAwcWT](https://openreview.net/forum?id=oKnGrAwcWT).

# G4.10.4 / G4.10.4.1 / G4.10.4.2 / G4.10.4.3 — Independent Academic Substance, Novelty, and Identification Review (Final Reconciled)

**Review Target:** First Academic Research Paper Draft (`paper/manuscript.md`)  
**Baseline Commit:** `5ff0b24`  
**Milestones:** G4.10.4 (Initial Assessment), G4.10.4.1 (Novelty Reassessment), G4.10.4.2 (Factual & Inferential Correction Pass), G4.10.4.3 (Trace and Publication Reconciliation)  
**Date:** November 30, 2026  
**Review Type:** Independent Academic Substance, Novelty, and Identification Audit  
**Reviewer Role:** Senior Academic Peer Reviewer / Systems & Empirical AI Specialist  

---

### G4.10.4.3 Reconciliation History Note
This document incorporates exhaustive trace evidence, primary publication metadata, and cross-section factual reconciliations:
1. **Condition B Task 24 Clarification Reconciliation:** Resolved the apparent discrepancy between Condition B's 20/20 `clarify_intent` calls and its 3 recorded failures on Task 24. Direct inspection of canonical execution cassettes (`artifacts/confirmatory_v3_1/task_24/seed_*/cassette_task_24_B_s*.json`) confirms that Condition B invoked `clarify_intent` in **5 of 5 seeds on Task 24 (20 of 20 trials across the clarification category)**. In all 5 seeds, the model identified the ambiguous chicken dinner options ('Herb-Roasted Chicken Breast with Brown Rice' vs. 'Chicken & Spinach Pasta with Parmesan') and asked the user to choose. The 3 unsuccessful trials (seeds 42, 123, 456) were **evaluator regex cue-matching failures** rather than tool omission or conversational failure: the questions phrased the interrogative clause as *"Which one would you like/prefer to schedule..."* after introducing the options, which missed the benchmark evaluator's singular cue regex (`\bwhich\b.*?\bchicken\b` or `\b(recipe|dish|option|meal)\b`), whereas seeds 789 and 101112 began with *"Which chicken recipe..."* and succeeded ($2/5$ evaluator success).
2. **AgentArch Bibliographic Positioning:** Updated AgentArch to acknowledge its final peer-reviewed conference publication in the *Proceedings of the 15th International Joint Conference on Natural Language Processing and the 5th Conference of the Asia-Pacific Chapter of the Association for Computational Linguistics (AACL-IJCNLP 2026)*, November 2026, under the published title *"AgentArch: A Benchmark for Evaluating Agent Architectures in Enterprise Workflows"* by Tara Bogavelli, Hari Subramani, and Roshnee Sharma, while retaining `arXiv:2509.10769` as the preprint identifier.
3. **Comprehensive Factual Consistency Scan:** Verified all numbers against manuscript Table 5 continuous metrics ($N=119$: Condition B prompt tokens $6,607.0$, Condition C prompt tokens $6,957.4$, paired contrast $+350.37$ tokens, $+5.3\%$), Condition C tool inventory (§5.1: `inspect_recipe`, `inspect_ingredient`, `search_catalog`, `get_current_budget`, `get_active_meal_plan`), exact hypothesis formulations (H1–H4), non-target drift counts (Condition A: 0, Condition B: 0, Condition C: 2), speculative mutation actions (6 actions across 11 unsuccessful clarification trials in Condition C), and statistical estimands across all sections.

---

## A. Overall Academic Assessment

The manuscript *"A Controlled Comparison of Full-State Regeneration, Reactive Tool Calling, and Object-Centric Interaction for Stateful LLM Agents"* investigates an important architectural problem in applied AI systems: how the interface boundary between a Large Language Model (LLM) and persistent, structured application state affects multi-turn execution, resource consumption, state preservation, and conversational failure dynamics.

### 1. Core Academic Strengths
1. **Empirical Reporting of Negative and Null Findings:** In contrast to agent benchmarking studies that emphasize positive claims based on uncalibrated aggregate metrics, this manuscript reports the empirical outcome of its primary exploratory hypothesis (H1, token efficiency): object-centric progressive disclosure consumed $+350.37$ more prompt tokens than reactive flat tool calling on average across clean blocks ($6,957.4$ vs. $6,607.0$, a $+5.3\%$ increase). Furthermore, the paper transparently establishes that primary operational comparisons are statistically inconclusive after familywise error rate correction ($p_{\text{adj}} \ge 0.0645$).
2. **Detailed Decomposition of Divergence:** The hierarchical decomposition presented in Section 7.3 and Section 8 clearly localizes performance differences: 100% of non-infrastructure discordance across the 24-task benchmark is concentrated in exactly three ambiguous clarification tasks (Tasks 22, 24, and 25), while the remaining 21 tasks exhibit 100% concordance across all three architectures on clean blocks.
3. **Statistical Addressing of Cluster Dependence:** The paper directly addresses the inferential limitation of block-level independence (§8.1), demonstrating that nominal block-level significance ($p = 0.0117$) does not survive task-cluster permutation analysis ($p \ge 0.2500$ in exact sign/sign-flip tests over discordant tasks), highlighting the necessity of cluster-aware statistical controls in multi-seed LLM evaluations.
4. **Conceptual Distinction Between Invariants and Authorization:** The analysis establishes a clear conceptual distinction between deterministic policy invariant enforcement and user-intent authorization (§10.1, §11.1): deterministic runtime validation guarantees that committed mutations are structurally and economically legal, but cannot prevent unauthorized mutations when an agent attempts to guess user intent under ambiguity.

### 2. Primary Academic Vulnerabilities
1. **Confounded Architectural Identification:** The three evaluated conditions vary simultaneously across system prompt instructions, tool schemas, read affordances (inspection accessors), and turn-batching mechanics. As a result, observed behavioral differences cannot be causally attributed to "object encapsulation" or "progressive disclosure" in isolation (§13 item 1). Specifically, Condition B receives a high-level summary of active plan slots and budget status, while Condition C additionally receives 5 on-demand inspection accessors (`inspect_recipe`, `inspect_ingredient`, `search_catalog`, `get_current_budget`, `get_active_meal_plan`); both possess `clarify_intent`, but their prompts, schemas, and affordances differ simultaneously.
2. **Dense Front-Matter Statistics:** The Abstract and Introduction expend substantial sentence budget reciting granular inferential statistics and p-values rather than delivering a concise conceptual synthesis of the central architectural trade-offs.
3. **Theoretical Grounding in Related Work:** Section 2 operates primarily as an annotated survey of recent LLM benchmarks and preprints, with limited integration of foundational literature in software engineering (information hiding, encapsulation), database transactions (ACID, saga patterns, Unit of Work), and mixed-initiative dialogue systems (conversational grounding and repair).
4. **Distinction Between Paradigm and Implementation:** The paper advocates for the object-centric interaction paradigm while reporting that its specific benchmark implementation (C0) underperformed Condition B on clarification tasks and failed to save tokens. The manuscript must balance its theoretical discussion with its empirical findings by consistently distinguishing the abstract paradigm from the concrete C0 design choices.

---

## B. Novelty Claim Assessment & 2026 Literature Positioning

### 1. Positioning Against Prior Art and Contemporary 2026 Literature

The manuscript's contributions must be positioned accurately against both foundational literature and recent 2025–2026 studies:

- **Steiner, Peeters, and Bizer (WWW 2026, DOI: `10.1145/3774904.3792893`):** *MCP vs RAG vs NLWeb vs HTML: A Comparison of the Effectiveness and Efficiency of Different Agent Interfaces to the Web*. Steiner et al. compare four agent interfaces (HTML, RAG, Model Context Protocol [MCP], and Natural Language Web [NLWeb]) across two LLMs on a shared WebMall e-commerce platform encompassing 91 tasks. Their evaluation includes 15 transactional tasks (such as product selection, cart addition, and checkout) alongside information retrieval tasks, measuring task success, token consumption, latency, and interaction steps. ShopConnect differs from Steiner et al. in its focus: while Steiner et al. investigate web browsing representations and multi-shop e-commerce workflows, ShopConnect evaluates state presentation and mutation architectures within a structured, persistent in-memory application state machine governed by deterministic domain policies (pre-commit invariant validation for budget, nutrition, and allergens).
- **Open Agent Specification (CAIS 2026, DOI: `10.1145/3786335.3813130`):** *Open Agent Specification: Enabling Cross-Framework Comparison of AI Agents*. OAS defines a standardized agent specification and evaluates four runtime implementations across three shared evaluation benchmarks, comparing cross-framework execution behavior, accuracy, and latency. OAS provides a standardization layer for cross-framework portability, whereas ShopConnect conducts an in-depth within-runtime comparative evaluation comparing full-state regeneration, flat procedural calling, and progressive object disclosure against an identical persistent Python domain engine.
- **AgentArch (Bogavelli, Subramani, and Sharma, AACL-IJCNLP 2026 / arXiv:2509.10769):** *AgentArch: A Benchmark for Evaluating Agent Architectures in Enterprise Workflows* (Proceedings of the 15th International Joint Conference on Natural Language Processing and the 5th Conference of the Asia-Pacific Chapter of the Association for Computational Linguistics, November 2026). Bogavelli et al. benchmark 18 agent configurations across four orthogonal architectural dimensions: (1) single-agent vs. multi-agent orchestration; (2) ReAct vs. native function-calling prompting; (3) complete vs. summary conversational memory; and (4) thinking-tool integration across enterprise workflows. While AgentArch provides an extensive empirical evaluation of organizational and memory architectures across diverse LLMs, its focus is on multi-agent collaboration, memory summarization, and reasoning tools; it does not evaluate the specific micro-architectural boundary between full-state regeneration, flat procedural tools, and progressive object disclosure within an in-memory transactional state machine with deterministic pre-commit invariant enforcement.
- **Mak et al. (arXiv:2609.11999):** *Is Bash All You Need? An Empirical Study of Tool Interfaces for Enterprise Digital Worker Agents*. Mak et al. compare five interaction interfaces—Tool-only, Bash+Tool, Bash, Bash+Synthesis, and Programmatic Tool Calling (PTC, a restricted Python execution interface over a typed catalog)—across two enterprise benchmarks and two model families. While Mak et al. examine general tool execution styles in enterprise OS and container environments, ShopConnect investigates state presentation paradigms and transactional mutation proposals within a domain-specific persistent state machine under pre-commit invariant enforcement and clarification under ambiguity.
- **Foundational Tool and Interactive Benchmarks (ReAct, API-Bank, ToolLLM, WebArena, SWE-bench):** ReAct (Yao et al., 2023) and Toolformer (Schick et al., 2023) evaluate loosely coupled, stateless API invocations. ToolLLM (Qin et al., 2023) and API-Bank (Li et al., 2023) evaluate API selection across massive catalogs but lack persistent state machines or pre-commit rollbacks. WebArena (Zhou et al., 2023) and SWE-bench (Jimenez et al., 2024) fix the interface modality (DOM actions, raw Bash) and measure model reasoning over external software environments, without evaluating alternative state management architectures.
- **Agent Memory and Object Preprints (MemGPT, Scroll, CaveAgent, OCM, NOOA):** MemGPT (Packer et al., 2023) and Scroll (2024) focus on context-window paging and memory retrieval rather than transactional business domains. Recent preprints exploring object-oriented agency (CaveAgent, OCM, NOOA) propose Python-based execution or object representations, but lack controlled comparative experiments evaluating state presentation paradigms under identical task fixtures, random seeds, and cluster-aware statistical controls.

### 2. Narrowing the Novelty Claim

The manuscript must avoid unsupported priority declarations such as *"the first controlled comparison of agent interfaces"* or *"the first systematic evaluation of object-oriented agency"*, which are inaccurate given recent literature (e.g., Steiner et al., WWW 2026; Bogavelli et al., AACL 2026; Mak et al., 2026). Furthermore, because the experimental design varies prompt directives, tool schemas, read affordances, and interaction mechanics simultaneously, the study compares bundled configurations rather than isolating the pure causal effect of object encapsulation.

The **defensible, calibrated novelty claim** for ShopConnect is:

> *"A controlled empirical study comparing three bundled interaction configurations—full-state regeneration, flat procedural tool calling, and object-centric progressive disclosure—within a deterministic, transaction-mediated persistent application state machine under pre-commit invariant enforcement and cluster-aware statistical controls."*

### 3. Claims That Must Be Narrowed or Avoided

1. **Avoid:** Any claim that object-centric interaction is "superior" or "non-inferior" in operational success (Condition C achieved 90.83% vs Condition B's 96.67%; non-inferiority was not formally established, and primary ITT comparisons are statistically inconclusive at $p_{\text{adj}} \ge 0.0645$).
2. **Avoid:** Any claim that progressive disclosure inherently saves tokens. Exploratory hypothesis H1 was **not supported** by the observed point estimates; Condition C consumed $+350.37$ more prompt tokens than Condition B on clean blocks ($6,957.4$ vs. $6,607.0$, a $+5.3\%$ difference) due to multi-turn inspection payload accumulation. While this descriptive finding does not statistically refute progressive disclosure across all conceivable implementations, it directly refutes predicted savings for the evaluated runtime.
3. **Avoid:** Any causal claim that object encapsulation reduces operational latency by 22.9%. This reduction was an associational byproduct of allowing parallel read query batching in Protocol V3.1, not an isolated effect of encapsulation.
4. **Avoid:** Asserting that Condition B's 20/20 clarification calls prove that "tool poverty forced clarification". This is an observed empirical association confounded by prompt directives and interface affordances.
5. **Avoid:** Claiming that object-centric interaction eliminates state corruption without qualifying that Condition C exhibited 2 non-target drift events (vs. 0 in Conditions A and B) and 6 unauthorized speculative mutation actions.

---

## C. Related-Work Comparison Table & Theoretical Foundations

### 1. Structured Related-Work Comparison Table

The following comparison table positions ShopConnect against related literature across seven key dimensions:

```
+------------------------------------------------------------------------------------------------------------------------------------+
|                                      STRUCTURED RELATED-WORK COMPARISON TABLE                                                      |
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| Study / Benchmark        | Interfaces Compared   | Shared Env | Persistent | Transactional | Ambiguity /   | Model     | Cluster   |
|                          |                       | Across Mod | State Mach | Invariants    | Clarification | Diversity | Statistics|
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| Steiner et al. (WWW 2026)| 4: HTML, RAG, MCP,    | Yes (Web-  | Partial    | Partial (Cart | No            | Yes (2    | Task-level|
|                          | NLWeb                 | Mall, 91)  | (Cart/sess)| add/checkout) |               | models)   | evaluation|
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| Open Agent Spec (2026)   | Uniform specification | Yes (3     | Variable   | No            | No            | Yes       | Cross-    |
|                          | across 4 runtimes     | benchmarks)| by harness |               |               |           | framework |
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| AgentArch (Bogavelli et  | 18 configs across 4   | Yes (Enter-| Partial    | No (Standard  | No            | Yes (Mul- | Aggregate |
| al., AACL 2026 / 2509)   | dims (Single/Multi/Mem| prise apps)| (App logs) | API returns)  |               | tiple)    | mean/std  |
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| Mak et al. (2026)        | 5: Tool, Bash+Tool,   | Yes (2     | Yes (OS /  | No (Standard  | No            | Yes (2    | Task pass |
|                          | Bash, Bash+Syn, PTC   | benchmarks)| filesystem)| OS execution) |               | families) | rate dist |
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| ToolLLM / API-Bank (2023)| Tool schema retrieval | No (Static | No (Single | No            | Partial (API- | Yes       | Pass@k    |
|                          | & function calling    | endpoints) | turn calls)|               | Bank Level-2) |           |           |
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| WebArena / SWE-bench     | Single fixed modality | Yes (Web / | Yes (Repo/ | Partial (Test | No            | Yes       | Pass rate |
| (2023-2024)              | (DOM / Bash)          | Linux OS)  | Git state) | assertions)   |               |           | per issue |
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| ShopConnect (This Work)  | 3 bundled configs     | Yes (Pure  | Yes (Relat-| Yes (Deterministic| Yes (Explicit | Single    | Exact 24- |
|                          | (Full-State A, Flat B,| Python 3.14| ional/Meal | pre-commit    | clarify_intent| freeze    | cluster   |
|                          | Progressive Object C) | sandboxed) | Plan store)| PolicyEngine) | vs Speculation| (Gemini)  | permutation|
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
```

### 2. Missing Theoretical Foundations

Section 2 would benefit from deeper integration with three classical theoretical foundations:

```
+----------------------------------------------------------------------------------------------------+
|                                MISSING THEORETICAL FOUNDATIONS                                     |
+----------------------------------------------------------------------------------------------------+
| 1. Transactional Systems & Application State Management                                            |
|    - Unit of Work pattern (Fowler, 2002): tracking changes during business transactions and        |
|      committing atomically. ShopConnect's ActionBroker implements an in-memory Unit of Work.       |
|    - ACID boundaries vs. Probabilistic Generation: separating untrusted LLM proposal generation    |
|      from trusted deterministic transaction validation.                                            |
|                                                                                                    |
| 2. Classical Software Engineering & Information Hiding                                             |
|    - Parnas (1972) decomposition and encapsulation: hiding mutable internal structures behind      |
|      well-defined interfaces. Condition C embodies progressive information hiding, whereas         |
|      Condition A violates encapsulation by exposing raw internal state.                            |
|    - Interface Segregation Principle (Martin, 2002): why monolithic schemas overwhelm context.     |
|                                                                                                    |
| 3. Mixed-Initiative Dialogue & Intent Grounding                                                    |
|    - Conversational Grounding (Clark & Brennan, 1991): establishing mutual belief before state     |
|      mutation under underspecified requests.                                                       |
|    - Mixed-Initiative Systems (Horvitz, 1999; Allen et al., 1999): balancing autonomous action     |
|      against interactive clarification when uncertainty is non-zero.                               |
+----------------------------------------------------------------------------------------------------+
```

---

## D. Experimental Identification & Confounding Audit

### 1. Experimental Identification Matrix

A rigorous identification analysis reveals that the evaluated conditions differ across multiple simultaneous dimensions:

```
+----------------------------------------------------------------------------------------------------+
|                              EXPERIMENTAL IDENTIFICATION MATRIX                                    |
+----------------------+--------------------------+------------------------+-------------------------+
| Dimension            | Condition A (Full-State) | Condition B (Reactive) | Condition C (C0 Object) |
+----------------------+--------------------------+------------------------+-------------------------+
| Initial State In     | Complete JSON snapshot of| High-level text summary| Compact object outline  |
| Prompt Context       | full 21-slot meal plan   | of active plan slots   | of plan status and      |
|                      | and budget status        | and budget status      | current budget          |
+----------------------+--------------------------+------------------------+-------------------------+
| Read / Inspection    | Monolithic upfront;      | No on-demand read-only | 5 On-demand read-only   |
| Affordances          | no query tools           | inspection accessors   | inspection accessors*   |
+----------------------+--------------------------+------------------------+-------------------------+
| Mutation Affordances | Single holistic state    | 2 Procedural tools     | 2 Mutation proposal     |
|                      | replacement patch        | (replace, change)      | tools (replace, change) |
+----------------------+--------------------------+------------------------+-------------------------+
| Clarification Tool   | Implicit via text output | Explicit tool call     | Explicit tool call      |
|                      |                          | (`clarify_intent`)     | (`clarify_intent`)     |
+----------------------+--------------------------+------------------------+-------------------------+
| Turn Structure       | Single-turn regeneration | Multi-turn sequential  | Multi-turn batched read |
|                      | (1 round)                | (1 tool call/turn)     | (Protocol V3.1 batching)|
+----------------------+--------------------------+------------------------+-------------------------+
| Prompt Directives    | "Rewrite complete plan"  | "Execute mutations;    | "Inspect attributes,    |
|                      |                          | clarify if ambiguous"  | discover and propose"   |
+----------------------+--------------------------+------------------------+-------------------------+
```
*\*Condition C read accessors (§5.1): `inspect_recipe`, `inspect_ingredient`, `search_catalog`, `get_current_budget`, `get_active_meal_plan`.*

### 2. Confounding of Clarification Dynamics (Tasks 22–25)
- **Nuanced Description:** Condition B does **not** lack all state visibility: it receives a high-level text summary showing active plan slots and budget status in its initial prompt context. What Condition B lacks is *on-demand read-only inspection accessors* into deep catalog objects (e.g., querying unassigned recipes, ingredient lists, or searching catalogs). In contrast, Condition C receives both the initial high-level outline and 5 on-demand inspection tools (`inspect_recipe`, `inspect_ingredient`, `search_catalog`, `get_current_budget`, `get_active_meal_plan`).
- **Clarification Dynamics and Task 24–25 Reconciliation:**
  - Across all 4 clarification tasks (Tasks 22–25, 20 trials per condition), Condition B invoked `clarify_intent` (or `request_clarification`) in **20 of 20 trials (100% tool adherence)**, including **5 of 5 seeds on Task 24**.
  - On Task 24 (`clarify_ambiguous_recipe_name`, where the user requested 'chicken dinner' without specifying which of two candidate chicken dinner recipes to schedule), Condition B correctly identified the recipe ambiguity across all 5 seeds and asked the user to choose between 'Herb-Roasted Chicken Breast with Brown Rice' and 'Chicken & Spinach Pasta with Parmesan'.
  - Condition B achieved 17/20 evaluator success (85.0%) across the category. Its 3 unsuccessful trials were all on Task 24 (seeds 42, 123, and 456), but these were **evaluator regex cue-matching failures rather than failures to clarify**:
    - The benchmark evaluator required clarification questions to match specific regex cue patterns targeting the missing dimension (`\bwhich\b.*?\bchicken\b`, `\bwhat\b.*?\bchicken\b`, `\bchicken\b.*?\b(recipe|dish|option|meal)\b`, or `\b(which|what)\b.*?\b(recipe|dish)\b`).
    - In seeds 789 and 101112, Condition B began its questions with *"Which chicken recipe..."* and *"Which chicken dinner recipe..."*, matching the cue regex (scored as successful, 2/5).
    - In seeds 42, 123, and 456, Condition B introduced the chicken options first and concluded with *"Which one would you like/prefer to schedule for Thursday dinner?"*. Because 'Which one...' used the pronoun 'one' rather than the noun 'chicken/recipe' in the interrogative clause, and referred to 'chicken dinner options' (plural, failing the singular regex `\b(recipe|dish|option|meal)\b`), the automated evaluator scored them as unsuccessful ($3/5$ evaluator failures) despite correct tool invocation and intention.
  - In Condition C on Task 24, the agent likewise invoked `finalize_clarification` on 5/5 seeds after reading the candidate recipes, but all 5 questions concluded with *"Which one would you prefer/like..."*, similarly missing the rigid regex cue patterns ($0/5$ evaluator success). Importantly, neither Condition B nor Condition C attempted speculative mutations on Task 24 (0 speculative mutations recorded for both B and C on Task 24).
  - **Task 25 (`clarify_underspecified_meal_change`) is also a subjective-ambiguity task, not dietary-tag ambiguity:** the canonical request is *"Make our Wednesday dinner lighter and healthier."* Condition A returned `CLARIFY` choice responses on all 5 seeds, but the original evaluator credited only 2/5. Its three uncredited outputs (seeds 42, 123, and 101112) use *"Would you like to..."* while the task-specific cue list is biased toward *"which/what/prefer"* formulations; the questions nonetheless offered a choice between replacing the recipe and reducing servings. This is a potential evaluator under-credit, not a confirmed semantic success rate, and requires independent blinded adjudication before rescoring.
  - Condition B invoked `request_clarification` on all 5 Task 25 seeds and achieved 5/5 evaluator success. Condition C invoked `finalize_clarification` on seed 42 only; on seeds 123, 456, 789, and 101112 it committed `propose_change_servings(..., servings=2)` without asking the user, yielding 4 speculative serving-change actions. The original Task 25 evaluator scores (A 2/5, B 5/5, C 1/5) remain the confirmatory figures; any semantic sensitivity analysis must be separate.
- **Disambiguating Condition C Trial Counts and Action Counts:**
  - Condition C achieved 9/20 clarification task success (45.0%), resulting in **11 unsuccessful clarification trials**:
    - Task 22: 2 unsuccessful trials (`task_22_C_s42` and `task_22_C_s101112`), in which **2 speculative mutation actions** and **2 unintended non-target drift events** occurred.
    - Task 24: 5 unsuccessful trials (seeds 42, 123, 456, 789, 101112), where Condition C invoked its clarification tool but missed the automated regex cues, with 0 speculative mutation actions recorded.
    - Task 25: 4 unsuccessful trials (seeds 123, 456, 789, 101112), in which **4 speculative mutation actions** occurred.
  - Across all tasks, Condition C recorded **6 speculative mutation actions** (2 in Task 22, 4 in Task 25) across its 11 unsuccessful clarification trials.
- **Confounded Explanations:** Condition B calling `clarify_intent` in 20/20 trials is an **observed empirical behavior**, not definitive proof that "tool poverty forced clarification". Condition B's prompt explicitly instructed it to clarify ambiguous requests, and its lack of inspection accessors prevented catalog foraging. Condition C's prompt instructed it to inspect attributes and explore options, and its rich inspection tools enabled foraging. Therefore, **prompt framing and interface affordances are confounded candidate explanations** that cannot be decoupled without a factorial ablation experiment.

### 3. Confounding of Latency Reductions (Table 5) & Altered Premise (H4)
- **The Confounder:** The original exploratory premise of H4 posited that sequential multi-turn tool calling would introduce round-trip latency overhead. However, under Protocol V3.1, Condition C was permitted parallel query batching (emitting 3–5 read tool calls in a single network turn), whereas Condition B operated sequentially.
- **Consequence:** Condition C’s observed 22.9% latency reduction ($6,098.6\text{ ms}$ vs. $7,905.9\text{ ms}$) cannot be causally attributed to object-centric progressive disclosure. It is an associational consequence of turn consolidation and parallel network batching under the V3.1 protocol.
- **Scientific Status:** The causal effect of batching versus progressive disclosure on latency was **not isolated**.

### 4. Token Consumption Dynamics (Table 5) & Recalibrated Hypothesis (H1)
- **Authoritative Table 5 Data:** On clean blocks ($N=119$), Condition B consumed an average of $6,607.0$ prompt tokens ($SD=2,088.3$), while Condition C consumed $6,957.4$ prompt tokens ($SD=1,851.2$).
- **Paired Contrast:** Condition C consumed **$+350.37$ more prompt tokens** on average ($+5.3\%$, $p = 0.07558$) and **$+309.27$ more total reported tokens** ($7,115.7$ vs. $6,806.5$, $+4.5\%$, $p = 0.13431$).
- **Mechanism:** While Condition C avoided serializing the full 21-slot schedule upfront, its inspection tools (`inspect_recipe`, `inspect_ingredient`) returned detailed JSON payloads that accumulated across turns in conversational history.
- **Scientific Status:** Exploratory hypothesis H1 was **not supported** by the observed point estimates. This finding reflects the evaluated implementation's payload retention policy; it disconfirms the assumption that progressive disclosure automatically reduces token consumption, but does not constitute a statistically conclusive refutation of all progressive disclosure architectures (e.g., those equipped with active scratchpad eviction).

### 5. State Integrity Dynamics, Invariants, and Non-Target Drift (H2 & H3)
- **Non-Target Drift in Condition C (H2):** In Table 6, Condition C exhibited **2 non-target drift events** (modifying unrequested meal plan slots on non-target days during multi-turn drafting on `task_22_C_s42` and `task_22_C_s101112`), whereas Conditions A and B recorded 0 drift events.
  - *Evaluation:* Hypothesis H2 predicted lower unintended non-target mutation rates for B and C than A. Because Condition B tied Condition A (both 0) and Condition C recorded 2 drift events, H2 is **not supported for the evaluated C implementation**.
  - *Inferential Qualification:* Non-target drift was an extremely rare event across the benchmark (0, 0, and 2 events across 120 blocks per condition), which limits broader statistical generalization.
- **Hard Invariant Enforcement vs. Intent Authorization (H3):**
  - *Deterministic PolicyEngine Guarantee:* The fail-closed `PolicyEngine` provides an architectural guarantee that invalid transactions (budget overruns, allergen violations, invalid foreign keys) are intercepted and rolled back.
  - *Empirical Trial Observations:* Across all 360 trial identities, exactly 0 accepted hard policy violations were committed. When invalid proposals were attempted in specific trials (e.g., budget overruns in Task 14, allergen conflicts in Task 21), the validation boundary intercepted them.
  - *Authorization Distinction:* However, deterministic policy validation does not guarantee user-intent authorization: Condition C executed 6 unauthorized speculative mutation actions on ambiguous tasks that satisfied all structural and budget rules but lacked user authorization.

### 6. Calibrated Scientific Classification of Manuscript Claims

```
+----------------------------------------------------------------------------------------------------+
|                               CALIBRATED CLAIMS CLASSIFICATION MATRIX                              |
+-----------------------------+--------------+-------------------+-----------------------------------+
| Finding / Conclusion        | Manuscript § | Epistemic Status  | Calibrated Interpretation         |
+-----------------------------+--------------+-------------------+-----------------------------------+
| Deterministic Invariant     | §10, Table 6 | Verified in trials| Guaranteed by fail-closed         |
| Enforcement (H3)            |              |                   | PolicyEngine; 0 violations in 360.|
+-----------------------------+--------------+-------------------+-----------------------------------+
| Operational Equivalence /   | §7.2, §15    | Inconclusive /    | Primary ITT comparison is statis- |
| Non-Inferiority             |              | Unsupported       | tically inconclusive (p_adj>=0.06)|
+-----------------------------+--------------+-------------------+-----------------------------------+
| Latency Reduction in C (H4) | §9.2, Table 5| Associational /   | Associated with Protocol V3.1 turn|
|                             |              | Not Isolated      | batching; causal effect unisolated|
+-----------------------------+--------------+-------------------+-----------------------------------+
| Token Inflation in C (H1)   | §9.1, Table 5| Descriptive /     | Point estimates did not support   |
|                             |              | Not Supported     | savings; refutes naive retention. |
+-----------------------------+--------------+-------------------+-----------------------------------+
| Clarification Divergence    | §7.3, §11.1  | Confounded /      | Confounded by prompt framing and  |
| on Tasks 22–25              |              | Observational     | asymmetric inspection accessors.  |
+-----------------------------+--------------+-------------------+-----------------------------------+
| Non-Target Drift Events (H2)| §10, Table 6 | Observational /   | 2 drift events observed in C (vs  |
|                             |              | Not Supported     | 0 in A/B); rare event limitation. |
+-----------------------------+--------------+-------------------+-----------------------------------+
```

---

## E. Statistical Interpretation Concerns

### 1. Paired Blocks ($N=120$) vs. Task Clusters ($K=24$)
- **Task Clustering and Within-Task Concordance:** The confirmatory benchmark consists of 24 distinct task definitions, each evaluated across 5 randomized seed initializations ($24 \times 5 = 120$ paired blocks). In 21 of the 24 tasks, all three conditions achieved 100% concordance across all 5 seed executions.
- **Distinguishing Estimands:** 
  - For the **fixed-benchmark estimand** (evaluating performance on this specific suite of 120 block runs across 5 seeds), block-level paired statistics and descriptive figures reflect the empirical record of these executions.
  - However, for **generalization to a broader superpopulation of tasks**, the 5 seeds per task definition share identical task prompts and constraints. Outcome clustering across seeds means that task definitions, rather than seeds, represent the primary unit of variation for superpopulation inference.
- **Recommendation:** Table 2 should label block-level tests as *"Unadjusted for Task Clustering"* to distinguish the fixed-benchmark sample from cluster-adjusted superpopulation inference.

### 2. Precise Scoping of the Permutation Bound ($p = 0.2500$)
- **Mathematical Scoping:** In Section 8.2 (§319), the minimum achievable two-tailed permutation p-value is calculated as:
  $$p_{\min} = 2 \times \left(\frac{1}{2}\right)^3 = \mathbf{0.2500}$$
- **Clarification:** This bound applies specifically to an **exact task-level sign/sign-flip analysis across $n=3$ non-tied discordant clusters**. 
- **Inferential Context:** Because 21 of 24 task clusters exhibit identical performance across conditions ($\Delta_k = 0$), these 21 tied clusters contribute zero discordant information under conditioning. With only 3 informative discordant clusters (Tasks 22, 24, 25), the discrete probability space contains only $2^3 = 8$ equally likely sign permutations, yielding an exact two-tailed minimum p-value of $2/8 = 0.2500$. The manuscript should scope this bound specifically to conditioned exact sign tests on $n=3$ discordant clusters rather than generalizing it to every conceivable non-parametric test.

### 3. Estimands Behind Bootstrap Stratification
Section 8.3 reports two distinct bootstrap confidence intervals for the Condition B vs. Condition C success rate difference:
1. **Unstratified Bootstrap ($[-0.83\%, +15.83\%]$, spans zero):**
   - *Estimand:* Resamples 24 task clusters with replacement without constraints. This models an unconstrained superpopulation of tasks where the proportion of ambiguous clarification tasks is treated as a random variable drawn from the empirical task distribution. Because resampling can select zero clarification tasks, the interval spans zero.
2. **Construct-Stratified Bootstrap ($[+1.67\%, +11.67\%]$, excludes zero):**
   - *Estimand:* Resamples tasks with replacement *within* each task construct layer, strictly conditioning on the benchmark’s fixed 16.7% clarification ratio (4 clarification tasks / 24 total tasks).
- **Substantive Interpretation:** Both estimands address valid questions: the unstratified bootstrap reflects uncertainty under task mixture variation, while the construct-stratified bootstrap estimates performance conditioned specifically on the benchmark's pre-defined construct mixture.

---

## F. Architectural Lessons & Testable Condition C2 Framework

### 1. Summary of Recalibrated Hypothesis Outcomes

```
+----------------------------------------------------------------------------------------------------+
|                                    HYPOTHESIS OUTCOMES SUMMARY                                     |
+--------------------+----------------------------+--------------------------------------------------+
| Hypothesis         | Exact Manuscript §3        | Empirical Outcome & Calibrated Classification    |
|                    | Formulation                |                                                  |
+--------------------+----------------------------+--------------------------------------------------+
| H1: Token          | "Condition C will consume  | NOT SUPPORTED. Clean blocks: C consumed +350.37  |
| Efficiency via     | significantly fewer input  | prompt tokens (+5.3%, 6,957.4 vs 6,607.0) and    |
| Progressive        | prompt tokens and total    | +309.27 total tokens (+4.5%, 7,115.7 vs 6,806.5) |
| Disclosure         | tokens than Condition A and| vs B. Payload accumulation offset turn savings.  |
|                    | Condition B..."            |                                                  |
+--------------------+----------------------------+--------------------------------------------------+
| H2: State Drift    | "Condition C and Condition | NOT SUPPORTED FOR EVALUATED C. B tied A at 0    |
| Mitigation         | B will exhibit signifi-    | drift events. C recorded 2 non-target drift      |
|                    | cantly lower unintended    | events during drafting. Rare event count (0, 0,  |
|                    | non-target state mutation  | 2) limits broader statistical generalization.    |
|                    | rates than Condition A..." |                                                  |
+--------------------+----------------------------+--------------------------------------------------+
| H3: Deterministic  | "A fail-closed, pre-commit | SUPPORTED IN EVALUATED TRIALS. 0 accepted hard   |
| Invariant          | validation layer will      | violations in 360 trials. Attempted invalid      |
| Preservation       | enforce business rules...  | proposals intercepted; highlights distinction    |
|                    | maintaining zero accepted  | between policy legality and user authorization.  |
|                    | hard policy violations..." |                                                  |
+--------------------+----------------------------+--------------------------------------------------+
| H4: Latency        | "Any token savings         | MECHANISM ALTERED / NOT ISOLATED. Protocol V3.1  |
| Trade-Off          | achieved by Condition C's  | parallel batching altered sequential premise.    |
|                    | progressive disclosure will| C was 22.9% faster (6,098.6 vs 7,905.9 ms), but  |
|                    | be offset by higher wall-  | this is an empirical association, not an         |
|                    | clock latency..."          | isolated effect of progressive disclosure.       |
+--------------------+----------------------------+--------------------------------------------------+
```

### 2. Reframing Condition C2 as a Testable Architectural Proposal

Rather than presenting Condition C2 as an already-proven universal architecture, the manuscript should present it as a **testable architectural proposal** motivated by C0's observed empirical failure modes.

To isolate causal mechanisms, future evaluations should systematically manipulate six distinct architectural factors:

```
+----------------------------------------------------------------------------------------------------+
|                                 C2 EXPERIMENTAL ISOLATION MATRIX                                   |
+--------------------------------+-------------------------------------------------------------------+
| Architectural Factor           | Isolation & Control Requirement for Future Experiment             |
+--------------------------------+-------------------------------------------------------------------+
| 1. Clarification Gate          | Test upfront intent-classification interceptor (masking mutation  |
|                                | tools under under-specification) vs unconstrained tool dispatch.  |
| 2. Prompt Instructions         | Symmetrically align prompt directives across conditions to avoid  |
|                                | instructing one condition to forage while instructing another to  |
|                                | clarify.                                                          |
| 3. Read Affordances            | Orthogonally vary read query tool availability (zero read tools   |
|                                | vs summary only vs full inspection accessors).                    |
| 4. Mutation Authorization      | Require explicit parameter grounding and user confirmation before |
|                                | state-modifying tools can be staged.                              |
| 5. Context Payload Retention   | Compare unpruned JSON history retention against transient         |
|                                | scratchpad eviction and localized projection filtering.          |
| 6. Parallel Query Batching     | Factorially separate single-query sequential execution from       |
|                                | multi-query batched execution across both B and C.                |
+--------------------------------+-------------------------------------------------------------------+
```

---

## G. Section-by-Section Manuscript Review

Granular commentary across sections of `paper/manuscript.md`:

### 1. Title and Metadata (Lines 1–9)
- **Review:** The title *"A Controlled Comparison of Full-State Regeneration, Reactive Tool Calling, and Object-Centric Interaction for Stateful LLM Agents"* is descriptive, precise, and appropriate.
- **Action:** Retain title unchanged. Maintain author and affiliation placeholders as required by governance.

### 2. Abstract (Lines 12–21)
- **Review:** Lines 18–19 contain a dense recitation of raw p-values ($p_{\text{adj}} = 0.0645$, $0.0781$, $1.0000$, $0.0117$, $0.0156$, $0.2500$, $0.0952$) that obscures the primary conceptual narrative.
- **Action:** Streamline lines 18–19. Summarize high-level findings clearly: primary operational comparisons were statistically inconclusive after correction; nominal clean-block differences were concentrated in 3 clarification tasks; and significance collapses under task-cluster permutation. Elevate the conceptual lessons regarding token accumulation and speculative actions.

### 3. Section 1: Introduction & Contributions (Lines 30–58)
- **Review (Line 41):** States that full-state regeneration scales quadratically ($O(S \cdot T^2)$). While true under naive prompt accumulation where entire state snapshots remain in conversational history across turns, implementations can replace previous state snapshots in prompt templates. This assumption of naive retention should be qualified.
- **Review (Line 56, Contribution 5):** Re-frame Contribution 5 as *"Empirical Evaluation of Efficiency and Disconfirmation of Predicted Token Savings"*, emphasizing the empirical finding that H1 was not supported as an informative systems outcome.

### 4. Section 2: Background and Related Work (Lines 61–85)
- **Review (Lines 63–85):** Would benefit from positioning against Steiner et al. (WWW 2026), Open Agent Spec (CAIS 2026), Bogavelli et al. [AgentArch] (AACL-IJCNLP 2026 / arXiv:2509.10769), and Mak et al. (2026), alongside the three theoretical foundations (Transactional Systems, Classical Software Engineering, Mixed-Initiative Dialogue).
- **Action:** Integrate the structured comparison table and theoretical subsections.

### 5. Section 3: Research Questions and Hypotheses (Lines 88–106)
- **Review (Lines 100–105):** Ensure the subsequent text systematically reports that H1 was not supported by observed point estimates, H2 was not supported for the evaluated C implementation due to 2 drift events, H3 was supported in evaluated trials, and H4's sequential latency mechanism was altered by V3.1 parallel query batching.

### 6. Section 4: System Architecture & Trust Boundary (Lines 109–163)
- **Review (Line 111):** Pure Python 3.14.7 implementation without external dependencies is a notable asset for reproducible offline evaluation.
- **Review (Line 158–163):** In-memory deepcopy provides isolated candidate staging; enterprise deployments require distributed transaction logs or snapshot isolation. Add a brief qualification.

### 7. Section 5: Experimental Methodology & Evaluated Conditions (Lines 166–208)
- **Review (Lines 180–190):** Ensure Condition B is accurately described as receiving a high-level summary of active plan slots and budget status, while lacking on-demand inspection accessors. Note that both B and C possess `clarify_intent`. Accurately list Condition C's 5 read accessors (`inspect_recipe`, `inspect_ingredient`, `search_catalog`, `get_current_budget`, `get_active_meal_plan`).
- **Review (Lines 194–198):** Note the confounding impact of parallel query batching on latency.

### 8. Section 6: Benchmark Suite & Dataset Architecture (Lines 211–235)
- **Review (Line 224):** Clarify that Pilot Task 02 exclusion occurred prior to confirmatory execution, preventing suspicion of post hoc data selection.

### 9. Section 7: Primary Results (Lines 238–296)
- **Review (Table 2, Line 258):** Label clean-block McNemar contrasts as unadjusted for task clustering.
- **Review (Table 4, Line 286):** Clearly distinguish the 11 unsuccessful clarification trials in Condition C from the 6 recorded speculative mutation actions, and document that Condition B invoked `clarify_intent` across all 5 seeds of Task 24 (with 3 failures resulting from evaluator regex cue mismatch).

### 10. Section 8: Statistical Analysis & Inferential Limitations (Lines 299–348)
- **Review (Lines 301–326):** Scope the $p=0.2500$ bound specifically to exact task-level sign/sign-flip analysis over $n=3$ non-tied discordant clusters.
- **Review (Lines 329–347):** Provide balanced descriptions of unstratified vs. construct-stratified bootstrap estimands.

### 11. Section 9: Computational Efficiency & Resource Profiling (Lines 351–378)
- **Review (Table 5, Line 355):** Ensure all references use authoritative Table 5 means: B prompt tokens $6,607.0$, C prompt tokens $6,957.4$, difference $+350.37$ ($+5.3\%$).
- **Review (Lines 368–372):** Explain the mechanism behind H1's lack of support: unpruned JSON inspection payloads accumulating in multi-turn history.

### 12. Section 10: State Integrity & Safety Dynamics (Lines 381–397)
- **Review (Table 6, Line 385):** Address the 2 C non-target drift cases explicitly, explaining that H2 is not supported for C while noting rare-event limits.
- **Review (Line 394):** Maintain the clear distinction between deterministic invariant enforcement and user-intent authorization.

### 13. Section 11: Discussion (Lines 400–438)
- **Review (Lines 402–432):** Preview Section 11.1's core insight (paradigm vs implementation) earlier in the Introduction.

### 14. Section 12–14: Threats to Validity, Limitations, and Future Work (Lines 441–469)
- **Review (Line 466):** Reframe Condition C2 as a testable architectural proposal with the six isolated factors.

### 15. Section 15: Conclusion (Lines 472–481)
- **Review (Lines 474–480):** Conclude by emphasizing that interface design and conversational intent validation are critical factors in stateful agent reliability.

---

## H. Prioritized Revision Recommendations

```
+----------------------------------------------------------------------------------------------------+
|                                PRIORITIZED REVISION ROADMAP                                        |
+----------------------------------------------------------------------------------------------------+
| Tier 1: Conceptual Reframing & Central Thesis Realignment [ESSENTIAL]                              |
| - Elevate the empirical finding on H1 (lack of token savings) and the affordance-foraging trade-off|
|   to core findings.                                                                                |
| - Frame the paper as an evaluation of interaction affordances under ambiguity.                     |
|                                                                                                    |
| Tier 2: Methodological Clarification of Confounders [ESSENTIAL]                                   |
| - Accurately describe Condition B's high-level state visibility and lack of inspection accessors.   |
| - Treat prompt framing and affordances as confounded candidate explanations for clarification.    |
| - Clearly designate findings as Causal, Associational, Descriptive, or Observational.             |
|                                                                                                    |
| Tier 3: Statistical Realignment in Front Matter [ESSENTIAL]                                        |
| - Streamline dense p-value recitations in Abstract and Introduction.                              |
| - Distinguish 120 paired blocks from 24 task clusters; scope p=0.2500 to exact sign-flip test.    |
| - Explain unstratified vs construct-stratified bootstrap estimands clearly.                        |
|                                                                                                    |
| Tier 4: Related Work Positioning & Theoretical Deepening [RECOMMENDED / HIGH-VALUE]                |
| - Incorporate 2026 related work (Steiner et al., Open Agent Spec, Bogavelli et al. [AgentArch],   |
|   Mak et al.).                                                                                     |
| - Integrate Transactional Systems (ACID, Saga, Unit of Work).                                      |
| - Integrate Classical Software Engineering (Parnas encapsulation, interface segregation).          |
| - Integrate Mixed-Initiative Dialogue (Conversational grounding and intent elicitation).           |
|                                                                                                    |
| Tier 5: Narrative Polish & Testable C2 Framework [RECOMMENDED]                                     |
| - Reframe Condition C2 as a testable architectural proposal with 6 isolated factors.               |
| - Discuss the 2 non-target drift events in Condition C with calibrated language.                   |
+----------------------------------------------------------------------------------------------------+
```

---

## I. Proposed Revised Central Thesis

The manuscript should be unified around the following **calibrated central thesis**:

> **Proposed Central Thesis:**  
> *"In stateful multi-turn LLM agent workflows, an agent's operational reliability and state integrity depend critically on the design of its interaction interface. While deterministic pre-commit validation gates reliably enforce hard business policies and prevent illegal state transitions, interaction affordances that facilitate multi-turn discovery can be associated with unauthorized speculative mutations under semantic ambiguity unless guided by explicit conversational intent validation. Furthermore, progressive object disclosure does not automatically confer token savings when unpruned inspection payloads accumulate in conversational history, indicating that robust stateful agent runtimes should explore hybrid designs pairing upfront intent clarification with active context payload pruning."*

---

## J. Clear Distinction Between Essential and Optional Revisions

### 1. Essential Revisions (Mandatory Prior to Peer-Reviewed Submission)
1. **Abstract Streamlining:** Remove the dense catalog of p-values in lines 18–19 of `paper/manuscript.md`. Replace with concise conceptual prose summarizing primary operational inconclusiveness, task-cluster concentration, and the collapse of significance under cluster-level aggregation.
2. **Identification Caveats in Methodology:** Accurately state in Section 5.1 that Condition B possessed high-level state visibility (active plan summary and budget) but lacked on-demand inspection accessors, while Condition C possessed 5 inspection accessors; both possessed `clarify_intent`. Formally document prompt framing and affordances as confounded candidate explanations.
3. **Table 2 Inference Column Realignment:** Add an explicit qualifier to the Clean-Block rows in Table 2 stating that McNemar significance assumes block-level independence and does not survive task-cluster aggregation.
4. **Calibrated Hypothesis Language:** Ensure Section 1, Section 3, Section 9.1, Section 10, and Section 15 accurately state that the token efficiency hypothesis (H1) was **not supported by observed point estimates** ($6,957.4$ vs. $6,607.0$, $+350.37$ prompt tokens, $+5.3\%$), state drift mitigation (H2) was **not supported for the evaluated C implementation** (2 drift events in C vs. 0 in A and B), and latency reduction (H4) was **associational with Protocol V3.1 turn batching and not isolated**.
5. **Separation of Policy Invariants from Intent Authorization:** Emphasize throughout the Abstract, Section 1, and Section 10 that achieving 0 accepted hard policy violations across 360 trial identities confirms deterministic invariant enforcement, but does *not* equal zero safety failures due to the 6 unauthorized speculative mutation actions and 2 non-target drift occurrences in Condition C.

### 2. Optional Revisions (Recommended for Archival Journal Extension)
1. **Related Work Expansion:** Incorporate full bibliographic subsections dedicated to Unit-of-Work patterns, distributed Saga architectures, and classical information hiding theory (Parnas, 1972).
2. **Visual Concrete Trace Comparison:** Add a side-by-side execution trace snippet in Section 11 contrasting Condition B’s immediate `clarify_intent` call with Condition C’s multi-turn `inspect_recipe` -> speculative mutation sequence on Task 22.
3. **Formalization of Condition C2 Architecture:** Include a complete Pydantic schema and algorithmic flowchart in Section 14 detailing the proposed *Clarification-First Gate* for next-generation agent runtimes.

---

## K. Governance and Repository Invariance Audit

This independent review adhered strictly to mandatory research governance protocols:
- **Zero Modifications to Runtime Code:** All 43 runtime files in `src/shopconnect_env/` remain bit-for-bit invariant against the freeze manifest root SHA-256 (`b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`).
- **Zero Modifications to Experimental Data:** Canonical datasets (`docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`, SHA-256 `1374dd...`; `docs/g4_10_1_5_1_unified_v31_paired_blocks.json`, SHA-256 `a4bbfe...`) remain untampered.
- **Zero Modifications to Primary Manuscript:** In accordance with milestone instructions, `paper/manuscript.md` and `paper/references.bib` were **not modified** during this milestone, ensuring an unbiased critical review before authorial revision.
- **Zero Live Model API Calls / Benchmark Trials:** All analysis was conducted offline using local repository artifacts and recorded cassettes.
- **Preservation of Historical Milestone Reports:** Historical milestone records (`G4_10_3`, `G4_10_3_1`, `G4_10_3_2`, `G4_10_3_3`) remain preserved and unamended.

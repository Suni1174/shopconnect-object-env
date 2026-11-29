# G4.10.4 / G4.10.4.1 — Independent Academic Substance, Novelty, and Identification Review (Calibrated)

**Review Target:** First Academic Research Paper Draft (`paper/manuscript.md`)  
**Baseline Commit:** `cb52d7d`  
**Milestones:** G4.10.4 (Initial Assessment) & G4.10.4.1 (Calibration and Novelty Reassessment)  
**Date:** November 30, 2026  
**Review Type:** Independent Academic Substance, Novelty, and Identification Audit  
**Reviewer Role:** Senior Academic Peer Reviewer / Systems & Empirical AI Specialist  

---

## A. Overall Academic Assessment

The manuscript *"A Controlled Comparison of Full-State Regeneration, Reactive Tool Calling, and Object-Centric Interaction for Stateful LLM Agents"* addresses an essential, timely, and under-theorized problem in applied AI systems: how the architectural boundary between a Large Language Model (LLM) and persistent, structured application state governs multi-turn planning, resource consumption, state integrity, and conversational failure dynamics.

### 1. Core Academic Strengths
1. **Rare Empirical Candor on Negative and Null Findings:** Unlike the predominant literature in agent benchmarking—which frequently overclaims architectural superiority based on uncalibrated aggregate metrics—this manuscript transparently documents the failure of its primary exploratory hypothesis (H1, token efficiency). It reports that object-centric progressive disclosure consumed $+350.37$ more prompt tokens than reactive flat tool calling on average across clean blocks ($6,971.07$ vs. $6,620.70$), and it establishes that primary operational comparisons are statistically inconclusive after familywise error rate correction ($p_{\text{adj}} \ge 0.0645$).
2. **Exemplary Decomposition of Divergence:** The hierarchical dissection presented in Section 7.3 and Section 8 is methodologically outstanding. Demonstrating that 100% of non-infrastructure discordance across a 24-task benchmark is concentrated in exactly three ambiguous clarification tasks (Tasks 22, 24, and 25)—while 21 tasks exhibit 100% clean concordance across all three architectures—is a textbook demonstration of rigorous empirical forensics.
3. **Statistical Self-Correction on Cluster Dependence:** The paper’s frank confrontation of the "fallacy of block-level independence" (§8.1) represents a major contribution to AI benchmarking methodology. Demonstrating that nominal significance ($p = 0.0117$) collapses to non-significance under task-cluster permutation exposes a widespread inferential flaw in contemporary LLM evaluation papers that treat repeated-seed runs as independent trials.
4. **Substantive Architectural Insight:** The conceptual distinction between **deterministic policy invariant enforcement** and **user-intent authorization** (§10.1, §11.1) is a profound systems takeaway: deterministic runtime guards prevent *illegal* mutations, but cannot prevent *unauthorized* mutations when rich discovery tools encourage autonomous speculative guessing under semantic ambiguity.

### 2. Primary Academic Vulnerabilities
1. **Confounded Architectural Identification:** The three evaluated conditions vary simultaneously across system prompt instructions, tool schemas, read affordances (inspection accessors), and turn-batching mechanics. As a result, observed behavioral differences cannot be strictly causally attributed to "object encapsulation" or "progressive disclosure" in isolation (§13 item 1). Specifically, Condition B receives a high-level summary of active plan slots and budget status, while Condition C additionally receives 5 on-demand inspection accessors; both possess `clarify_intent`, but their prompts and affordances differ substantially.
2. **Narrative Over-Complication in Front Matter:** The Abstract and Introduction expend disproportionate sentence budget reporting granular inferential statistics and p-values rather than delivering a sharp, compelling conceptual synthesis of the central architectural trade-offs.
3. **Missing Theoretical Grounding in Related Work:** Section 2 operates primarily as an annotated bibliography of recent LLM benchmarks and preprints, lacking deep integration with foundational literature in software engineering (information hiding, encapsulation), database transactions (ACID, saga patterns, Unit of Work), and mixed-initiative dialogue systems (conversational grounding and repair).
4. **Framing Ambiguity Regarding "Object-Centricity":** The paper advocates for the object-centric interaction paradigm while reporting that its specific benchmark implementation (C0) underperformed Condition B on clarification tasks and failed to save tokens. The manuscript must balance its theoretical advocacy with its empirical reality by sharpening the distinction between the abstract paradigm and the concrete C0 design choices.

---

## B. Novelty Claim Assessment & 2026 Literature Positioning

### 1. Positioning Against Prior Art and Contemporary 2026 Literature

To establish genuine scholarly defensibility, the manuscript's claims must be rigorously positioned against both historical benchmarks and major 2025–2026 contributions:

- **Steiner, Peeters, and Bizer (WWW 2026, DOI: `10.1145/3774904.3792893`):** *MCP vs RAG vs NLWeb vs HTML: A Comparison of the Effectiveness and Efficiency of Different Agent Interfaces to the Web*. Steiner et al. conduct a rigorous empirical comparison of agent interfaces (Model Context Protocol, RAG, Natural Language Web APIs, and raw HTML) for web agents. While Steiner et al. evaluate token and latency efficiency across interface representations, their domain is open web navigation, document QA, and read-heavy retrieval. ShopConnect differs critically by investigating *persistent, transaction-mediated domain state*, where state mutations must satisfy relational constraints, monotonic budget counters, pre-commit invariants, and post-commit state integrity across multi-turn workflows.
- **Open Agent Specification (CAIS 2026, DOI: `10.1145/3786335.3813130`):** *Enabling Cross-Framework Comparison of AI Agents*. OAS standardizes schemas, execution traces, and messaging interfaces to enable cross-framework evaluations (e.g., across LangChain, AutoGen, and CrewAI). OAS provides the standardization layer for cross-framework portability, whereas ShopConnect conducts an in-depth *within-framework micro-architectural ablation* comparing holistic state regeneration, flat tool calling, and progressive disclosure against an identical Python domain engine.
- **AgentArch (arXiv:2509.10769):** *A Comprehensive Benchmark to Evaluate Agent Architectures in Enterprise*. AgentArch benchmarks diverse enterprise organizational architectures (single-agent, hierarchical, swarms) across multi-turn business workflows and multiple model families. However, AgentArch treats the agent-environment interface as fixed procedural function calls; it does not isolate or ablate the underlying state presentation paradigm (full-state vs. procedural vs. progressive object disclosure), nor does it evaluate deterministic pre-commit invariant gates vs. conversational clarification.
- **Mak et al. (arXiv:2609.11999):** *Is Bash All You Need? An Empirical Study of Tool Interfaces for Enterprise Digital Worker Agents*. Mak et al. compare tool interface paradigms for enterprise digital workers, evaluating Bash CLI execution, Python REPLs, and structured REST APIs. While Mak et al. compare interaction modalities, their focus is on general computing execution environments rather than structured, persistent enterprise application state machines governed by domain-specific business policies and relational invariants.
- **Foundational Tool and Interactive Benchmarks (ReAct, API-Bank, ToolLLM, WebArena, SWE-bench):** ReAct (Yao et al., 2023) and Toolformer (Schick et al., 2023) evaluate loosely coupled, stateless API invocations. ToolLLM (Qin et al., 2023) and API-Bank (Li et al., 2023) evaluate API selection across massive catalogs but lack persistent state machines or pre-commit rollbacks. WebArena (Zhou et al., 2023) and SWE-bench (Jimenez et al., 2024) fix the interface modality (DOM actions, raw Bash) and measure model reasoning over external software environments, without ablating alternative state management architectures.
- **Agent Memory and Object Preprints (MemGPT, Scroll, CaveAgent, OCM, NOOA):** MemGPT (Packer et al., 2023) and Scroll (2024) focus on context-window paging and memory retrieval rather than transactional business domains. Recent preprints exploring object-oriented agency (CaveAgent, OCM, NOOA) propose Python-based execution or object representations, but lack controlled, sandboxed comparative experiments isolating state presentation paradigms under identical task fixtures, random seeds, and cluster-aware statistical controls.

### 2. Reassessing and Removing Unsupported Priority Claims

The manuscript must avoid sweeping priority declarations such as *"the first controlled comparison of agent interfaces"* or *"the first systematic evaluation of object-oriented agency"*. Such broad claims are unsupportable given recent work by Steiner et al. (WWW 2026) and Mak et al. (2026), which also compare interface paradigms.

The **narrowest, most rigorous, and fully defensible novelty claim** for ShopConnect is:

> *"A controlled comparative evaluation isolating the performance, token consumption dynamics, and state-integrity failure modes of full-state regeneration, flat procedural tool calling, and object-centric progressive disclosure within a deterministic, transaction-mediated persistent application state machine under pre-commit invariant enforcement and cluster-aware statistical controls."*

### 3. Claims That Must Be Narrowed or Avoided

1. **Avoid:** Any claim that object-centric interaction is "superior" or "non-inferior" in operational success (Condition C achieved 90.83% vs Condition B's 96.67%; non-inferiority was not formally established, and primary ITT comparisons are statistically inconclusive at $p_{\text{adj}} \ge 0.0645$).
2. **Avoid:** Any claim that progressive disclosure inherently saves tokens. The exploratory hypothesis (H1) was **not supported** by the observed data; Condition C consumed $+350.37$ more prompt tokens than Condition B on clean blocks ($+5.3\%$) due to multi-turn inspection payload accumulation. While this descriptive finding does not statistically refute progressive disclosure across all conceivable implementations, it directly refutes the predicted savings for the evaluated runtime.
3. **Avoid:** Any causal claim that object encapsulation reduces operational latency by 22.9%. This reduction was an associational byproduct of allowing parallel read query batching in Protocol V3.1, not an isolated effect of encapsulation.
4. **Avoid:** Asserting that Condition B's 20/20 clarification success proves that "tool poverty forced clarification". This is an observed empirical association confounded by prompt directives and interface affordances.
5. **Avoid:** Claiming that object-centric interaction eliminates state corruption without qualifying that Condition C exhibited 2 non-target drift events (vs. 0 in Conditions A and B) and 6 unauthorized speculative mutations.

---

## C. Related-Work Comparison Table & Theoretical Foundations

### 1. Structured Related-Work Comparison Table

The following comparison table positions ShopConnect against the state-of-the-art across seven rigorous dimensions:

```
+------------------------------------------------------------------------------------------------------------------------------------+
|                                      STRUCTURED RELATED-WORK COMPARISON TABLE                                                      |
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| Study / Benchmark        | Interfaces Compared   | Shared Env | Persistent | Transactional | Ambiguity /   | Model     | Cluster   |
|                          |                       | Across Mod | State Mach | Invariants    | Clarification | Diversity | Statistics|
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| Steiner et al. (WWW 2026)| MCP vs RAG vs         | Yes (Web)  | No (Read/  | No            | No            | Yes (3)   | Task-level|
|                          | NLWeb vs HTML         |            | Stateless) |               |               |           | ANOVA     |
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| Open Agent Spec (2026)   | Framework schemas     | No (Cross- | Variable   | No            | No            | Yes       | N/A (Spec |
|                          | (LangChain/AutoGen)   | framework) | by harness |               |               |           | benchmark)|
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| AgentArch (2025)         | Single vs Multi-agent | Yes        | Partial    | No (Standard  | No            | Yes (4)   | Aggregate |
|                          | vs Hierarchical/Swarm | (Workflow) | (App logs) | API returns)  |               |           | mean/std  |
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| Mak et al. (2026)        | Bash CLI vs Python    | Yes (OS/   | Yes (OS/   | No (Standard  | No            | Yes (3)   | Aggregate |
|                          | REPL vs REST API      | Container) | Filesystem)| OS permissions|               |           | pass rates|
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| ToolLLM / API-Bank (2023)| Tool schema retrieval | No (Static | No (Single | No            | Partial (API- | Yes       | Pass@k    |
|                          | & function calling    | endpoints) | turn calls)|               | Bank Level-2) |           |           |
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| WebArena / SWE-bench     | Single fixed modality | Yes (Web / | Yes (Repo/ | Partial (Test | No            | Yes       | Pass rate |
| (2023-2024)              | (DOM / Bash)          | Linux OS)  | Git state) | assertions)   |               |           | per issue |
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
| ShopConnect (This Work)  | Full-State (A) vs     | Yes (Pure  | Yes (Relat-| Yes (Deterministic| Yes (Explicit | Single    | Exact 24- |
|                          | Flat Procedural (B) vs| Python 3.14| ional/Meal | pre-commit    | clarify_intent| freeze    | cluster   |
|                          | Progressive OO (C)    | sandboxed) | Plan store)| PolicyEngine) | vs Speculation| (Gemini)  | permutation|
+--------------------------+-----------------------+------------+------------+---------------+---------------+-----------+-----------+
```

### 2. Missing Theoretical Foundations

To elevate the manuscript from an empirical report to an enduring systems contribution, Section 2 must integrate three classical theoretical foundations:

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
| Prompt Context       | full 7-day meal plan     | of active plan slots   | of active plan & budget |
|                      | and budget status        | and budget status      | summary                 |
+----------------------+--------------------------+------------------------+-------------------------+
| Read / Inspection    | Monolithic upfront;      | No on-demand read-only | 5 On-demand read-only   |
| Affordances          | no query tools           | inspection accessors   | inspection accessors    |
+----------------------+--------------------------+------------------------+-------------------------+
| Mutation Affordances | Single holistic state    | 2 Procedural tools     | 2 Mutation proposal     |
|                      | replacement patch        | (replace, remove)      | tools (replace, remove) |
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

### 2. Confounding of Clarification Dynamics (Tasks 22–25)
- **Nuanced Description:** Condition B does **not** lack all state visibility: it receives a high-level text summary showing the current active plan slots and budget status in its initial prompt context. What Condition B lacks is *on-demand read-only inspection accessors* into deep catalog objects (e.g., querying unassigned recipes, ingredient lists, or nutritional attributes). In contrast, Condition C receives both the initial high-level outline and 5 on-demand inspection tools (`get_active_meal_plan`, `inspect_recipe`, `inspect_ingredient`, `estimate_plan_cost`, `validate_plan_draft`).
- **Observed Behavior vs. Causal Attribution:** In ambiguous tasks (Tasks 22–25, e.g., *"Replace Wednesday dinner"* with multiple candidate recipes or unspecified targets), Condition B invoked `clarify_intent` in 20/20 trials (100% adherence on executed blocks), whereas Condition C attempted autonomous speculative mutations in 11 trials (achieving only 45.0% adherence).
- **The Confounder:** Condition B calling `clarify_intent` 20/20 times is an **observed empirical behavior**, not definitive proof that "tool poverty forced clarification". Condition B's prompt explicitly directed it to clarify ambiguous requests, and because it lacked inspection accessors, it could not forage. Condition C's prompt instructed it to inspect attributes and explore options, and its rich inspection tools enabled autonomous foraging. Therefore, **prompt framing and interface affordances are confounded candidate explanations** that cannot be cleanly decoupled without a factorial ablation experiment.

### 3. Confounding of Latency Reductions (Table 5) & Altered Premise (H4)
- **The Confounder:** The original exploratory premise of H4 posited that sequential multi-turn tool calling would introduce substantial round-trip latency overhead. However, under Protocol V3.1, Condition C was permitted parallel query batching (emitting 3–5 read tool calls in a single network turn), whereas Condition B operated sequentially.
- **Consequence:** Condition C’s observed 22.9% latency reduction ($6,098.6\text{ ms}$ vs. $7,905.9\text{ ms}$) cannot be causally attributed to object-centric progressive disclosure. It is an associational consequence of turn consolidation and parallel network batching.
- **Scientific Status:** The causal effect of batching versus progressive disclosure on latency was **not isolated**.

### 4. Confounding of Token Inflation (Table 5) & Recalibrated Hypothesis (H1)
- **The Confounder:** While Condition C saved prompt tokens on initial turn presentation by omitting full state JSON dumps, its 5 inspection tools returned rich, verbose JSON payloads (including full ingredient descriptions, aisle metadata, and nutritional breakdowns). Under standard multi-turn conversation accumulation, these inspection responses remained in the conversational context window across subsequent turns.
- **Consequence:** In multi-turn workflows, cumulative prompt tokens expanded rapidly ($6,971.07$ vs. $6,620.70$ on clean blocks, a $+5.3\%$ inflation).
- **Scientific Status:** Exploratory hypothesis H1 (predicting token savings for progressive disclosure) was **not supported** by the observed point estimates. This finding reflects the specific implementation's payload retention policy; it disconfirms the naive assumption that progressive disclosure automatically reduces token consumption, but does not constitute a statistically conclusive refutation of all progressive disclosure architectures (e.g., those equipped with active scratchpad eviction).

### 5. State Integrity Dynamics & Non-Target Drift (H2 & H3)
- **Non-Target Drift in Condition C (H2):** In Table 6, Condition C exhibited **2 non-target drift events** (specifically modifying unrequested meal plan slots on non-target days during multi-turn drafting), whereas Conditions A and B recorded 0 drift events.
  - *What this establishes:* Demonstrates that interactive multi-turn mutation drafting with inspection affordances creates surface area for unrequested modifications that satisfy schema and budget checks but diverge from user intent.
  - *What this does NOT establish:* Does not prove that object-centricity inherently causes state drift. The 2 drift events are an observational finding in a sample of $N=120$ runs, confounded by multi-turn drafting prompts and LLM attention drift.
- **Hard Invariant Enforcement vs. Intent Authorization (H3):** Condition C successfully prevented 100% of invalid mutation proposals (allergens, budget overruns, invalid foreign keys) through the deterministic `PolicyEngine`. However, it permitted 6 unauthorized speculative mutations on ambiguous tasks because those mutations were syntactically and economically legal. This confirms hypothesis H3 regarding invariant enforcement while illustrating the critical boundary between policy invariants and intent authorization.

### 6. Calibrated Scientific Classification of Manuscript Claims

```
+----------------------------------------------------------------------------------------------------+
|                               CALIBRATED CLAIMS CLASSIFICATION MATRIX                              |
+-----------------------------+--------------+-------------------+-----------------------------------+
| Finding / Conclusion        | Manuscript § | Epistemic Status  | Calibrated Interpretation         |
+-----------------------------+--------------+-------------------+-----------------------------------+
| Deterministic Invariant     | §10, Table 6 | Causal / Verified | Guaranteed by trusted deterministic|
| Enforcement (H3)            |              |                   | PolicyEngine runtime boundary.    |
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
|                             |              | Partially Support | 0 in A/B); risk during drafting.  |
+-----------------------------+--------------+-------------------+-----------------------------------+
```

---

## E. Statistical Interpretation Concerns

### 1. Paired Blocks ($N=120$) vs. Task Clusters ($K=24$)
- **The Methodological Flaw of Block-Level Independence:** The confirmatory benchmark consists of 24 distinct task definitions, each evaluated across 5 randomized seed initializations ($24 \times 5 = 120$ paired blocks). 
- **Inferential Correction:** Five randomized initializations of the same task do **not** represent five independent task definitions. In 21 of 24 tasks, all three conditions achieved 100% concordance across all 5 seeds. As a result, the within-task variance is near zero ($\rho \approx 1.0$), and the effective sample size for comparing condition performance is fundamentally determined by the number of task clusters ($K=24$), not the number of executed blocks ($N=120$).
- **Recommendation:** Table 2 must explicitly label block-level tests as *"Unadjusted for Task Clustering (Subject to Cluster Bias)"*.

### 2. Precise Scoping of the Permutation Bound ($p = 0.2500$)
- **Mathematical Scoping:** In Section 8.2 (§319), the minimum achievable two-tailed permutation p-value is calculated as:
  $$p_{\min} = 2 \times \left(\frac{1}{2}\right)^3 = \mathbf{0.2500}$$
- **Clarification:** This bound must be strictly scoped: it applies specifically to an **exact task-level sign/sign-flip analysis across $n=3$ non-tied discordant clusters**. 
- **Inferential Context:** Because 21 of 24 task clusters exhibit identical performance across conditions ($\Delta_k = 0$), these 21 tied clusters contribute zero discordant information under conditioning. With only 3 informative discordant clusters, the discrete probability space contains only $2^3 = 8$ equally likely sign permutations, yielding an exact two-tailed minimum p-value of $2/8 = 0.2500$. The manuscript must not generalize this bound to assert that "no non-parametric test can achieve significance"; rather, it is an exact mathematical property of conditioned sign tests on $n=3$ discordant observations.

### 3. Estimands Behind Bootstrap Stratification
Section 8.3 reports two distinct bootstrap confidence intervals for the Condition B vs. Condition C success rate difference:
1. **Unstratified Bootstrap ($[-0.83\%, +15.83\%]$, crosses zero):**
   - *Estimand:* Resamples 24 task clusters with replacement without constraints. This models an unconstrained superpopulation of tasks where the proportion of ambiguous clarification tasks is treated as a random variable drawn from the empirical task distribution. Because resampling can select zero clarification tasks, the interval spans zero.
2. **Construct-Stratified Bootstrap ($[+1.67\%, +11.67\%]$, excludes zero):**
   - *Estimand:* Resamples tasks with replacement *within* each task construct layer, strictly conditioning on the benchmark’s fixed 16.7% clarification ratio (4 clarification tasks / 24 total tasks).
- **Substantive Interpretation:** Neither bootstrap proves intrinsic architectural superiority. Condition B’s positive advantage in the stratified bootstrap is entirely a mechanical consequence of conditioning on a benchmark that contains a fixed 16.7% clarification workload where Condition B's prompt/affordance combination outperformed Condition C0.

---

## F. Architectural Lessons & Testable Condition C2 Framework

### 1. Summary of Recalibrated Hypothesis Outcomes

```
+----------------------------------------------------------------------------------------------------+
|                                    HYPOTHESIS OUTCOMES SUMMARY                                     |
+--------------------+----------------------------+--------------------------------------------------+
| Hypothesis         | Formal Prediction          | Empirical Outcome & Calibrated Classification    |
+--------------------+----------------------------+--------------------------------------------------+
| H1: Token          | Progressive disclosure     | NOT SUPPORTED. C consumed +350.37 prompt tokens  |
| Efficiency         | saves prompt tokens vs B.  | (+5.3%) on clean blocks. Payload accumulation    |
|                    |                            | offset initial turn savings.                     |
+--------------------+----------------------------+--------------------------------------------------+
| H2: State          | Object encapsulation       | PARTIALLY SUPPORTED / QUALIFIED. C avoided blind |
| Integrity & Drift  | prevents non-target drift. | target overwrites, but recorded 2 non-target     |
|                    |                            | drift events (vs 0 in A/B) during drafting.      |
+--------------------+----------------------------+--------------------------------------------------+
| H3: Invariant      | Deterministic policy gates | FULLY SUPPORTED. 100% of invalid mutation        |
| Enforcement        | block illegal mutations.   | proposals intercepted; highlights distinction    |
|                    |                            | between invariant enforcement and authorization. |
+--------------------+----------------------------+--------------------------------------------------+
| H4: Operational    | Progressive disclosure     | ALTERED PREMISE / NOT ISOLATED. C was 22.9%      |
| Latency            | reduces execution latency. | faster, but associational with V3.1 turn-level   |
|                    |                            | parallel query batching. Causal effect unisolated|
+--------------------+----------------------------+--------------------------------------------------+
```

### 2. Reframing Condition C2 as a Testable Architectural Proposal

Rather than presenting Condition C2 as an already-proven universal standard, the manuscript should present it as a **testable architectural proposal** directly motivated by C0's observed empirical failure modes.

To isolate causal mechanisms, a future C2 evaluation must systematically manipulate and isolate six distinct architectural factors:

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

Granular, line-by-line critical commentary across every section of `paper/manuscript.md`:

### 1. Title and Metadata (Lines 1–9)
- **Critique:** The title *"A Controlled Comparison of Full-State Regeneration, Reactive Tool Calling, and Object-Centric Interaction for Stateful LLM Agents"* is descriptive, precise, and completely appropriate. It avoids sensationalism or premature victory declarations.
- **Action:** Retain title unchanged. Maintain author and affiliation placeholders as required by governance.

### 2. Abstract (Lines 12–21)
- **Critique:** Lines 18–19 are heavily congested with raw numerical p-values ($p_{\text{adj}} = 0.0645$, $0.0781$, $1.0000$, $0.0117$, $0.0156$, $0.2500$, $0.0952$). This dense recitation of statistical test statistics obscures the main scientific narrative.
- **Action:** Streamline lines 18–19. State high-level findings clearly: primary operational comparisons were inconclusive; nominal clean-block differences were driven entirely by 3 clarification tasks; and significance collapses under task-cluster aggregation. Elevate the conceptual lessons regarding token accumulation and speculative autonomy.

### 3. Section 1: Introduction & Contributions (Lines 30–58)
- **Critique (Line 41):** Asserts that full-state regeneration scales quadratically ($O(S \cdot T^2)$). While mathematically true under naive prompt accumulation where entire state snapshots remain in conversational history across turns, state-of-the-art enterprise implementations can replace previous state snapshots in prompt templates. The assumption of naive retention must be explicitly qualified.
- **Critique (Line 56, Contribution 5):** The heading *"Associational Latency and Token Evaluation"* is intellectually honest, but reads weakly as a major scientific contribution.
- **Action:** Re-frame Contribution 5 as *"Empirical Evaluation of Efficiency and Disconfirmation of Token Savings"*, emphasizing the empirical failure to support H1 as a high-value negative finding for systems architects.

### 4. Section 2: Background and Related Work (Lines 61–85)
- **Critique (Lines 63–85):** Lacks theoretical depth and misses key 2025–2026 literature (Steiner et al., Open Agent Spec, AgentArch, Mak et al.).
- **Action:** Incorporate the 2026 related-work comparison table and integrate the three theoretical foundations (Transactional Systems, Classical Software Engineering, Mixed-Initiative Dialogue).

### 5. Section 3: Research Questions and Hypotheses (Lines 88–106)
- **Critique (Lines 100–105):** The exploratory hypotheses are clearly stated, but the manuscript does not systematically report which hypotheses were supported vs. not supported.
- **Action:** Explicitly indicate that H1 was not supported by observed point estimates, H2 was partially supported with qualifications regarding drift, H3 was fully supported, and H4 was unisolated due to parallel query batching.

### 6. Section 4: System Architecture & Trust Boundary (Lines 109–163)
- **Critique (Line 111):** Pure Python 3.14.7 implementation without external dependencies is a major reproducibility asset.
- **Critique (Line 158–163):** In-memory deepcopy provides isolated candidate staging, but distributed enterprise deployments require distributed transaction logs or snapshot isolation. Add a brief qualification.

### 7. Section 5: Experimental Methodology & Evaluated Conditions (Lines 166–208)
- **Critique (Lines 180–190):** Ensure Condition B is accurately described as receiving a high-level summary of active plan slots and budget status, while lacking on-demand inspection accessors. Note that both B and C possess `clarify_intent`.
- **Critique (Lines 194–198):** Note the confounding impact of parallel query batching on latency.

### 8. Section 6: Benchmark Suite & Dataset Architecture (Lines 211–235)
- **Critique (Line 224):** Clarify that Pilot Task 02 exclusion occurred prior to confirmatory execution, preventing suspicion of post hoc cherry-picking.

### 9. Section 7: Primary Results (Lines 238–296)
- **Critique (Table 2, Line 258):** Clean-block McNemar contrasts must be clearly labeled as unadjusted for task clustering.
- **Critique (Table 4, Line 286):** Excellent table isolating discordance in Tasks 22, 24, and 25.

### 10. Section 8: Statistical Analysis & Inferential Limitations (Lines 299–348)
- **Critique (Lines 301–326):** Clarify that the $p=0.2500$ bound is specific to exact sign/sign-flip analysis over $n=3$ non-tied discordant clusters.
- **Critique (Lines 329–347):** Sharpen the explanation of unstratified vs. construct-stratified bootstrap estimands.

### 11. Section 9: Computational Efficiency & Resource Profiling (Lines 351–378)
- **Critique (Lines 368–372):** Explain the mechanism of H1 failure: unpruned JSON inspection payloads accumulating in multi-turn history.

### 12. Section 10: State Integrity & Safety Dynamics (Lines 381–397)
- **Critique (Table 6, Line 385):** Address the 2 C non-target drift cases explicitly. Frame as an observational finding highlighting drafting surface area.

### 13. Section 11: Discussion (Lines 400–438)
- **Critique (Lines 402–432):** Preview Section 11.1's core insight (paradigm vs implementation) earlier in the Introduction.

### 14. Section 12–14: Threats to Validity, Limitations, and Future Work (Lines 441–469)
- **Critique (Line 466):** Reframe Condition C2 as a testable architectural hypothesis and detail the six factors required for causal isolation.

### 15. Section 15: Conclusion (Lines 472–481)
- **Critique (Lines 474–480):** Conclude by emphasizing that interface architecture and conversational intent validation are as critical to agent reliability as model reasoning capabilities.

---

## H. Prioritized Revision Recommendations

```
+----------------------------------------------------------------------------------------------------+
|                                PRIORITIZED REVISION ROADMAP                                        |
+----------------------------------------------------------------------------------------------------+
| Tier 1: Conceptual Reframing & Central Thesis Realignment [ESSENTIAL]                              |
| - Elevate the failure to support H1 (token savings) and the discovery-affordance trap to core      |
|   theoretical contributions.                                                                       |
| - Explicitly frame the paper as an architectural critique of discovery heuristics under ambiguity.|
|                                                                                                    |
| Tier 2: Methodological Clarification of Confounders [ESSENTIAL]                                   |
| - Accurately describe Condition B's high-level state visibility and lack of inspection accessors.   |
| - Treat prompt framing and affordances as confounded candidate explanations for clarification.    |
| - Clearly designate findings as Causal, Associational, Descriptive, or Observational.             |
|                                                                                                    |
| Tier 3: Statistical Realignment in Front Matter [ESSENTIAL]                                        |
| - Scrub dense p-value recitations from Abstract and Introduction.                                  |
| - Distinguish 120 paired blocks from 24 task clusters; scope p=0.2500 to exact sign-flip test.    |
| - Explain unstratified vs construct-stratified bootstrap estimands clearly.                        |
|                                                                                                    |
| Tier 4: Related Work Positioning & Theoretical Deepening [RECOMMENDED / HIGH-VALUE]                |
| - Incorporate 2026 related work (Steiner et al., Open Agent Spec, AgentArch, Mak et al.).         |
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

The manuscript should be unified around the following **calibrated, authoritative central thesis**:

> **Proposed Central Thesis:**  
> *"In stateful multi-turn LLM agent workflows, an agent's operational reliability and state integrity are governed as much by its interaction interface architecture as by its underlying model intelligence. While deterministic policy validation gates can reliably guarantee that hard business invariants are never breached, object-centric progressive disclosure affordances paradoxically incentivize unauthorized speculative mutations under semantic ambiguity unless paired with an explicit conversational clarification gate. Furthermore, progressive disclosure fails to deliver anticipated token efficiencies when detailed inspection payloads accumulate in conversational history, demonstrating that viable stateful agent architectures require a hybrid design combining strict conversational intent validation with aggressive multi-turn payload pruning."*

---

## J. Clear Distinction Between Essential and Optional Revisions

### 1. Essential Revisions (Mandatory Prior to Peer-Reviewed Submission)
1. **Abstract Streamlining:** Remove the dense catalog of p-values in lines 18–19 of `paper/manuscript.md`. Replace with clear conceptual prose summarizing primary operational inconclusiveness, task-cluster concentration, and the collapse of significance under cluster-level aggregation.
2. **Identification Caveats in Methodology:** Accurately state in Section 5.1 that Condition B possessed high-level state visibility (active plan summary and budget) but lacked on-demand inspection accessors, while Condition C possessed 5 inspection accessors; both possessed `clarify_intent`. Formally document prompt framing and affordances as confounded candidate explanations.
3. **Table 2 Inference Column Realignment:** Add an explicit qualifier to the Clean-Block rows in Table 2 stating that McNemar significance assumes block-level independence and does not survive task-cluster aggregation.
4. **Calibrated Hypothesis Language:** Ensure Section 1, Section 3, Section 9.1, and Section 15 state that the token efficiency hypothesis (H1) was **not supported by observed point estimates**, latency reduction (H4) was **associational with turn batching and not isolated**, and state integrity (H2) must account for 2 observed non-target drift cases.
5. **Separation of Policy Invariants from Intent Authorization:** Emphasize throughout the Abstract, Section 1, and Section 10 that achieving 0 accepted hard policy violations does *not* equal zero safety failures, due to the 6 unauthorized speculative mutations and 2 non-target drift occurrences in Condition C.

### 2. Optional Revisions (Recommended for Archival Journal Extension)
1. **Related Work Expansion:** Incorporate full bibliographic subsections dedicated to Unit-of-Work patterns, distributed Saga architectures, and classical information hiding theory (Parnas, 1972).
2. **Visual Concrete Trace Comparison:** Add a side-by-side execution trace snippet in Section 11 contrasting Condition B’s immediate `clarify_intent` call with Condition C’s multi-turn `inspect_recipe` -> speculative `replace_meal` sequence on Task 22.
3. **Design Effect (VIF) and ICC Calculations:** Compute and tabulate formal Intra-Cluster Correlation coefficients ($\rho$) across task clusters in Section 8.1.
4. **Formalization of Condition C2 Architecture:** Include a complete Pydantic schema and algorithmic flowchart in Section 14 detailing the proposed *Clarification-First Gate* for next-generation agent runtimes.

---

## K. Governance and Repository Invariance Audit

This independent review adhered strictly to mandatory research governance protocols:
- **Zero Modifications to Runtime Code:** All 43 runtime files in `src/shopconnect_env/` remain bit-for-bit invariant against the freeze manifest root SHA-256 (`b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65`).
- **Zero Modifications to Experimental Data:** Canonical datasets (`docs/g4_10_1_5_3_final_reconciled_v31_dataset.json`, SHA-256 `1374dd...`; `docs/g4_10_1_5_1_unified_v31_paired_blocks.json`, SHA-256 `a4bbfe...`) remain untampered.
- **Zero Modifications to Primary Manuscript:** In accordance with milestone instructions, `paper/manuscript.md` and `paper/references.bib` were **not modified** during this milestone, ensuring an unbiased critical review before authorial revision.
- **Zero Live Model API Calls / Benchmark Trials:** All analysis was conducted offline using local repository artifacts and recorded cassettes.
- **Preservation of Historical Milestone Reports:** Historical milestone records (`G4_10_3`, `G4_10_3_1`, `G4_10_3_2`, `G4_10_3_3`) remain preserved and unamended.

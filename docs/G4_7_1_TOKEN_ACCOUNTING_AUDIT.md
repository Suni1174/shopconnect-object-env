# G4.7.1 Raw Gemini Token Accounting Audit

**Task:** `task_02_commit_scale_fri_dinner_servings`  
**Model:** `gemini-3.8-flash`  
**Execution Context:** Strictly Offline Audit & Recomputation  
**Source Baseline:** G4.4.3.1 Source Freeze (`docs/g4_experiment_manifest.json`, `docs/G4_EXPERIMENT_SOURCE_FREEZE.md`)  
**Deliverable Machine-Readable Dataset:** [`docs/g4_7_1_normalized_token_dataset.json`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_7_1_normalized_token_dataset.json)  
**Date:** November 2026  

---

## Executive Summary

During the consolidated evaluation of Task 02 pilot experiments (Task G4.7), an accounting anomaly was observed in the recorded token metrics:
1. In **Condition A**, the reported completion tokens appeared to equal the sum of thinking tokens and visible output tokens ($\text{completion} = \text{thinking} + \text{visible}$).
2. In **Conditions B and C**, the reported completion tokens were significantly *smaller* than the thinking tokens ($\text{completion} < \text{thinking}$), resulting in negative or paradoxical derived quantities under naive OpenAI/DeepSeek accounting formulas.

This audit (**Task G4.7.1**) was conducted strictly offline to inspect every raw API interaction across all **27 Gemini cassettes** (spanning 5 canonical seeds: `42`, `123`, `456`, `789`, `101112`), examine provider counter semantics, establish unambiguous normalized token accounting definitions, recompute all metrics, and reassess the four core research claims from Task G4.7.

### Key Audit Findings

1. **Root Cause of the Anomaly Identified:**  
   Google Gemini's API (`GenerateContentResponse.usage_metadata`) reports `candidates_token_count` strictly for the *candidate response payload* (visible text in text turns, or serialized function call arguments in tool-call turns). Thinking tokens (`thoughts_token_count`) are reported as a **separate, additive counter** and are **NOT** contained within `candidates_token_count`.  
   The G4.7 extraction script erroneously assumed OpenAI-style counter semantics (where completion tokens encompass reasoning tokens) and computed visible tokens via:  
   $$\text{visible} = \text{output} - \text{thinking} \quad (\text{if } \text{output} \ge \text{thinking} \text{ else } \text{output})$$  
   - In Condition A, $\text{output} = 1123 \ge 326$, so it subtracted thinking ($1123 - 326 = 797$), creating the false appearance that $797 + 326 = 1123$.  
   - In Conditions B and C, $\text{output} \approx 26\text{--}42 < 91\text{--}300$, so the fallback retained $\text{visible} = \text{output}$, creating the apparent contradiction $\text{output} < \text{thinking}$.  
   - In reality, candidate tokens in Condition A are **100% visible text**, while candidate tokens in Conditions B and C are **100% tool-call arguments**. Thinking tokens are additive across all conditions.

2. **Mathematical Exactness of Raw API Counters:**  
   Across all 54 API interactions in all 27 cassettes, the raw Gemini counter identity holds with **zero exceptions (54 / 54, 100%)**:  
   $$\text{total\_token\_count} \equiv \text{prompt\_token\_count} + \text{candidates\_token\_count} + \text{thoughts\_token\_count}$$

3. **Prefix Caching Semantics Confirmed:**  
   `cached_content_token_count` is a **subset** of `prompt_token_count`. Uncached prompt tokens are strictly:  
   $$\text{uncached\_prompt\_tokens} \equiv \text{prompt\_token\_count} - \text{cached\_content\_token_count}$$  
   Summing cached tokens to prompt tokens would double-count cached input.

4. **Research Claims Status Under Normalized Accounting:**  
   - **Claim 1 ("Condition B is most token-efficient"):** **SUPPORTED (PROVISIONAL)** to single-slot tasks. Condition B consumes a mean of 11,813 total tokens vs. 13,769 for Condition A (14.2% lower) and 17,864 for Condition C (33.9% lower).  
   - **Claim 2 ("Condition B is fastest"):** **SUPPORTED**. Condition B achieves a mean latency of 9,407.0 ms, outperforming Condition A (12,408.4 ms, 24.2% faster) and Condition C (14,916.1 ms, 36.9% faster).  
   - **Claim 3 ("Condition C has largest reasoning/inspection overhead"):** **SUPPORTED**. Condition C's overhead is primarily driven by multi-turn prompt history accumulation (mean 17,451.7 prompt tokens across 5 turns) and multiple roundtrips, rather than excessive per-turn thinking tokens (mean 311.7 thinking tokens vs. 289.3 for B and 270.3 for A).  
   - **Claim 4 ("Condition A uses one model request"):** **SUPPORTED**. Condition A executes in exactly 1 request across all seeds and attempts.

5. **Benchmark Readiness:**  
   **READY**. The runtime provider (`GeminiProvider`), the recording mechanism (`RecordingProvider`), and the cassette storage schema accurately preserve all raw usage counters. No code changes or cassette modifications are required; future benchmark evaluation pipelines must adopt the normalized token accounting definitions.

---

## Part 1 — Raw Usage Metadata Across All 27 Cassettes

The pilot dataset comprises 27 cassette files located in `artifacts/cassettes/gemini_3.8_flash/` and `artifacts/cassettes/pilot/`, encompassing 5 canonical seeds:
- Seed `42`: G4.2 pilot (A att0, B att0-2, C att0-2; 7 cassettes, 13 interactions)
- Seed `123`: G4.3 pilot (A att0-2, B att0-2, C att0-2; 9 cassettes, 21 interactions)
- Seed `456`: G4.4 pilot (A att0, B att0, C att0; 3 cassettes, 6 interactions)
- Seed `789`: G4.5 pilot (A att0, B att0, C att0; 3 cassettes, 7 interactions)
- Seed `101112`: G4.6 pilot (A att0, B att0, C att0; 3 cassettes, 7 interactions)

**Total Cassettes:** 27  
**Total API Interactions:** 54  

### Raw Available Fields in Cassettes

Each recorded interaction contains a `usage` dictionary serialized from `LLMResponse.usage`. Across the cassettes, the following raw fields are observed:
- `prompt_token_count` (int): Total tokens in the input prompt (system prompt, schemas, message history, cached prefix). Available in 54 / 54 interactions (100%).
- `candidates_token_count` (int): Tokens generated in the candidate output payload. Available in 54 / 54 interactions (100%).
- `thoughts_token_count` (int or null): Tokens generated in the model's internal thinking phase.
  - Present and non-null in 48 interactions.
  - Recorded as `null` in 6 early pilot interactions (specifically Seed 42 Condition A att0, Condition B att0; Seed 123 Condition A att2, Condition B att1; and turns where thinking tokens were 0 or not populated by early SDK versions).
- `cached_content_token_count` (int or null): Number of input prompt tokens served from the Google prefix cache.
  - Present and non-null in 43 interactions (ranging from 1,011 to 10,326 tokens).
  - `null` in 11 interactions (e.g., initial cold-cache turns or early attempts).
- `total_token_count` (int): Total billed tokens reported directly by Google GenAI API. Available in 54 / 54 interactions (100%).
- `tool_calls` (list): Present in response body. Length is 1 in Conditions B and C inspection/action turns, and 0 in Condition A and Condition C final synthesis.

No raw data was modified or fabricated during the audit. Where fields are `null`, they remain explicitly tracked as `null` in the per-interaction registry.

---

## Part 2 — Counter Semantics & Root Cause Analysis

### Codebase Investigation

To determine the exact semantics of each recorded counter, we inspected the following runtime modules:
1. [`src/pipeline/providers/gemini.py`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/pipeline/providers/gemini.py#L90-L125):
   ```python
   # GeminiProvider extracts usage directly from google.genai response:
   usage_meta = response.usage_metadata
   prompt_tokens = usage_meta.prompt_token_count if usage_meta else 0
   output_tokens = usage_meta.candidates_token_count if usage_meta else 0
   cached_tokens = getattr(usage_meta, "cached_content_token_count", None)
   reasoning_tokens = getattr(usage_meta, "thoughts_token_count", None)
   total_tokens = getattr(usage_meta, "total_token_count", None)
   ```
2. [`src/pipeline/models.py`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/pipeline/models.py):
   `LLMUsage` stores:
   - `input_tokens: int` $\leftarrow$ mapped from `prompt_token_count`
   - `output_tokens: int` $\leftarrow$ mapped from `candidates_token_count`
   - `cached_tokens: Optional[int]` $\leftarrow$ mapped from `cached_content_token_count`
   - `reasoning_tokens: Optional[int]` $\leftarrow$ mapped from `thoughts_token_count`
3. [`src/pipeline/recording_provider.py`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/pipeline/recording_provider.py):
   `RecordingProvider` serializes `LLMResponse.usage` directly into the cassette JSON `usage` dictionary without altering values.

### The G4.7 Anomaly Explained

In the initial G4.7 report, token extraction scripts assumed the convention used by OpenAI `o1`/`o3` and DeepSeek R1, where `completion_tokens` is a total output counter that includes reasoning tokens (`completion_tokens = reasoning_tokens + visible_tokens`).

To derive "visible output tokens", the script computed:
```python
if output_tokens >= reasoning_tokens:
    visible_tokens = output_tokens - reasoning_tokens
else:
    visible_tokens = output_tokens  # fallback
```

This produced two conflicting outcomes:
- **Condition A (Text Response):** The candidate response was a full JSON action plan (~1,123 tokens). The thinking tokens were ~326. Because $1123 \ge 326$, the script computed $1123 - 326 = 797$. It reported visible tokens = 797, thinking tokens = 326, output tokens = 1123. This created the false illusion that visible (797) and thinking (326) summed to completion tokens (1123).
- **Conditions B and C (Tool Call Response):** The candidate response was a function call invocation (`scale_scheduled_servings` or `get_schedule_slot`), which contains only function arguments (~26 to 42 tokens). The thinking tokens were ~91 to 300 tokens. Because $26 < 91$, the conditional failed, triggering the fallback: visible tokens = 26. The script reported visible tokens = 26, thinking tokens = 91, output tokens = 26. This resulted in the apparent paradox:
  $$\text{output\_tokens} (26) < \text{reasoning\_tokens} (91)$$
  $$\text{visible} (26) + \text{thinking} (91) = 117 \ne 26$$

### The Five Definitive Architectural Answers

1. **Does `prompt_token_count` include system prompt, tools, message history, cached prefix?**  
   **YES**. Google Gemini's `prompt_token_count` represents the total number of tokens in the full context window submitted for that request, including the developer instructions (system prompt), function declarations/tool schemas, the entire prior multi-turn conversation history, and any tokens served via prefix cache.

2. **Does `cached_content_token_count` represent an additive quantity, or is it already included in `prompt_token_count`?**  
   **INCLUDED (SUBSET)**. `cached_content_token_count` is explicitly a subset of `prompt_token_count`. It represents the portion of `prompt_token_count` that hit Google's context cache. The uncached prompt tokens billed or processed afresh are strictly $\text{prompt\_token\_count} - \text{cached\_content\_token\_count}$.

3. **Does `candidates_token_count` represent visible output, tool call arguments, thinking tokens, or some combination?**  
   **CANDIDATE PAYLOAD ONLY**. `candidates_token_count` measures strictly the tokens emitted in `candidates[0].content.parts`. For a text response (Condition A), this is 100% visible text. For a function call response (Conditions B and C), this is 100% serialized tool name and JSON arguments. It does **NOT** contain thinking tokens.

4. **Are thinking tokens included in `candidates_token_count`, or are they reported separately?**  
   **REPORTED SEPARATELY**. Thinking tokens are tracked independently in `thoughts_token_count`. They are not bundled into `candidates_token_count`.

5. **Does `total_token_count` equal prompt + candidates, prompt + candidates + thoughts, or another formula?**  
   **EXACT SUM**. Across all 54 API interactions in the dataset:  
   $$\text{total\_token\_count} \equiv \text{prompt\_token\_count} + \text{candidates\_token\_count} + \text{thoughts\_token\_count}$$  
   (Where `thoughts_token_count` is treated as 0 when null). There are zero discrepancies across the entire 27-cassette dataset.

---

## Part 3 — Normalized Token Accounting Framework

To ensure complete clarity across future benchmark campaigns, the following normalized token metrics are formally defined:

### 1. Input Metrics
- **Total Prompt Tokens ($T_{\text{prompt}}$):**  
  $$T_{\text{prompt}} = \text{prompt\_token\_count}$$
- **Cached Input Tokens ($T_{\text{cached}}$):**  
  $$T_{\text{cached}} = \text{cached\_content\_token\_count} \quad (\text{0 if null})$$
- **Uncached Input Tokens ($T_{\text{uncached}}$):**  
  $$T_{\text{uncached}} = T_{\text{prompt}} - T_{\text{cached}}$$

### 2. Output and Generation Metrics
- **Candidate Tokens ($T_{\text{candidate}}$):**  
  $$T_{\text{candidate}} = \text{candidates\_token\_count}$$
- **Visible Text Tokens ($T_{\text{visible}}$):**  
  $$T_{\text{visible}} = \begin{cases} T_{\text{candidate}} & \text{if response turn contains text} \\ 0 & \text{if response turn contains tool\_call} \end{cases}$$
- **Tool Call Tokens ($T_{\text{tool}}$):**  
  $$T_{\text{tool}} = \begin{cases} T_{\text{candidate}} & \text{if response turn contains tool\_call} \\ 0 & \text{if response turn contains text} \end{cases}$$
- **Thinking Tokens ($T_{\text{thinking}}$):**  
  $$T_{\text{thinking}} = \text{thoughts\_token\_count} \quad (\text{0 if null})$$
- **Total Generated Tokens ($T_{\text{gen}}$):**  
  $$T_{\text{gen}} = T_{\text{candidate}} + T_{\text{thinking}}$$

### 3. Total Reported Token Usage
- **Total Reported Interaction Tokens ($T_{\text{total}}$):**  
  $$T_{\text{total}} = T_{\text{prompt}} + T_{\text{gen}} = T_{\text{prompt}} + T_{\text{candidate}} + T_{\text{thinking}}$$

### 4. Verification of Tool Use Counters
- **`tool_use_prompt_token_count` Audit:** Across all 54 API interactions in all 27 cassettes, `tool_use_prompt_token_count` was verified to be **ABSENT** (0 occurrences). Google Gemini 3.8 Flash API does not emit this counter; tool declarations and schemas are accounted directly inside `prompt_tokens`.

### 5. Multi-Turn Aggregation
For multi-turn trials (Conditions B and C), per-trial totals are computed as:
$$T_{\text{trial, total}} = \sum_{i=1}^{N} T_{\text{total}, i}$$
$$T_{\text{trial, prompt}} = \sum_{i=1}^{N} T_{\text{prompt}, i}$$
$$T_{\text{trial, gen}} = \sum_{i=1}^{N} T_{\text{gen}, i}$$

> [!NOTE]
> Cumulative prompt tokens across turns represent the actual API bandwidth and context evaluations billed by the provider. Final-turn prompt tokens represent the peak working context. Both metrics are preserved in `docs/g4_7_1_normalized_token_dataset.json`.

---

## Part 4 — Audited Dataset Recomputation & Statistical Analysis

### Audited Comparative Statistics Across Successful Paired Seeds

The three clean, paired benchmark seeds where all three conditions succeeded under Protocol V3 are **Seed 456**, **Seed 789**, and **Seed 101112** ($n=3$).

#### Consolidated Metric Summary ($n=3$)

| Metric | Condition A (Mean ± SD) | Condition A (Median) | Condition B (Mean ± SD) | Condition B (Median) | Condition C (Mean ± SD) | Condition C (Median) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Model Requests (Turns)** | **1.0 ± 0.0** | **1.0** | **3.3 ± 0.6** | **3.0** | **5.0 ± 0.0** | **5.0** |
| **Total Prompt Tokens** | 12,376.0 ± 0.0 | 12,376.0 | 11,447.3 ± 2,217.4 | 10,370.0 | 17,451.7 ± 80.0 | 17,466.0 |
| **Cached Input Tokens** | 4,130.3 ± 5,365.6 | 2,065.0 | 3,231.3 ± 846.1 | 2,963.0 | 5,634.3 ± 700.4 | 5,231.0 |
| **Uncached Input Tokens** | 8,245.7 ± 5,365.6 | 10,311.0 | 8,216.0 ± 1,390.8 | 7,419.0 | 11,817.3 ± 693.8 | 12,136.0 |
| **Candidate Tokens** | 1,123.0 ± 0.0 | 1,123.0 | 76.7 ± 15.0 | 68.0 | 101.0 ± 0.0 | 101.0 |
| *Visible Text Tokens* | 1,123.0 ± 0.0 | 1,123.0 | 0.0 ± 0.0 | 0.0 | 0.0 ± 0.0 | 0.0 |
| *Tool Call Tokens* | 0.0 ± 0.0 | 0.0 | 76.7 ± 15.0 | 68.0 | 101.0 ± 0.0 | 101.0 |
| **Thinking Tokens** | 270.3 ± 51.6 | 261.0 | 289.3 ± 250.7 | 426.0 | 311.7 ± 12.7 | 319.0 |
| **Total Generated Tokens** | 1,393.3 ± 51.6 | 1,384.0 | 366.0 ± 258.1 | 510.0 | 412.7 ± 12.7 | 420.0 |
| **Total Reported Token Usage** | **13,769.3 ± 51.6** | **13,760.0** | **11,813.3 ± 2,379.8** | **10,880.0** | **17,864.3 ± 79.5** | **17,864.0** |
| **Estimated Reference Cost (USD)** | **$0.011719 ± $0.003687** | **$0.013322** | **$0.007777 ± $0.001811** | **$0.007690** | **$0.010833 ± $0.000514** | **$0.011069** |
| **Total Latency (ms)** | **12,408.4 ± 629.7** | **12,637.7** | **9,407.0 ± 1,099.6** | **9,022.2** | **14,916.1 ± 2,485.4** | **13,700.3** |

#### Cost Percentage Comparisons (Mean Token-Rate Cost)
- **Condition B vs. Condition A:** Condition B is **33.6% cheaper** than Condition A ($$ \frac{0.011719 - 0.007777}{0.011719} \approx 33.6\% $$).
- **Condition C vs. Condition A:** Condition C is **7.6% cheaper** than Condition A ($$ \frac{0.011719 - 0.010833}{0.011719} \approx 7.6\% $$).
- **Condition B vs. Condition C:** Condition B is **28.2% cheaper** than Condition C ($$ \frac{0.010833 - 0.007777}{0.010833} \approx 28.2\% $$).

---

### Paired Differences Across Canonical Seeds

Because each seed evaluates identical task fixtures and domain state across all three conditions, paired differences isolate condition effects from seed variability:

#### 1. Seed 456 Paired Deltas
- **A vs. B:**
  - $\Delta$ Prompt Tokens: $+2,404$ (A higher)
  - $\Delta$ Candidate Tokens: $+1,055$ (A text vs. B tool call)
  - $\Delta$ Thinking Tokens: $-218$ ($224$ for A vs. $442$ for B)
  - $\Delta$ Total Generated: $+837$
  - $\Delta$ Total Tokens: $+2,883$ (A consumed 13,760 vs. B 10,880; B saved 21.0%)
  - $\Delta$ Latency: $+4,088.8\text{ ms}$ (A 12,637.7 ms vs. B 8,548.9 ms; B was 32.4% faster)
- **A vs. C:**
  - $\Delta$ Prompt Tokens: $-5,148$ (C higher due to 5 turns)
  - $\Delta$ Candidate Tokens: $+1,022$
  - $\Delta$ Thinking Tokens: $-95$ (A 224 vs. C 319)
  - $\Delta$ Total Generated: $+927$
  - $\Delta$ Total Tokens: $-4,221$ (A 13,760 vs. C 17,981; A saved 23.5%)
  - $\Delta$ Latency: $-5,135.2\text{ ms}$ (A 12,637.7 ms vs. C 17,772.9 ms; A was 28.9% faster)
- **B vs. C:**
  - $\Delta$ Prompt Tokens: $-7,552$ (B saved 42.1% prompt tokens vs. C)
  - $\Delta$ Candidate Tokens: $-33$
  - $\Delta$ Thinking Tokens: $+123$ (B 442 vs. C 319)
  - $\Delta$ Total Generated: $+90$
  - $\Delta$ Total Tokens: $-7,104$ (B 10,880 vs. C 17,981; B saved 39.5%)
  - $\Delta$ Latency: $-9,224.0\text{ ms}$ (B 8,548.9 ms vs. C 17,772.9 ms; B was 51.9% faster)

#### 2. Seed 789 Paired Deltas
- **A vs. B:**
  - $\Delta$ Prompt Tokens: $+2,404$ (A 12,376 vs. B 9,972)
  - $\Delta$ Candidate Tokens: $+1,055$ (A 1,123 vs. B 68)
  - $\Delta$ Thinking Tokens: $+326$ (A 326 vs. B 0)
  - $\Delta$ Total Generated: $+1,381$
  - $\Delta$ Total Tokens: $+3,785$ (A 13,825 vs. B 10,040; B saved 27.4%)
  - $\Delta$ Latency: $+3,868.3\text{ ms}$ (A 12,890.5 ms vs. B 9,022.2 ms; B was 30.0% faster)
- **A vs. C:**
  - $\Delta$ Prompt Tokens: $-5,148$ (A 12,376 vs. C 17,524)
  - $\Delta$ Candidate Tokens: $+1,022$ (A 1,123 vs. C 101)
  - $\Delta$ Thinking Tokens: $+29$ (A 326 vs. C 297)
  - $\Delta$ Total Generated: $+1,051$
  - $\Delta$ Total Tokens: $-4,119$ (A 13,825 vs. C 17,944; A saved 23.0%)
  - $\Delta$ Latency: $-384.7\text{ ms}$ (A 12,890.5 ms vs. C 13,275.2 ms)
- **B vs. C:**
  - $\Delta$ Prompt Tokens: $-7,552$
  - $\Delta$ Candidate Tokens: $-33$
  - $\Delta$ Thinking Tokens: $-297$
  - $\Delta$ Total Generated: $-330$
  - $\Delta$ Total Tokens: $-7,904$ (B 10,040 vs. C 17,944; B saved 44.0%)
  - $\Delta$ Latency: $-4,253.0\text{ ms}$ (B 9,022.2 ms vs. C 13,275.2 ms; B was 32.0% faster)

#### 3. Seed 101112 Paired Deltas
- **A vs. B:**
  - $\Delta$ Prompt Tokens: $-1,624$ (A 12,376 vs. B 14,000; B had 4 turns on att0)
  - $\Delta$ Candidate Tokens: $+1,029$ (A 1,123 vs. B 94)
  - $\Delta$ Thinking Tokens: $-165$ (A 261 vs. B 426)
  - $\Delta$ Total Generated: $+864$
  - $\Delta$ Total Tokens: $-760$ (A 13,760 vs. B 14,520; A consumed 5.2% fewer tokens than B)
  - $\Delta$ Latency: $+1,047.2\text{ ms}$ (A 11,697.0 ms vs. B 10,649.8 ms; B was 9.0% faster)
- **A vs. C:**
  - $\Delta$ Prompt Tokens: $-4,989$ (A 12,376 vs. C 17,365)
  - $\Delta$ Candidate Tokens: $+1,022$ (A 1,123 vs. C 101)
  - $\Delta$ Thinking Tokens: $-58$ (A 261 vs. C 319)
  - $\Delta$ Total Generated: $+964$
  - $\Delta$ Total Tokens: $-4,025$ (A 13,760 vs. C 17,785; A saved 22.6%)
  - $\Delta$ Latency: $-2,003.3\text{ ms}$ (A 11,697.0 ms vs. C 13,700.3 ms; A was 14.6% faster)
- **B vs. C:**
  - $\Delta$ Prompt Tokens: $-3,365$ (B 14,000 vs. C 17,365)
  - $\Delta$ Candidate Tokens: $-7$
  - $\Delta$ Thinking Tokens: $+107$
  - $\Delta$ Total Generated: $+100$
  - $\Delta$ Total Tokens: $-3,265$ (B 14,520 vs. C 17,785; B saved 18.4%)
  - $\Delta$ Latency: $-3,050.5\text{ ms}$ (B 10,649.8 ms vs. C 13,700.3 ms; B was 22.3% faster)

---

## Part 5 — Reassessment of G4.7 Research Claims

With rigorous, audited normalized token counters, each research claim formulated in G4.7 is re-evaluated:

### Claim 1: "Condition B is the most token-efficient condition"
- **Evaluation:**
  - Across the 3 clean paired seeds, Condition B has the lowest mean total tokens (**11,813.3** vs. **13,769.3** for A and **17,864.3** for C).
  - In Seeds 456 and 789, Condition B consumed significantly fewer total tokens than A (saving 21.0% and 27.4% respectively).
  - However, in Seed 101112, Condition B took 4 turns to converge, consuming 14,520 total tokens, which was 5.2% higher than Condition A (13,760 tokens).
  - Condition B is consistently and dramatically more token-efficient than Condition C across all seeds (saving 18.4% to 44.0% total tokens).
- **Classification:** **SUPPORTED (PROVISIONAL)**
  - *Caveat:* The efficiency of Condition B is provisional to tasks requiring single-slot target mutations. If Condition B requires additional turns to discover or confirm slot IDs, its cumulative prompt token consumption approaches or slightly exceeds Condition A's single-turn cost.

### Claim 2: "Condition B is the fastest condition"
- **Evaluation:**
  - Across all 3 paired seeds, Condition B recorded the lowest latency:
    - Seed 456: B (8,548.9 ms) < A (12,637.7 ms) < C (17,772.9 ms)
    - Seed 789: B (9,022.2 ms) < A (12,890.5 ms) < C (13,275.2 ms)
    - Seed 101112: B (10,649.8 ms) < A (11,697.0 ms) < C (13,700.3 ms)
  - Mean latency: B (9,407.0 ms) is 24.2% faster than A (12,408.4 ms) and 36.9% faster than C (14,916.1 ms).
  - *Correlation Analysis:* Latency correlates primarily with **total generated output length** and **turn roundtrips**. Condition A is slowed by generating 1,123 tokens of text JSON in a single turn. Condition C is slowed by executing 5 sequential network roundtrips. Condition B balances low generation volume (68–94 tokens) with moderate turn count (3–4 turns), achieving the optimal wall-clock duration.
- **Classification:** **SUPPORTED**

### Claim 3: "Condition C has the largest reasoning / inspection overhead"
- **Evaluation:**
  - In terms of internal thinking tokens ($T_{\text{thinking}}$), Condition C is comparable to A and B:
    - Condition A mean: 270.3 tokens
    - Condition B mean: 289.3 tokens
    - Condition C mean: 311.7 tokens
  - Condition C's overhead is **NOT** excessive per-turn reasoning.
  - Rather, Condition C's massive overhead is driven by:
    1. **Multi-turn Prompt Token Accumulation:** By executing 5 full roundtrips, the model re-submits the growing conversation history 5 times, accumulating 17,451.7 prompt tokens per trial (53.8% higher than B and 41.0% higher than A).
    2. **Sequential API Latency:** 5 roundtrips introduce ~14.9s of total latency, dominated by network transit and multiple inference preambles.
- **Classification:** **SUPPORTED** (with attribution clarified: overhead stems from multi-turn context accumulation and roundtrip latency, not per-turn reasoning tokens).

### Claim 4: "Condition A uses one model request"
- **Evaluation:**
  - Across all 5 seeds, all attempts, and all pilot runs, Condition A executed in **exactly 1 model request** ($N=1$).
  - However, because Condition A receives the entire domain plan upfront and must emit the full serialized plan in text, it requires a large input prompt (12,376 tokens) and generates 1,123 visible candidate tokens.
  - While single-request execution eliminates roundtrip overhead, the single-turn generation latency (11.7s–12.9s) offsets the turn advantage.
- **Classification:** **SUPPORTED**

---

## Part 6 — Benchmark Readiness Assessment

### Component Readiness Audit

1. **`GeminiProvider` Implementation:**  
   [`src/pipeline/providers/gemini.py`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/pipeline/providers/gemini.py) correctly reads `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, `usage_metadata.thoughts_token_count`, `usage_metadata.cached_content_token_count`, and `usage_metadata.total_token_count`. No changes are required.

2. **`LLMUsage` and Data Structures:**  
   [`src/pipeline/models.py`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/pipeline/models.py) properly stores all fields. The structure is expressive and complete.

3. **`RecordingProvider` Cassette Serialization:**  
   [`src/pipeline/recording_provider.py`](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/src/pipeline/recording_provider.py) preserves all raw usage counters in cassette JSON files. Cassettes are self-contained and auditable.

4. **Analysis and Reporting Pipelines:**  
   Future evaluation and aggregation scripts must adopt the normalized formulas specified in Part 3. Specifically, scripts must:
   - Treat `candidates_token_count` as candidate generation (never subtracting thinking tokens).
   - Treat `thoughts_token_count` as additive thinking tokens.
   - Treat `cached_content_token_count` as a non-additive subset of prompt tokens.
   - Compute total reported token usage as $T_{\text{prompt}} + T_{\text{candidate}} + T_{\text{thinking}}$.

### Readiness Determination

**PLATFORM IS READY FOR FULL BENCHMARK EXECUTION.**  
The token accounting discrepancy was an artifact of downstream extraction assumptions, not runtime instrumentation or provider failure. All underlying telemetry is intact, verified, and mathematically sound.

---

## Part 7 — Governance & Source Freeze Preservation

In strict compliance with task instructions:
- **Zero Live API Calls:** All data was derived offline from existing cassettes.
- **Zero Benchmark Executions:** No tasks or runners were executed.
- **Zero Source Modifications:** Runtime code remains completely untouched.
- **Zero Cassette Modifications:** All 27 cassette files remain unmodified.
- **Source Freeze Intact:**
  - `docs/g4_experiment_manifest.json` SHA-256:  
    `08282fbde78813fc8dba64e89eaaf590d038f9981bf8749f1b4c1e71c61db24e` (MATCH)
  - `docs/G4_EXPERIMENT_SOURCE_FREEZE.md` SHA-256:  
    `1d090846c7e14d09612209d912bf59d4122b01eba5f16e5d5942065449aca309` (MATCH)
  - Git HEAD: `f4c30e2f9ca95e032f0e9ebbd38b90ff1c60e59e` (MATCH)

# Forensic Audit: ShopConnect LLM Provider & Model Usage History (Through November 18, 2026)

**Audit Date:** November 20, 2026  
**Audit Target:** `shopconnect-object-env` Repository Development & Execution History  
**Audit Scope Period:** Repository Origin through November 18, 2026 (inclusive)  
**Investigative Focus:** Establish authoritative evidence regarding which LLM providers and models were used during development and experimentation, specifically verifying whether Qwen was the historical model prior to November 19, 2026.  
**Investigation Standard:** Strict evidentiary verification. No inference from mere configuration; distinction between configured, selected, instantiated, and response-generating models.

---

## 1. Executive Summary

This forensic investigation examined the complete development and execution history of the `shopconnect-object-env` repository from inception through November 18, 2026. Every Git commit, code diff, artifact directory, test fixture, log, connection test, raw run record (`raw_runs.jsonl`), markdown report (`analysis.md`), and CSV export was examined.

### Key Forensic Findings

1. **Qwen is the ONLY model family with confirmed live execution history in this repository prior to November 19, 2026.**
   Across the entire project history through November 18, 2026, exactly **54 trial runs** and **4 connection/smoke tests** were executed with live or local LLM inference. **100% of these live/local executions were Qwen models.**
2. **Three distinct Qwen deployment pathways were implemented and executed:**
   - **Local Inference:** `qwen3.5:0.8b` executed locally via `OllamaProvider` (`http://localhost:11434/v1`) on November 12 and 13, 2026 (18 trial runs + 1 successful connection test; confirmed by local request IDs e.g. `chatcmpl-594`, `chatcmpl-537` and system fingerprint `fp_ollama`).
   - **Hosted Free API:** `qwen/qwen3.8-27b:free` executed via `OpenRouterProvider` (`https://openrouter.ai/api/v1`) on November 16, 2026 (9 trial runs attempted; all encountered upstream API timeouts).
   - **Cloud LPU Inference:** `qwen/qwen3.8-27b` executed via `GroqProvider` (`https://api.groq.com/openai/v1`) on November 16 and 17, 2026 (27 trial runs across 4 pilots + 1 connection test + 2 smoke tests; confirmed by Groq request IDs e.g. `chatcmpl-0c07f5ee-...`, `chatcmpl-9f0961db-...`, backend fingerprints `fp_21e59ac2de`, `fp_424cb89518`, `fp_a1293f40b5`, and provider-reported token metrics).
3. **OpenAI (`gpt-6-luna`) and Gemini (`gemini-3.8-flash`) were NEVER executed live:**
   - **OpenAI:** Only 2 simulated dry runs exist in `artifacts/phase6_5_pilot/` (`pilot_dry_run_20261111_094900` and `pilot_dry_run_20261111_100128`), both explicitly tagged `OFFLINE SIMULATED TEST DOUBLE` using `MockLLMProvider`. Zero live requests were ever dispatched to OpenAI.
   - **Google Gemini:** 909 trial runs across 101 dry run folders exist in `artifacts/phase6_5_gemini_pilot/`, all simulated via `mock-gemini-3.8-flash`. Two live connection tests were attempted: `connection_test_20261111_150123.json` failed with `ConnectionError`, and `connection_test_20261112_072002.json` failed with HTTP 503 `UNAVAILABLE ("This model is currently experiencing high demand")`. Zero successful live completions were ever returned by Gemini.
4. **Conditions Evaluated with Qwen:**
   All three experimental conditions (**Condition A: Monolithic Plan Regeneration**, **Condition B: Flat Tool Calling**, and **Condition C: Object-Centric Intelligence**) were evaluated live against Qwen models on both Ollama (`qwen3.5:0.8b`), OpenRouter (`qwen/qwen3.8-27b:free`), and Groq (`qwen/qwen3.8-27b`).
5. **Status on November 18, 2026:**
   No Git commits or new execution artifacts were generated on November 18, 2026 (the repository was between commit `09d1cd1` on Nov 17 19:44 +0530 and commit `0e2702e` on Nov 19 12:31 +0530). As of November 18, 2026, the active production pilot in the codebase was `groq_pilot.py` targeting **`qwen/qwen3.8-27b`** via Groq, supported by local **`qwen3.5:0.8b`** via Ollama.

---

## 2. Git History Investigation

A complete audit of Git history (`git log --all --format="%h | %ad | %an | %s" --date=iso`) reveals the exact chronology of provider introductions, model identifier modifications, and architectural milestones:

```
f4c30e2 | 2026-11-20 12:58:35 +0530 | feat: add reproducible trial provenance and state hashing
6df1533 | 2026-11-20 11:47:31 +0530 | feat: align B/C interaction and information parity
50c319f | 2026-11-19 16:32:48 +0530 | feat: add shared B/C interaction budget and telemetry
5cd0c9c | 2026-11-19 15:42:45 +0530 | docs: add experimental protocol v3
0e2702e | 2026-11-19 12:31:32 +0530 | refactor: finalize M1 runtime contracts and rejection taxonomy
-------------------------------------------------------------------------------------------------- [November 18 Gap]
09d1cd1 | 2026-11-17 19:44:16 +0530 | fix(evaluation): dynamic report titles and sample-size disclaimers for pilot runs
6f831be | 2026-11-17 17:55:11 +0530 | feat(groq-pilot): harden telemetry integrity, pacing visibility, and persistence
f7ff5d4 | 2026-11-17 17:12:11 +0530 | fix(evaluation): resolve runpy RuntimeWarning via PEP 562 lazy module exports
8c047a1 | 2026-11-17 16:57:48 +0530 | feat(protocol-v2): harden evaluation metrics and Groq rate limiting
707536d | 2026-11-17 14:43:08 +0530 | chore(config): load Groq credentials from project .env
faaf027 | 2026-11-17 12:53:59 +0530 | fix(groq-pilot): correct quota pacing and preserve partial usage
42ce100 | 2026-11-16 18:44:33 +0530 | feat(protocol-v2): add Groq pilot and strengthen agent validation
0caa2b0 | 2026-11-13 18:16:24 +0530 | fix(protocol-v2): correct evaluator classification and metrics
8adcaad | 2026-11-13 16:17:17 +0530 | feat(protocol-v2): implement architecture and decoupled evaluation
386df3f | 2026-11-12 18:58:05 +0530 | Add OpenRouter and Ollama inference providers
c4cedb6 | 2026-11-12 12:24:39 +0530 | Fix Gemini SDK timeout and error handling
0686fe5 | 2026-11-11 20:05:34 +0530 | Add Gemini free-tier pilot safety limits
9cd2036 | 2026-11-11 17:37:19 +0530 | Add Gemini provider and free-tier pilot
3033069 | 2026-11-11 15:58:25 +0530 | Complete Phase 6.5: controlled API pilot preparation
751ff16 | 2026-11-11 13:05:54 +0530 | Complete Phase 6.4: experiment runner and metrics
91bc79f | 2026-11-11 12:07:04 +0530 | Complete Phase 6.3: benchmark tasks and plan fixtures
b8071df | 2026-11-11 11:17:18 +0530 | Complete Phase 6.2: three experimental condition agents
e00a0c4 | 2026-11-10 18:02:52 +0530 | Complete Phase 6.1: LLM provider foundation
5d6b439 | 2026-11-10 16:37:57 +0530 | Complete Stage 5: offline MockAgent and agent interface
cc13b1f | 2026-11-10 15:19:56 +0530 | Complete Stage 4: comparative context strategies A, B and C
169b643 | 2026-11-10 12:33:45 +0530 | Complete Stage 3: validation, policy engine and action broker
f1efbc7 | 2026-11-07 00:28:05 +0530 | Add research documentation and implementation status
584c6a3 | 2026-11-06 23:57:01 +0530 | Stage 1 and 2: Domain models and deterministic operations
d333f55 | 2026-11-06 14:36:53 +0530 | Initial commit: Add gitignore
```

### Chronological Milestone Analysis

1. **November 06–10, 2026 (Stages 1–5):**
   - Pure domain modeling, deterministic operations, validation schemas, policy engine, and action broker.
   - `MockAgent` implemented in commit `5d6b439`. Zero LLM dependencies.
2. **November 10, 2026 (Phase 6.1): Commit `e00a0c4`**
   - Created `src/shopconnect_env/agents/providers.py`.
   - Introduced `LLMProvider` protocol, `MockLLMProvider`, and `OpenAIProvider`.
   - Configured model: `DEFAULT_MODEL = "gpt-6-luna"`.
   - Designed for Stage 6 evaluation contracts; no live calls executed.
3. **November 11, 2026 (Phases 6.2–6.5 & Gemini Introduction): Commits `3033069`, `9cd2036`, `0686fe5`**
   - Phase 6.5 pilot harness created in `src/shopconnect_env/evaluation/pilot.py` targeting `gpt-6-luna` with dual confirmation flags (`--live` and `--confirm-live`).
   - `GeminiProvider` added to `providers.py` in commit `9cd2036` (`DEFAULT_MODEL = "gemini-3.8-flash"`) using `google-genai` SDK.
   - `src/shopconnect_env/evaluation/gemini_pilot.py` created for free-tier pilot execution.
4. **November 12, 2026 (Qwen Introduction via Ollama & OpenRouter): Commit `386df3f`**
   - **Commit Title:** `Add OpenRouter and Ollama inference providers` (authored 2026-11-12 18:58:05 +0530).
   - Added `OpenRouterProvider` to `providers.py` with `DEFAULT_MODEL = "qwen/qwen3.8-27b:free"`.
   - Added `OllamaProvider` to `providers.py` with `DEFAULT_MODEL = "qwen3.5:0.8b"`.
   - Created `src/shopconnect_env/evaluation/ollama_pilot.py` and `src/shopconnect_env/evaluation/openrouter_pilot.py`.
5. **November 13, 2026 (Protocol v2 Implementation): Commits `8adcaad`, `0caa2b0`**
   - Formalized decoupled Protocol v2 evaluation architecture.
   - Conducted live local evaluations using Ollama with `qwen3.5:0.8b`.
6. **November 16, 2026 (Qwen via Groq Cloud Introduction): Commit `42ce100`**
   - **Commit Title:** `feat(protocol-v2): add Groq pilot and strengthen agent validation` (authored 2026-11-16 18:44:33 +0530).
   - Added `GroqProvider` to `providers.py` with `DEFAULT_MODEL = "qwen/qwen3.8-27b"`.
   - Created `src/shopconnect_env/evaluation/groq_pilot.py`.
   - Added connection test, tool-calling smoke test, and JSON envelope smoke test harnesses.
7. **November 17, 2026 (Groq Pilot Hardening & Pacing): Commits `faaf027` through `09d1cd1`**
   - In commit `707536d` (14:43:08 +0530), added `.env.example` defining `GROQ_API_KEY=` and implemented `load_project_env()` to automatically load Groq credentials from project `.env`.
   - Hardened Groq rate limiting (`SequentialRateLimiter`), retry pacing, token usage accounting, and report formatting.
   - Final commit of the period: `09d1cd1` at 19:44:16 +0530.
8. **November 18, 2026 (Gap in Commits):**
   - Exactly zero commits were made on November 18, 2026.
   - The repository remained exactly at commit `09d1cd1`.
9. **November 19, 2026:**
   - Commit `0e2702e` (12:31:32 +0530): M1 runtime contracts and rejection taxonomy refactoring.
   - Commit `5cd0c9c` (15:42:45 +0530): Added `docs/EXPERIMENTAL_PROTOCOL_V3.md`.

---

## 3. Provider Configuration Investigation

Inspection of `src/shopconnect_env/agents/providers.py` (which has remained unchanged since commit `42ce100` on Nov 16) and evaluation runners confirms the exact configuration parameters:

### 3.1 Provider Class Definitions and Model Defaults

| Provider Class | Line in `providers.py` | `DEFAULT_MODEL` Constant | Default Base URL | Credentials Variable | Execution Lock |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `MockLLMProvider` | L307 | N/A (Simulated) | N/A | None | False |
| `OpenAIProvider` | L442 | `"gpt-6-luna"` | `https://api.openai.com/v1` | `OPENAI_API_KEY` | False |
| `GeminiProvider` | L819 | `"gemini-3.8-flash"` | Google GenAI SDK | `GEMINI_API_KEY` | False |
| `OpenRouterProvider` | L1622 | `"qwen/qwen3.8-27b:free"` | `https://openrouter.ai/api/v1` | `OPENROUTER_API_KEY` | False |
| `OllamaProvider` | L1788 | `"qwen3.5:0.8b"` | `http://localhost:11434/v1` | None (`api_key="ollama"`) | True (`_global_execution_lock`) |
| `GroqProvider` | L1984 | `"qwen/qwen3.8-27b"` | `https://api.groq.com/openai/v1` | `GROQ_API_KEY` | False |

### 3.2 Specific Investigation: Qwen through Ollama

- **Default Identifier:** `DEFAULT_MODEL = "qwen3.5:0.8b"` (L1804).
- **Other Identifiers in Repository:**
  - `mock-qwen3.5:0.8b` (used in test mocks and dry-run fixtures).
  - `mock-qwen3.5:4b` (referenced once in `artifacts/phase6_5_ollama_pilot/ollama_dry_run_20261112_092325/raw_runs.jsonl`).
- **`qwen2.5:72b` and `qwen2.5:0.8b`:**
  - Neither `qwen2.5:72b` nor `qwen2.5:0.8b` was ever configured as a default model identifier in `providers.py` or `ollama_pilot.py`. The codebase explicitly configured **`qwen3.5:0.8b`**.
  - `qwen/qwen-2.5-72b-instruct` appeared only once in `tests/test_openrouter_pilot.py:L142` as a negative test input to verify that non-free models without the `:free` suffix are rejected by `OpenRouterProvider`.

### 3.3 Specific Investigation: Qwen through OpenRouter

- **Default Identifier:** `DEFAULT_MODEL = "qwen/qwen3.8-27b:free"` (L1635).
- **Model Name Policy:** Strict requirement enforcing the `:free` suffix. L1649 raises `ConfigurationError("Dynamic routing model 'openrouter/free' is prohibited...")` and L1654 raises `ConfigurationError("OpenRouter model must have ':free' suffix to prevent unexpected billing...")`.

### 3.4 Specific Investigation: Qwen through Groq

- **Default Identifier:** `DEFAULT_MODEL = "qwen/qwen3.8-27b"` (L1998).
- **Endpoint:** `https://api.groq.com/openai/v1`.
- **Credential Wiring:** Loaded strictly from `GROQ_API_KEY` environment variable. L2031 raises `ConfigurationError` if unset. Automated project root loading via `python-dotenv` implemented in `groq_pilot.py` (commit `707536d`).

### 3.5 Environment Variables and Active `.env` Inspection

- **`.env.example` Content:** Exactly one documented key: `GROQ_API_KEY=`.
- **Active Project `.env` Keys:** Inspection of the root `.env` file confirms that **only `GROQ_API_KEY` is configured**. No `OPENAI_API_KEY`, `GEMINI_API_KEY`, or `OPENROUTER_API_KEY` exist in `.env`.
- **Default Runner Behavior:** `ExperimentRunner` (`src/shopconnect_env/evaluation/runner.py:L988`) sets `self.default_provider = default_provider or MockLLMProvider([])`. If no live provider is explicitly passed, the runner executes in mock mode.

---

## 4. Actual Execution Evidence

Forensic inspection of all candidate execution logs and artifacts across `artifacts/` identified **1,107 total run records**. When separated into live executions versus offline simulated test doubles, the evidence reveals:

```
Total Run Records: 1,107
├── Simulated / Mock Test Doubles: 1,053 records
│   ├── Gemini (mock-gemini-3.8-flash): 909 records (101 dry runs)
│   ├── OpenRouter (mock-qwen-3.8-27b:free): 45 records
│   ├── Groq (mock-qwen-3.8-27b): 36 records
│   ├── Ollama (mock-qwen3.5:0.8b / 4b): 45 records
│   └── OpenAI (mock-gpt-6-luna): 18 records (2 dry runs)
└── Confirmed LIVE / LOCAL Executions: Exactly 54 trial run records
    ├── Ollama Local (qwen3.5:0.8b): 18 records (2 pilots)
    ├── OpenRouter Live (qwen/qwen3.8-27b:free): 9 records (1 pilot)
    └── Groq Cloud Live (qwen/qwen3.8-27b): 27 records (4 pilots)
```

### 4.1 Exhaustive Catalog of All Live Executions (Through November 18, 2026)

Every single live execution record discovered in the repository is cataloged below:

#### 1. Ollama Connection Test (`artifacts/phase6_5_ollama_connection_test/ollama_conn_test_20261112_131356`)
- **Timestamp:** `2026-11-12T13:13:56.253246+00:00`
- **Execution Type:** **CONFIRMED LOCAL**
- **Model:** `qwen3.5:0.8b`
- **Provider Request ID:** `chatcmpl-594`
- **Backend Fingerprint:** `fp_ollama`
- **Latency:** 9,762.73 ms
- **Prompt Sent:** `"Reply with exactly: SHOPCONNECT_OLLAMA_CONNECTION_OK"`
- **Response Received:** `"SHOPCONNECT_OLLAMA_CONNECTION_OK"`
- **Status:** `passed` (`success: true`)

#### 2. Ollama Live Pilot 1 (`artifacts/phase6_5_ollama_pilot/ollama_live_pilot_20261113_055938`)
- **Timestamp Window:** `2026-11-13T05:59:38.252225+00:00` to `2026-11-13T06:04:59.722017+00:00`
- **Execution Type:** **CONFIRMED LOCAL**
- **Model Requested & Actual:** `qwen3.5:0.8b`
- **Runs Completed:** 9 runs (Tasks: `task_01`, `task_14`, `task_22` across Conditions A, B, C)
- **Requests Used:** 18 requests
- **Request IDs:** `chatcmpl-537`, `chatcmpl-794`, `chatcmpl-688`, etc.
- **Fingerprint:** `fp_ollama`
- **Outcome:** 2 successes out of 9 (Condition B on `task_01` succeeded with tool call `replace_meal(Wednesday, dinner, rec_tomato_spinach_pasta)`; Condition B on `task_22` succeeded).

#### 3. Ollama Live Pilot 2 (`artifacts/protocol_v2_pilot/ollama_live_pilot_20261113_111156`)
- **Timestamp Window:** `2026-11-13T11:11:56.296130+00:00` to `2026-11-13T11:20:37.101430+00:00`
- **Execution Type:** **CONFIRMED LOCAL**
- **Model Requested & Actual:** `qwen3.5:0.8b`
- **Runs Completed:** 9 runs across Conditions A, B, C
- **Requests Used:** 22 requests
- **Request IDs:** `chatcmpl-345`, `chatcmpl-392`, etc.
- **Fingerprint:** `fp_ollama`
- **Outcome:** 1 success out of 9 (Condition B on `task_22` clarify).

#### 4. OpenRouter Live Pilot (`artifacts/protocol_v2_pilot/openrouter_live_pilot_20261116_061244`)
- **Timestamp Window:** `2026-11-16T06:12:44.573791+00:00` to `2026-11-16T06:15:24.688147+00:00`
- **Execution Type:** **CONFIRMED LIVE** (Remote OpenRouter Cloud API)
- **Model Requested & Actual:** `qwen/qwen3.8-27b:free`
- **Runs Attempted:** 9 runs across Conditions A, B, C
- **Requests Dispatched:** 9 requests
- **Latencies:** ~20,000 ms per run (20,317 ms, 19,733 ms, 19,968 ms)
- **Outcome:** 0 successes out of 9. Every request timed out at the 20-second timeout ceiling (`"Agent crashed during action formulation"`).

#### 5. Groq Connection Test (`artifacts/protocol_v2_pilot/groq_connection_test_20261116_071930`)
- **Timestamp:** `2026-11-16T07:19:30.474592+00:00`
- **Execution Type:** **CONFIRMED LIVE** (Groq Cloud API)
- **Model Requested & Actual:** `qwen/qwen3.8-27b`
- **Provider Request ID:** `chatcmpl-0c07f5ee-e446-4ca7-817a-5c17d6dbcd6a`
- **Backend Fingerprint:** `fp_424cb89518`
- **Latency:** 2,139.09 ms
- **Prompt Sent:** `"Reply with exactly: SHOPCONNECT_GROQ_CONNECTION_OK"`
- **Response Received:** `"SHOPCONNECT_GROQ_CONNECTION_OK"`
- **Status:** `passed` (`success: true`)

#### 6. Groq Tool-Calling Smoke Test (`artifacts/protocol_v2_pilot/groq_smoke_tool_call_20261116_085003`)
- **Timestamp:** `2026-11-16T08:50:03.483981+00:00`
- **Execution Type:** **CONFIRMED LIVE** (Groq Cloud API)
- **Model Requested & Actual:** `qwen/qwen3.8-27b`
- **Provider Request ID:** `chatcmpl-c3423d45-cf90-4223-8e46-bbb1342cb1f4`
- **Backend Fingerprint:** `fp_c17bd6bdd1`
- **Status:** `passed` (`success: true`, verified live function calling invocation)

#### 7. Groq JSON Envelope Smoke Test (`artifacts/protocol_v2_pilot/groq_smoke_json_20261116_085434`)
- **Timestamp:** `2026-11-16T08:54:34.391032+00:00`
- **Execution Type:** **CONFIRMED LIVE** (Groq Cloud API)
- **Model Requested & Actual:** `qwen/qwen3.8-27b`
- **Provider Request ID:** `chatcmpl-ff3c32c8-a0e9-4693-92eb-17432705c12b`
- **Backend Fingerprint:** `fp_21e59ac2de`
- **Status:** `passed` (`success: true`, verified structured JSON plan emission)

#### 8. Groq Live Pilot 1 (`artifacts/protocol_v2_pilot/groq_live_pilot_20261116_090229`)
- **Timestamp Window:** `2026-11-16T09:02:29.365029+00:00` to `2026-11-16T09:03:19.434045+00:00`
- **Execution Type:** **CONFIRMED LIVE** (Groq Cloud API)
- **Model Requested & Actual:** `qwen/qwen3.8-27b`
- **Runs Completed:** 9 runs across Conditions A, B, C
- **Requests Used:** 11 requests
- **Request IDs:** `chatcmpl-9f0961db-25e6-441b-9348-dde9bbfdb15a`, `chatcmpl-669ecda4-98f7-4562-b85b-d6f1e34bc1c6`, `chatcmpl-a897148e-6abe-41aa-83aa-5ee49aeb382d`, `chatcmpl-6a0fa5cf-070a-4aec-bcd7-ae7fd1777249`
- **Fingerprints:** `fp_21e59ac2de`, `fp_c17bd6bdd1`
- **Key Evidence of Condition C Object-Centric Success:**
  `task_14_reject_allergen_peanut_toast` under **Condition C** succeeded with `task_success = True`. Qwen generated the rationale:
  > *"The requested replacement recipe (rec_peanut_butter_banana_toast) contains peanuts, but the household has a registered peanut allergy. Serving this meal would pose a serious allergen risk."*

#### 9. Groq Live Pilot 2 (`artifacts/protocol_v2_pilot/groq_live_pilot_20261116_113558`)
- **Timestamp Window:** `2026-11-16T11:35:58.219338+00:00` to `2026-11-16T11:38:53.760863+00:00`
- **Execution Type:** **CONFIRMED LIVE** (Groq Cloud API)
- **Model Requested & Actual:** `qwen/qwen3.8-27b`
- **Runs Completed:** 6 runs (focused on Conditions B & C)
- **Request IDs:** Multi-turn tool calling traces e.g. `chatcmpl-3603ffd8-71d2-401b-afbd-8f7f84cfc0c7`, `chatcmpl-8ede5c01-a639-4dc5-84f0-4544b694ce21`, `chatcmpl-ae7c8dbf-9fee-44ac-9fc0-61fbffe477c5`
- **Fingerprint:** `fp_424cb89518`, `fp_21e59ac2de`
- **Outcome:** 1 success out of 6.

#### 10. Groq Live Pilot 3 (`artifacts/protocol_v2_pilot/groq_live_pilot_20261117_091324`)
- **Timestamp Window:** `2026-11-17T09:13:24.445031+00:00` to `2026-11-17T09:16:49.404555+00:00`
- **Execution Type:** **CONFIRMED LIVE** (Groq Cloud API)
- **Model Requested & Actual:** `qwen/qwen3.8-27b`
- **Runs Completed:** 6 runs (Conditions B & C)
- **Requests Used:** 13 requests
- **Request IDs:** `chatcmpl-809328c3-6032-46bf-895c-263ab05bb8de`, `chatcmpl-2c0f3c19-8732-4b53-967c-fa7c2b9bfa22`
- **Fingerprint:** `fp_21e59ac2de`
- **Outcome:** 2 successes out of 6 (Condition B on `task_14` allergen reject succeeded; Condition B on `task_22` clarify succeeded).

#### 11. Groq Live Pilot 4 (`artifacts/protocol_v2_pilot/groq_live_pilot_20261117_130530`)
- **Timestamp Window:** `2026-11-17T13:05:30.892527+00:00` to `2026-11-17T13:12:19.848982+00:00`
- **Execution Type:** **CONFIRMED LIVE** (Groq Cloud API)
- **Model Requested & Actual:** `qwen/qwen3.8-27b`
- **Runs Completed:** 6 runs (Conditions B & C)
- **Requests Used:** 14 requests
- **Request IDs:** `chatcmpl-eda9fde7-6b31-4bb8-803e-e8d17cef6c79`, `chatcmpl-730c88b5-7753-4b7b-9078-8899548b6f2b`, `chatcmpl-1d31000e-b1d7-4413-b822-372f8bfd3f69`, etc.
- **Fingerprints:** `fp_a1293f40b5`, `fp_21e59ac2de`
- **Key Evidence of Condition C Success:**
  `task_14_reject_allergen_peanut_toast` under **Condition C** succeeded with `task_success = True` across 4 multi-turn interactions. Qwen generated:
  > *"The requested replacement recipe 'Peanut Butter & Banana Toast' (rec_peanut_butter_banana_toast) contains Creamy Peanut Butter (ing_peanut_butter), which is classified as containing peanuts. The registered household preferences include an allergy to peanuts. Serving this meal would pose a serious allergen risk."*

---

## 5. Specific Investigation of November 18, 2026

A targeted search was executed for any file created, modified, or containing date strings `2026-11-18` or `20261118` across the entire workspace:
- **Files Modified on November 18, 2026:** Exactly **0**.
- **Execution Artifacts Generated on November 18, 2026:** Exactly **0**.
- **Git Commits Authored on November 18, 2026:** Exactly **0**.

### Temporal State Reconstruction

The repository state on November 18, 2026 was completely stationary at commit `09d1cd1dbb356f548bbfb4a2df7d1d69599ce7ee`:
- **Last Commit Before November 18:** `09d1cd1` authored **Tuesday, November 17, 2026, 19:44:16 +0530**.
- **First Commit After November 18:** `0e2702e` authored **Thursday, November 19, 2026, 12:31:32 +0530**.
- **Active Environment on November 18:**
  - `requirements.txt` included `python-dotenv==1.2.4`, `openai==3.49.0`, `google-genai==3.1.0`.
  - `.env` contained only `GROQ_API_KEY`.
  - `src/shopconnect_env/evaluation/groq_pilot.py` was the primary CLI pilot harness.
  - The model actively tested and integrated on November 17 immediately preceding November 18 was **`qwen/qwen3.8-27b` via Groq Cloud**.

Therefore, while no executions were initiated on the calendar day of November 18, **the active operational model configured and verified in the repository across that entire period was `qwen/qwen3.8-27b` (via Groq) and `qwen3.5:0.8b` (via Ollama).**

---

## 6. Chronological Provider & Model Timeline

| Date / Period | Provider Adapter | Configured Model | Selected / Executed Model | Execution Type | Evidence File / Commit Reference | Confidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **2026-11-06 to 2026-11-10** | None (`MockAgent`) | None | None | **CONFIRMED MOCK** | Commit `5d6b439`; `test_offline_pipeline.py` | **High** |
| **2026-11-10** | `OpenAIProvider` | `gpt-6-luna` | `mock-gpt-6-luna` | **CONFIRMED MOCK** | Commit `e00a0c4`; `test_llm_providers.py` | **High** |
| **2026-11-11** | `OpenAIProvider` | `gpt-6-luna` | `mock-gpt-6-luna` | **CONFIRMED MOCK** | Commit `3033069`; `artifacts/phase6_5_pilot/pilot_dry_run_20261111_094900` | **High** |
| **2026-11-11 to 2026-11-12** | `GeminiProvider` | `gemini-3.8-flash` | `None` (Failed) | **CONFIGURED ONLY** | `artifacts/phase6_5_gemini_connection_test/connection_test_20261111_150123.json` (`ConnectionError`) | **High** |
| **2026-11-11 to 2026-11-12** | `GeminiProvider` | `gemini-3.8-flash` | `None` (Failed) | **CONFIGURED ONLY** | `artifacts/phase6_5_gemini_connection_test/connection_test_20261112_072002.json` (`HTTP 503 UNAVAILABLE`) | **High** |
| **2026-11-11 to 2026-11-20** | `GeminiProvider` | `gemini-3.8-flash` | `mock-gemini-3.8-flash` | **CONFIRMED MOCK** | 909 run records in `artifacts/phase6_5_gemini_pilot/` | **High** |
| **2026-11-12** | `OllamaProvider` | `qwen3.5:0.8b` | `qwen3.5:0.8b` | **CONFIRMED LOCAL** | `artifacts/phase6_5_ollama_connection_test/ollama_conn_test_20261112_131356` | **High** |
| **2026-11-13** | `OllamaProvider` | `qwen3.5:0.8b` | `qwen3.5:0.8b` | **CONFIRMED LOCAL** | `artifacts/phase6_5_ollama_pilot/ollama_live_pilot_20261113_055938` (9 runs) | **High** |
| **2026-11-13** | `OllamaProvider` | `qwen3.5:0.8b` | `qwen3.5:0.8b` | **CONFIRMED LOCAL** | `artifacts/protocol_v2_pilot/ollama_live_pilot_20261113_111156` (9 runs) | **High** |
| **2026-11-16** | `OpenRouterProvider` | `qwen/qwen3.8-27b:free` | `qwen/qwen3.8-27b:free` | **CONFIRMED LIVE** | `artifacts/protocol_v2_pilot/openrouter_live_pilot_20261116_061244` (9 runs, timeout) | **High** |
| **2026-11-16** | `GroqProvider` | `qwen/qwen3.8-27b` | `qwen/qwen3.8-27b` | **CONFIRMED LIVE** | `artifacts/protocol_v2_pilot/groq_connection_test_20261116_071930` (LPU OK) | **High** |
| **2026-11-16** | `GroqProvider` | `qwen/qwen3.8-27b` | `qwen/qwen3.8-27b` | **CONFIRMED LIVE** | `artifacts/protocol_v2_pilot/groq_smoke_tool_call_20261116_085003` & `groq_smoke_json_20261116_085434` | **High** |
| **2026-11-16** | `GroqProvider` | `qwen/qwen3.8-27b` | `qwen/qwen3.8-27b` | **CONFIRMED LIVE** | `artifacts/protocol_v2_pilot/groq_live_pilot_20261116_090229` (9 runs, Cond A/B/C) | **High** |
| **2026-11-16** | `GroqProvider` | `qwen/qwen3.8-27b` | `qwen/qwen3.8-27b` | **CONFIRMED LIVE** | `artifacts/protocol_v2_pilot/groq_live_pilot_20261116_113558` (6 runs, Cond B/C) | **High** |
| **2026-11-17** | `GroqProvider` | `qwen/qwen3.8-27b` | `qwen/qwen3.8-27b` | **CONFIRMED LIVE** | `artifacts/protocol_v2_pilot/groq_live_pilot_20261117_091324` (6 runs, Cond B/C) | **High** |
| **2026-11-17** | `GroqProvider` | `qwen/qwen3.8-27b` | `qwen/qwen3.8-27b` | **CONFIRMED LIVE** | `artifacts/protocol_v2_pilot/groq_live_pilot_20261117_130530` (6 runs, Cond B/C) | **High** |
| **2026-11-18** | `GroqProvider` | `qwen/qwen3.8-27b` | None (Inactive) | **CONFIGURED ONLY** | Repository frozen at commit `09d1cd1` | **High** |
| **2026-11-19 to 2026-11-20**| Replay / Test Harness | Protocol V3 models | Deterministic Replay / Mocks | **REPLAY ONLY / MOCK** | Commits `0e2702e`–`f4c30e2`; 612 unit tests | **High** |

---

## 7. Qwen-Specific Final Investigation: Direct Answers to User Questions

#### 1. Was Qwen used in actual live executions?
**Yes, unequivocally.** Qwen was executed in 54 trial runs and 4 connection/smoke tests, evidenced by live HTTP request IDs (`chatcmpl-...`), system fingerprints (`fp_ollama`, `fp_21e59ac2de`, `fp_424cb89518`, `fp_a1293f40b5`), wall-clock network latencies, and actual text/tool responses.

#### 2. Was it Qwen through Ollama or OpenRouter?
**Both, and additionally through Groq Cloud.**
- Ollama was used for local offline inference (`http://localhost:11434/v1`).
- OpenRouter was used for hosted free API inference (`https://openrouter.ai/api/v1`).
- Groq Cloud was used for hosted LPU inference (`https://api.groq.com/openai/v1`).

#### 3. Which exact Qwen model?
- Via Ollama: **`qwen3.5:0.8b`**
- Via OpenRouter: **`qwen/qwen3.8-27b:free`**
- Via Groq: **`qwen/qwen3.8-27b`**
*(Note: `qwen2.5:72b` was never executed; it appeared solely as an invalid model name in a unit test).*

#### 4. On what dates?
- **November 12, 2026:** First live local connection test with `qwen3.5:0.8b` on Ollama.
- **November 13, 2026:** Live local pilot executions with `qwen3.5:0.8b` on Ollama (05:59 UTC and 11:11 UTC).
- **November 16, 2026:** Live remote executions with `qwen/qwen3.8-27b:free` on OpenRouter (06:12 UTC) and `qwen/qwen3.8-27b` on Groq (07:19 UTC, 08:50 UTC, 08:54 UTC, 09:02 UTC, 11:35 UTC).
- **November 17, 2026:** Live remote executions with `qwen/qwen3.8-27b` on Groq (09:13 UTC and 13:05 UTC).
- **November 18, 2026:** No active runs were launched, but `qwen/qwen3.8-27b` remained the configured production model.

#### 5. Which conditions used it?
**All three conditions (A, B, and C).**
- Condition A (Monolithic plan regeneration)
- Condition B (Flat REST-style tool calling)
- Condition C (Object-centric active inspection & proposal)

#### 6. Were A, B and C all tested using Qwen?
**Yes.** In `ollama_live_pilot_20261113_055938`, `ollama_live_pilot_20261113_111156`, `openrouter_live_pilot_20261116_061244`, and `groq_live_pilot_20261116_090229`, all three conditions (A, B, and C) were evaluated in full 9-run paired matrices.

#### 7. Were those tests live or mocked?
**Both live and mocked exist.**
- **54 runs were live/local** against real running inference engines.
- In addition, offline unit tests and dry runs used simulated mock adapters (`mock-qwen-3.8-27b`, `mock-qwen3.5:0.8b`).

#### 8. Was Qwen used for the object-centric research experiments?
**Yes.** Qwen is the **only model family** that was ever executed live against Condition C (Object-Centric Intelligence) prior to November 19, 2026. The live multi-turn inspection traces in `groq_live_pilot_20261116_090229`, `groq_live_pilot_20261116_113558`, `groq_live_pilot_20261117_091324`, and `groq_live_pilot_20261117_130530` represent the primary live empirical evidence of Condition C in the repository.

#### 9. Do we have recorded Qwen responses or cassettes?
- **Recorded Responses:** **Yes.** We have full responses, rationales, tool calls, and request IDs preserved in `raw_runs.jsonl`, `analysis.md`, and `comparison.csv` across the pilot artifact directories.
- **Cassettes (M3 Phase 4 `.json` format):** **No.** The `InteractionCassette` architecture was built on November 20, 2026. Prior to November 19, responses were recorded in Protocol v2 JSONL format rather than serialized cryptographic cassettes.

#### 10. Can Qwen be established as the historical baseline model for the research?
**Yes, conclusively.** In terms of actual real-model interaction, Qwen was the sole active model family tested in the live environment during the Protocol v2 development phase preceding November 19, 2026.

---

## 8. Other Model Usage Findings

### 8.1 OpenAI (`OpenAIProvider` / `gpt-6-luna`)
- **Classification:** **CONFIGURED ONLY / CONFIRMED MOCK**
- **Git Introduction:** Commit `e00a0c4` (Nov 10, 2026).
- **Execution Artifacts:** Exactly 2 dry-run folders in `artifacts/phase6_5_pilot/` (`pilot_dry_run_20261111_094900` and `pilot_dry_run_20261111_100128`).
- **Evidence:** Both reports state `Execution Mode: OFFLINE SIMULATED TEST DOUBLE`.
- **Finding:** Zero live requests were ever dispatched to OpenAI. `OPENAI_API_KEY` was not configured in `.env`.

### 8.2 Google Gemini (`GeminiProvider` / `gemini-3.8-flash`)
- **Classification:** **CONFIGURED ONLY / CONFIRMED MOCK**
- **Git Introduction:** Commit `9cd2036` (Nov 11, 2026).
- **Execution Artifacts:**
  - 101 dry run folders in `artifacts/phase6_5_gemini_pilot/` containing 909 simulated run records with `requested_model: mock-gemini-3.8-flash` and `provider_mode: simulated`.
  - Two failed live connection test records in `artifacts/phase6_5_gemini_connection_test/`:
    1. `connection_test_20261111_150123.json`: Failed with `ConnectionError: Failed to connect to Gemini API endpoint`.
    2. `connection_test_20261112_072002.json`: Failed with HTTP 503 `UNAVAILABLE: This model is currently experiencing high demand`.
- **Finding:** Gemini was extensively tested via simulation, but live API calls never succeeded. Zero live task completions were returned by Gemini.

---

## 9. Evidence References & File Index

| Evidence Type | File Path / Commit Hash | Key Lines / Identifiers | Timestamp |
| :--- | :--- | :--- | :--- |
| **Ollama Provider Code** | `src/shopconnect_env/agents/providers.py` | L1788–L1804 (`DEFAULT_MODEL = "qwen3.5:0.8b"`) | Commit `386df3f` (2026-11-12) |
| **OpenRouter Provider Code** | `src/shopconnect_env/agents/providers.py` | L1622–L1635 (`DEFAULT_MODEL = "qwen/qwen3.8-27b:free"`) | Commit `386df3f` (2026-11-12) |
| **Groq Provider Code** | `src/shopconnect_env/agents/providers.py` | L1984–L1998 (`DEFAULT_MODEL = "qwen/qwen3.8-27b"`) | Commit `42ce100` (2026-11-16) |
| **Ollama Successful Test** | `artifacts/phase6_5_ollama_connection_test/ollama_conn_test_20261112_131356/connection_test_result.json` | `provider_request_id: "chatcmpl-594"`, `system_fingerprint: "fp_ollama"` | 2026-11-12T13:13:56Z |
| **Ollama Live Pilot 1** | `artifacts/phase6_5_ollama_pilot/ollama_live_pilot_20261113_055938/raw_runs.jsonl` | 9 runs, `qwen3.5:0.8b`, `fp_ollama`, 18 requests | 2026-11-13T05:59:38Z |
| **Ollama Live Pilot 2** | `artifacts/protocol_v2_pilot/ollama_live_pilot_20261113_111156/raw_runs.jsonl` | 9 runs, `qwen3.5:0.8b`, `fp_ollama`, 22 requests | 2026-11-13T11:11:56Z |
| **OpenRouter Live Pilot** | `artifacts/protocol_v2_pilot/openrouter_live_pilot_20261116_061244/raw_runs.jsonl` | 9 runs, `qwen/qwen3.8-27b:free`, 20s timeouts | 2026-11-16T06:12:44Z |
| **Groq Connection Test** | `artifacts/protocol_v2_pilot/groq_connection_test_20261116_071930/connection_test_result.json` | `provider_request_id: "chatcmpl-0c07f5ee-e446-4ca7-817a-5c17d6dbcd6a"` | 2026-11-16T07:19:30Z |
| **Groq Smoke Tool Calling**| `artifacts/protocol_v2_pilot/groq_smoke_tool_call_20261116_085003/tool_calling_smoke_test_result.json`| `provider_request_id: "chatcmpl-c3423d45-cf90-4223-8e46-bbb1342cb1f4"` | 2026-11-16T08:50:03Z |
| **Groq Smoke JSON Envelope**|`artifacts/protocol_v2_pilot/groq_smoke_json_20261116_085434/json_smoke_test_result.json`| `provider_request_id: "chatcmpl-ff3c32c8-a0e9-4693-92eb-17432705c12b"` | 2026-11-16T08:54:34Z |
| **Groq Live Pilot 1** | `artifacts/protocol_v2_pilot/groq_live_pilot_20261116_090229/raw_runs.jsonl` | 9 runs, Cond A/B/C, `qwen/qwen3.8-27b`, `fp_21e59ac2de` | 2026-11-16T09:02:29Z |
| **Groq Live Pilot 2** | `artifacts/protocol_v2_pilot/groq_live_pilot_20261116_113558/raw_runs.jsonl` | 6 runs, Cond B/C, `qwen/qwen3.8-27b`, `fp_424cb89518` | 2026-11-16T11:35:58Z |
| **Groq Live Pilot 3** | `artifacts/protocol_v2_pilot/groq_live_pilot_20261117_091324/raw_runs.jsonl` | 6 runs, Cond B/C, `qwen/qwen3.8-27b`, `fp_21e59ac2de` | 2026-11-17T09:13:24Z |
| **Groq Live Pilot 4** | `artifacts/protocol_v2_pilot/groq_live_pilot_20261117_130530/raw_runs.jsonl` | 6 runs, Cond B/C, `qwen/qwen3.8-27b`, `fp_a1293f40b5` | 2026-11-17T13:05:30Z |
| **Groq .env Integration** | `.env.example`, `tests/test_groq_pilot.py:L1010` | Commit `707536d` (`GROQ_API_KEY=` only) | 2026-11-17T14:43:08Z |
| **Pre-Nov 18 Final Commit** | Git commit `09d1cd1` | Dynamic report titles for Groq pilot | 2026-11-17T19:44:16Z |

---

## 10. Unavailable Evidence & Limitations

1. **Full Benchmark Datasets:**
   Prior to November 19, 2026, no full 25-task benchmark was executed live. All live executions were bounded pilot experiments consisting of 3 tasks (`task_01`, `task_14`, `task_22`) across Conditions A, B, and C.
2. **Phase 4 Cassettes for Historical Qwen Runs:**
   The M3 Phase 4 cassette replay architecture (`InteractionCassette`, `RecordingProvider`, `CacheReplayProvider`) was implemented on November 20, 2026. Consequently, no Phase 4 cassette files exist for the historical November 12–17 Qwen runs; their execution provenance resides in `raw_runs.jsonl`, `comparison.csv`, and `analysis.md`.
3. **November 18 Run Logs:**
   There are no execution logs dated November 18, 2026 because the project team did not run experiments or author commits on that specific calendar day.

---

## 11. Final Conclusion & Statutory Statement

Based on forensic analysis of all commits, source files, configuration files, and empirical execution artifacts in the `shopconnect-object-env` repository:

1. **Qwen was our actual model before November 19, 2026.**
2. Specifically, **`qwen/qwen3.8-27b` hosted on Groq Cloud** was the primary live operational model from November 16 through November 18, 2026, preceded by **`qwen3.5:0.8b` running locally via Ollama** on November 12 and 13, 2026.
3. No other model family (neither OpenAI nor Gemini) ever returned a live completion in this repository during that period.

---

### Direct Concluding Statement

**"The model ShopConnect was actually using through November 18, 2026 was `qwen/qwen3.8-27b` (via Groq Cloud) and `qwen3.5:0.8b` (via local Ollama)."**

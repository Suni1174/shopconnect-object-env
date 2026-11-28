# G4.10.1.8 — Test Suite Inventory and Categorization

## 1. Environment & Framework Specification

- **Python Runtime:** Python 3.14.7 (AMD64, MSC v.1944 64-bit)
- **Virtual Environment Path:** `C:\Users\deepu\OneDrive\Desktop\shopconnect-object-env\.venv`
- **Test Runner Framework:** `pytest` version 9.2.0
- **Configuration File:** `pytest.ini` (`pythonpath = src .`, `testpaths = tests`, `addopts = -p no:cacheprovider`)
- **Key Installed Dependencies:**
  - `pydantic==2.14.3` (Runtime domain and validation schemas)
  - `google-genai==3.1.0` (Google GenAI Gemini SDK)
  - `openai==3.49.0` (OpenAI Python SDK)
  - `python-dotenv==1.2.4` (Environment file parser)
  - `requests==2.34.2`, `httpx==0.28.1` (HTTP client transports)

---

## 2. Test Suite Structural Summary

- **Total Test Files:** 35 modules in `tests/`
- **Total Test Cases Collected:** **727 tests**
- **Offline Executable Tests:** **727 tests (100.0%)** when external live execution flags (`--live`, `--confirm-live`) are omitted.
- **Network-Dependent Tests (Guarded):** 0 tests make unmocked external socket calls in standard execution. All pilot and provider test suites feature dual confirmation gates (`--live` and `--confirm-live` required) and mock provider layers, executing deterministically offline by default.

---

## 3. Detailed Module-by-Module Inventory

The 35 test modules are organized into six functional architectural groups:

### Group 1: Core Domain, Schemas & Policy Engine (6 Modules, 83 Tests)
Verifies underlying meal plan data structures, action broker execution semantics, validation schemas, and policy invariant enforcement.

| Module Path | Test Count | Scope & Verification Purpose | Execution Mode |
| :--- | :---: | :--- | :--- |
| `tests/test_domain_models.py` | 9 | Pydantic domain models: `MealPlan`, `GroceryBasket`, `MealSlot`, immutability and deep-copy semantics. | Offline (Unit) |
| `tests/test_validation_schemas.py` | 13 | Validation schemas: `ReplaceMealProposal`, `ChangeServingsProposal`, JSON schema rejection, strict typing. | Offline (Unit) |
| `tests/test_operations.py` | 11 | Transactional state operations: meal replacement, serving adjustment, catalog dependency propagation. | Offline (Unit) |
| `tests/test_action_broker.py` | 16 | Action Broker: proposal staging, validation, atomic commit, rollback on failure, postcondition verification. | Offline (Unit) |
| `tests/test_policy_engine.py` | 14 | Hard policy engine constraints: allergen checks, dietary requirements, caloric/macro bounds, fail-closed enforcement. | Offline (Unit) |
| `tests/test_m1_contracts.py` | 20 | Milestone 1 core interface contracts: contract enforcement, error typing, and state immutability. | Offline (Unit) |

### Group 2: Agent Implementations & Context Architecture (5 Modules, 118 Tests)
Verifies the prompt generation, tool context builders, and interaction turn execution for Conditions A, B, and C.

| Module Path | Test Count | Scope & Verification Purpose | Execution Mode |
| :--- | :---: | :--- | :--- |
| `tests/test_condition_agents.py` | 29 | Condition A full-state generation, Condition B reactive tool calls, and Condition C object inspection loop. | Offline (Unit) |
| `tests/test_condition_b_agent.py` | 20 | Condition B dedicated tool dispatch: function call parsing, `clarify_intent`, tool error propagation. | Offline (Unit) |
| `tests/test_context_builders.py` | 27 | Progressive disclosure contexts: object context filtering, token budget management, snapshot isolation. | Offline (Unit) |
| `tests/test_interaction_budget.py` | 23 | Interaction budgets: request limits, tool turn ceilings, query budget enforcement, graceful exhaustion. | Offline (Unit) |
| `tests/test_parallel_read_tools.py` | 22 | Protocol V3.1 parallel read batching: grouped read queries, deduplication, batch size tracking, snapshot pinning. | Offline (Unit) |

### Group 3: Evaluation, Tasks & Repetition Runner (5 Modules, 99 Tests)
Verifies task scenario definitions, evaluator scoring logic, repetition scheduling, and simulation determinism.

| Module Path | Test Count | Scope & Verification Purpose | Execution Mode |
| :--- | :---: | :--- | :--- |
| `tests/test_evaluation_runner.py` | 30 | Task execution runner: paired-block execution, retry policy, error classification, evaluation metrics. | Offline (Unit/Mock) |
| `tests/test_evaluation_tasks.py` | 16 | Task catalog: canonical task specifications, goal predicates, expected outcomes (COMMIT, REJECT, CLARIFY). | Offline (Unit) |
| `tests/test_repetition_runner.py` | 12 | Multi-seed repetition scheduler: paired-block scheduling, seed propagation, missing observation accounting. | Offline (Unit) |
| `tests/test_pilot_runner.py` | 15 | Pilot characterization runner: dry-run modes, checkpoint persistence, error isolation. | Offline (Unit/Mock) |
| `tests/test_simulation_reproducibility.py` | 26 | Cryptographic state hashing: SHA-256 plan/basket content hashing, deterministic JSON serialization, hash sensitivity. | Offline (Unit) |

### Group 4: Telemetry, Tracing & Cache Replay (5 Modules, 84 Tests)
Verifies cassette recording, offline zero-network cache replay, runtime telemetry classification, and observatory analytics.

| Module Path | Test Count | Scope & Verification Purpose | Execution Mode |
| :--- | :---: | :--- | :--- |
| `tests/test_cache_replay.py` | 24 | `CacheReplayProvider`: zero-network cassette replay, exact prompt/turn matching, cassette tampering detection. | Offline (Unit/Mock) |
| `tests/test_dialogue_tracing.py` | 21 | Full-turn dialogue tracing: message sequence logging, token accounting, latency recording, tool output capture. | Offline (Unit) |
| `tests/test_telemetry_hardening.py` | 7 | Hardened runtime telemetry: authoritative tool classification via capability registry, batch accounting. | Offline (Unit) |
| `tests/test_offline_pipeline.py` | 19 | Offline processing pipeline: cassette loading, dataset normalization, paired block collation. | Offline (Unit) |
| `tests/test_observatory.py` | 13 | Observatory analytics: data loaders, web visualization endpoints, metric aggregation, chart serialization. | Offline (Unit) |

### Group 5: Protocol Specifications & Version Matrices (3 Modules, 69 Tests)
Verifies protocol versioning rules, legacy compatibility barriers, and rate-limit/error categorization.

| Module Path | Test Count | Scope & Verification Purpose | Execution Mode |
| :--- | :---: | :--- | :--- |
| `tests/test_protocol_v2.py` | 41 | Protocol V2 baseline contracts: legacy schemas, backward compatibility, and feature barriers. | Offline (Unit) |
| `tests/test_protocol_version_matrix.py` | 19 | Cross-protocol version isolation: Protocol V3 vs V3.1 barriers, frozen schema enforcement, isolation tests. | Offline (Unit) |
| `tests/test_rate_limit_and_failure_classification.py` | 11 | Error classifier: HTTP 429 rate limit vs HTTP 503 provider failure vs model refusal vs syntax error. | Offline (Unit) |

### Group 6: Provider Implementations & Guarded Pilot Suites (11 Modules, 274 Tests)
Verifies provider client wrappers, request guardrails, safety refusal gates, and mock dry-run executions.

| Module Path | Test Count | Scope & Verification Purpose | Execution Mode |
| :--- | :---: | :--- | :--- |
| `tests/test_llm_providers.py` | 17 | Abstract provider protocol (`LLMProvider`), factory instantiation, exception hierarchy, credential scrubbing. | Offline (Unit) |
| `tests/test_gemini_guardrails.py` | 31 | Gemini request guardrails: ceiling enforcement, request tracking, rate limiting with mock clock, refusal safety. | Offline (Unit/Mock) |
| `tests/test_gemini_provider.py` | 26 | `GeminiProvider`: Google GenAI SDK mapping, manual tool dispatch, response schema extraction, error wrapping. | Offline (Unit/Mock) |
| `tests/test_gemini_pilot_preparation.py` | 15 | Gemini pilot preflight: catalog checks, pricing constants, offline mock validation, seed verification. | Offline (Unit/Mock) |
| `tests/test_gemini_pilot.py` | 34 | Gemini pilot suite: dual confirmation safety gate (`--live` & `--confirm-live`), dry-run execution, secret scrubbing. | Offline (Unit/Mock) |
| `tests/test_groq_provider.py` | 11 | Groq provider wrapper: message formatting, tool definitions, response parsing, error translation. | Offline (Unit/Mock) |
| `tests/test_groq_pilot.py` | 66 | Groq pilot suite: dual confirmation safety gates, sequential rate limiting with mock sleeper, request ceilings. | Offline (Unit/Mock) |
| `tests/test_ollama_provider.py` | 18 | Ollama local provider: prompt assembly, stream handling, timeout configuration, mock HTTP client. | Offline (Unit/Mock) |
| `tests/test_ollama_pilot.py` | 17 | Ollama pilot suite: connection testing gates, dry-run execution, model identifier validation. | Offline (Unit/Mock) |
| `tests/test_openrouter_provider.py` | 15 | OpenRouter provider wrapper: client routing, fallback headers, response validation. | Offline (Unit/Mock) |
| `tests/test_openrouter_pilot.py` | 18 | OpenRouter pilot suite: confirmation safety gates, mock execution, secret safety checks. | Offline (Unit/Mock) |

---

## 4. Execution Summary

- **Total Collected:** 727 tests
- **Total Executed Offline:** 727 tests
- **Total Passed:** **727 (100.0%)**
- **Total Failed:** **0 (0.0%)**
- **Total Skipped:** **0 (0.0%)**
- **Total Errored:** **0 (0.0%)**
- **Total Runtime:** ~34.4 seconds across all groups
- **External Network Sockets:** 0 opened (verified via sandbox network isolation)

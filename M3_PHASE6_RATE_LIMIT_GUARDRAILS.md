# M3.6.4 — GROQ RATE-LIMIT-AWARE EXECUTION & FAILURE CLASSIFICATION

**Date:** November 21, 2026  
**Environment:** `shopconnect-object-env`  
**Target Baseline:** `qwen/qwen3.8-27b` via Groq Cloud (`GroqProvider`)  
**Status:** All Engineering Corrective Actions (CA-01 through CA-06) Implemented & Verified  

---

## 1. Executive Summary

Following the M3.6.2 pilot execution and M3.6.3 failure diagnosis, six engineering corrective actions (CA-01 through CA-06) have been implemented and verified. These corrections address all three distinct failure classes exposed during pilot recording:
1. **HTTP 413 (Structural input-token quota incompatibility):** Differentiated from transient errors, with an immediate fail-fast gate in the paired repetition runner preventing futile block retries.
2. **HTTP 429 (Transient rate-limit exhaustion):** Equipped with header-based adaptive backoff (`retry-after`, `x-ratelimit-reset-tokens`) and conservative fallback, preserving Protocol V3 Section 6.5 whole-block retry integrity.
3. **HTTP 400 (Model tool-call validation failure):** Disentangled from provider/infrastructure faults and classified as model execution failures (`infra_success = True`, `task_success = False`), preserving raw error diagnostics without argument fabrication.
4. **Generation Parameter Control:** Pinned generation temperature ($T=0.0$) in `GroqProvider` in compliance with Protocol V3 and ensured generation parameters are recorded in cassette metadata.
5. **Quota Preflight:** Introduced `QuotaPreflightChecker` to validate that verified account limits can support task demands before initiating live inference.
6. **Regression Verification:** Full test suite expanded from 612 to **622 passing tests** (0 failed).

---

## 2. Corrective Action Implementation Details

### CA-01 — Structural Failure Detection (HTTP 413)

#### The Problem
In the initial pilot, when Condition A received HTTP 413 (`Request too large ... on input tokens per minute (ITPM): Limit 7000, Requested 12169`), the runner treated it as a transient infrastructure failure. It triggered `max_block_reruns=2`, repeatedly resending the identical 12,169-token payload in Attempt 1 and Attempt 2, wasting API calls and exhausting the token bucket.

#### Implementation Changes
1. **Typed Structural Error:**
   Introduced `StructuralQuotaExceededError(ProviderError)` in `src/shopconnect_env/agents/providers.py`.
   - Stores `status_code=413`, `requested_tokens`, `limit_tokens`, and `is_structural=True`.
   - `GroqProvider._handle_api_exception()` parses HTTP 413 and token limits directly from Groq's error payload.
2. **Runner Classification:**
   In `src/shopconnect_env/evaluation/runner.py`, `eval_dict` identifies structural failures and populates `rec.is_structural_failure = True`.
3. **Fail-Fast in Paired Repetition Runner:**
   In `src/shopconnect_env/evaluation/repetition_runner.py` (`run_paired_block`):
   ```python
   has_structural = any(getattr(r, "is_structural_failure", False) for r in attempt_records.values())
   if has_structural:
       result.has_structural_failure = True
       result.failure_reason = "structural_quota_incompatibility"
       result.is_complete = False
       break  # Fail-fast: do not retry deterministic payload mismatches
   ```
   - Attempt 0 error evidence is fully preserved.
   - The paired block is marked incomplete (`is_complete = False`).
   - Retries for structural failures require explicit quota upgrade authorization.

---

### CA-02 — Adaptive 429 Handling & Response Headers

#### The Problem
In Attempt 0, Condition C encountered HTTP 429 after 7,033 tokens were processed. The runner applied an uncoordinated 5.0-second delay. Because Groq's ITPM operates on a 60-second rolling window, Attempts 1 and 2 arrived with an empty token bucket and failed immediately.

#### Implementation Changes
1. **Header-Aware Exception:**
   Updated `RateLimitError(ProviderError)` in `src/shopconnect_env/agents/providers.py` to capture:
   - `retry_after_seconds: Optional[float]`
   - `reset_tokens_seconds: Optional[float]`
   - `reset_requests_seconds: Optional[float]`
   - `remaining_tokens: Optional[int]`
   - `remaining_requests: Optional[int]`
   - `headers: Dict[str, str]`
2. **Provider Delegation:**
   `RecordingProvider` delegates `retry_after_seconds`, `rate_limit_reset_tokens`, and `last_response_headers` directly from the wrapped inner provider.
3. **Adaptive Backoff in Whole-Block Retries:**
   In `src/shopconnect_env/evaluation/repetition_runner.py`:
   - If an attempt encounters a rate limit (HTTP 429) and retry attempts remain (`attempt < max_attempts - 1`):
     - The runner checks `provider.retry_after_seconds` or `provider.rate_limit_reset_tokens`.
     - If headers are absent, it applies a documented conservative backoff (`default_rate_limit_backoff_seconds = 60.0`).
     - A pluggable `pacing_fn` (defaults to `time.sleep`) enforces the backoff without exceeding `max_block_reruns`.
   - All three conditions (A, B, and C) are re-executed together in the subsequent attempt, preserving Protocol V3 Section 6.5 paired block semantics.

---

### CA-03 — HTTP 400 Tool-Call Validation

#### The Problem
In Condition B Attempt 2, Groq Cloud returned:
`Error code: 400 - tool call validation failed: parameters for tool get_recipe_details did not match schema: errors: [missing properties: 'recipe_id']`
Groq Cloud validates model-generated tool arguments server-side. Because the model omitted the mandatory `recipe_id` parameter, Groq's gateway returned HTTP 400. In earlier code, any 400 was at risk of being conflated with client infrastructure or network issues.

#### Implementation Changes
1. **ModelToolCallValidationError:**
   Defined `ModelToolCallValidationError(ProviderError)` in `src/shopconnect_env/agents/providers.py`:
   - Stores `tool_name` (e.g. `'get_recipe_details'`), `missing_properties` (e.g. `['recipe_id']`), `status_code=400`, and `is_model_failure=True`.
   - `GroqProvider._handle_api_exception()` detects schema validation errors and raises `ModelToolCallValidationError`.
2. **Decoupled Classification in Runner:**
   In `src/shopconnect_env/evaluation/runner.py`:
   - When `ModelToolCallValidationError` occurs:
     - `infra_success = True` (Infrastructure correctly delivered request and returned model validation diagnostics).
     - `task_success = False` (Model failed to emit valid tool arguments).
     - `is_model_tool_call_error = True`.
     - `actual_outcome = "ERROR"`.
   - When a generic HTTP 400 occurs (e.g. bad client parameters, invalid model endpoint):
     - `infra_success = False` (True infrastructure/client failure).
     - `is_model_tool_call_error = False`.
   - No missing arguments are fabricated or injected. The raw diagnostic is stored intact in `rec.error_detail` and dialogue traces.

---

### CA-04 — Generation Parameter Control

#### The Problem
`GroqProvider` previously omitted the `temperature` parameter from `request_kwargs`, causing Groq Cloud to use default non-zero sampling temperatures. This introduced stochastic divergence between attempts (e.g. Attempt 0 succeeded, while Attempt 2 tried an invalid tool call).

#### Implementation Changes
1. **Protocol V3 Enforcement ($T = 0.0$):**
   `docs/EXPERIMENTAL_PROTOCOL_V3.md` explicitly mandates:
   `| Generation Temperature | T = 0.0 strictly enforced across all provider calls. |`
2. **Provider Parameter Configuration:**
   - `GroqProvider.__init__` now defaults to `temperature: Optional[float] = 0.0`.
   - `GroqProvider.complete()` forwards `"temperature": effective_temperature` to Groq's `client.chat.completions.create()`.
3. **Cassette Metadata Preservation:**
   - In `RecordingProvider.__init__`, generation parameters are automatically recorded in cassette metadata:
     ```python
     gen_params = {
         "temperature": 0.0,
         "max_output_tokens": 2048,
     }
     self.cassette.metadata["generation_parameters"] = gen_params
     ```
   - **Precautionary Note:** Setting $T = 0.0$ minimizes sampling variance, but does not mathematically guarantee valid tool arguments; models may still deterministically emit schema-violating outputs if prompts are ambiguous.

---

### CA-05 — Quota Preflight Module

#### The Problem
Live recording pilots could previously be launched without checking whether the account quota was sufficient, leading to immediate HTTP 413 crashes.

#### Implementation Changes
Created `src/shopconnect_env/evaluation/quota_preflight.py` and exported `QuotaPreflightChecker` and `QuotaPreflightResult` via `src/shopconnect_env/evaluation/__init__.py`.

**Verification Criteria Checked by `QuotaPreflightChecker`:**
1. **Condition A Input Tokens:** Evaluates ~12,500 estimated tokens against `verified_itpm`. If $12,500 > \text{verified\_itpm}$, preflight fails fast with `StructuralQuotaExceededError`.
2. **Aggregate Block Tokens:** Evaluates ~24,000 block tokens against `verified_itpm`. If aggregate tokens exceed 1-minute capacity, warns and enforces minimum 65.0s inter-condition pacing.
3. **RPM Capacity:** Compares expected requests per attempt against `verified_rpm`.
4. **Retry Budget:** Computes worst-case retry volume ($\text{tokens} \times (1 + \text{max\_block\_reruns})$).
5. **Zero Secret Leakage:** Uses static comparisons; does not query or modify billing information or log credentials.

---

## 3. Regression Test Suite (CA-06)

A dedicated test suite was implemented in `tests/test_rate_limit_and_failure_classification.py`:

| # | Test Name | Target Behavior Verified | Status |
| :-: | :--- | :--- | :---: |
| 1 | `test_http_413_structural_failure_detection` | `GroqProvider` raises `StructuralQuotaExceededError` with token counts | **PASS** |
| 2 | `test_http_413_runner_classification_and_fail_fast` | Runner sets `is_structural_failure=True`; runner halts without retries | **PASS** |
| 3 | `test_http_429_adaptive_headers_parsing` | `RateLimitError` parses `retry-after` and `x-ratelimit-reset-tokens` | **PASS** |
| 4 | `test_whole_block_retry_adaptive_pacing_and_integrity` | Whole-block retry reruns A/B/C together with adaptive backoff delay | **PASS** |
| 5 | `test_http_400_tool_call_validation_classification` | `GroqProvider` extracts `ModelToolCallValidationError` and missing props | **PASS** |
| 6 | `test_http_400_runner_distinguishes_model_tool_vs_infra` | Tool schema error has `infra_success=True`; generic 400 has `infra_success=False` | **PASS** |
| 7 | `test_generation_parameters_stored_in_cassette_metadata` | $T=0.0$ enforced and generation parameters saved in cassette metadata | **PASS** |
| 8 | `test_quota_preflight_blocks_insufficient_itpm` | Preflight raises `StructuralQuotaExceededError` if Condition A > ITPM | **PASS** |
| 9 | `test_quota_preflight_passes_with_adequate_quota` | Preflight succeeds when verified ITPM is $\ge 30,000$ | **PASS** |
| 10| `test_no_silent_provider_fallback` | Provider failures never silently substitute alternative LLMs | **PASS** |

---

## 4. Full Test Suite Verification

- **Previous Baseline:** 612 passed in 15.62s.
- **Current Baseline:** **622 passed, 0 failed** in 32.14s.
- **Regression Count:** 0.

---

## 5. Working Tree & Git Status

- **Git Commits Made:** 0
- **Git Pushes:** 0
- **Modified Working Tree Files:**
  - `src/shopconnect_env/agents/providers.py`
  - `src/shopconnect_env/agents/__init__.py`
  - `src/shopconnect_env/evaluation/metrics.py`
  - `src/shopconnect_env/evaluation/runner.py`
  - `src/shopconnect_env/evaluation/repetition_runner.py`
  - `src/shopconnect_env/evaluation/quota_preflight.py` *(New module)*
  - `src/shopconnect_env/evaluation/__init__.py`
  - `src/shopconnect_env/providers/recording_provider.py`
  - `tests/test_rate_limit_and_failure_classification.py` *(New test suite)*
- **Preserved Artifacts:**
  - All 9 original pilot cassettes in `artifacts/cassettes/pilot/` intact.
  - `artifacts/cassette_inventory.json` intact.
  - `artifacts/benchmark_coverage.csv` intact.

---

## 6. Remaining Blockers & Readiness Assessment

### Remaining Blocker
The sole remaining blocker is external to the codebase:
- **Groq Account Limit:** The active Groq account (`org_01jxkmc221e4y8m0x935rzvvxk`) is currently assigned **7,000 ITPM** on `qwen/qwen3.8-27b`.
- Condition A requires **12,169 input tokens**, which exceeds this limit.
- Under CA-05, the new `QuotaPreflightChecker` will prevent any campaign execution until an account administrator verifies that Groq has increased the allocation for `qwen/qwen3.8-27b` to at least **30,000 ITPM**.

### Readiness Conclusion
> **Is the recording infrastructure ready for a new Qwen/Groq pilot once the required account quota is verified?**
>
> **YES.** The recording and evaluation architecture is fully hardened, tested, and ready. Once the account administrator confirms $\ge 30,000$ ITPM in the Groq Console, the preflight check will pass, and the pilot can be re-executed with full rate-limit awareness, adaptive pacing, deterministic generation ($T=0.0$), and fail-fast safety.

---
*Report completed and frozen under M3.6.4.*

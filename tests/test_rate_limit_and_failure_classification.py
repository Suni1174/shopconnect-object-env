"""Tests for Groq Rate-Limit-Aware Execution & Failure Classification (M3.6.4 / CA-01 through CA-06)."""

import json
from unittest.mock import MagicMock
import pytest

from shopconnect_env.agents.providers import (
    GroqProvider,
    LLMMessage,
    ModelToolCallValidationError,
    ProviderError,
    RateLimitError,
    StructuralQuotaExceededError,
)
from shopconnect_env.domain.models import load_catalog_from_json
from shopconnect_env.evaluation.quota_preflight import (
    QuotaPreflightChecker,
    QuotaPreflightResult,
)
from shopconnect_env.evaluation.repetition_runner import PairedRepetitionRunner
from shopconnect_env.evaluation.runner import ExperimentRunner
from shopconnect_env.evaluation.tasks import load_benchmark_tasks, load_plan_fixtures
from shopconnect_env.providers import RecordingProvider


@pytest.fixture
def test_domain_fixtures():
    ingredients, catalog = load_catalog_from_json("data/catalog_seed.json")
    fixtures = load_plan_fixtures("data/plan_fixtures.json", catalog, ingredients)
    all_tasks = load_benchmark_tasks("data/tasks.jsonl", fixtures, catalog)
    task_map = {t.task_id: t for t in all_tasks}
    task = task_map["task_02_commit_scale_fri_dinner_servings"]
    return {
        "ingredients": ingredients,
        "catalog": catalog,
        "fixtures": fixtures,
        "task": task,
    }


# =============================================================================
# CA-01: STRUCTURAL FAILURE DETECTION (HTTP 413)
# =============================================================================

def test_http_413_structural_failure_detection():
    """Verify GroqProvider parses HTTP 413 into StructuralQuotaExceededError with token diagnostics."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = Exception(
        "Error code: 413 - Request too large for model `qwen/qwen3.8-27b` on input tokens per minute (ITPM): Limit 7000, Requested 12169"
    )

    provider = GroqProvider(client=mock_client)
    msgs = [LLMMessage(role="user", content="Test large request")]

    with pytest.raises(StructuralQuotaExceededError) as exc_info:
        provider.complete(messages=msgs)

    err = exc_info.value
    assert err.status_code == 413
    assert err.limit_tokens == 7000
    assert err.requested_tokens == 12169
    assert err.is_structural is True
    assert "413" in str(err)
    assert "Limit 7000" in str(err)


def test_http_413_runner_classification_and_fail_fast(test_domain_fixtures):
    """Verify runner sets is_structural_failure=True and PairedRepetitionRunner fails fast without retrying."""
    fixtures = test_domain_fixtures["fixtures"]
    catalog = test_domain_fixtures["catalog"]
    ingredients = test_domain_fixtures["ingredients"]
    task = test_domain_fixtures["task"]

    mock_client = MagicMock()
    # Always raise 413
    mock_client.chat.completions.create.side_effect = Exception(
        "Error code: 413 - Request too large on input tokens per minute (ITPM): Limit 7000, Requested 12169"
    )
    provider = GroqProvider(client=mock_client)

    runner = ExperimentRunner(
        fixtures=fixtures,
        tasks=[task],
        catalog=catalog,
        ingredients=ingredients,
        default_provider=provider,
        protocol_version="v3",
    )

    # 1. Single task run check
    rec = runner.run_task(task=task, condition_id="A", provider=provider)
    assert rec.is_structural_failure is True
    assert rec.infra_success is False
    assert rec.actual_outcome == "ERROR"

    # 2. Paired block execution with max_block_reruns=2
    rep_runner = PairedRepetitionRunner(runner=runner, seeds=[42], conditions=["A", "B", "C"])
    block_result = rep_runner.run_paired_block(
        task=task,
        trial_seed=42,
        repetition_index=0,
        conditions=["A", "B", "C"],
        provider=provider,
        max_block_reruns=2,
    )

    # Must fail fast after attempt 0
    assert block_result.has_structural_failure is True
    assert block_result.is_complete is False
    assert block_result.failure_reason == "structural_quota_incompatibility"
    assert block_result.attempt_count == 1
    assert len(block_result.attempts) == 1  # Did NOT waste attempt 1 or attempt 2!


# =============================================================================
# CA-02: ADAPTIVE 429 HANDLING & HEADERS
# =============================================================================

def test_http_429_adaptive_headers_parsing():
    """Verify GroqProvider extracts retry-after and x-ratelimit headers into RateLimitError."""
    mock_client = MagicMock()
    mock_exc = Exception("Error code: 429 - Rate limit reached")
    mock_resp = MagicMock()
    mock_resp.headers = {
        "retry-after": "14.5",
        "x-ratelimit-reset-tokens": "12.0s",
        "x-ratelimit-remaining-tokens": "0",
        "x-ratelimit-reset-requests": "2.0s",
        "x-ratelimit-remaining-requests": "29",
    }
    mock_exc.response = mock_resp
    mock_client.chat.completions.create.side_effect = mock_exc

    provider = GroqProvider(client=mock_client)
    msgs = [LLMMessage(role="user", content="Hello")]

    with pytest.raises(RateLimitError) as exc_info:
        provider.complete(messages=msgs)

    err = exc_info.value
    assert err.retry_after_seconds == 14.5
    assert err.reset_tokens_seconds == 12.0
    assert err.remaining_tokens == 0
    assert err.reset_requests_seconds == 2.0
    assert err.remaining_requests == 29
    assert provider.last_response_headers["retry-after"] == "14.5"


def test_whole_block_retry_adaptive_pacing_and_integrity(test_domain_fixtures):
    """Verify that transient 429 triggers adaptive backoff and reruns all conditions together."""
    fixtures = test_domain_fixtures["fixtures"]
    catalog = test_domain_fixtures["catalog"]
    ingredients = test_domain_fixtures["ingredients"]
    task = test_domain_fixtures["task"]

    # Provider that fails with 429 on attempt 0, then succeeds on attempt 1
    call_counts = {"count": 0}

    class MockFlakyProvider:
        def __init__(self):
            self.model = "qwen/qwen3.8-27b"
            self.retry_after_seconds = 15.0
            self.rate_limit_reset_tokens = None
            self.last_response_headers = {"retry-after": "15.0"}
            self.temperature = 0.0

        def complete(self, messages, tools=None, **kwargs):
            call_counts["count"] += 1
            if call_counts["count"] <= 3:  # Fail first attempt (A, B, C)
                raise RateLimitError("Rate limit reached", retry_after_seconds=15.0)

            # Succeed on attempt 1
            from shopconnect_env.agents.providers import LLMCompletionResult, LLMUsage
            return LLMCompletionResult(
                content='{"plan_id": "plan_fixture_standard", "days": {}}' if not tools else "Scaled Friday dinner",
                tool_calls=[{"name": "change_servings", "arguments": {"day": "Friday", "meal_type": "dinner", "servings": 4}}] if tools else None,
                usage=LLMUsage(input_tokens=3000, output_tokens=100, total_tokens=3100),
                model="qwen/qwen3.8-27b",
            )

    provider = MockFlakyProvider()
    runner = ExperimentRunner(
        fixtures=fixtures,
        tasks=[task],
        catalog=catalog,
        ingredients=ingredients,
        default_provider=provider,
        protocol_version="v3",
    )

    pacing_log = []

    def mock_sleeper(seconds: float):
        pacing_log.append(seconds)

    rep_runner = PairedRepetitionRunner(runner=runner, seeds=[42], conditions=["A", "B", "C"])
    block_result = rep_runner.run_paired_block(
        task=task,
        trial_seed=42,
        repetition_index=0,
        conditions=["A", "B", "C"],
        provider=provider,
        max_block_reruns=1,
        pacing_fn=mock_sleeper,
    )

    # Verify adaptive pacing was called with 15.0 seconds
    assert len(pacing_log) == 1
    assert pacing_log[0] == 15.0

    # Verify both attempts are preserved
    assert block_result.attempt_count == 2
    assert len(block_result.attempts) == 2
    assert block_result.has_infra_failure is False
    assert block_result.is_complete is True
    # Attempt 0 had failures
    assert any(not r.infra_success for r in block_result.attempts[0].values())
    # Attempt 1 succeeded across all conditions
    assert all(r.infra_success for r in block_result.attempts[1].values())


# =============================================================================
# CA-03: HTTP 400 TOOL-CALL VALIDATION CLASSIFICATION
# =============================================================================

def test_http_400_tool_call_validation_classification():
    """Verify GroqProvider parses HTTP 400 schema error into ModelToolCallValidationError."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = Exception(
        "Error code: 400 - tool call validation failed: parameters for tool get_recipe_details did not match schema: errors: [missing properties: 'recipe_id']"
    )

    provider = GroqProvider(client=mock_client)
    msgs = [LLMMessage(role="user", content="Call recipe")]

    with pytest.raises(ModelToolCallValidationError) as exc_info:
        provider.complete(messages=msgs)

    err = exc_info.value
    assert err.tool_name == "get_recipe_details"
    assert "recipe_id" in err.missing_properties
    assert err.is_model_failure is True
    assert err.status_code == 400


def test_http_400_runner_distinguishes_model_tool_vs_infra(test_domain_fixtures):
    """Verify runner treats tool-call schema validation as model error (infra_success=True, task_success=False)."""
    fixtures = test_domain_fixtures["fixtures"]
    catalog = test_domain_fixtures["catalog"]
    ingredients = test_domain_fixtures["ingredients"]
    task = test_domain_fixtures["task"]

    # 1. Model Tool Validation Error -> infra_success=True, task_success=False
    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = Exception(
        "Error code: 400 - tool call validation failed: parameters for tool get_recipe_details did not match schema: errors: [missing properties: 'recipe_id']"
    )
    provider = GroqProvider(client=mock_client)
    runner = ExperimentRunner(
        fixtures=fixtures,
        tasks=[task],
        catalog=catalog,
        ingredients=ingredients,
        default_provider=provider,
        protocol_version="v3",
    )

    rec_tool_err = runner.run_task(task=task, condition_id="B", provider=provider)
    assert rec_tool_err.is_model_tool_call_error is True
    assert rec_tool_err.infra_success is True  # Infrastructure worked!
    assert rec_tool_err.task_success is False  # Model failed!
    assert rec_tool_err.actual_outcome == "ERROR"

    # 2. Generic 400 BadRequest (e.g. invalid endpoint / bad parameter) -> infra_success=False
    mock_client2 = MagicMock()
    mock_client2.chat.completions.create.side_effect = Exception(
        "Error code: 400 - Invalid request body parameter 'unknown_foo'"
    )
    provider2 = GroqProvider(client=mock_client2)
    rec_infra_err = runner.run_task(task=task, condition_id="B", provider=provider2)
    assert rec_infra_err.is_model_tool_call_error is False
    assert rec_infra_err.infra_success is False  # Real infrastructure/client failure!


# =============================================================================
# CA-04: GENERATION PARAMETER CONTROL & CASSETTE METADATA
# =============================================================================

def test_generation_parameters_stored_in_cassette_metadata():
    """Verify GroqProvider enforces T=0.0 and RecordingProvider records generation parameters."""
    mock_client = MagicMock()
    raw_resp = MagicMock()
    raw_resp.id = "chatcmpl-test-01"
    raw_resp.model = "qwen/qwen3.8-27b"
    raw_resp.choices = [MagicMock(message=MagicMock(content="Test", tool_calls=None))]
    raw_resp.usage = MagicMock(prompt_tokens=10, completion_tokens=5, total_tokens=15)
    mock_client.chat.completions.create.return_value = raw_resp

    provider = GroqProvider(client=mock_client, temperature=0.0)
    rec_provider = RecordingProvider(inner_provider=provider)

    assert rec_provider.cassette.metadata.get("generation_parameters") == {
        "temperature": 0.0,
        "max_output_tokens": 2048,
    }

    # Verify complete() passes temperature=0.0 to underlying client
    msgs = [LLMMessage(role="user", content="Ping")]
    rec_provider.complete(messages=msgs)
    called_kwargs = mock_client.chat.completions.create.call_args.kwargs
    assert called_kwargs.get("temperature") == 0.0


# =============================================================================
# CA-05: QUOTA PREFLIGHT CHECKER
# =============================================================================

def test_quota_preflight_blocks_insufficient_itpm():
    """Verify QuotaPreflightChecker blocks campaign if Condition A exceeds account ITPM."""
    checker = QuotaPreflightChecker(
        model="qwen/qwen3.8-27b",
        verified_itpm=7000,
        condition_a_tokens=12169,
    )
    res = checker.check()
    assert res.passed is False
    assert len(res.errors) == 1
    assert "Condition A prompt requires ~12169 input tokens" in res.errors[0]
    assert "exceeds the verified account limit of 7000 ITPM" in res.errors[0]

    with pytest.raises(StructuralQuotaExceededError) as exc_info:
        checker.assert_ready()
    assert exc_info.value.requested_tokens == 12169
    assert exc_info.value.limit_tokens == 7000


def test_quota_preflight_passes_with_adequate_quota():
    """Verify QuotaPreflightChecker passes when ITPM >= 30,000."""
    checker = QuotaPreflightChecker(
        model="qwen/qwen3.8-27b",
        verified_itpm=30000,
        verified_rpm=30,
        condition_a_tokens=12169,
        condition_b_tokens=3600,
        condition_c_tokens=7200,
    )
    res = checker.check()
    assert res.passed is True
    assert len(res.errors) == 0
    # Aggregate is 22,969 <= 30,000, no pacing warning
    assert res.recommended_pacing_seconds == 5.0


def test_no_silent_provider_fallback(test_domain_fixtures):
    """Verify that failures in GroqProvider never silently fall back to another provider."""
    fixtures = test_domain_fixtures["fixtures"]
    catalog = test_domain_fixtures["catalog"]
    ingredients = test_domain_fixtures["ingredients"]
    task = test_domain_fixtures["task"]

    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = Exception("Groq failure")
    provider = GroqProvider(client=mock_client)

    runner = ExperimentRunner(
        fixtures=fixtures,
        tasks=[task],
        catalog=catalog,
        ingredients=ingredients,
        default_provider=provider,
        protocol_version="v3",
    )

    rec = runner.run_task(task=task, condition_id="B", provider=provider)
    assert rec.provider_name == "GroqProvider"
    assert rec.actual_outcome == "ERROR"
    assert "Groq API provider error" in (rec.rationale or "")

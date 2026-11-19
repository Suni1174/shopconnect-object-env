"""Tests for shared interaction budget, ceiling enforcement, and Protocol v3 telemetry.

Verifies:
1. Strict numerical ceilings (6 turns, 5 queries, 1 terminal action, 6 total tool calls).
2. Operational accounting semantics across all event types in Protocol v3 Table 6.3.
3. Decoupling of provider attempts vs. model response turns under infrastructure failures.
4. Caching parity: duplicate query consumes query & tool budget, increments cache_hits,
   spares backend_data_retrievals.
5. Atomic tool contract: multiple tool calls count every emitted call, terminate task.
6. Invalid terminal action terminates immediately with PROTOCOL_ERROR (no second attempt).
7. Dynamic Turn-6 and query-limit schema stripping triggers.
8. Backward compatibility: historical records deserialize missing counters as None.
9. Integration with ConditionCAgent and ExperimentRunner.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import pytest

from shopconnect_env.agents.condition_c_agent import (
    ConditionCAgent,
    get_condition_c_tools,
)
from shopconnect_env.agents.interaction_budget import (
    CONDITION_B_QUERY_TOOLS,
    CONDITION_B_TERMINAL_TOOLS,
    CONDITION_C_QUERY_TOOLS,
    CONDITION_C_TERMINAL_TOOLS,
    InteractionBudget,
    TelemetryCounters,
)
from shopconnect_env.agents.providers import (
    LLMCompletionResult,
    LLMMessage,
    LLMUsage,
    MockLLMProvider,
)
from shopconnect_env.context.base import ContextRequest
from shopconnect_env.context.object_context import ObjectContextBuilder
from shopconnect_env.domain.models import RejectionCategory, load_catalog_from_json
from shopconnect_env.evaluation.metrics import RunMetrics
from shopconnect_env.evaluation.runner import ExperimentRunner, RunRecord, load_plan_fixtures
from shopconnect_env.evaluation.tasks import load_benchmark_tasks


# =============================================================================
# FIXTURES
# =============================================================================

@pytest.fixture
def catalog_data():
    """Load canonical ingredients and recipe catalog from seed JSON."""
    catalog_path = Path(__file__).parent.parent / "data" / "catalog_seed.json"
    return load_catalog_from_json(catalog_path)


@pytest.fixture
def plan_fixtures(catalog_data):
    """Load and validate all 4 starting plan fixtures."""
    ingredients, recipes = catalog_data
    fixtures_path = Path(__file__).parent.parent / "data" / "plan_fixtures.json"
    return load_plan_fixtures(fixtures_path, recipes, ingredients, expected_count=4)


@pytest.fixture
def benchmark_tasks(plan_fixtures, catalog_data):
    """Load and validate all 25 benchmark tasks."""
    _, recipes = catalog_data
    tasks_path = Path(__file__).parent.parent / "data" / "tasks.jsonl"
    return load_benchmark_tasks(tasks_path, plan_fixtures, recipes, expected_count=25)


def make_completion(
    content: Optional[str] = None,
    tool_calls: Optional[List[Dict[str, Any]]] = None,
    usage: Optional[LLMUsage] = None,
    model: str = "mock-model",
    request_id: Optional[str] = None,
) -> LLMCompletionResult:
    """Helper to construct typed LLMCompletionResult doubles."""
    return LLMCompletionResult(
        message=LLMMessage(
            role="assistant",
            content=content,
            tool_calls=tuple(tool_calls) if tool_calls else None,
        ),
        usage=usage or LLMUsage(
            input_tokens=100,
            output_tokens=30,
            total_tokens=130,
            is_provider_reported=True,
        ),
        model_identifier=model,
        provider_request_id=request_id,
        latency_ms=50.0,
    )


# =============================================================================
# 1. UNIT TESTS: BUDGET CEILINGS & BASIC ACCOUNTING
# =============================================================================

def test_telemetry_counters_initialization_and_serialization():
    """11 Protocol v3 counters initialize to 0 and serialize/deserialize cleanly."""
    tc = TelemetryCounters()
    d = tc.to_dict()
    assert len(d) == 11
    for k, v in d.items():
        assert v == 0

    # Modify values and roundtrip
    tc.model_response_turns = 3
    tc.provider_api_attempts = 4
    tc.infrastructure_failures = 1
    tc.model_issued_tool_calls = 3
    tc.runtime_dispatched_tool_calls = 3
    tc.successful_tool_operations = 3
    tc.model_issued_queries = 2
    tc.backend_data_retrievals = 1
    tc.cache_hits = 1
    tc.invalid_tool_calls = 0
    tc.terminal_action_attempts = 1

    d2 = tc.to_dict()
    tc2 = TelemetryCounters.from_dict(d2)
    assert tc2 == tc


def test_interaction_budget_default_ceilings():
    """InteractionBudget enforces Protocol v3 default numerical ceilings."""
    budget = InteractionBudget()
    assert budget.max_model_response_turns == 6
    assert budget.max_attempted_queries == 5
    assert budget.max_terminal_actions == 1
    assert budget.max_total_tool_calls == 6

    assert budget.can_request_model() is True
    assert budget.is_terminal_only() is False
    assert budget.turns_remaining() == 6
    assert budget.queries_remaining() == 5
    assert budget.tool_calls_remaining() == 6


def test_turn_ceiling_enforcement():
    """Completing 6 assistant turns exhausts turn budget."""
    budget = InteractionBudget()
    for turn in range(5):
        assert budget.can_request_model() is True
        budget.record_provider_attempt()
        budget.record_model_response()
        # Query on each turn
        budget.record_backend_data_retrieval("inspect_slot", {"day": "Monday", "meal_type": "lunch"}, 1, {"status": "ok"})

    assert budget.counters.model_response_turns == 5
    # Turn 6 trigger: is_terminal_only() becomes True
    assert budget.is_terminal_only() is True
    assert budget.can_request_model() is True

    # Execute Turn 6 (terminal action)
    budget.record_provider_attempt()
    budget.record_model_response()
    budget.record_valid_terminal_action("propose_replace_meal")

    assert budget.counters.model_response_turns == 6
    assert budget.counters.terminal_action_attempts == 1
    assert budget.can_request_model() is False
    assert budget.turns_remaining() == 0


def test_query_ceiling_enforcement_triggers_terminal_only():
    """Attempting 5 queries triggers terminal-only mode even before Turn 6."""
    budget = InteractionBudget()
    for i in range(5):
        assert budget.is_terminal_only() is False
        budget.record_provider_attempt()
        budget.record_model_response()
        budget.record_backend_data_retrieval(
            "inspect_recipe",
            {"recipe_id": f"rec_{i}"},
            1,
            {"recipe_id": f"rec_{i}"},
        )

    assert budget.counters.model_issued_queries == 5
    assert budget.counters.backend_data_retrievals == 5
    # Limit trigger: query ceiling reached -> must strip query schemas
    assert budget.is_terminal_only() is True
    assert budget.queries_remaining() == 0


def test_terminal_action_ceiling_terminates_loop():
    """Attempting 1 terminal action immediately prevents subsequent model requests."""
    budget = InteractionBudget()
    budget.record_provider_attempt()
    budget.record_model_response()
    budget.record_valid_terminal_action("propose_replace_meal")

    assert budget.counters.terminal_action_attempts == 1
    assert budget.counters.model_issued_tool_calls == 1
    assert budget.can_request_model() is False


def test_invalid_terminal_action_consumes_terminal_budget_and_terminates():
    """Invalid terminal action consumes terminal attempt, increments invalid_tool_calls, terminates."""
    budget = InteractionBudget()
    budget.record_provider_attempt()
    budget.record_model_response()
    budget.record_invalid_terminal_action("propose_replace_meal")

    assert budget.counters.terminal_action_attempts == 1
    assert budget.counters.model_issued_tool_calls == 1
    assert budget.counters.invalid_tool_calls == 1
    # Model cannot request another turn to fix the terminal action
    assert budget.can_request_model() is False


# =============================================================================
# 2. OPERATIONAL ACCOUNTING SEMANTICS (TABLE 6.3)
# =============================================================================

def test_operational_successful_query_accounting():
    """Successful query increments queries, dispatched, successful operations, and retrievals."""
    budget = InteractionBudget.for_condition_c()
    budget.record_provider_attempt()
    budget.record_model_response()
    budget.record_backend_data_retrieval(
        "inspect_slot",
        {"day": "Monday", "meal_type": "lunch"},
        1,
        {"recipe_id": "rec_salad"},
        is_success=True,
    )

    c = budget.counters
    assert c.model_response_turns == 1
    assert c.provider_api_attempts == 1
    assert c.infrastructure_failures == 0
    assert c.model_issued_tool_calls == 1
    assert c.runtime_dispatched_tool_calls == 1
    assert c.successful_tool_operations == 1
    assert c.model_issued_queries == 1
    assert c.backend_data_retrievals == 1
    assert c.cache_hits == 0
    assert c.invalid_tool_calls == 0
    assert c.terminal_action_attempts == 0


def test_operational_cached_query_parity():
    """Cached query consumes query & tool budget, increments cache_hits, does NOT retrieve backend."""
    budget = InteractionBudget.for_condition_c()
    # Turn 1: Fresh retrieval
    budget.record_provider_attempt()
    budget.record_model_response()
    payload = {"recipe_id": "rec_berry_oatmeal", "name": "Berry Oatmeal"}
    budget.record_backend_data_retrieval("inspect_recipe", {"recipe_id": "rec_berry_oatmeal"}, 1, payload)

    # Turn 2: Repeated query hits cache
    budget.record_provider_attempt()
    budget.record_model_response()
    cached = budget.check_query_cache("inspect_recipe", {"recipe_id": "rec_berry_oatmeal"}, 1)
    assert cached == payload
    budget.record_cached_query_hit("inspect_recipe")

    c = budget.counters
    assert c.model_response_turns == 2
    assert c.provider_api_attempts == 2
    assert c.model_issued_tool_calls == 2
    assert c.model_issued_queries == 2
    assert c.runtime_dispatched_tool_calls == 2
    assert c.successful_tool_operations == 2
    assert c.backend_data_retrievals == 1  # Fresh retrieval only 1
    assert c.cache_hits == 1               # Cache hit 1
    assert c.invalid_tool_calls == 0


def test_operational_malformed_and_invalid_queries():
    """Malformed and invalid query calls consume query attempt & total tool call, flag invalid_tool_calls."""
    budget = InteractionBudget.for_condition_c()
    # Turn 1: Malformed JSON arguments
    budget.record_provider_attempt()
    budget.record_model_response()
    budget.record_malformed_query("inspect_recipe")

    # Turn 2: Invalid arguments schema
    budget.record_provider_attempt()
    budget.record_model_response()
    budget.record_invalid_query_arguments("inspect_slot")

    c = budget.counters
    assert c.model_response_turns == 2
    assert c.model_issued_tool_calls == 2
    assert c.model_issued_queries == 2
    assert c.invalid_tool_calls == 2
    assert c.runtime_dispatched_tool_calls == 0
    assert c.successful_tool_operations == 0
    assert c.backend_data_retrievals == 0
    assert c.cache_hits == 0


def test_operational_failed_query_execution():
    """Failed query (entity not found) increments queries, dispatched, retrievals, but NOT successful_ops."""
    budget = InteractionBudget.for_condition_c()
    budget.record_provider_attempt()
    budget.record_model_response()
    budget.record_backend_data_retrieval(
        "inspect_recipe",
        {"recipe_id": "rec_unknown"},
        1,
        {"error": "Recipe rec_unknown not found in catalog"},
        is_success=False,
    )

    c = budget.counters
    assert c.model_issued_tool_calls == 1
    assert c.model_issued_queries == 1
    assert c.runtime_dispatched_tool_calls == 1
    assert c.backend_data_retrievals == 1
    assert c.successful_tool_operations == 0  # Failed operation


def test_operational_multiple_tool_calls_atomic_violation():
    """Multiple tool calls in a turn count ALL emitted invocations and flag protocol error."""
    budget = InteractionBudget.for_condition_c()
    budget.record_provider_attempt()
    budget.record_model_response()

    multi_calls = [
        {"function": {"name": "inspect_slot", "arguments": "{}"}},
        {"function": {"name": "inspect_recipe", "arguments": "{}"}},
        {"function": {"name": "propose_replace_meal", "arguments": "{}"}},
    ]
    budget.record_multiple_tool_calls(multi_calls)

    c = budget.counters
    assert c.model_response_turns == 1
    assert c.model_issued_tool_calls == 3
    assert c.model_issued_queries == 2
    assert c.terminal_action_attempts == 1
    assert c.invalid_tool_calls == 3
    # Terminal action was emitted in the multi-call; can_request_model() must be False
    assert budget.can_request_model() is False


def test_provider_infrastructure_failure_does_not_increment_model_response_turns():
    """Network/5xx/rate-limit fault increments provider attempts & failures, NOT model response turns."""
    budget = InteractionBudget.for_condition_c()
    # Attempt 1: succeeds
    budget.record_provider_attempt()
    budget.record_model_response()
    budget.record_backend_data_retrieval("inspect_slot", {"day": "Monday", "meal_type": "lunch"}, 1, {"ok": True})

    # Attempt 2: fails with 500 error
    budget.record_provider_attempt()
    budget.record_infrastructure_failure(RuntimeError("500 Internal Server Error"))

    c = budget.counters
    assert c.provider_api_attempts == 2
    assert c.infrastructure_failures == 1
    assert c.model_response_turns == 1  # Only 1 completed turn!


# =============================================================================
# 3. SCHEMA STRIPPING & TOTAL ALLOWANCE
# =============================================================================

def test_dynamic_turn_6_schema_stripping_logic():
    """Turn 6 schema stripping strips inspect tools so only terminal tools remain."""
    all_tools = get_condition_c_tools(terminal_only=False)
    all_names = {t["function"]["name"] for t in all_tools}
    assert all_names == (CONDITION_C_QUERY_TOOLS | CONDITION_C_TERMINAL_TOOLS)

    terminal_tools = get_condition_c_tools(terminal_only=True)
    term_names = {t["function"]["name"] for t in terminal_tools}
    assert term_names == CONDITION_C_TERMINAL_TOOLS
    assert not any(n.startswith("inspect_") for n in term_names)


def test_query_after_terminal_only_trigger_is_rejected():
    """Emitting a query when terminal-only mode is active is recorded as forbidden/rejected."""
    budget = InteractionBudget.for_condition_c()
    # Fast forward to 5 model turns
    for _ in range(5):
        budget.record_provider_attempt()
        budget.record_model_response()
        budget.record_backend_data_retrieval("inspect_slot", {"day": "Monday", "meal_type": "lunch"}, 1, {"ok": True})

    assert budget.is_terminal_only() is True

    # Turn 6: Model erroneously emits inspect_recipe instead of terminal action
    budget.record_provider_attempt()
    budget.record_model_response()
    budget.record_forbidden_or_exceeded_query("inspect_recipe")

    c = budget.counters
    assert c.model_response_turns == 6
    assert c.model_issued_queries == 6
    assert c.invalid_tool_calls == 1
    assert budget.rejected_inspection_calls == 1
    assert budget.can_request_model() is False


# =============================================================================
# 4. BACKWARD COMPATIBILITY & HISTORICAL DESERIALIZATION
# =============================================================================

def test_run_metrics_backward_compatibility():
    """RunMetrics deserializes without Protocol v3 counters defaulting to None."""
    m = RunMetrics(
        task_id="task_01",
        fixture_id="fixture_01",
        condition_id="A",
        task_success=True,
        expected_outcome="COMMIT",
        actual_outcome="COMMIT",
        target_accuracy=True,
        false_rejection=False,
    )
    d = m.to_dict()
    assert d["model_response_turns"] is None
    assert d["provider_api_attempts"] is None
    assert d["infrastructure_failures"] is None
    assert d["model_issued_tool_calls"] is None
    assert d["backend_data_retrievals"] is None
    assert d["cache_hits"] is None


def test_run_record_from_dict_historical_compatibility():
    """Historical RunRecord JSON without Protocol v3 counters loads with None without invented data."""
    historical_dict = {
        "experiment_run_id": "pilot_01",
        "experiment_config_version": "1.0.0",
        "task_id": "task_01",
        "fixture_id": "fixture_standard",
        "condition_id": "C",
        "timestamp_start_utc": "2026-03-01T00:00:00Z",
        "timestamp_end_utc": "2026-03-01T00:00:05Z",
        "wall_clock_latency_ms": 5000.0,
        "provider_name": "GroqProvider",
        "provider_mode": "live",
        "requested_model": "llama-3.3-70b-versatile",
        "actual_model_identifier": "llama-3.3-70b-versatile",
        "provider_request_ids": ["req_1", "req_2"],
        "backend_fingerprint": "fp_123",
        "sdk_version": "0.1.0",
        "reasoning_effort": "none",
        "per_request_latencies_ms": [2500.0, 2500.0],
        "aggregated_token_usage": {"input_tokens": 1000, "output_tokens": 100, "total_tokens": 1100},
        "usage_provenance": "provider_reported",
        "fixture_dataset_hash": "hash_fix",
        "task_dataset_hash": "hash_task",
        "prompt_template_hash": "hash_prompt",
        "pricing_version": "1.0",
        "user_request": "Replace Tuesday dinner with salmon.",
        "expected_outcome": "COMMIT",
        "expected_operation": "replace_meal",
        "expected_day": "Tuesday",
        "expected_meal_type": "dinner",
        "expected_recipe_id": "rec_salmon",
        "expected_servings": 2,
        "expected_rejection_category": None,
        "has_proposal": True,
        "proposal": {"operation": "replace_meal"},
        "rationale": "Replaced Tuesday dinner.",
        "clarification_message": None,
        "inspection_calls_made": 1,
        "inspection_trajectory": [],
        "actual_outcome": "COMMIT",
        "task_success": True,
        "target_accuracy": True,
        "false_rejection": False,
        "rejection_category_match": None,
        "error_detail": None,
        "plan_diff": {},
        "metrics": {},
    }

    rec = RunRecord.from_dict(historical_dict)
    assert rec.task_id == "task_01"
    assert rec.condition_id == "C"
    # Ensure missing counters deserialize as None, NOT 0 or invented integers
    assert rec.model_response_turns is None
    assert rec.provider_api_attempts is None
    assert rec.infrastructure_failures is None
    assert rec.model_issued_tool_calls is None
    assert rec.runtime_dispatched_tool_calls is None
    assert rec.successful_tool_operations is None
    assert rec.model_issued_queries is None
    assert rec.backend_data_retrievals is None
    assert rec.cache_hits is None
    assert rec.invalid_tool_calls is None
    assert rec.terminal_action_attempts is None


def test_run_record_roundtrip_with_v3_counters():
    """RunRecord with populated Protocol v3 counters round-trips perfectly."""
    rec = RunRecord(
        experiment_run_id="exp_v3",
        experiment_config_version="3.0.0",
        task_id="task_02",
        fixture_id="fixture_standard",
        condition_id="C",
        timestamp_start_utc="2026-03-01T00:00:00Z",
        timestamp_end_utc="2026-03-01T00:00:02Z",
        wall_clock_latency_ms=2000.0,
        provider_name="MockLLMProvider",
        provider_mode="mock",
        requested_model="mock-model",
        actual_model_identifier="mock-model",
        provider_request_ids=["req_1"],
        backend_fingerprint=None,
        sdk_version=None,
        reasoning_effort=None,
        per_request_latencies_ms=[2000.0],
        aggregated_token_usage=None,
        usage_provenance="simulated",
        fixture_dataset_hash="hash_fix",
        task_dataset_hash="hash_task",
        prompt_template_hash="hash_prompt",
        pricing_version=None,
        user_request="Replace meal",
        expected_outcome="COMMIT",
        expected_operation="replace_meal",
        expected_day="Monday",
        expected_meal_type="dinner",
        expected_recipe_id="rec_berry_oatmeal",
        expected_servings=2,
        expected_rejection_category=None,
        has_proposal=True,
        proposal=None,
        rationale="Done",
        clarification_message=None,
        inspection_calls_made=0,
        inspection_trajectory=[],
        actual_outcome="COMMIT",
        task_success=True,
        target_accuracy=True,
        false_rejection=False,
        rejection_category_match=None,
        error_detail=None,
        plan_diff={},
        metrics={},
        # Protocol v3 counters
        model_response_turns=2,
        provider_api_attempts=2,
        infrastructure_failures=0,
        model_issued_tool_calls=2,
        runtime_dispatched_tool_calls=2,
        successful_tool_operations=2,
        model_issued_queries=1,
        backend_data_retrievals=1,
        cache_hits=0,
        invalid_tool_calls=0,
        terminal_action_attempts=1,
    )

    d = rec.to_dict()
    assert d["model_response_turns"] == 2
    assert d["model_issued_queries"] == 1
    assert d["terminal_action_attempts"] == 1

    rec_loaded = RunRecord.from_dict(d)
    assert rec_loaded.model_response_turns == 2
    assert rec_loaded.model_issued_queries == 1
    assert rec_loaded.terminal_action_attempts == 1


# =============================================================================
# 5. INTEGRATION TESTS: CONDITION C AGENT WITH SHARED BUDGET
# =============================================================================

def test_condition_c_agent_single_turn_terminal_proposal(catalog_data, plan_fixtures):
    """Condition C single-turn terminal proposal records 1 turn, 0 queries, 1 terminal attempt."""
    ingredients, recipes = catalog_data
    fixture = plan_fixtures["fixture_standard"]
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Replace Monday breakfast with Berry Oatmeal for 2 servings.",
        plan=fixture.plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc_prop = [{
        "call_id": "c_term",
        "function": {
            "name": "propose_replace_meal",
            "arguments": json.dumps({
                "day": "Monday",
                "meal_type": "breakfast",
                "recipe_id": "rec_berry_oatmeal",
                "servings": 2,
            }),
        },
    }]
    provider = MockLLMProvider([make_completion(tool_calls=tc_prop)])
    agent = ConditionCAgent(provider=provider)

    resp = agent.propose_action(context=context_res, inspector=builder)
    meta = resp.metadata_dict

    assert meta["status"] == "ok"
    assert meta["model_response_turns"] == 1
    assert meta["provider_api_attempts"] == 1
    assert meta["infrastructure_failures"] == 0
    assert meta["model_issued_tool_calls"] == 1
    assert meta["runtime_dispatched_tool_calls"] == 1
    assert meta["successful_tool_operations"] == 1
    assert meta["model_issued_queries"] == 0
    assert meta["backend_data_retrievals"] == 0
    assert meta["cache_hits"] == 0
    assert meta["invalid_tool_calls"] == 0
    assert meta["terminal_action_attempts"] == 1


def test_condition_c_agent_multi_turn_with_cache_parity(catalog_data, plan_fixtures):
    """Condition C multi-turn dialogue with fresh inspection, cache hit, and terminal action."""
    ingredients, recipes = catalog_data
    fixture = plan_fixtures["fixture_standard"]
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Inspect Tuesday lunch, inspect Tuesday lunch again, then change servings to 4.",
        plan=fixture.plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc_query = [{
        "call_id": "c1",
        "function": {
            "name": "inspect_slot",
            "arguments": json.dumps({"day": "Tuesday", "meal_type": "lunch"}),
        },
    }]
    tc_term = [{
        "call_id": "c2",
        "function": {
            "name": "propose_change_servings",
            "arguments": json.dumps({"day": "Tuesday", "meal_type": "lunch", "servings": 4}),
        },
    }]

    provider = MockLLMProvider([
        make_completion(tool_calls=tc_query),
        make_completion(tool_calls=tc_query),  # Duplicate query
        make_completion(tool_calls=tc_term),   # Terminal action
    ])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)
    meta = resp.metadata_dict

    assert meta["status"] == "ok"
    assert meta["model_response_turns"] == 3
    assert meta["provider_api_attempts"] == 3
    assert meta["infrastructure_failures"] == 0
    assert meta["model_issued_tool_calls"] == 3
    assert meta["runtime_dispatched_tool_calls"] == 3
    assert meta["successful_tool_operations"] == 3
    assert meta["model_issued_queries"] == 2
    assert meta["backend_data_retrievals"] == 1  # Only 1 unique retrieval
    assert meta["cache_hits"] == 1               # 1 cache hit
    assert meta["invalid_tool_calls"] == 0
    assert meta["terminal_action_attempts"] == 1

    # Invariant identity
    assert meta["model_issued_queries"] == (
        meta["backend_data_retrievals"]
        + meta["cache_hits"]
        + meta["malformed_inspection_calls"]
        + meta["rejected_inspection_calls"]
    )


def test_condition_c_agent_invalid_terminal_action_stops_immediately(catalog_data, plan_fixtures):
    """Condition C invalid terminal arguments terminates immediately with PROTOCOL_ERROR."""
    ingredients, recipes = catalog_data
    fixture = plan_fixtures["fixture_standard"]
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Replace meal with invalid servings",
        plan=fixture.plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc_invalid_term = [{
        "call_id": "c_bad",
        "function": {
            "name": "propose_replace_meal",
            "arguments": json.dumps({
                "day": "Monday",
                "meal_type": "breakfast",
                "recipe_id": "rec_berry_oatmeal",
                "servings": 0,  # Invalid: servings must be positive (>= 1)
            }),
        },
    }]

    provider = MockLLMProvider([make_completion(tool_calls=tc_invalid_term)])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)
    meta = resp.metadata_dict

    assert meta["status"] == "protocol_error"
    assert meta["model_response_turns"] == 1
    assert meta["model_issued_tool_calls"] == 1
    assert meta["terminal_action_attempts"] == 1
    assert meta["invalid_tool_calls"] == 1
    assert "Invalid arguments for propose_replace_meal" in resp.rationale


def test_condition_c_agent_multiple_tool_calls_terminates(catalog_data, plan_fixtures):
    """Condition C multiple tool calls terminates with unsupported_multiple_tool_calls and counts all calls."""
    ingredients, recipes = catalog_data
    fixture = plan_fixtures["fixture_standard"]
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Multiple tool calls test",
        plan=fixture.plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc_multi = [
        {
            "call_id": "c1",
            "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "dinner"})},
        },
        {
            "call_id": "c2",
            "function": {"name": "inspect_recipe", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})},
        },
    ]

    provider = MockLLMProvider([make_completion(tool_calls=tc_multi)])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)
    meta = resp.metadata_dict

    assert meta["status"] == "unsupported_multiple_tool_calls"
    assert meta["model_response_turns"] == 1
    assert meta["model_issued_tool_calls"] == 2
    assert meta["model_issued_queries"] == 2
    assert meta["invalid_tool_calls"] == 2
    assert meta["rejected_inspection_calls"] == 2


def test_condition_c_agent_provider_failure_does_not_increment_response_turns(catalog_data, plan_fixtures):
    """Condition C records provider failure without incrementing model_response_turns."""
    ingredients, recipes = catalog_data
    fixture = plan_fixtures["fixture_standard"]
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Provider failure test",
        plan=fixture.plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc_query = [{
        "call_id": "c1",
        "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "dinner"})},
    }]

    class FailingSecondTurnProvider:
        def __init__(self):
            self.turn = 0

        def complete(self, **kwargs):
            self.turn += 1
            if self.turn == 1:
                return make_completion(tool_calls=tc_query)
            raise RuntimeError("Upstream provider 503 Service Unavailable")

    agent = ConditionCAgent(provider=FailingSecondTurnProvider())
    resp = agent.propose_action(context=context_res, inspector=builder)
    meta = resp.metadata_dict

    assert meta["status"] == "error"
    assert meta["provider_api_attempts"] == 2
    assert meta["infrastructure_failures"] == 1
    assert meta["model_response_turns"] == 1  # Second turn failed before response
    assert meta["backend_data_retrievals"] == 1


# =============================================================================
# 6. INTEGRATION WITH EXPERIMENT RUNNER
# =============================================================================

def test_experiment_runner_populates_v3_telemetry(catalog_data, plan_fixtures, benchmark_tasks):
    """ExperimentRunner populates all 11 Protocol v3 counters in RunRecord and RunMetrics."""
    ingredients, recipes = catalog_data
    runner = ExperimentRunner(
        fixtures=plan_fixtures,
        tasks=benchmark_tasks,
        catalog=recipes,
        ingredients=ingredients,
        pricing=None,
        experiment_run_id="test_v3_runner",
        protocol_version="v3",
    )

    task = benchmark_tasks[0]  # First task
    rec = runner.run_task(task=task, condition_id="C")

    # Verify RunMetrics contains v3 telemetry
    m = rec.metrics
    assert "model_response_turns" in m
    assert "provider_api_attempts" in m
    assert "infrastructure_failures" in m
    assert "model_issued_tool_calls" in m
    assert "runtime_dispatched_tool_calls" in m
    assert "successful_tool_operations" in m
    assert "model_issued_queries" in m
    assert "backend_data_retrievals" in m
    assert "cache_hits" in m
    assert "invalid_tool_calls" in m
    assert "terminal_action_attempts" in m

    # Verify RunRecord contains v3 telemetry
    assert rec.model_response_turns is not None
    assert rec.provider_api_attempts is not None
    assert rec.infrastructure_failures is not None
    assert rec.model_issued_tool_calls is not None
    assert rec.model_issued_queries is not None
    assert rec.backend_data_retrievals is not None
    assert rec.cache_hits is not None
    assert rec.terminal_action_attempts is not None

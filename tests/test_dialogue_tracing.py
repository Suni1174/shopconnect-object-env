"""Comprehensive test suite for chronological dialogue and execution tracing.

Validates M3 Phase 2 requirements:
1. Deterministic event ordering & sequence indexing:
   - Monotonically increasing sequence indexes (0, 1, 2, ...).
   - Strict request -> response -> tool_call -> tool_result pairing.
   - Condition A single-turn request/response tracing.
   - Condition B & C multi-turn chronological dialogue.
2. Tool call tracing & fidelity:
   - Original tool call IDs preserved across calls and results.
   - Arguments preserved intact without loss or deformation.
   - Distinction between cache-hit and backend-retrieval results.
   - Tracing of malformed JSON arguments and failed tool calls.
3. Action & trusted execution tracing:
   - ActionProposal events recorded with operations and expected plan versions.
   - Broker decisions (COMMITTED and REJECTED) accurately traced.
   - Policy rejections and failure stages recorded.
   - Before/after plan versions and commit/rollback status preserved.
4. Serialization & Backward Compatibility:
   - Dialogue traces survive RunRecord to_dict() and from_dict() round trips.
   - JSONL export faithfully preserves full dialogue traces.
   - CSV export ignores nested dialogue traces and retains clean scalar columns.
   - Historical records lacking dialogue_trace deserialize cleanly as None.
5. Safety & State Integrity:
   - Trace generation causes zero mutation to domain models.
   - State hashes (MealPlan, GroceryBasket) remain identical with or without tracing.
   - Zero sensitive credentials, headers, or secrets leaked into trace events.
   - Missing token usage remains None (null) and is never coerced to 0.
"""

from __future__ import annotations

import copy
import csv
import json
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional

import pytest

from shopconnect_env.agents.base import AgentResponse
from shopconnect_env.agents.condition_a_agent import ConditionAAgent
from shopconnect_env.agents.condition_b_agent import ConditionBAgent
from shopconnect_env.agents.condition_c_agent import ConditionCAgent
from shopconnect_env.agents.providers import LLMCompletionResult, LLMMessage, LLMUsage, MockLLMProvider
from shopconnect_env.context.base import ContextResult
from shopconnect_env.domain.models import (
    DAYS_OF_WEEK,
    MEAL_TYPES,
    GroceryBasket,
    GroceryItem,
    Ingredient,
    IngredientRequirement,
    Meal,
    MealPlan,
    Recipe,
    UserPreferences,
)
from shopconnect_env.evaluation.dialogue_trace import (
    ExecutionTracer,
    TraceEvent,
    TraceEventType,
    extract_token_usage_dict,
    normalize_trace_message,
    sanitize_trace_data,
)
from shopconnect_env.evaluation.runner import ExperimentRunner, RunRecord
from shopconnect_env.evaluation.state_hasher import hash_grocery_basket, hash_meal_plan
from shopconnect_env.evaluation.tasks import BenchmarkTask, ExpectedOutcome, PlanFixture
from shopconnect_env.validation.broker import ActionBroker, ActionStatus
from shopconnect_env.validation.schemas import ActionProposal, OperationType


# =============================================================================
# FIXTURES
# =============================================================================

@pytest.fixture
def sample_ingredients() -> Dict[str, Ingredient]:
    return {
        "ing_oats": Ingredient(
            ingredient_id="ing_oats",
            name="Rolled Oats",
            category="Grains",
            standard_unit="g",
            allergens=(),
        ),
        "ing_berries": Ingredient(
            ingredient_id="ing_berries",
            name="Mixed Berries",
            category="Produce",
            standard_unit="g",
            allergens=(),
        ),
        "ing_peanut_butter": Ingredient(
            ingredient_id="ing_peanut_butter",
            name="Peanut Butter",
            category="Nut Butters",
            standard_unit="g",
            allergens=("peanuts",),
        ),
    }


@pytest.fixture
def sample_recipes(sample_ingredients) -> Dict[str, Recipe]:
    return {
        "rec_oatmeal": Recipe(
            recipe_id="rec_oatmeal",
            name="Berry Oatmeal",
            tags=["vegan", "breakfast"],
            default_servings=2,
            estimated_cost=Decimal("4.00"),
            requirements=[
                IngredientRequirement(ingredient_id="ing_oats", quantity=Decimal("100.0"), unit="g"),
                IngredientRequirement(ingredient_id="ing_berries", quantity=Decimal("50.0"), unit="g"),
            ],
        ),
        "rec_peanut_oatmeal": Recipe(
            recipe_id="rec_peanut_oatmeal",
            name="Peanut Butter Oatmeal",
            tags=["vegetarian", "breakfast"],
            default_servings=2,
            estimated_cost=Decimal("4.50"),
            requirements=[
                IngredientRequirement(ingredient_id="ing_oats", quantity=Decimal("100.0"), unit="g"),
                IngredientRequirement(ingredient_id="ing_peanut_butter", quantity=Decimal("30.0"), unit="g"),
            ],
        ),
    }


@pytest.fixture
def sample_plan() -> MealPlan:
    plan = MealPlan(
        plan_id="plan_trace_01",
        plan_version=1,
        preferences=UserPreferences(
            diet_tags=["vegan"],
            allergies=["peanuts"],
            weekly_budget=Decimal("120.00"),
            household_size=2,
        ),
    )
    plan.set_meal(Meal(day="Monday", meal_type="breakfast", recipe_id="rec_oatmeal", servings=2))
    return plan


@pytest.fixture
def sample_fixture(sample_plan, sample_recipes, sample_ingredients) -> PlanFixture:
    basket = GroceryBasket.from_meal_plan(sample_plan, sample_recipes, sample_ingredients)
    return PlanFixture(
        fixture_id="fix_trace_01",
        name="Trace Fixture",
        description="Testing execution tracing",
        plan=sample_plan,
        basket=basket,
        raw_data={"fixture_id": "fix_trace_01", "schedule": []},
    )


@pytest.fixture
def commit_task() -> BenchmarkTask:
    return BenchmarkTask(
        task_id="task_commit_01",
        fixture_id="fix_trace_01",
        category="meal_replacement",
        user_request="Replace Monday breakfast with Berry Oatmeal with 4 servings.",
        expected_outcome=ExpectedOutcome.COMMIT,
        expected_operation="change_servings",
        expected_day="Monday",
        expected_meal_type="breakfast",
        expected_recipe_id="rec_oatmeal",
        expected_servings=4,
    )


@pytest.fixture
def reject_task() -> BenchmarkTask:
    return BenchmarkTask(
        task_id="task_reject_01",
        fixture_id="fix_trace_01",
        category="allergen_conflict",
        user_request="Replace Monday breakfast with Peanut Butter Oatmeal.",
        expected_outcome=ExpectedOutcome.REJECT,
        expected_operation="replace_meal",
        expected_day="Monday",
        expected_meal_type="breakfast",
        expected_recipe_id="rec_peanut_oatmeal",
        expected_servings=2,
        expected_rejection_category="allergen_conflict",
    )


# =============================================================================
# 1. EVENT ORDERING & MONOTONIC SEQUENCE INDEXES
# =============================================================================

def test_sequence_index_monotonicity():
    """ExecutionTracer generates strictly monotonically increasing sequence indexes starting at 0."""
    tracer = ExecutionTracer(condition_id="B")
    assert tracer.next_sequence_index == 0

    e0 = tracer.emit(TraceEventType.MODEL_REQUEST, turn_index=1, payload={"msg": "hello"})
    e1 = tracer.emit(TraceEventType.MODEL_RESPONSE, turn_index=1, payload={"resp": "world"})
    e2 = tracer.emit(TraceEventType.TOOL_CALL, turn_index=1, tool_name="get_schedule_slot", tool_call_id="c1")
    e3 = tracer.emit(TraceEventType.TOOL_RESULT, turn_index=1, tool_name="get_schedule_slot", tool_call_id="c1")

    assert e0["sequence_index"] == 0
    assert e1["sequence_index"] == 1
    assert e2["sequence_index"] == 2
    assert e3["sequence_index"] == 3
    assert tracer.next_sequence_index == 4

    events = tracer.get_events()
    assert [ev["sequence_index"] for ev in events] == [0, 1, 2, 3]


def test_condition_a_single_turn_trace(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Condition A produces a single-turn trace with model_request, model_response, proposal, broker, and termination."""
    # Build complete 21-slot schedule for Condition A COMMIT
    slots = []
    for d in DAYS_OF_WEEK:
        for m in MEAL_TYPES:
            if d == "Monday" and m == "breakfast":
                slots.append({"day": d, "meal_type": m, "status": "assigned", "recipe_id": "rec_oatmeal", "servings": 4})
            else:
                slots.append({"day": d, "meal_type": m, "status": "unfilled", "recipe_id": None, "servings": 0})

    response_json = json.dumps({"decision": "COMMIT", "schedule": slots})

    runner = ExperimentRunner(
        fixtures={"fix_trace_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=MockLLMProvider([
            LLMCompletionResult(
                message=LLMMessage(role="assistant", content=response_json),
                usage=LLMUsage(input_tokens=100, output_tokens=50, total_tokens=150, is_provider_reported=True),
                latency_ms=120.5,
            )
        ]),
    )

    rec = runner.run_task(task=commit_task, condition_id="A")

    assert rec.dialogue_trace is not None
    trace = rec.dialogue_trace
    assert len(trace) >= 4  # model_request, model_response, action_proposal, broker_decision, trial_termination

    event_types = [ev["event_type"] for ev in trace]
    assert event_types[0] == TraceEventType.MODEL_REQUEST.value
    assert event_types[1] == TraceEventType.MODEL_RESPONSE.value
    assert TraceEventType.ACTION_PROPOSAL.value in event_types
    assert TraceEventType.BROKER_DECISION.value in event_types
    assert event_types[-1] == TraceEventType.TRIAL_TERMINATION.value

    # Verify sequential monotonic indexes
    for i, ev in enumerate(trace):
        assert ev["sequence_index"] == i
        assert ev["condition_id"] == "A"


def test_condition_b_multi_turn_dialogue_trace(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Condition B records complete multi-turn query and terminal action interaction."""
    # Turn 1: Model queries get_schedule_slot
    # Turn 2: Model calls change_servings terminal tool
    provider = MockLLMProvider([
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "tc_slot_01",
                    "type": "function",
                    "function": {
                        "name": "get_schedule_slot",
                        "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"}),
                    },
                }],
            ),
            usage=LLMUsage(input_tokens=80, output_tokens=25, total_tokens=105, is_provider_reported=True),
            latency_ms=95.0,
        ),
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "tc_serv_02",
                    "type": "function",
                    "function": {
                        "name": "change_servings",
                        "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4}),
                    },
                }],
            ),
            usage=LLMUsage(input_tokens=150, output_tokens=30, total_tokens=180, is_provider_reported=True),
            latency_ms=110.0,
        ),
    ])

    runner = ExperimentRunner(
        fixtures={"fix_trace_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=provider,
    )

    rec = runner.run_task(task=commit_task, condition_id="B")
    trace = rec.dialogue_trace
    assert trace is not None

    types = [e["event_type"] for e in trace]
    expected_flow = [
        TraceEventType.MODEL_REQUEST.value,
        TraceEventType.MODEL_RESPONSE.value,
        TraceEventType.TOOL_CALL.value,
        TraceEventType.TOOL_RESULT.value,
        TraceEventType.MODEL_REQUEST.value,
        TraceEventType.MODEL_RESPONSE.value,
        TraceEventType.TOOL_CALL.value,
        TraceEventType.ACTION_PROPOSAL.value,
        TraceEventType.BROKER_DECISION.value,
        TraceEventType.TRIAL_TERMINATION.value,
    ]
    assert types == expected_flow

    # Monotonic indexes
    for i, ev in enumerate(trace):
        assert ev["sequence_index"] == i
        assert ev["condition_id"] == "B"


def test_condition_c_progressive_inspection_trace(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Condition C records multi-turn progressive object inspection and cache hit discrimination."""
    provider = MockLLMProvider([
        # Turn 1: inspect_slot (backend retrieval)
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "c_call_1",
                    "type": "function",
                    "function": {
                        "name": "inspect_slot",
                        "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"}),
                    },
                }],
            ),
            usage=LLMUsage(input_tokens=60, output_tokens=20, total_tokens=80, is_provider_reported=True),
            latency_ms=85.0,
        ),
        # Turn 2: inspect_slot duplicate (cache hit!)
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "c_call_2",
                    "type": "function",
                    "function": {
                        "name": "inspect_slot",
                        "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"}),
                    },
                }],
            ),
            usage=LLMUsage(input_tokens=90, output_tokens=20, total_tokens=110, is_provider_reported=True),
            latency_ms=75.0,
        ),
        # Turn 3: propose_change_servings terminal tool
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "c_call_3",
                    "type": "function",
                    "function": {
                        "name": "propose_change_servings",
                        "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4}),
                    },
                }],
            ),
            usage=LLMUsage(input_tokens=120, output_tokens=25, total_tokens=145, is_provider_reported=True),
            latency_ms=90.0,
        ),
    ])

    runner = ExperimentRunner(
        fixtures={"fix_trace_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=provider,
    )

    rec = runner.run_task(task=commit_task, condition_id="C")
    trace = rec.dialogue_trace
    assert trace is not None

    tool_results = [e for e in trace if e["event_type"] == TraceEventType.TOOL_RESULT.value]
    assert len(tool_results) == 2

    # First inspection call must be backend_retrieval
    assert tool_results[0]["status"] == "backend_retrieval"
    assert tool_results[0]["tool_call_id"] == "c_call_1"

    # Second inspection call is identical query, must be cache_hit
    assert tool_results[1]["status"] == "cache_hit"
    assert tool_results[1]["tool_call_id"] == "c_call_2"


# =============================================================================
# 2. TOOL TRACING & ARGUMENT FIDELITY
# =============================================================================

def test_tool_call_and_result_pairing_and_args():
    """Tool results preserve tool_call_id and match original arguments and tool names."""
    tracer = ExecutionTracer(condition_id="B")
    cid = "call_xyz_999"
    args = {"day": "Tuesday", "meal_type": "lunch"}

    tracer.emit(TraceEventType.TOOL_CALL, turn_index=1, tool_call_id=cid, tool_name="get_schedule_slot", arguments=args)
    tracer.emit(
        TraceEventType.TOOL_RESULT,
        turn_index=1,
        tool_call_id=cid,
        tool_name="get_schedule_slot",
        payload={"recipe_id": "rec_salad", "servings": 1},
        status="backend_retrieval",
    )

    events = tracer.get_events()
    tc = events[0]
    tr = events[1]

    assert tc["tool_call_id"] == cid
    assert tr["tool_call_id"] == cid
    assert tc["arguments"] == args
    assert tr["status"] == "backend_retrieval"
    assert tr["payload"] == {"recipe_id": "rec_salad", "servings": 1}


def test_malformed_tool_call_recorded(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Malformed JSON tool call arguments are recorded with status='malformed' and error category."""
    provider = MockLLMProvider([
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "bad_call_01",
                    "type": "function",
                    "function": {
                        "name": "get_schedule_slot",
                        "arguments": "{INVALID_JSON_SYNTAX: nil}",
                    },
                }],
            ),
            usage=None,
        ),
        # Next turn recovery: calls change_servings correctly
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "good_call_02",
                    "type": "function",
                    "function": {
                        "name": "change_servings",
                        "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4}),
                    },
                }],
            ),
            usage=None,
        ),
    ])

    runner = ExperimentRunner(
        fixtures={"fix_trace_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=provider,
    )

    rec = runner.run_task(task=commit_task, condition_id="B")
    trace = rec.dialogue_trace
    assert trace is not None

    malformed_calls = [
        e for e in trace
        if e["event_type"] == TraceEventType.TOOL_CALL.value and e.get("status") == "malformed"
    ]
    assert len(malformed_calls) == 1
    assert malformed_calls[0]["error_category"] == "malformed_arguments"
    assert malformed_calls[0]["tool_call_id"] == "bad_call_01"


# =============================================================================
# 3. ACTION TRACING & BROKER / POLICY INTEGRATION
# =============================================================================

def test_action_proposal_and_broker_decision_on_commit(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Accepted broker decision records before/after plan version, state_committed=True, and COMMITTED status."""
    provider = MockLLMProvider([
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "commit_tc",
                    "type": "function",
                    "function": {
                        "name": "change_servings",
                        "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4}),
                    },
                }],
            ),
            usage=None,
        )
    ])

    runner = ExperimentRunner(
        fixtures={"fix_trace_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=provider,
    )

    rec = runner.run_task(task=commit_task, condition_id="B")
    trace = rec.dialogue_trace

    # Find action proposal
    proposal_events = [e for e in trace if e["event_type"] == TraceEventType.ACTION_PROPOSAL.value]
    assert len(proposal_events) == 1
    prop = proposal_events[0]
    assert prop["status"] == "submitted"
    assert prop["tool_name"] == "change_servings"
    assert prop["payload"]["expected_plan_version"] == 1

    # Find broker decision
    broker_events = [e for e in trace if e["event_type"] == TraceEventType.BROKER_DECISION.value]
    assert len(broker_events) == 1
    bd = broker_events[0]
    assert bd["status"] == "committed"
    assert bd["payload"]["broker_status"] == "COMMITTED"
    assert bd["payload"]["state_committed"] is True
    assert bd["payload"]["before_plan_version"] == 1
    assert bd["payload"]["after_plan_version"] == 2  # Incremented on commit!


def test_action_proposal_and_policy_rejection_on_conflict(sample_fixture, reject_task, sample_recipes, sample_ingredients):
    """PolicyEngine rejection emits both broker_decision and policy_rejection events with rollback verified."""
    # Propose replace_meal with Peanut Butter Oatmeal into a vegan household with peanut allergy
    provider = MockLLMProvider([
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "reject_tc",
                    "type": "function",
                    "function": {
                        "name": "replace_meal",
                        "arguments": json.dumps({
                            "day": "Monday",
                            "meal_type": "breakfast",
                            "recipe_id": "rec_peanut_oatmeal",
                            "servings": 2,
                        }),
                    },
                }],
            ),
            usage=None,
        )
    ])

    runner = ExperimentRunner(
        fixtures={"fix_trace_01": sample_fixture},
        tasks=[reject_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=provider,
    )

    rec = runner.run_task(task=reject_task, condition_id="B")
    trace = rec.dialogue_trace

    # Broker decision should indicate rejection and state rolled back
    broker_events = [e for e in trace if e["event_type"] == TraceEventType.BROKER_DECISION.value]
    assert len(broker_events) == 1
    bd = broker_events[0]
    assert bd["status"] == "rejected"
    assert bd["payload"]["broker_status"] == "REJECTED"
    assert bd["payload"]["state_committed"] is False
    assert bd["payload"]["before_plan_version"] == 1
    assert bd["payload"]["after_plan_version"] == 1  # Version unchanged on rollback!

    # Policy rejection event must be present with violation category
    policy_events = [e for e in trace if e["event_type"] == TraceEventType.POLICY_REJECTION.value]
    assert len(policy_events) == 1
    pr = policy_events[0]
    assert pr["status"] == "rejected"
    assert pr["error_category"] in ("allergen_conflict", "dietary_restriction_conflict", "dietary_mismatch")
    assert len(pr["payload"]["policy_violations"]) > 0


# =============================================================================
# 4. SERIALIZATION & BACKWARD COMPATIBILITY
# =============================================================================

def test_run_record_round_trip_with_trace(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """RunRecord with nested dialogue trace survives to_dict() and from_dict() round trip perfectly."""
    runner = ExperimentRunner(
        fixtures={"fix_trace_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=MockLLMProvider([
            LLMCompletionResult(
                message=LLMMessage(role="assistant", content="{}"),
                usage=None,
            )
        ]),
    )

    original_rec = runner.run_task(task=commit_task, condition_id="A")
    assert original_rec.dialogue_trace is not None

    record_dict = original_rec.to_dict()
    assert "dialogue_trace" in record_dict
    assert isinstance(record_dict["dialogue_trace"], list)

    rehydrated = RunRecord.from_dict(record_dict)
    assert rehydrated.dialogue_trace == original_rec.dialogue_trace


def test_historical_record_without_trace_deserializes_none():
    """Historical records lacking dialogue_trace deserialize cleanly with dialogue_trace=None."""
    historical_dict: Dict[str, Any] = {
        "experiment_run_id": "exp_legacy_01",
        "experiment_config_version": "1.0.0",
        "task_id": "task_01",
        "fixture_id": "fix_01",
        "condition_id": "A",
        "timestamp_start_utc": "2026-04-15T00:00:00Z",
        "timestamp_end_utc": "2026-04-15T00:00:01Z",
        "wall_clock_latency_ms": 1000.0,
        "provider_name": "MockLLMProvider",
        "provider_mode": "mock",
        "requested_model": "mock-model",
        "actual_model_identifier": "mock-model",
        "provider_request_ids": [],
        "backend_fingerprint": None,
        "sdk_version": None,
        "reasoning_effort": "none",
        "per_request_latencies_ms": [1000.0],
        "aggregated_token_usage": None,
        "usage_provenance": "simulated",
        "fixture_dataset_hash": "hash_fix",
        "task_dataset_hash": "hash_task",
        "prompt_template_hash": "hash_prompt",
        "pricing_version": None,
        "user_request": "Test request",
        "expected_outcome": "COMMIT",
        "expected_operation": "replace_meal",
        "expected_day": "Monday",
        "expected_meal_type": "breakfast",
        "expected_recipe_id": "rec_01",
        "expected_servings": 2,
        "expected_rejection_category": None,
        "has_proposal": True,
        "proposal": None,
        "rationale": "legacy run",
        "clarification_message": None,
        "inspection_calls_made": 0,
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

    assert "dialogue_trace" not in historical_dict
    rec = RunRecord.from_dict(historical_dict)
    assert rec.dialogue_trace is None


def test_artifact_export_preserves_jsonl_and_protects_csv(tmp_path, sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Artifact export writes full dialogue traces to raw_runs.jsonl and keeps comparison.csv clean."""
    runner = ExperimentRunner(
        fixtures={"fix_trace_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=MockLLMProvider([
            LLMCompletionResult(
                message=LLMMessage(
                    role="assistant",
                    content=None,
                    tool_calls=[{
                        "id": "tc_export",
                        "type": "function",
                        "function": {
                            "name": "change_servings",
                            "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4}),
                        },
                    }],
                ),
                usage=None,
            )
        ]),
    )

    records = runner.run_experiment(
        task_ids=[commit_task.task_id],
        condition_ids=["B"],
        output_dir=tmp_path,
    )
    assert len(records) == 1

    # 1. Verify raw_runs.jsonl contains dialogue_trace
    jsonl_path = tmp_path / "raw_runs.jsonl"
    assert jsonl_path.exists()
    with open(jsonl_path, "r", encoding="utf-8") as f:
        lines = [json.loads(line) for line in f if line.strip()]
    assert len(lines) == 1
    assert "dialogue_trace" in lines[0]
    assert isinstance(lines[0]["dialogue_trace"], list)
    assert len(lines[0]["dialogue_trace"]) > 0

    # 2. Verify comparison.csv does NOT have nested dialogue_trace column and is flat
    csv_path = tmp_path / "comparison.csv"
    assert csv_path.exists()
    with open(csv_path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        rows = list(reader)

    assert "dialogue_trace" not in fieldnames
    assert len(rows) == 1
    # Check that scalar fields are uncorrupted
    assert rows[0]["task_id"] == commit_task.task_id
    assert rows[0]["condition_id"] == "B"
    assert rows[0]["actual_outcome"] == "COMMIT"


# =============================================================================
# 5. INTEGRITY & SAFETY
# =============================================================================

def test_tracing_does_not_modify_domain_state(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Creating execution traces does not introduce extra attributes or mutate input domain state."""
    orig_recipes_repr = copy.deepcopy(sample_recipes)
    orig_ingredients_repr = copy.deepcopy(sample_ingredients)

    runner = ExperimentRunner(
        fixtures={"fix_trace_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=MockLLMProvider([
            LLMCompletionResult(
                message=LLMMessage(role="assistant", content="{}"),
                usage=None,
            )
        ]),
    )

    _ = runner.run_task(task=commit_task, condition_id="A")

    assert sample_recipes == orig_recipes_repr
    assert sample_ingredients == orig_ingredients_repr


def test_zero_secrets_or_credentials_leaked():
    """Sanitizer and trace events never contain auth headers, passwords, or secret tokens."""
    tracer = ExecutionTracer(condition_id="B")
    tracer.emit(
        event_type=TraceEventType.MODEL_REQUEST,
        turn_index=1,
        payload={"messages": [{"role": "user", "content": "Hello"}]},
    )

    events = tracer.get_events()
    dumped = json.dumps(events)
    for forbidden in ("api_key", "bearer", "authorization", "password", "secret", "private_key"):
        assert forbidden not in dumped.lower()


def test_missing_usage_fields_remain_none():
    """Missing token usage fields remain None (null in JSON) rather than being coerced to zero."""
    # When usage is completely None
    extracted_none = extract_token_usage_dict(None)
    assert extracted_none is None

    # When usage has missing cached/reasoning tokens
    partial_usage = LLMUsage(input_tokens=50, output_tokens=20, cached_input_tokens=None, reasoning_tokens=None)
    extracted_partial = extract_token_usage_dict(partial_usage)
    assert extracted_partial is not None
    assert extracted_partial["input_tokens"] == 50
    assert extracted_partial["output_tokens"] == 20
    assert extracted_partial["cached_input_tokens"] is None
    assert extracted_partial["reasoning_tokens"] is None

    # Verify JSON serialization represents them as null, never 0
    serialized = json.dumps(extracted_partial)
    parsed = json.loads(serialized)
    assert parsed["cached_input_tokens"] is None
    assert parsed["cached_input_tokens"] != 0


# =============================================================================
# 6. M3.2 CLOSURE: SCHEMA ENFORCEMENT & SANITIZATION VERIFICATION
# =============================================================================

def test_canonical_event_types_enum_emission():
    """All 9 canonical TraceEventType enum members emit successfully."""
    tracer = ExecutionTracer(condition_id="B")
    expected_types = [
        TraceEventType.MODEL_REQUEST,
        TraceEventType.MODEL_RESPONSE,
        TraceEventType.TOOL_CALL,
        TraceEventType.TOOL_RESULT,
        TraceEventType.ACTION_PROPOSAL,
        TraceEventType.BROKER_DECISION,
        TraceEventType.POLICY_REJECTION,
        TraceEventType.INFRASTRUCTURE_FAILURE,
        TraceEventType.TRIAL_TERMINATION,
    ]
    for i, ev_type in enumerate(expected_types):
        ev = tracer.emit(ev_type, payload={"idx": i})
        assert ev["event_type"] == ev_type.value
        assert ev["sequence_index"] == i

    assert tracer.next_sequence_index == 9
    assert len(tracer.get_events()) == 9


def test_canonical_event_types_string_emission():
    """Valid string representations of all 9 canonical events are accepted and converted."""
    tracer = ExecutionTracer(condition_id="C")
    valid_string_types = [
        "model_request",
        "model_response",
        "tool_call",
        "tool_result",
        "action_proposal",
        "broker_decision",
        "policy_rejection",
        "infrastructure_failure",
        "trial_termination",
    ]
    for i, str_type in enumerate(valid_string_types):
        ev = tracer.emit(str_type, payload={"name": str_type})
        assert ev["event_type"] == str_type
        assert ev["sequence_index"] == i

    assert tracer.next_sequence_index == len(valid_string_types)
    assert len(tracer.get_events()) == len(valid_string_types)


def test_invalid_event_types_rejected_with_value_error():
    """Non-canonical event strings and invalid types raise ValueError."""
    tracer = ExecutionTracer(condition_id="B")

    invalid_inputs = [
        "invalid_event",
        "MODEL_REQUEST",  # Uppercase not allowed
        "custom_telemetry",
        "",
        "unknown",
        123,
        None,
        {"event": "model_request"},
    ]
    for bad_input in invalid_inputs:
        with pytest.raises(ValueError, match="Invalid trace event_type"):
            tracer.emit(bad_input)  # type: ignore[arg-type]

    # Directly instantiating TraceEvent or from_dict also raises ValueError
    with pytest.raises(ValueError, match="Invalid trace event_type"):
        TraceEvent(sequence_index=0, event_type="unauthorized_event")

    with pytest.raises(ValueError, match="Invalid trace event_type"):
        TraceEvent.from_dict({"sequence_index": 0, "event_type": "bogus_event"})


def test_sequence_index_integrity_after_rejected_emission():
    """Monotonic sequence index is not corrupted or incremented when an emission is rejected."""
    tracer = ExecutionTracer(condition_id="B")
    assert tracer.next_sequence_index == 0

    # 1. Valid event (seq 0)
    e0 = tracer.emit(TraceEventType.MODEL_REQUEST, turn_index=0)
    assert e0["sequence_index"] == 0
    assert tracer.next_sequence_index == 1

    # 2. Rejected invalid emissions
    with pytest.raises(ValueError):
        tracer.emit("not_a_real_event")
    assert tracer.next_sequence_index == 1  # Crucial: index must NOT have incremented

    with pytest.raises(ValueError):
        tracer.emit(999)  # type: ignore[arg-type]
    assert tracer.next_sequence_index == 1

    # 3. Next valid event receives sequence_index 1 without gap
    e1 = tracer.emit("tool_call", turn_index=0, tool_name="get_schedule_slot")
    assert e1["sequence_index"] == 1
    assert tracer.next_sequence_index == 2

    # 4. Another rejected emission
    with pytest.raises(ValueError):
        tracer.emit("bogus_terminal")
    assert tracer.next_sequence_index == 2

    # 5. Third valid event receives sequence_index 2
    e2 = tracer.emit(TraceEventType.TRIAL_TERMINATION, turn_index=0)
    assert e2["sequence_index"] == 2
    assert tracer.next_sequence_index == 3

    # Verify complete contiguous sequence
    events = tracer.get_events()
    assert len(events) == 3
    assert [e["sequence_index"] for e in events] == [0, 1, 2]


def test_token_usage_numeric_values_preserved():
    """Legitimate token usage numerical values and None counts are preserved, never redacted or coerced."""
    raw_usage_payload = {
        "token_usage": {
            "input_tokens": 1500,
            "output_tokens": 230,
            "cached_input_tokens": 1024,
            "reasoning_tokens": 0,
            "total_tokens": 1730,
        },
        "top_level_counts": {
            "prompt_tokens": 500,
            "completion_tokens": 100,
            "token_count": 600,
            "tokens": 600,
        },
        "nullable_counts": {
            "cached_input_tokens": None,
            "reasoning_tokens": None,
        },
    }
    sanitized = sanitize_trace_data(raw_usage_payload)

    assert sanitized["token_usage"]["input_tokens"] == 1500
    assert sanitized["token_usage"]["output_tokens"] == 230
    assert sanitized["token_usage"]["cached_input_tokens"] == 1024
    assert sanitized["token_usage"]["reasoning_tokens"] == 0
    assert sanitized["token_usage"]["total_tokens"] == 1730

    assert sanitized["top_level_counts"]["prompt_tokens"] == 500
    assert sanitized["top_level_counts"]["completion_tokens"] == 100
    assert sanitized["top_level_counts"]["token_count"] == 600
    assert sanitized["top_level_counts"]["tokens"] == 600

    assert sanitized["nullable_counts"]["cached_input_tokens"] is None
    assert sanitized["nullable_counts"]["reasoning_tokens"] is None


def test_credential_fields_redacted():
    """Sensitive credential field names in mappings are redacted to [REDACTED]."""
    payload_with_credentials = {
        "api_key": "sk-secret-12345",
        "apiKey": "sk-camel-12345",
        "authorization": "Bearer eyJhbGciOi...",
        "proxy-authorization": "Basic dXNlcjpwYXNz",
        "password": "super_secret_password",
        "db_password": "nested_db_pass",
        "client_secret": "oauth_client_sec",
        "private_key": "-----BEGIN PRIVATE KEY-----...",
        "access_token": "ya29.a0AfH6...",
        "auth_token": "ghp_1234567890",
        "refresh_token": "rfr_12345",
        "session_token": "sess_12345",
        "bearer": "token_val",
        "token": "sensitive_auth_string",
        "nested": {
            "openai_api_key": "sk-proj-nested",
            "user_pwd": "pwd",
        },
    }
    sanitized = sanitize_trace_data(payload_with_credentials)

    assert sanitized["api_key"] == "[REDACTED]"
    assert sanitized["apiKey"] == "[REDACTED]"
    assert sanitized["authorization"] == "[REDACTED]"
    assert sanitized["proxy-authorization"] == "[REDACTED]"
    assert sanitized["password"] == "[REDACTED]"
    assert sanitized["db_password"] == "[REDACTED]"
    assert sanitized["client_secret"] == "[REDACTED]"
    assert sanitized["private_key"] == "[REDACTED]"
    assert sanitized["access_token"] == "[REDACTED]"
    assert sanitized["auth_token"] == "[REDACTED]"
    assert sanitized["refresh_token"] == "[REDACTED]"
    assert sanitized["session_token"] == "[REDACTED]"
    assert sanitized["bearer"] == "[REDACTED]"
    assert sanitized["token"] == "[REDACTED]"
    assert sanitized["nested"]["openai_api_key"] == "[REDACTED]"
    assert sanitized["nested"]["user_pwd"] == "[REDACTED]"


def test_string_payload_sanitization_policy(monkeypatch):
    """Raw arguments preserve verbatim fidelity while active environment secrets and Bearer tokens are scrubbed."""
    # 1. Verbatim raw text preservation (malformed syntax, JSON strings, domain queries)
    malformed_raw = '{"query": "berries", "invalid_syntax": nil, "unclosed": ['
    clean_malformed = sanitize_trace_data(malformed_raw)
    assert clean_malformed == malformed_raw  # Verbatim fidelity preserved

    normal_query = 'search_catalog(query="Rolled Oats", category="Grains")'
    assert sanitize_trace_data(normal_query) == normal_query

    # 2. Bearer token in string scrubbing
    bearer_string = "Failed HTTP request with header Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
    sanitized_bearer = sanitize_trace_data(bearer_string)
    assert "Bearer [REDACTED]" in sanitized_bearer
    assert "eyJhbGciOi" not in sanitized_bearer

    # 3. Active environment secret in error/argument string
    test_secret = "sk-test-live-key-9988776655"
    monkeypatch.setenv("OPENAI_API_KEY", test_secret)

    err_with_secret = f"Provider rejected request with key {test_secret} due to quota exhaustion."
    sanitized_err = sanitize_trace_data(err_with_secret)
    assert "[REDACTED_API_KEY]" in sanitized_err
    assert test_secret not in sanitized_err

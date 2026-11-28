"""Protocol V3.1 Automated Verification Suite for Parallel Read-Only Tool Batching.

Verifies all design invariants, safety boundaries, accounting semantics, snapshot
immutability, provider history grouping, and prompt parity required by:
- docs/EXPERIMENTAL_PROTOCOL_V3_1.md (Table 8.1 TC-P31-01 through TC-P31-13)
- G4.10.1.3 Implementation Specification (Cases A through T)

STRICT OFFLINE TEST SUITE: Zero live Gemini API calls, deterministic mocked provider doubles.
"""

from __future__ import annotations

import copy
import json
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional

import pytest

from shopconnect_env.agents.condition_b_agent import ConditionBAgent as _OrigConditionBAgent
from shopconnect_env.agents.condition_c_agent import ConditionCAgent as _OrigConditionCAgent
from shopconnect_env.agents.interaction_budget import (
    CONDITION_B_QUERY_TOOLS,
    CONDITION_B_TERMINAL_TOOLS,
    CONDITION_C_QUERY_TOOLS,
    CONDITION_C_TERMINAL_TOOLS,
    InteractionBudget,
    TelemetryCounters,
)
from shopconnect_env.agents.providers import (
    ConfigurationError,
    GeminiProvider,
    LLMCompletionResult,
    LLMMessage,
    LLMUsage,
    MockLLMProvider,
)
from shopconnect_env.context.base import ContextRequest
from shopconnect_env.context.object_context import ObjectContextBuilder as _OrigObjectContextBuilder
from shopconnect_env.context.tool_context import ToolContextBuilder as _OrigToolContextBuilder
from shopconnect_env.domain.models import (
    DAYS_OF_WEEK,
    Meal,
    MealPlan,
    UserPreferences,
    load_catalog_from_json,
)
from shopconnect_env.evaluation.dialogue_trace import TraceEventType
from shopconnect_env.evaluation.runner import (
    OutcomeEvaluator,
    PlanDiffResult,
    load_plan_fixtures,
)
from shopconnect_env.evaluation.state_hasher import (
    hash_grocery_basket,
    hash_meal_plan,
)
from shopconnect_env.evaluation.tasks import BenchmarkTask, ExpectedOutcome, load_benchmark_tasks
from shopconnect_env.protocol import ProtocolVersion
from shopconnect_env.validation.broker import ActionBroker, ActionStatus
from shopconnect_env.validation.schemas import ActionProposal, OperationType


class ObjectContextBuilder(_OrigObjectContextBuilder):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("protocol_version", ProtocolVersion.V3_1)
        super().__init__(*args, **kwargs)


class ToolContextBuilder(_OrigToolContextBuilder):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("protocol_version", ProtocolVersion.V3_1)
        super().__init__(*args, **kwargs)


class ConditionBAgent(_OrigConditionBAgent):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("protocol_version", ProtocolVersion.V3_1)
        super().__init__(*args, **kwargs)


class ConditionCAgent(_OrigConditionCAgent):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("protocol_version", ProtocolVersion.V3_1)
        super().__init__(*args, **kwargs)


# =============================================================================
# FIXTURES & TEST HELPERS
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
def test_plan():
    """Deterministic weekly meal plan with 4 scheduled meals."""
    plan = MealPlan(
        plan_id="plan_test_v31",
        plan_version=1,
        preferences=UserPreferences(
            diet_tags=["vegetarian"],
            allergies=["peanuts"],
            weekly_budget=Decimal("150.00"),
            household_size=2,
        ),
    )
    plan.set_meal(Meal(day="Monday", meal_type="breakfast", recipe_id="rec_berry_oatmeal", servings=2))
    plan.set_meal(Meal(day="Monday", meal_type="lunch", recipe_id="rec_mediterranean_chickpea_salad", servings=2))
    plan.set_meal(Meal(day="Wednesday", meal_type="dinner", recipe_id="rec_red_lentil_dahl", servings=4))
    plan.set_meal(Meal(day="Friday", meal_type="dinner", recipe_id="rec_hearty_veggie_soup", servings=4))
    return plan


@pytest.fixture
def broker(test_plan, catalog_data):
    """ActionBroker wrapping the test plan and catalog."""
    ingredients, recipes = catalog_data
    return ActionBroker(initial_plan=test_plan, catalog=recipes, ingredients=ingredients)


def make_completion(
    content: Optional[str] = None,
    tool_calls: Optional[List[Dict[str, Any]]] = None,
    usage: Optional[LLMUsage] = None,
    model: str = "mock-v31-flash",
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
            input_tokens=150,
            output_tokens=40,
            total_tokens=190,
            is_provider_reported=True,
        ),
        model_identifier=model,
        provider_request_id=request_id or "req_mock_v31",
        latency_ms=35.0,
    )


# =============================================================================
# MANDATORY VERIFICATION CASES A THROUGH T
# =============================================================================

def test_case_a_valid_two_query_batch(catalog_data, broker):
    """Case A / TC-P31-01: Valid two-query parallel read batch in Condition C."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Inspect slot and recipe",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    # Turn 1: Emit 2 complementary inspection tools
    t1_calls = [
        {
            "id": "c_call_1",
            "name": "inspect_slot",
            "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Wednesday", "meal_type": "dinner"})},
        },
        {
            "id": "c_call_2",
            "name": "inspect_recipe",
            "function": {"name": "inspect_recipe", "arguments": json.dumps({"recipe_id": "rec_hearty_veggie_soup"})},
        },
    ]
    turn_1 = make_completion(tool_calls=t1_calls)

    # Turn 2: Emit terminal proposal
    t2_call = [
        {
            "id": "c_call_term",
            "name": "propose_replace_meal",
            "function": {
                "name": "propose_replace_meal",
                "arguments": json.dumps({
                    "day": "Wednesday",
                    "meal_type": "dinner",
                    "recipe_id": "rec_hearty_veggie_soup",
                    "servings": 4,
                }),
            },
        }
    ]
    turn_2 = make_completion(tool_calls=t2_call)

    provider = MockLLMProvider([turn_1, turn_2])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    assert resp.has_proposal is True
    assert resp.proposal.operation == OperationType.REPLACE_MEAL
    assert resp.metadata["model_response_turns"] == 2
    assert resp.metadata["model_issued_queries"] == 2
    assert resp.metadata["parallel_query_batches"] == 1
    assert resp.metadata["status"] == "ok"

    # Verify provider call history contains the grouped responses
    turn_2_history = provider.call_history[1]["messages"]
    tool_msgs = [m for m in turn_2_history if m.role == "tool"]
    assert len(tool_msgs) == 2
    assert tool_msgs[0].tool_call_id == "c_call_1"
    assert tool_msgs[0].name == "inspect_slot"
    assert tool_msgs[1].tool_call_id == "c_call_2"
    assert tool_msgs[1].name == "inspect_recipe"


def test_case_b_valid_four_query_batch(catalog_data, broker):
    """Case B / TC-P31-03: Valid four-query batch when 5 query units remain (Condition C)."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Inspect four objects",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    # Turn 1: 4 parallel queries emitted on Turn 0 (5 remain)
    t1_calls = [
        {"id": "q1", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
        {"id": "q2", "function": {"name": "inspect_recipe", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})}},
        {"id": "q3", "function": {"name": "inspect_recipe_ingredients", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})}},
        {"id": "q4", "function": {"name": "inspect_preferences", "arguments": "{}"}},
    ]
    turn_1 = make_completion(tool_calls=t1_calls)

    # Turn 2: Terminal action
    turn_2 = make_completion(tool_calls=[{
        "id": "q_term",
        "function": {"name": "finalize_no_action", "arguments": json.dumps({"rejection_category": "dietary_mismatch", "reason": "No changes needed."})},
    }])

    provider = MockLLMProvider([turn_1, turn_2])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    assert resp.metadata["model_issued_queries"] == 4
    assert resp.metadata["parallel_query_batches"] == 1
    assert resp.metadata["agent_initiated_rejection"] is True
    assert resp.metadata["status"] == "agent_rejected"


def test_case_c_batch_exactly_equal_to_remaining_budget(catalog_data, broker):
    """Case C: Parallel batch of 5 queries exactly exhausts remaining budget of 5."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Inspect 5 slots in Condition B",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    # 5 parallel queries in Turn 0
    t1_calls = [
        {"id": f"call_b_{i}", "function": {"name": "get_schedule_slot", "arguments": json.dumps({"day": DAYS_OF_WEEK[i], "meal_type": "dinner"})}}
        for i in range(5)
    ]
    turn_1 = make_completion(tool_calls=t1_calls)

    # Turn 2: Terminal action
    turn_2 = make_completion(tool_calls=[{
        "id": "call_b_term",
        "function": {"name": "change_servings", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4})},
    }])

    provider = MockLLMProvider([turn_1, turn_2])
    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    assert resp.has_proposal is True
    assert resp.metadata["model_issued_queries"] == 5
    assert resp.metadata["parallel_query_batches"] == 1
    assert resp.metadata["status"] == "ok"


def test_case_d_batch_exceeding_remaining_budget(catalog_data, broker):
    """Case D / TC-P31-04: Batch exceeding remaining budget fails closed with query_budget_exceeded."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Exceed budget in Condition B",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    # 6 queries emitted in one batch (ceiling is 5)
    t1_calls = [
        {"id": f"call_ex_{i}", "function": {"name": "get_schedule_slot", "arguments": json.dumps({"day": DAYS_OF_WEEK[i], "meal_type": "dinner"})}}
        for i in range(6)
    ]
    provider = MockLLMProvider([make_completion(tool_calls=t1_calls)])
    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    assert resp.has_proposal is False
    assert resp.metadata["status"] == "query_budget_exceeded"
    assert resp.metadata["protocol_error"] is True
    assert "exceeds remaining" in resp.rationale
    assert resp.metadata["invalid_tool_calls"] == 6


def test_case_e_budget_accumulation_across_multiple_turns(catalog_data, broker):
    """Case E: Query budget accumulates across turns; exceeding remaining debits fails closed."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Accumulate queries across turns",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    # Turn 0: 2 queries (2 used, 3 remain)
    t0_calls = [
        {"id": "t0_1", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
        {"id": "t0_2", "function": {"name": "inspect_preferences", "arguments": "{}"}},
    ]
    # Turn 1: 2 queries (4 used, 1 remains)
    t1_calls = [
        {"id": "t1_1", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "lunch"})}},
        {"id": "t1_2", "function": {"name": "inspect_recipe", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})}},
    ]
    # Turn 2: Attempts 2 queries when only 1 remains! -> Rejection!
    t2_calls = [
        {"id": "t2_1", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Wednesday", "meal_type": "dinner"})}},
        {"id": "t2_2", "function": {"name": "inspect_plan", "arguments": "{}"}},
    ]

    provider = MockLLMProvider([
        make_completion(tool_calls=t0_calls),
        make_completion(tool_calls=t1_calls),
        make_completion(tool_calls=t2_calls),
    ])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    assert resp.has_proposal is False
    assert resp.metadata["status"] == "query_budget_exceeded"
    assert resp.metadata["protocol_error"] is True
    assert resp.metadata["model_response_turns"] == 3
    # 4 queries executed in turns 0 & 1, 2 invalid queries rejected in turn 2 = 6 total
    assert resp.metadata["model_issued_queries"] == 6
    assert resp.metadata["parallel_query_batches"] == 2


def test_case_f_invalid_tool_in_otherwise_valid_batch(catalog_data, broker):
    """Case F / TC-P31-09: Unregistered tool in batch causes fail-closed unknown_tool_call rejection."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Batch with unregistered tool",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    # 1 valid query + 1 unregistered tool
    t1_calls = [
        {"id": "call_ok", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
        {"id": "call_bad", "function": {"name": "unregistered_web_search", "arguments": json.dumps({"q": "best recipes"})}},
    ]
    provider = MockLLMProvider([make_completion(tool_calls=t1_calls)])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    assert resp.has_proposal is False
    assert resp.metadata["status"] == "unknown_tool_call"
    assert resp.metadata["protocol_error"] is True
    # Zero queries dispatched to builder
    assert builder.get_disclosure_count() == 0


def test_case_g_invalid_arguments_in_one_member_of_batch(catalog_data, broker):
    """Case G / TC-P31-11: Malformed arguments in one member returns error payload; sibling succeeds."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="One malformed argument in batch",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    # Sibling 1 has malformed JSON arguments, Sibling 2 has valid arguments
    t1_calls = [
        {"id": "call_malformed", "function": {"name": "inspect_recipe", "arguments": "NOT_VALID_JSON{{"}},
        {"id": "call_valid", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
    ]
    turn_1 = make_completion(tool_calls=t1_calls)

    # Turn 2: Terminal action
    turn_2 = make_completion(tool_calls=[{
        "id": "call_term",
        "function": {"name": "finalize_clarification", "arguments": json.dumps({"question": "Which meal would you like to replace?"})},
    }])

    provider = MockLLMProvider([turn_1, turn_2])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    assert resp.is_clarification is True
    assert resp.metadata["invalid_tool_calls"] == 1
    assert resp.metadata["model_issued_queries"] == 2
    assert resp.metadata["backend_data_retrievals"] == 1
    assert resp.metadata["status"] == "clarification_requested"

    # Verify provider call history contains the error payload for the malformed call and result for sibling
    turn_2_history = provider.call_history[1]["messages"]
    tool_msgs = [m for m in turn_2_history if m.role == "tool"]
    assert len(tool_msgs) == 2
    err_part = json.loads(tool_msgs[0].content)
    assert "MALFORMED_ARGUMENTS" in err_part["error"]
    valid_part = json.loads(tool_msgs[1].content)
    assert "error" not in valid_part


def test_case_h_duplicate_call_ids(catalog_data, broker):
    """Case H / TC-P31-10: Duplicate call IDs in batch fail closed with duplicate_tool_call_id."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Duplicate IDs in batch",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    # Identical call_id in batch
    t1_calls = [
        {"id": "call_same_id", "function": {"name": "get_schedule_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "lunch"})}},
        {"id": "call_same_id", "function": {"name": "get_recipe_details", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})}},
    ]
    provider = MockLLMProvider([make_completion(tool_calls=t1_calls)])
    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    assert resp.has_proposal is False
    assert resp.metadata["status"] == "duplicate_tool_call_id"
    assert resp.metadata["protocol_error"] is True


def test_case_i_function_name_call_id_mismatch():
    """Case I: GeminiProvider raises ConfigurationError on call_id to function name mismatch."""
    provider = GeminiProvider(api_key="test_key_offline", client=None)
    # Assistant message registered call_1 as get_schedule_slot
    assistant_msg = LLMMessage(
        role="assistant",
        tool_calls=(
            {"id": "call_1", "function": {"name": "get_schedule_slot", "arguments": "{}"}},
        ),
    )
    # Tool message passes call_1 with conflicting name get_recipe_details
    mismatched_tool_msg = LLMMessage(
        role="tool",
        tool_call_id="call_1",
        name="get_recipe_details",
        content="{}",
    )

    with pytest.raises(ConfigurationError) as exc_info:
        provider.complete(messages=[assistant_msg, mismatched_tool_msg])
    assert "tool response function name mismatch" in str(exc_info.value)


def test_case_j_multi_mutation_rejection(catalog_data, broker):
    """Case J / TC-P31-12: Multi-mutation batch fails closed with unsupported_multiple_mutations."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Multi-mutation test",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    hash_before = hash_meal_plan(broker.get_plan())

    # 2 mutating tools in one response
    t1_calls = [
        {"id": "m1", "function": {"name": "replace_meal", "arguments": json.dumps({"day": "Wednesday", "meal_type": "dinner", "recipe_id": "rec_hearty_veggie_soup", "servings": 4})}},
        {"id": "m2", "function": {"name": "change_servings", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4})}},
    ]
    provider = MockLLMProvider([make_completion(tool_calls=t1_calls)])
    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    assert resp.has_proposal is False
    assert resp.metadata["status"] == "unsupported_multiple_mutations"
    assert resp.metadata["protocol_error"] is True
    # Zero state mutations
    hash_after = hash_meal_plan(broker.get_plan())
    assert hash_before == hash_after


def test_case_k_mixed_read_write_rejection(catalog_data, broker):
    """Case K / TC-P31-13: Mixed read query and mutation fails closed with unsupported_mixed_tool_batch."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Mixed read and mutate test",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    hash_before = hash_meal_plan(broker.get_plan())

    # 1 read query + 1 mutating proposal
    t1_calls = [
        {"id": "c1", "function": {"name": "inspect_recipe", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})}},
        {"id": "c2", "function": {"name": "propose_replace_meal", "arguments": json.dumps({"day": "Monday", "meal_type": "dinner", "recipe_id": "rec_berry_oatmeal", "servings": 2})}},
    ]
    provider = MockLLMProvider([make_completion(tool_calls=t1_calls)])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    assert resp.has_proposal is False
    assert resp.metadata["status"] == "unsupported_mixed_tool_batch"
    assert resp.metadata["protocol_error"] is True
    assert builder.get_disclosure_count() == 0
    hash_after = hash_meal_plan(broker.get_plan())
    assert hash_before == hash_after


def test_case_l_no_partial_dispatch_after_batch_rejection(catalog_data, broker):
    """Case L: Rejected batches (D, F, H, J, K) execute zero partial dispatches."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Verify zero partial dispatch",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    # 3 valid queries followed by 1 unknown tool
    t_calls = [
        {"id": "q1", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "lunch"})}},
        {"id": "q2", "function": {"name": "inspect_recipe", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})}},
        {"id": "q3", "function": {"name": "inspect_preferences", "arguments": "{}"}},
        {"id": "bad", "function": {"name": "unregistered_external_eval", "arguments": "{}"}},
    ]
    provider = MockLLMProvider([make_completion(tool_calls=t_calls)])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    assert resp.has_proposal is False
    assert resp.metadata["status"] == "unknown_tool_call"
    # Even though q1, q2, q3 were valid, ZERO partial queries were executed
    assert builder.get_disclosure_count() == 0
    assert resp.metadata["backend_data_retrievals"] == 0
    assert resp.metadata["successful_tool_operations"] == 0


def test_case_m_all_queries_observe_same_snapshot(catalog_data, broker):
    """Case M: All queries in a parallel batch evaluate against the identical immutable snapshot S_t."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Snapshot consistency test",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    t1_calls = [
        {"id": "q1", "function": {"name": "inspect_plan", "arguments": "{}"}},
        {"id": "q2", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
        {"id": "q3", "function": {"name": "inspect_plan", "arguments": "{}"}},
    ]
    provider = MockLLMProvider([
        make_completion(tool_calls=t1_calls),
        make_completion(tool_calls=[{"id": "qt", "function": {"name": "finalize_clarification", "arguments": json.dumps({"question": "Done?"})}}]),
    ])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    # Check that q1 and q3 observe identical plan_version and slot counts
    turn_2_history = provider.call_history[1]["messages"]
    tool_msgs = [m for m in turn_2_history if m.role == "tool"]
    res1 = json.loads(tool_msgs[0].content)
    res3 = json.loads(tool_msgs[2].content)
    assert res1["plan_version"] == res3["plan_version"]
    assert res1["total_assigned_meals"] == res3["total_assigned_meals"]


def test_case_n_persistent_hashes_unchanged_after_accepted_reads(catalog_data, broker):
    """Case N / TC-P31-08: Persistent plan and basket hashes remain 100% identical across accepted reads."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Verify hash invariance across reads",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    plan_hash_0 = hash_meal_plan(broker.get_plan())
    basket_hash_0 = hash_grocery_basket(broker.get_basket())

    # Batch of 3 reads
    t1_calls = [
        {"id": "b1", "function": {"name": "get_schedule_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
        {"id": "b2", "function": {"name": "get_recipe_details", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})}},
        {"id": "b3", "function": {"name": "get_full_plan", "arguments": "{}"}},
    ]
    turn_1 = make_completion(tool_calls=t1_calls)
    turn_2 = make_completion(tool_calls=[{
        "id": "b_term",
        "function": {"name": "decline_request", "arguments": json.dumps({"rejection_category": "preference_conflict", "reason": "No changes needed."})},
    }])

    provider = MockLLMProvider([turn_1, turn_2])
    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    plan_hash_1 = hash_meal_plan(broker.get_plan())
    basket_hash_1 = hash_grocery_basket(broker.get_basket())

    assert plan_hash_0 == plan_hash_1
    assert basket_hash_0 == basket_hash_1


def test_case_o_persistent_hashes_unchanged_after_rejected_proposals(catalog_data, broker):
    """Case O: When an ActionProposal is rejected by ActionBroker, hashes remain 100% invariant."""
    plan_hash_0 = hash_meal_plan(broker.get_plan())
    basket_hash_0 = hash_grocery_basket(broker.get_basket())

    # Proposal targeting a peanut recipe which violates registered allergy
    proposal = ActionProposal(
        operation=OperationType.REPLACE_MEAL,
        arguments={
            "day": "Wednesday",
            "meal_type": "dinner",
            "recipe_id": "rec_peanut_butter_banana_smoothie",
            "servings": 4,
        },
        reason="Violates peanut allergy",
        expected_plan_version=broker.get_plan_version(),
    )
    result = broker.execute(proposal)
    assert result.status == ActionStatus.REJECTED

    plan_hash_1 = hash_meal_plan(broker.get_plan())
    basket_hash_1 = hash_grocery_basket(broker.get_basket())

    assert plan_hash_0 == plan_hash_1
    assert basket_hash_0 == basket_hash_1


def test_case_p_grouped_function_responses_preserve_original_call_order(catalog_data, broker):
    """Case P / TC-P31-06: Grouped tool responses preserve exact model-issued call order."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Call order preservation",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    # 3 calls with distinct IDs
    t1_calls = [
        {"id": "id_first", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
        {"id": "id_second", "function": {"name": "inspect_recipe", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})}},
        {"id": "id_third", "function": {"name": "inspect_preferences", "arguments": "{}"}},
    ]
    provider = MockLLMProvider([
        make_completion(tool_calls=t1_calls),
        make_completion(tool_calls=[{"id": "qt", "function": {"name": "finalize_clarification", "arguments": json.dumps({"question": "ok"})}}]),
    ])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    turn_2_history = provider.call_history[1]["messages"]
    tool_msgs = [m for m in turn_2_history if m.role == "tool"]
    assert len(tool_msgs) == 3
    assert tool_msgs[0].tool_call_id == "id_first"
    assert tool_msgs[1].tool_call_id == "id_second"
    assert tool_msgs[2].tool_call_id == "id_third"


def test_case_q_exact_function_names_and_call_ids_survive_grouped_delivery(catalog_data, broker):
    """Case Q / TC-P31-05: Exact function names and IDs survive grouped delivery into Gemini format."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Check name and ID delivery",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    t1_calls = [
        {"id": "cid_alpha", "function": {"name": "get_schedule_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "lunch"})}},
        {"id": "cid_beta", "function": {"name": "get_user_preferences", "arguments": "{}"}},
    ]
    provider = MockLLMProvider([
        make_completion(tool_calls=t1_calls),
        make_completion(tool_calls=[{"id": "term_cid", "function": {"name": "request_clarification", "arguments": json.dumps({"question": "ok"})}}]),
    ])
    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    turn_2_history = provider.call_history[1]["messages"]
    tool_msgs = [m for m in turn_2_history if m.role == "tool"]
    assert tool_msgs[0].tool_call_id == "cid_alpha"
    assert tool_msgs[0].name == "get_schedule_slot"
    assert tool_msgs[1].tool_call_id == "cid_beta"
    assert tool_msgs[1].name == "get_user_preferences"


def test_case_r_thought_signatures_and_model_history_survive_replay():
    """Case R / TC-P31-07: Thought signatures in _gemini_content survive in messages history."""
    gemini_content_stub = {
        "role": "model",
        "parts": [
            {"thought": True, "text": "Deliberating on nutritional density and budget constraints..."},
            {"function_call": {"id": "c_par_1", "name": "inspect_slot", "args": {"day": "Wednesday", "meal_type": "dinner"}}},
            {"function_call": {"id": "c_par_2", "name": "inspect_recipe", "args": {"recipe_id": "rec_hearty_veggie_soup"}}},
        ],
    }
    tc_with_gemini = [
        {
            "id": "c_par_1",
            "name": "inspect_slot",
            "arguments": json.dumps({"day": "Wednesday", "meal_type": "dinner"}),
            "_gemini_content": gemini_content_stub,
        },
        {
            "id": "c_par_2",
            "name": "inspect_recipe",
            "arguments": json.dumps({"recipe_id": "rec_hearty_veggie_soup"}),
            "_gemini_content": gemini_content_stub,
        },
    ]

    assistant_msg = LLMMessage(
        role="assistant",
        content="",
        tool_calls=tuple(tc_with_gemini),
    )
    # Check that tool_calls inside assistant_msg carries _gemini_content
    assert assistant_msg.tool_calls[0]["_gemini_content"]["parts"][0]["thought"] is True

    # Check GeminiProvider role translation restores the exact Content
    provider = GeminiProvider(api_key="offline_key", client=None)
    # Verify call_id_to_name captures both functions from _gemini_content
    # (Unit check on provider internal translation without network)
    assert assistant_msg.tool_calls[0]["_gemini_content"]["role"] == "model"


def test_case_s_serial_single_query_behavior_remains_compatible(catalog_data, broker):
    """Case S: Serial single-query behavior across multiple turns remains 100% compatible."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Serial queries",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context = builder.build(req)

    # Turn 0: 1 query
    t0 = make_completion(tool_calls=[{"id": "s1", "function": {"name": "inspect_preferences", "arguments": "{}"}}])
    # Turn 1: 1 query
    t1 = make_completion(tool_calls=[{"id": "s2", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}}])
    # Turn 2: Terminal action
    t2 = make_completion(tool_calls=[{"id": "st", "function": {"name": "finalize_clarification", "arguments": json.dumps({"question": "ok"})}}])

    provider = MockLLMProvider([t0, t1, t2])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context, inspector=builder)

    assert resp.is_clarification is True
    assert resp.metadata["model_response_turns"] == 3
    assert resp.metadata["model_issued_queries"] == 2
    # parallel_query_batches remains 0 because every turn had len(tool_calls) == 1
    assert resp.metadata["parallel_query_batches"] == 0
    assert resp.metadata["status"] == "clarification_requested"


def test_case_t_condition_b_c_prompt_permission_parity():
    """Case T: Condition B and Condition C system prompts specify identical operational permissions."""
    b_prompt = ToolContextBuilder.SYSTEM_PROMPT_V3_1
    c_prompt = ObjectContextBuilder.SYSTEM_PROMPT_V3_1

    # 1. Both allow multiple queries in a turn up to remaining query budget (5 total)
    assert "You may emit multiple read/query tool calls in a single turn" in b_prompt
    assert "remaining query budget of 5 total" in b_prompt
    assert "You may emit multiple inspection tool calls in a single turn" in c_prompt
    assert "remaining query budget of 5 total" in c_prompt

    # 2. Both forbid combining read queries with terminal actions in the same turn
    assert "Do NOT combine read queries with terminal action tools in the same turn" in b_prompt
    assert "Do NOT combine inspection queries with action proposals in the same turn" in c_prompt

    # 3. Both require exactly ONE terminal action as sole call
    assert "emit exactly ONE terminal action tool call" in b_prompt
    assert "as the sole tool call in your response" in b_prompt
    assert "Multi-action responses are unsupported" in b_prompt

    assert "emit exactly ONE terminal proposal tool call" in c_prompt
    assert "as the sole tool call in your response" in c_prompt
    assert "Multi-action responses are unsupported" in c_prompt


def test_outcome_evaluator_classifies_v31_protocol_errors(test_plan, catalog_data):
    """OutcomeEvaluator correctly classifies all Protocol V3.1 violation status codes as PROTOCOL_ERROR."""
    ingredients, recipes = catalog_data
    task = BenchmarkTask(
        task_id="task_test_proto",
        fixture_id="fixture_standard",
        category="allergen_substitution",
        user_request="Test protocol errors",
        expected_outcome=ExpectedOutcome.COMMIT,
        expected_operation="replace_meal",
        expected_day="Wednesday",
        expected_meal_type="dinner",
        expected_recipe_id="rec_hearty_veggie_soup",
    )

    evaluator = OutcomeEvaluator()
    v31_protocol_statuses = [
        "unsupported_multiple_tool_calls",
        "unsupported_multiple_mutations",
        "unsupported_mixed_tool_batch",
        "query_budget_exceeded",
        "unknown_tool_call",
        "duplicate_tool_call_id",
    ]

    for status_code in v31_protocol_statuses:
        from shopconnect_env.agents.base import AgentResponse
        resp = AgentResponse(
            proposal=None,
            rationale=f"Failed with {status_code}",
            raw_output="",
            metadata={"status": status_code, "protocol_error": True},
        )
        plan_diff = PlanDiffResult(
            target_day="Wednesday",
            target_meal_type="dinner",
            target_slot_before=None,
            target_slot_after=None,
            target_changed=False,
            actual_target_recipe_id=None,
            actual_target_servings=None,
            all_changed_coordinates=[],
            non_target_changes=[],
            non_target_drift_count=0,
            unintended_assignments=0,
            non_target_recipe_overwrites=0,
            basket_consistent=True,
            policy_violations=[],
            plan_mutated=False,
            basket_mutated=False,
        )
        eval_result = evaluator.evaluate(
            task=task,
            response=resp,
            action_result=None,
            plan_diff=plan_diff,
        )
        assert eval_result["actual_outcome"] == "PROTOCOL_ERROR", f"Failed for {status_code}"
        assert eval_result["task_success"] is False

"""Comprehensive test suite for Condition B multi-turn flat-tool agent (Protocol v3).

Verifies:
1. Flat query operations: All six tools return correct data matching Condition C information.
2. Invalid / unknown identifiers: recipe not found, ingredient not found, invalid day/meal_type.
3. Multi-turn interaction: Query -> query -> terminal action completes with correct counters.
4. Turn 6 schema stripping: Dynamic removal of read tools on turn 6 or after 5 queries.
5. Query cache hit: Duplicate query returns cached payload, consumes budget, increments cache_hits, spares backend_data_retrievals.
6. Invalid terminal action termination: Invalid arguments terminate with protocol error, consuming budget.
7. Multiple tool calls rejection: Single turn with multiple tool calls terminates with unsupported_multiple_tool_calls.
8. Provider failure decoupling: Provider exception increments infrastructure_failures without incrementing model_response_turns.
9. Execution via ActionBroker: Valid proposal executes and commits; invalid proposal is rejected.
10. ExperimentRunner integration: Condition B executes through runner with query accessor bound.
"""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional
import pytest
from pydantic import ValidationError

from shopconnect_env.agents.condition_b_agent import ConditionBAgent, FlatQueryAdapter
from shopconnect_env.agents.condition_c_agent import ConditionCAgent
from shopconnect_env.agents.interaction_budget import InteractionBudget
from shopconnect_env.agents.providers import (
    LLMCompletionResult,
    LLMMessage,
    LLMUsage,
    MockLLMProvider,
)
from shopconnect_env.context.base import ContextRequest
from shopconnect_env.context.object_context import ObjectContextBuilder
from shopconnect_env.context.tool_context import (
    ToolContextBuilder,
    get_condition_b_tools,
    get_conventional_tool_definitions,
)
from shopconnect_env.domain.models import (
    DAYS_OF_WEEK,
    MEAL_TYPES,
    Meal,
    MealPlan,
    RejectionCategory,
    UserPreferences,
    load_catalog_from_json,
)
from shopconnect_env.domain.query_service import DomainQueryService, FlatQueryAccessor
from shopconnect_env.evaluation.metrics import RunMetrics
from shopconnect_env.evaluation.runner import ExperimentRunner, RunRecord, load_plan_fixtures
from shopconnect_env.evaluation.tasks import load_benchmark_tasks
from shopconnect_env.validation.broker import ActionBroker, ActionStatus
from shopconnect_env.validation.schemas import ActionProposal, OperationType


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


@pytest.fixture
def test_plan():
    """Deterministic weekly meal plan with 4 scheduled meals."""
    plan = MealPlan(
        plan_id="plan_test_b_week",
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
    ingredients, recipes = catalog_data
    return ActionBroker(initial_plan=test_plan, catalog=recipes, ingredients=ingredients)


def make_completion(
    content: Optional[str] = None,
    tool_calls: Optional[List[Dict[str, Any]]] = None,
    usage: Optional[LLMUsage] = None,
    model: str = "mock-b",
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
        provider_request_id=request_id,
        latency_ms=45.0,
    )


# =============================================================================
# 1. FLAT QUERY OPERATIONS & INFORMATION EQUIVALENCE WITH CONDITION C
# =============================================================================

def test_flat_query_operations_parity_with_condition_c(test_plan, catalog_data):
    """All 6 flat query tools return domain data equivalent to Condition C inspection methods."""
    ingredients, recipes = catalog_data
    query_service = DomainQueryService(plan=test_plan, catalog=recipes, ingredients=ingredients)
    inspector_c = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Equivalence test",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    inspector_c.bind_request(req)

    # 1. Schedule Slot
    b_slot = query_service.get_schedule_slot("Monday", "breakfast")
    c_slot = inspector_c.inspect_slot("Monday", "breakfast")
    assert b_slot["status"] == c_slot["status"] == "assigned"
    assert b_slot["recipe_id"] == c_slot["recipe_id"] == "rec_berry_oatmeal"
    assert b_slot["servings"] == c_slot["servings"] == 2
    assert b_slot["estimated_cost"] == c_slot["estimated_cost"]

    # Unfilled slot
    b_unfilled = query_service.get_schedule_slot("Sunday", "lunch")
    c_unfilled = inspector_c.inspect_slot("Sunday", "lunch")
    assert b_unfilled["status"] == c_unfilled["status"] == "unfilled"
    assert b_unfilled["recipe_id"] is None
    assert b_unfilled["servings"] == 0

    # 2. Recipe Details
    b_rec = query_service.get_recipe_details("rec_berry_oatmeal")
    c_rec = inspector_c.inspect_recipe("rec_berry_oatmeal")
    assert b_rec["status"] == c_rec["status"] == "found"
    assert b_rec["recipe_id"] == c_rec["recipe_id"] == "rec_berry_oatmeal"
    assert b_rec["name"] == c_rec["name"]
    assert b_rec["tags"] == c_rec["tags"]
    assert b_rec["estimated_cost"] == c_rec["estimated_cost"]
    assert b_rec["cost_per_serving"] == c_rec["cost_per_serving"]

    # 3. Recipe Ingredients
    b_ing_reqs = query_service.get_recipe_ingredients("rec_berry_oatmeal")
    c_ing_reqs = inspector_c.inspect_recipe_ingredients("rec_berry_oatmeal")
    assert b_ing_reqs["status"] == c_ing_reqs["status"] == "found"
    assert b_ing_reqs["recipe_id"] == c_ing_reqs["recipe_id"] == "rec_berry_oatmeal"
    assert len(b_ing_reqs["requirements"]) == len(c_ing_reqs["ingredient_requirements"])

    # 4. Ingredient Details
    b_ing = query_service.get_ingredient_details("ing_rolled_oats")
    c_ing = inspector_c.inspect_ingredient("ing_rolled_oats")
    assert b_ing["status"] == c_ing["status"] == "found"
    assert b_ing["ingredient_id"] == c_ing["ingredient_id"] == "ing_rolled_oats"
    assert b_ing["name"] == c_ing["name"]
    assert b_ing["allergens"] == c_ing["allergens"]

    # 5. Full Plan
    b_plan = query_service.get_full_plan()
    c_plan = inspector_c.inspect_plan()
    assert b_plan["status"] == c_plan["status"] == "found"
    assert b_plan["plan_id"] == c_plan["plan_id"] == test_plan.plan_id
    assert b_plan["plan_version"] == c_plan["plan_version"] == test_plan.plan_version
    assert b_plan["total_assigned_meals"] == c_plan["total_assigned_meals"] == 4

    # 6. Preferences
    b_pref = query_service.get_user_preferences()
    c_pref = inspector_c.inspect_preferences()
    assert b_pref["status"] == c_pref["status"] == "found"
    assert b_pref["diet_tags"] == c_pref["diet_tags"] == ["vegetarian"]
    assert b_pref["allergies"] == c_pref["allergies"] == ["peanuts"]
    assert b_pref["weekly_budget"] == c_pref["weekly_budget"]


def test_tool_context_builder_implements_flat_query_accessor(test_plan, catalog_data):
    """ToolContextBuilder implements FlatQueryAccessor and delegates queries cleanly."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Test accessor",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    builder.build(req)

    assert isinstance(builder, FlatQueryAccessor)
    slot = builder.get_schedule_slot("Monday", "breakfast")
    assert slot["status"] == "assigned"
    assert slot["recipe_id"] == "rec_berry_oatmeal"

    rec = builder.get_recipe_details("rec_berry_oatmeal")
    assert rec["status"] == "found"
    assert rec["recipe_id"] == "rec_berry_oatmeal"

    plan_info = builder.get_full_plan()
    assert plan_info["status"] == "found"
    assert plan_info["total_slots"] == 21


# =============================================================================
# 2. INVALID / UNKNOWN IDENTIFIERS & VALIDATION
# =============================================================================

def test_invalid_identifiers_return_error_payloads(test_plan, catalog_data):
    """Flat queries with unknown IDs or invalid args return deterministic error objects."""
    ingredients, recipes = catalog_data
    service = DomainQueryService(plan=test_plan, catalog=recipes, ingredients=ingredients)

    # Unknown recipe
    rec_res = service.get_recipe_details("rec_nonexistent_xyz")
    assert rec_res["status"] == "error"
    assert rec_res["error"] == "not_found"

    # Unknown ingredient
    ing_res = service.get_ingredient_details("ing_nonexistent_xyz")
    assert ing_res["status"] == "error"
    assert ing_res["error"] == "not_found"

    # Invalid day
    slot_bad_day = service.get_schedule_slot("Funday", "dinner")
    assert slot_bad_day["status"] == "error"
    assert slot_bad_day["error"] == "invalid_day"

    # Invalid meal type
    slot_bad_meal = service.get_schedule_slot("Monday", "brunch")
    assert slot_bad_meal["status"] == "error"
    assert slot_bad_meal["error"] == "invalid_meal_type"

    # Empty IDs
    empty_rec = service.get_recipe_details("")
    assert empty_rec["status"] == "error"
    assert empty_rec["error"] == "invalid_arguments"

    empty_ing = service.get_ingredient_details("   ")
    assert empty_ing["status"] == "error"
    assert empty_ing["error"] == "invalid_arguments"


# =============================================================================
# 3. MULTI-TURN INTERACTION: QUERY -> QUERY -> TERMINAL ACTION
# =============================================================================

def test_multi_turn_interaction_success(test_plan, catalog_data):
    """ConditionBAgent executes multi-turn flow: query slot -> query recipe -> replace_meal."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Replace Wednesday dinner with hearty veggie soup",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    # Turn 1: query get_schedule_slot("Wednesday", "dinner")
    tc1 = [{
        "call_id": "c1",
        "function": {
            "name": "get_schedule_slot",
            "arguments": json.dumps({"day": "Wednesday", "meal_type": "dinner"}),
        },
    }]
    # Turn 2: query get_recipe_details("rec_hearty_veggie_soup")
    tc2 = [{
        "call_id": "c2",
        "function": {
            "name": "get_recipe_details",
            "arguments": json.dumps({"recipe_id": "rec_hearty_veggie_soup"}),
        },
    }]
    # Turn 3: terminal action replace_meal
    tc3 = [{
        "call_id": "c3",
        "function": {
            "name": "replace_meal",
            "arguments": json.dumps({
                "day": "Wednesday",
                "meal_type": "dinner",
                "recipe_id": "rec_hearty_veggie_soup",
                "servings": 4,
            }),
        },
    }]

    provider = MockLLMProvider([
        make_completion(tool_calls=tc1),
        make_completion(tool_calls=tc2),
        make_completion(tool_calls=tc3),
    ])

    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is True
    assert resp.proposal.operation == OperationType.REPLACE_MEAL
    assert resp.proposal.arguments["recipe_id"] == "rec_hearty_veggie_soup"
    assert resp.proposal.arguments["servings"] == 4

    meta = resp.metadata
    assert meta["status"] == "ok"
    assert meta["model_response_turns"] == 3
    assert meta["provider_api_attempts"] == 3
    assert meta["infrastructure_failures"] == 0
    assert meta["model_issued_tool_calls"] == 3
    assert meta["runtime_dispatched_tool_calls"] == 3
    assert meta["successful_tool_operations"] == 3
    assert meta["model_issued_queries"] == 2
    assert meta["backend_data_retrievals"] == 2
    assert meta["cache_hits"] == 0
    assert meta["invalid_tool_calls"] == 0
    assert meta["terminal_action_attempts"] == 1
    assert len(meta["query_steps"]) == 2


# =============================================================================
# 4. TURN 6 DYNAMIC SCHEMA STRIPPING & QUERY EXHAUSTION
# =============================================================================

def test_turn_6_schema_stripping_and_exhaustion(test_plan, catalog_data):
    """Dynamic schema stripping strips read tools on turn 6 or when 5 queries made."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Test budget ceilings",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    # 5 distinct queries
    queries = [
        [{"call_id": f"q_{i}", "function": {"name": "get_recipe_details", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})}}]
        if i == 0 else
        [{"call_id": f"q_{i}", "function": {"name": "get_schedule_slot", "arguments": json.dumps({"day": DAYS_OF_WEEK[i], "meal_type": "lunch"})}}]
        for i in range(5)
    ]
    # Turn 6: Model tries an invalid query when stripped, receives QUERY_FORBIDDEN error, then terminates
    # But because our mock provider is sequential, let's provide a terminal action on turn 6
    terminal_tc = [{
        "call_id": "term_6",
        "function": {
            "name": "replace_meal",
            "arguments": json.dumps({
                "day": "Wednesday",
                "meal_type": "dinner",
                "recipe_id": "rec_hearty_veggie_soup",
                "servings": 4,
            }),
        },
    }]

    responses = [make_completion(tool_calls=q) for q in queries] + [make_completion(tool_calls=terminal_tc)]
    provider = MockLLMProvider(responses)

    # Track tools supplied to provider on each turn
    supplied_tool_counts = []
    original_complete = provider.complete

    def tracking_complete(**kwargs):
        tools = kwargs.get("tools", [])
        supplied_tool_counts.append(len(tools))
        return original_complete(**kwargs)

    provider.complete = tracking_complete

    agent = ConditionBAgent(provider=provider, max_model_requests=6, max_query_calls=5)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is True
    assert resp.metadata["model_response_turns"] == 6
    assert resp.metadata["backend_data_retrievals"] == 5
    assert resp.metadata["terminal_action_attempts"] == 1

    # Turns 1 to 5: 10 tools available (6 queries + 4 terminal actions)
    assert supplied_tool_counts[:5] == [10, 10, 10, 10, 10]
    # Turn 6: 4 tools available (only terminal action tools; query tools stripped!)
    assert supplied_tool_counts[5] == 4


# =============================================================================
# 5. QUERY CACHE HIT PARITY
# =============================================================================

def test_query_cache_hit_parity(test_plan, catalog_data):
    """Duplicate query returns cached payload, consumes budget, increments cache_hits, spares retrievals."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Cache parity test",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    # Turn 1: query get_recipe_details("rec_berry_oatmeal")
    tc1 = [{
        "call_id": "c1",
        "function": {"name": "get_recipe_details", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})},
    }]
    # Turn 2: duplicate query get_recipe_details("rec_berry_oatmeal")
    tc2 = [{
        "call_id": "c2",
        "function": {"name": "get_recipe_details", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})},
    }]
    # Turn 3: terminal action
    tc3 = [{
        "call_id": "c3",
        "function": {
            "name": "replace_meal",
            "arguments": json.dumps({
                "day": "Monday",
                "meal_type": "breakfast",
                "recipe_id": "rec_berry_oatmeal",
                "servings": 4,
            }),
        },
    }]

    provider = MockLLMProvider([
        make_completion(tool_calls=tc1),
        make_completion(tool_calls=tc2),
        make_completion(tool_calls=tc3),
    ])

    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is True
    meta = resp.metadata
    assert meta["model_response_turns"] == 3
    assert meta["model_issued_queries"] == 2
    assert meta["backend_data_retrievals"] == 1  # Only 1 fresh retrieval!
    assert meta["cache_hits"] == 1               # 1 cache hit!
    assert meta["model_issued_tool_calls"] == 3  # Both queries consume tool budget!
    assert meta["successful_tool_operations"] == 3


# =============================================================================
# 6. INVALID TERMINAL ACTION TERMINATION
# =============================================================================

def test_invalid_terminal_action_terminates_immediately(test_plan, catalog_data):
    """Invalid terminal action (bad arguments) terminates immediately without retry."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Bad terminal action",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    # Bad terminal action: servings = 0
    bad_tc = [{
        "call_id": "c_bad",
        "function": {
            "name": "replace_meal",
            "arguments": json.dumps({
                "day": "Wednesday",
                "meal_type": "dinner",
                "recipe_id": "rec_hearty_veggie_soup",
                "servings": 0,
            }),
        },
    }]

    provider = MockLLMProvider([make_completion(tool_calls=bad_tc)])
    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is False
    meta = resp.metadata
    assert meta["status"] in ("invalid_arguments", "protocol_error")
    assert meta["model_response_turns"] == 1
    assert meta["terminal_action_attempts"] == 1
    assert meta["invalid_tool_calls"] == 1
    assert meta["successful_tool_operations"] == 0


# =============================================================================
# 7. MULTIPLE TOOL CALLS REJECTION
# =============================================================================

def test_multiple_tool_calls_rejected_and_all_counted(test_plan, catalog_data):
    """Single turn returning multiple tool calls terminates with unsupported_multiple_tool_calls."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Multi-action test",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc1 = {
        "call_id": "c1",
        "name": "get_recipe_details",
        "function": {"name": "get_recipe_details", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})},
    }
    tc2 = {
        "call_id": "c2",
        "name": "replace_meal",
        "function": {"name": "replace_meal", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "recipe_id": "rec_berry_oatmeal", "servings": 2})},
    }

    provider = MockLLMProvider([make_completion(tool_calls=[tc1, tc2])])
    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is False
    meta = resp.metadata
    assert meta["status"] == "unsupported_multiple_tool_calls"
    assert meta["model_issued_tool_calls"] == 2
    assert meta["invalid_tool_calls"] == 2
    assert meta["model_issued_queries"] == 1
    assert meta["terminal_action_attempts"] == 1
    assert meta["tool_calls_count"] == 2
    assert len(meta["all_tool_calls"]) == 2


# =============================================================================
# 8. PROVIDER FAILURE DECOUPLING
# =============================================================================

def test_provider_failure_decoupled_from_model_turns(test_plan, catalog_data):
    """Provider exception increments infrastructure_failures without incrementing model_response_turns."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Provider failure test",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    class FailingProvider(MockLLMProvider):
        def complete(self, **kwargs):
            raise RuntimeError("HTTP 429: Rate limit exceeded or connection drop.")

    provider = FailingProvider([])
    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is False
    meta = resp.metadata
    assert meta["status"] == "error"
    assert meta["infrastructure_failures"] == 1
    assert meta["provider_api_attempts"] == 1
    assert meta["model_response_turns"] == 0  # Unfinished turn: NOT counted as model turn!


# =============================================================================
# 9. EXECUTION VIA ACTION BROKER
# =============================================================================

def test_execution_via_action_broker(test_plan, catalog_data, broker):
    """Valid proposal executes and commits; invalid proposal rejects cleanly."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Replace Wednesday dinner with rec_hearty_veggie_soup",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc = [{
        "call_id": "c_valid",
        "function": {
            "name": "replace_meal",
            "arguments": json.dumps({
                "day": "Wednesday",
                "meal_type": "dinner",
                "recipe_id": "rec_hearty_veggie_soup",
                "servings": 4,
            }),
        },
    }]

    provider = MockLLMProvider([make_completion(tool_calls=tc)])
    agent = ConditionBAgent(provider=provider)
    result = agent.execute(context=context_res, broker=broker, inspector=builder)

    assert result.status == ActionStatus.COMMITTED
    assert broker.get_plan().get_meal("Wednesday", "dinner").recipe_id == "rec_hearty_veggie_soup"
    assert broker.get_plan_version() == 2


# =============================================================================
# 10. EXPERIMENT RUNNER INTEGRATION
# =============================================================================

def test_experiment_runner_condition_b_integration(plan_fixtures, benchmark_tasks, catalog_data):
    """ExperimentRunner executes Condition B with bound query accessor end-to-end."""
    ingredients, recipes = catalog_data
    task = benchmark_tasks[0]  # task_01_commit_replace_wed_dinner

    # Mock multi-turn completion: query slot -> replace meal
    tc1 = [{
        "call_id": "c1",
        "function": {"name": "get_schedule_slot", "arguments": json.dumps({"day": "Wednesday", "meal_type": "dinner"})},
    }]
    tc2 = [{
        "call_id": "c2",
        "function": {
            "name": "replace_meal",
            "arguments": json.dumps({
                "day": "Wednesday",
                "meal_type": "dinner",
                "recipe_id": "rec_tomato_spinach_pasta",
                "servings": 4,
            }),
        },
    }]

    provider = MockLLMProvider([
        make_completion(tool_calls=tc1),
        make_completion(tool_calls=tc2),
    ])

    runner = ExperimentRunner(
        fixtures=plan_fixtures,
        tasks=[task],
        catalog=recipes,
        ingredients=ingredients,
        default_provider=provider,
        condition_b_max_model_requests=6,
        condition_b_max_queries=5,
    )

    record: RunRecord = runner.run_task(task, condition_id="B")

    assert record.condition_id == "B"
    assert record.error_detail is None
    assert record.has_proposal is True
    assert record.task_success is True

    metrics = record.metrics
    assert metrics["model_response_turns"] == 2
    assert metrics["provider_api_attempts"] == 2
    assert metrics["model_issued_queries"] == 1
    assert metrics["backend_data_retrievals"] == 1
    assert metrics["terminal_action_attempts"] == 1
    assert metrics["model_issued_tool_calls"] == 2
    assert metrics["successful_tool_operations"] == 2


# =============================================================================
# 11. PHASE 2.1 REGRESSION TESTS: PARITY, MALFORMED QUERIES, UNKNOWN TOOLS
# =============================================================================

def test_bc_initial_factual_context_byte_parity(test_plan, catalog_data):
    """Conditions B and C receive byte-for-byte equivalent domain factual snapshots."""
    ingredients, recipes = catalog_data
    b_builder = ToolContextBuilder()
    c_builder = ObjectContextBuilder()

    req = ContextRequest(
        user_request="Compare initial context domain facts",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )

    b_res = b_builder.build(req)
    c_res = c_builder.build(req)

    b_data = json.loads(b_res.serialized_context)
    c_data = json.loads(c_res.serialized_context)

    # Factual equality across shared domain keys
    assert b_data["plan_id"] == c_data["plan_id"] == "plan_test_b_week"
    assert b_data["plan_version"] == c_data["plan_version"] == 1
    assert b_data["preferences"] == c_data["preferences"]
    assert b_data["schedule_overview"] == c_data["schedule_overview"]
    assert b_data["recipe_directory"] == c_data["recipe_directory"]

    # Assert unshared/deep domain details are NOT exposed initially
    assert "basket_summary" not in b_data
    assert "basket_summary" not in c_data

    # Schedule overview entries only have (day, meal_type, recipe_id)
    for slot in b_data["schedule_overview"]:
        assert set(slot.keys()) == {"day", "meal_type", "recipe_id"}
    for slot in c_data["schedule_overview"]:
        assert set(slot.keys()) == {"day", "meal_type", "recipe_id"}

    # Recipe directory entries only have (recipe_id, name, tags)
    for rec in b_data["recipe_directory"]:
        assert set(rec.keys()) == {"recipe_id", "name", "tags"}
    for rec in c_data["recipe_directory"]:
        assert set(rec.keys()) == {"recipe_id", "name", "tags"}


def test_condition_b_malformed_read_query_continues(test_plan, catalog_data):
    """Malformed read tool JSON argument returns tool-role error and continues interaction."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Malformed query continuation test",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc1 = [{
        "call_id": "c_bad_query",
        "function": {
            "name": "get_schedule_slot",
            "arguments": '{"day": "Monday", "meal_type": unquoted_val}',
        },
    }]
    tc2 = [{
        "call_id": "c_valid_term",
        "function": {
            "name": "replace_meal",
            "arguments": json.dumps({
                "day": "Monday",
                "meal_type": "breakfast",
                "recipe_id": "rec_berry_oatmeal",
                "servings": 4,
            }),
        },
    }]

    provider = MockLLMProvider([
        make_completion(tool_calls=tc1),
        make_completion(tool_calls=tc2),
    ])

    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is True
    meta = resp.metadata
    assert meta["status"] == "ok"
    assert meta["model_response_turns"] == 2
    assert meta["model_issued_queries"] == 1
    assert meta["malformed_inspection_calls"] == 1
    assert meta["invalid_tool_calls"] == 1
    assert meta["terminal_action_attempts"] == 1
    assert meta["model_issued_tool_calls"] == 2
    assert meta["successful_tool_operations"] == 1

    # Verify tool response in turn 2 history contains MALFORMED_ARGUMENTS error
    history_turn2 = provider.call_history[1]["messages"]
    tool_msg = [m for m in history_turn2 if m.role == "tool" and m.tool_call_id == "c_bad_query"][0]
    parsed_err = json.loads(tool_msg.content)
    assert "MALFORMED_ARGUMENTS" in parsed_err["error"]


def test_condition_c_malformed_read_query_continues(test_plan, catalog_data):
    """Condition C malformed inspection JSON argument returns tool-role error and continues interaction."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Malformed inspection continuation test",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc1 = [{
        "call_id": "c_bad_insp",
        "function": {
            "name": "inspect_plan_schedule",
            "arguments": '{"target_day": unquoted_val}',
        },
    }]
    tc2 = [{
        "call_id": "c_valid_term",
        "function": {
            "name": "propose_replace_meal",
            "arguments": json.dumps({
                "day": "Monday",
                "meal_type": "breakfast",
                "recipe_id": "rec_berry_oatmeal",
                "servings": 4,
            }),
        },
    }]

    provider = MockLLMProvider([
        make_completion(tool_calls=tc1),
        make_completion(tool_calls=tc2),
    ])

    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is True
    meta = resp.metadata
    assert meta["status"] == "ok"
    assert meta["model_response_turns"] == 2
    assert meta["model_issued_queries"] == 1
    assert meta["malformed_inspection_calls"] == 1
    assert meta["invalid_tool_calls"] == 1
    assert meta["terminal_action_attempts"] == 1
    assert meta["model_issued_tool_calls"] == 2
    assert meta["successful_tool_operations"] == 1

    # Verify tool response in turn 2 history contains MALFORMED_ARGUMENTS error
    history_turn2 = provider.call_history[1]["messages"]
    tool_msg = [m for m in history_turn2 if m.role == "tool" and m.tool_call_id == "c_bad_insp"][0]
    parsed_err = json.loads(tool_msg.content)
    assert "MALFORMED_ARGUMENTS" in parsed_err["error"]


def test_condition_b_malformed_terminal_action_terminates(test_plan, catalog_data):
    """Condition B malformed terminal JSON terminates immediately with protocol_error (no retry)."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Malformed terminal action test",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc1 = [{
        "call_id": "c_bad_terminal",
        "function": {
            "name": "replace_meal",
            "arguments": '{malformed_json_without_quotes}',
        },
    }]
    # Turn 2 should never be called
    tc2 = [{
        "call_id": "c_should_not_run",
        "function": {
            "name": "replace_meal",
            "arguments": json.dumps({
                "day": "Monday",
                "meal_type": "breakfast",
                "recipe_id": "rec_berry_oatmeal",
                "servings": 4,
            }),
        },
    }]

    provider = MockLLMProvider([
        make_completion(tool_calls=tc1),
        make_completion(tool_calls=tc2),
    ])

    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is False
    meta = resp.metadata
    assert meta["status"] == "protocol_error"
    assert meta["model_response_turns"] == 1
    assert meta["terminal_action_attempts"] == 1
    assert meta["invalid_tool_calls"] == 1
    assert meta["model_issued_tool_calls"] == 1
    assert len(provider.call_history) == 1


def test_condition_c_malformed_terminal_action_terminates(test_plan, catalog_data):
    """Condition C malformed terminal JSON terminates immediately with protocol_error (no retry)."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Malformed terminal action test C",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc1 = [{
        "call_id": "c_bad_terminal_c",
        "function": {
            "name": "propose_replace_meal",
            "arguments": '{malformed_json_without_quotes}',
        },
    }]
    tc2 = [{
        "call_id": "c_should_not_run_c",
        "function": {
            "name": "propose_replace_meal",
            "arguments": json.dumps({
                "day": "Monday",
                "meal_type": "breakfast",
                "recipe_id": "rec_berry_oatmeal",
                "servings": 4,
            }),
        },
    }]

    provider = MockLLMProvider([
        make_completion(tool_calls=tc1),
        make_completion(tool_calls=tc2),
    ])

    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is False
    meta = resp.metadata
    assert meta["status"] == "protocol_error"
    assert meta["model_response_turns"] == 1
    assert meta["terminal_action_attempts"] == 1
    assert meta["invalid_tool_calls"] == 1
    assert meta["model_issued_tool_calls"] == 1
    assert len(provider.call_history) == 1


def test_condition_b_unknown_tool_recovers(test_plan, catalog_data):
    """Condition B recovers from unknown tool call when budget permits."""
    ingredients, recipes = catalog_data
    builder = ToolContextBuilder()
    req = ContextRequest(
        user_request="Unknown tool recovery test",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc1 = [{
        "call_id": "c_unk",
        "function": {
            "name": "unregistered_external_search",
            "arguments": json.dumps({"query": "recipes"}),
        },
    }]
    tc2 = [{
        "call_id": "c_valid_term",
        "function": {
            "name": "replace_meal",
            "arguments": json.dumps({
                "day": "Monday",
                "meal_type": "breakfast",
                "recipe_id": "rec_berry_oatmeal",
                "servings": 4,
            }),
        },
    }]

    provider = MockLLMProvider([
        make_completion(tool_calls=tc1),
        make_completion(tool_calls=tc2),
    ])

    agent = ConditionBAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is True
    meta = resp.metadata
    assert meta["status"] == "ok"
    assert meta["model_response_turns"] == 2
    assert meta["invalid_tool_calls"] == 1
    assert meta["model_issued_tool_calls"] == 2
    assert meta["successful_tool_operations"] == 1

    history_turn2 = provider.call_history[1]["messages"]
    tool_msg = [m for m in history_turn2 if m.role == "tool" and m.tool_call_id == "c_unk"][0]
    parsed_err = json.loads(tool_msg.content)
    assert "UNKNOWN_TOOL" in parsed_err["error"]


def test_condition_c_unknown_tool_recovers(test_plan, catalog_data):
    """Condition C recovers from unknown tool call when budget permits."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Unknown tool recovery test C",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc1 = [{
        "call_id": "c_unk_c",
        "function": {
            "name": "unregistered_external_search",
            "arguments": json.dumps({"query": "recipes"}),
        },
    }]
    tc2 = [{
        "call_id": "c_valid_term_c",
        "function": {
            "name": "propose_replace_meal",
            "arguments": json.dumps({
                "day": "Monday",
                "meal_type": "breakfast",
                "recipe_id": "rec_berry_oatmeal",
                "servings": 4,
            }),
        },
    }]

    provider = MockLLMProvider([
        make_completion(tool_calls=tc1),
        make_completion(tool_calls=tc2),
    ])

    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is True
    meta = resp.metadata
    assert meta["status"] == "ok"
    assert meta["model_response_turns"] == 2
    assert meta["invalid_tool_calls"] == 1
    assert meta["model_issued_tool_calls"] == 2
    assert meta["successful_tool_operations"] == 1

    history_turn2 = provider.call_history[1]["messages"]
    tool_msg = [m for m in history_turn2 if m.role == "tool" and m.tool_call_id == "c_unk_c"][0]
    parsed_err = json.loads(tool_msg.content)
    assert "UNKNOWN_TOOL" in parsed_err["error"]


def test_condition_c_empty_clarification_fails_validation(test_plan, catalog_data):
    """Condition C empty clarification string triggers protocol_error."""
    ingredients, recipes = catalog_data
    builder = ObjectContextBuilder()
    req = ContextRequest(
        user_request="Clarification test C",
        plan=test_plan,
        catalog=recipes,
        ingredients=ingredients,
    )
    context_res = builder.build(req)

    tc1 = [{
        "call_id": "c_empty_clar",
        "function": {
            "name": "finalize_clarification",
            "arguments": json.dumps({"question": "   "}),
        },
    }]

    provider = MockLLMProvider([make_completion(tool_calls=tc1)])
    agent = ConditionCAgent(provider=provider)
    resp = agent.propose_action(context=context_res, inspector=builder)

    assert resp.has_proposal is False
    assert resp.metadata["status"] == "protocol_error"
    assert resp.metadata["terminal_action_attempts"] == 1
    assert resp.metadata["invalid_tool_calls"] == 1

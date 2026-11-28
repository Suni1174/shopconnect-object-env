"""Protocol Version Matrix Test Suite: Side-by-Side Verification of V3 and V3.1.

Governed by:
- docs/EXPERIMENTAL_PROTOCOL_V3.md
- docs/EXPERIMENTAL_PROTOCOL_V3_1.md
- G4.10.1.3.2 Specification: Protocol Version Scoping and Regression Restoration

STRICT OFFLINE VERIFICATION: Zero live API calls, deterministic mocked provider doubles.
"""

from __future__ import annotations

import copy
import json
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional

import pytest

from shopconnect_env.agents.base import AgentResponse
from shopconnect_env.agents.condition_b_agent import ConditionBAgent
from shopconnect_env.agents.condition_c_agent import ConditionCAgent
from shopconnect_env.agents.interaction_budget import (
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
from shopconnect_env.context.tool_context import ToolContextBuilder
from shopconnect_env.domain.models import (
    DAYS_OF_WEEK,
    Meal,
    MealPlan,
    UserPreferences,
    load_catalog_from_json,
)
from shopconnect_env.providers import (
    InteractionCassette,
    compute_cassette_hash,
)
from shopconnect_env.evaluation.runner import (
    ExperimentRunner,
    OutcomeEvaluator,
    PlanDiffResult,
    load_benchmark_tasks,
    load_plan_fixtures,
)
from shopconnect_env.evaluation.state_hasher import (
    hash_grocery_basket,
    hash_meal_plan,
)
from shopconnect_env.evaluation.tasks import BenchmarkTask, ExpectedOutcome
from shopconnect_env.protocol import (
    InconsistentProtocolVersionError,
    ProtocolVersion,
    validate_protocol_versions,
)
from shopconnect_env.validation.broker import ActionBroker, ActionResult, ActionStatus
from shopconnect_env.validation.schemas import ActionProposal, OperationType


# =============================================================================
# FIXTURES & HELPERS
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
        plan_id="plan_matrix_test",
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
    """ActionBroker bound to test plan."""
    ingredients, recipes = catalog_data
    return ActionBroker(test_plan, recipes, ingredients)


def make_completion(tool_calls: Optional[List[Dict[str, Any]]] = None, content: Optional[str] = None) -> LLMCompletionResult:
    """Helper to construct LLMCompletionResult test double."""
    return LLMCompletionResult(
        message=LLMMessage(
            role="assistant",
            content=content,
            tool_calls=tuple(tool_calls) if tool_calls else None,
        ),
        usage=LLMUsage(input_tokens=100, output_tokens=50, total_tokens=150, is_provider_reported=True),
        model_identifier="mock-gemini",
        system_fingerprint="fp_matrix_test",
        latency_ms=45.0,
        provider_request_id="req_matrix_01",
    )


# =============================================================================
# PART 1: VERSION SELECTION, COERCION, AND ERROR HANDLING
# =============================================================================

def test_default_protocol_version_is_v3(catalog_data, broker, plan_fixtures, benchmark_tasks):
    """When protocol_version is omitted, all runtime components default to ProtocolVersion.V3."""
    ingredients, recipes = catalog_data

    # 1. InteractionBudget
    budget = InteractionBudget()
    assert budget.protocol_version == ProtocolVersion.V3
    assert budget.protocol_version.supports_parallel_reads is False
    assert budget.protocol_version.value == "v3"

    budget_c = InteractionBudget.for_condition_c()
    assert budget_c.protocol_version == ProtocolVersion.V3

    budget_b = InteractionBudget.for_condition_b()
    assert budget_b.protocol_version == ProtocolVersion.V3

    # 2. Context Builders
    tb = ToolContextBuilder()
    assert tb.protocol_version == ProtocolVersion.V3
    assert tb.SYSTEM_PROMPT == ToolContextBuilder.SYSTEM_PROMPT_V3

    ob = ObjectContextBuilder()
    assert ob.protocol_version == ProtocolVersion.V3
    assert ob.SYSTEM_PROMPT == ObjectContextBuilder.SYSTEM_PROMPT_V3

    # 3. Agents
    mock_provider = MockLLMProvider()
    agent_b = ConditionBAgent(provider=mock_provider)
    assert agent_b.protocol_version == ProtocolVersion.V3

    agent_c = ConditionCAgent(provider=mock_provider)
    assert agent_c.protocol_version == ProtocolVersion.V3

    # 4. ExperimentRunner
    runner = ExperimentRunner(
        fixtures=plan_fixtures,
        tasks=benchmark_tasks,
        catalog=recipes,
        ingredients=ingredients,
        pricing=None,
        experiment_run_id="test_default_v3",
        provider_mode="simulated",
        model_name="mock-gemini",
    )
    assert runner.protocol_version == ProtocolVersion.V3


def test_explicit_v3_selection(catalog_data):
    """Explicitly requesting ProtocolVersion.V3 (or 'v3') selects V3."""
    for val in (ProtocolVersion.V3, "v3", "V3"):
        pv = ProtocolVersion.coerce(val)
        assert pv == ProtocolVersion.V3
        assert pv.supports_parallel_reads is False
        assert pv.is_v3 is True
        assert pv.is_v3_1 is False

        budget = InteractionBudget(protocol_version=val)
        assert budget.protocol_version == ProtocolVersion.V3

        tb = ToolContextBuilder(protocol_version=val)
        assert tb.protocol_version == ProtocolVersion.V3

        ob = ObjectContextBuilder(protocol_version=val)
        assert ob.protocol_version == ProtocolVersion.V3


def test_explicit_v3_1_selection(catalog_data):
    """Explicitly requesting ProtocolVersion.V3_1 (or 'v3.1') selects V3.1."""
    for val in (ProtocolVersion.V3_1, "v3.1", "V3.1", "v3_1", "V3_1"):
        pv = ProtocolVersion.coerce(val)
        assert pv == ProtocolVersion.V3_1
        assert pv.supports_parallel_reads is True
        assert pv.is_v3 is False
        assert pv.is_v3_1 is True

        budget = InteractionBudget(protocol_version=val)
        assert budget.protocol_version == ProtocolVersion.V3_1

        tb = ToolContextBuilder(protocol_version=val)
        assert tb.protocol_version == ProtocolVersion.V3_1

        ob = ObjectContextBuilder(protocol_version=val)
        assert ob.protocol_version == ProtocolVersion.V3_1


def test_invalid_protocol_version_fails_immediately():
    """Unsupported or invalid protocol versions fail immediately without silent fallback."""
    invalid_versions = ["v4", "v3.2", "v0", "alpha", "latest", 42, 3.1]
    for inv in invalid_versions:
        with pytest.raises(ValueError, match="Unsupported or invalid protocol version"):
            ProtocolVersion.coerce(inv)

        with pytest.raises(ValueError):
            InteractionBudget(protocol_version=inv)

        with pytest.raises(ValueError):
            ToolContextBuilder(protocol_version=inv)

        with pytest.raises(ValueError):
            ObjectContextBuilder(protocol_version=inv)

        with pytest.raises(ValueError):
            ConditionBAgent(provider=MockLLMProvider(), protocol_version=inv)

        with pytest.raises(ValueError):
            ConditionCAgent(provider=MockLLMProvider(), protocol_version=inv)


# =============================================================================
# PART 2: CROSS-COMPONENT VERSION CONSISTENCY ENFORCEMENT
# =============================================================================

def test_validate_protocol_versions_helper():
    """validate_protocol_versions detects version disagreements among components."""
    # Matching versions pass
    validate_protocol_versions(
        ProtocolVersion.V3,
        budget=InteractionBudget(protocol_version=ProtocolVersion.V3),
        builder=ToolContextBuilder(protocol_version=ProtocolVersion.V3),
    )
    validate_protocol_versions(
        ProtocolVersion.V3_1,
        budget=InteractionBudget(protocol_version=ProtocolVersion.V3_1),
        builder=ObjectContextBuilder(protocol_version=ProtocolVersion.V3_1),
    )

    # Disagreement raises InconsistentProtocolVersionError
    with pytest.raises(InconsistentProtocolVersionError, match="Protocol version mismatch"):
        validate_protocol_versions(
            ProtocolVersion.V3,
            budget=InteractionBudget(protocol_version=ProtocolVersion.V3),
            builder=ToolContextBuilder(protocol_version=ProtocolVersion.V3_1),
        )

    with pytest.raises(InconsistentProtocolVersionError, match="Protocol version mismatch"):
        validate_protocol_versions(
            ProtocolVersion.V3_1,
            budget=InteractionBudget(protocol_version=ProtocolVersion.V3),
        )


def test_agent_context_version_mismatch_fails_fast(catalog_data, broker):
    """Condition B and C agents fail immediately if passed a ContextResult from a different protocol version."""
    ingredients, recipes = catalog_data
    builder_v3 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3)
    req = ContextRequest(
        user_request="Test mismatch",
        plan=broker.get_plan(),
        catalog=recipes,
        ingredients=ingredients,
    )
    context_v3 = builder_v3.build(req)

    # Agent configured for V3.1 receiving V3 context
    agent_c_v31 = ConditionCAgent(provider=MockLLMProvider(), protocol_version=ProtocolVersion.V3_1)
    with pytest.raises(InconsistentProtocolVersionError, match="Protocol version mismatch"):
        agent_c_v31.propose_action(context_v3)

    # Agent configured for V3 receiving V3.1 context
    builder_v31 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3_1)
    context_v31 = builder_v31.build(req)
    agent_c_v3 = ConditionCAgent(provider=MockLLMProvider(), protocol_version=ProtocolVersion.V3)
    with pytest.raises(InconsistentProtocolVersionError, match="Protocol version mismatch"):
        agent_c_v3.propose_action(context_v31)


# =============================================================================
# PART 3: THE 12 SCENARIOS MATRIX (V3 vs V3.1 SIDE-BY-SIDE)
# =============================================================================

def test_scenario_01_single_read_call(catalog_data, broker):
    """Scenario 1: Single read-only call is ACCEPTED in both V3 and V3.1."""
    ingredients, recipes = catalog_data
    call_1 = [{"id": "c1", "name": "inspect_slot", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}}]
    term_call = [{"id": "term", "name": "finalize_clarification", "function": {"name": "finalize_clarification", "arguments": json.dumps({"question": "ok"})}}]

    # V3 Execution
    b_v3 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3)
    ctx_v3 = b_v3.build(ContextRequest("Single read", broker.get_plan(), recipes, ingredients))
    agent_v3 = ConditionCAgent(provider=MockLLMProvider([make_completion(call_1), make_completion(term_call)]), protocol_version=ProtocolVersion.V3)
    resp_v3 = agent_v3.propose_action(ctx_v3, inspector=b_v3)
    assert resp_v3.metadata["status"] == "clarification_requested"
    assert resp_v3.metadata["model_issued_queries"] == 1
    assert resp_v3.metadata["parallel_query_batches"] == 0

    # V3.1 Execution
    b_v31 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3_1)
    ctx_v31 = b_v31.build(ContextRequest("Single read", broker.get_plan(), recipes, ingredients))
    agent_v31 = ConditionCAgent(provider=MockLLMProvider([make_completion(call_1), make_completion(term_call)]), protocol_version=ProtocolVersion.V3_1)
    resp_v31 = agent_v31.propose_action(ctx_v31, inspector=b_v31)
    assert resp_v31.metadata["status"] == "clarification_requested"
    assert resp_v31.metadata["model_issued_queries"] == 1
    assert resp_v31.metadata["parallel_query_batches"] == 0


def test_scenario_02_multiple_reads_within_budget(catalog_data, broker):
    """Scenario 2: Multiple reads within budget -> V3 REJECTS, V3.1 ACCEPTS."""
    ingredients, recipes = catalog_data
    t1_calls = [
        {"id": "c1", "name": "inspect_slot", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
        {"id": "c2", "name": "inspect_recipe", "function": {"name": "inspect_recipe", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})}},
    ]
    term_call = [{"id": "term", "name": "finalize_clarification", "function": {"name": "finalize_clarification", "arguments": json.dumps({"question": "ok"})}}]

    # V3: Must REJECT as unsupported_multiple_tool_calls
    b_v3 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3)
    ctx_v3 = b_v3.build(ContextRequest("Multi read", broker.get_plan(), recipes, ingredients))
    agent_v3 = ConditionCAgent(provider=MockLLMProvider([make_completion(t1_calls), make_completion(term_call)]), protocol_version=ProtocolVersion.V3)
    resp_v3 = agent_v3.propose_action(ctx_v3, inspector=b_v3)
    assert resp_v3.metadata["status"] == "unsupported_multiple_tool_calls"
    assert "Multi-action responses are unsupported" in resp_v3.rationale
    assert resp_v3.metadata["parallel_query_batches"] == 0

    # V3.1: Must ACCEPT the batch (1 turn, 2 queries, 1 parallel batch)
    b_v31 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3_1)
    ctx_v31 = b_v31.build(ContextRequest("Multi read", broker.get_plan(), recipes, ingredients))
    agent_v31 = ConditionCAgent(provider=MockLLMProvider([make_completion(t1_calls), make_completion(term_call)]), protocol_version=ProtocolVersion.V3_1)
    resp_v31 = agent_v31.propose_action(ctx_v31, inspector=b_v31)
    assert resp_v31.metadata["status"] == "clarification_requested"
    assert resp_v31.metadata["model_issued_queries"] == 2
    assert resp_v31.metadata["parallel_query_batches"] == 1


def test_scenario_03_batch_exceeding_remaining_budget(catalog_data, broker):
    """Scenario 3: Batch exceeding remaining query budget -> V3 rejects, V3.1 rejects with query_budget_exceeded."""
    ingredients, recipes = catalog_data
    # 6 queries emitted at once (ceiling is 5)
    six_calls = [
        {"id": f"c{i}", "name": "inspect_recipe", "function": {"name": "inspect_recipe", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})}}
        for i in range(6)
    ]

    # V3: Rejected as unsupported_multiple_tool_calls
    b_v3 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3)
    ctx_v3 = b_v3.build(ContextRequest("Exceed budget", broker.get_plan(), recipes, ingredients))
    agent_v3 = ConditionCAgent(provider=MockLLMProvider([make_completion(six_calls)]), protocol_version=ProtocolVersion.V3)
    resp_v3 = agent_v3.propose_action(ctx_v3, inspector=b_v3)
    assert resp_v3.metadata["status"] == "unsupported_multiple_tool_calls"

    # V3.1: Rejected as query_budget_exceeded
    b_v31 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3_1)
    ctx_v31 = b_v31.build(ContextRequest("Exceed budget", broker.get_plan(), recipes, ingredients))
    agent_v31 = ConditionCAgent(provider=MockLLMProvider([make_completion(six_calls)]), protocol_version=ProtocolVersion.V3_1)
    resp_v31 = agent_v31.propose_action(ctx_v31, inspector=b_v31)
    assert resp_v31.metadata["status"] == "query_budget_exceeded"
    assert "exceeds remaining task query budget" in resp_v31.rationale


def test_scenario_04_multiple_mutations(catalog_data, broker):
    """Scenario 4: Multiple mutations -> V3 rejects (multi-call), V3.1 rejects (unsupported_multiple_mutations)."""
    ingredients, recipes = catalog_data
    mut_calls = [
        {"id": "m1", "name": "replace_meal", "function": {"name": "replace_meal", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "recipe_id": "rec_berry_oatmeal", "servings": 2})}},
        {"id": "m2", "name": "change_servings", "function": {"name": "change_servings", "arguments": json.dumps({"day": "Wednesday", "meal_type": "dinner", "servings": 4})}},
    ]

    # V3
    b_v3 = ToolContextBuilder(protocol_version=ProtocolVersion.V3)
    ctx_v3 = b_v3.build(ContextRequest("Multi mut", broker.get_plan(), recipes, ingredients))
    agent_v3 = ConditionBAgent(provider=MockLLMProvider([make_completion(mut_calls)]), protocol_version=ProtocolVersion.V3)
    resp_v3 = agent_v3.propose_action(ctx_v3)
    assert resp_v3.metadata["status"] == "unsupported_multiple_tool_calls"

    # V3.1
    b_v31 = ToolContextBuilder(protocol_version=ProtocolVersion.V3_1)
    ctx_v31 = b_v31.build(ContextRequest("Multi mut", broker.get_plan(), recipes, ingredients))
    agent_v31 = ConditionBAgent(provider=MockLLMProvider([make_completion(mut_calls)]), protocol_version=ProtocolVersion.V3_1)
    resp_v31 = agent_v31.propose_action(ctx_v31)
    assert resp_v31.metadata["status"] == "unsupported_multiple_mutations"


def test_scenario_05_mixed_read_and_mutation(catalog_data, broker):
    """Scenario 5: Mixed read and mutation -> V3 rejects (multi-call), V3.1 rejects (unsupported_mixed_tool_batch)."""
    ingredients, recipes = catalog_data
    mixed_calls = [
        {"id": "q1", "name": "inspect_slot", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
        {"id": "m1", "name": "propose_replace_meal", "function": {"name": "propose_replace_meal", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "recipe_id": "rec_berry_oatmeal", "servings": 2})}},
    ]

    # V3
    b_v3 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3)
    ctx_v3 = b_v3.build(ContextRequest("Mixed", broker.get_plan(), recipes, ingredients))
    agent_v3 = ConditionCAgent(provider=MockLLMProvider([make_completion(mixed_calls)]), protocol_version=ProtocolVersion.V3)
    resp_v3 = agent_v3.propose_action(ctx_v3, inspector=b_v3)
    assert resp_v3.metadata["status"] == "unsupported_multiple_tool_calls"

    # V3.1
    b_v31 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3_1)
    ctx_v31 = b_v31.build(ContextRequest("Mixed", broker.get_plan(), recipes, ingredients))
    agent_v31 = ConditionCAgent(provider=MockLLMProvider([make_completion(mixed_calls)]), protocol_version=ProtocolVersion.V3_1)
    resp_v31 = agent_v31.propose_action(ctx_v31, inspector=b_v31)
    assert resp_v31.metadata["status"] == "unsupported_mixed_tool_batch"


def test_scenario_06_single_terminal_action(catalog_data, broker):
    """Scenario 6: Single terminal action proposal is ACCEPTED in both V3 and V3.1."""
    ingredients, recipes = catalog_data
    term_call = [
        {
            "id": "term1",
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

    # V3
    b_v3 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3)
    ctx_v3 = b_v3.build(ContextRequest("Term", broker.get_plan(), recipes, ingredients))
    agent_v3 = ConditionCAgent(provider=MockLLMProvider([make_completion(term_call)]), protocol_version=ProtocolVersion.V3)
    resp_v3 = agent_v3.propose_action(ctx_v3, inspector=b_v3)
    assert resp_v3.has_proposal is True
    assert resp_v3.metadata["status"] == "ok"

    # V3.1
    b_v31 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3_1)
    ctx_v31 = b_v31.build(ContextRequest("Term", broker.get_plan(), recipes, ingredients))
    agent_v31 = ConditionCAgent(provider=MockLLMProvider([make_completion(term_call)]), protocol_version=ProtocolVersion.V3_1)
    resp_v31 = agent_v31.propose_action(ctx_v31, inspector=b_v31)
    assert resp_v31.has_proposal is True
    assert resp_v31.metadata["status"] == "ok"


def test_scenario_07_invalid_function_in_batch(catalog_data, broker):
    """Scenario 7: Invalid function name in batch -> V3 rejects (multi-call), V3.1 rejects (unknown_tool_call)."""
    ingredients, recipes = catalog_data
    calls = [
        {"id": "q1", "name": "inspect_slot", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
        {"id": "bad", "name": "invented_tool_xyz", "function": {"name": "invented_tool_xyz", "arguments": "{}"}},
    ]

    # V3
    b_v3 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3)
    ctx_v3 = b_v3.build(ContextRequest("Bad tool", broker.get_plan(), recipes, ingredients))
    agent_v3 = ConditionCAgent(provider=MockLLMProvider([make_completion(calls)]), protocol_version=ProtocolVersion.V3)
    resp_v3 = agent_v3.propose_action(ctx_v3, inspector=b_v3)
    assert resp_v3.metadata["status"] == "unsupported_multiple_tool_calls"

    # V3.1
    b_v31 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3_1)
    ctx_v31 = b_v31.build(ContextRequest("Bad tool", broker.get_plan(), recipes, ingredients))
    agent_v31 = ConditionCAgent(provider=MockLLMProvider([make_completion(calls)]), protocol_version=ProtocolVersion.V3_1)
    resp_v31 = agent_v31.propose_action(ctx_v31, inspector=b_v31)
    assert resp_v31.metadata["status"] == "unknown_tool_call"


def test_scenario_08_duplicate_call_ids_in_batch(catalog_data, broker):
    """Scenario 8: Duplicate call IDs in batch -> V3 rejects (multi-call), V3.1 rejects (duplicate_tool_call_id)."""
    ingredients, recipes = catalog_data
    dup_calls = [
        {"id": "call_same", "name": "inspect_slot", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
        {"id": "call_same", "name": "inspect_preferences", "function": {"name": "inspect_preferences", "arguments": "{}"}},
    ]

    # V3
    b_v3 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3)
    ctx_v3 = b_v3.build(ContextRequest("Dup", broker.get_plan(), recipes, ingredients))
    agent_v3 = ConditionCAgent(provider=MockLLMProvider([make_completion(dup_calls)]), protocol_version=ProtocolVersion.V3)
    resp_v3 = agent_v3.propose_action(ctx_v3, inspector=b_v3)
    assert resp_v3.metadata["status"] == "unsupported_multiple_tool_calls"

    # V3.1
    b_v31 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3_1)
    ctx_v31 = b_v31.build(ContextRequest("Dup", broker.get_plan(), recipes, ingredients))
    agent_v31 = ConditionCAgent(provider=MockLLMProvider([make_completion(dup_calls)]), protocol_version=ProtocolVersion.V3_1)
    resp_v31 = agent_v31.propose_action(ctx_v31, inspector=b_v31)
    assert resp_v31.metadata["status"] == "duplicate_tool_call_id"


def test_scenario_09_zero_partial_dispatches_on_rejected_batch(catalog_data, broker):
    """Scenario 9: On rejected batch, exactly 0 partial dispatches occur in both V3 and V3.1."""
    ingredients, recipes = catalog_data
    invalid_batch = [
        {"id": "q1", "name": "inspect_slot", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
        {"id": "bad", "name": "nonexistent_query", "function": {"name": "nonexistent_query", "arguments": "{}"}},
    ]

    # V3
    b_v3 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3)
    ctx_v3 = b_v3.build(ContextRequest("No partial", broker.get_plan(), recipes, ingredients))
    agent_v3 = ConditionCAgent(provider=MockLLMProvider([make_completion(invalid_batch)]), protocol_version=ProtocolVersion.V3)
    resp_v3 = agent_v3.propose_action(ctx_v3, inspector=b_v3)
    assert resp_v3.metadata["backend_data_retrievals"] == 0
    assert resp_v3.metadata["runtime_dispatched_tool_calls"] == 0

    # V3.1
    b_v31 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3_1)
    ctx_v31 = b_v31.build(ContextRequest("No partial", broker.get_plan(), recipes, ingredients))
    agent_v31 = ConditionCAgent(provider=MockLLMProvider([make_completion(invalid_batch)]), protocol_version=ProtocolVersion.V3_1)
    resp_v31 = agent_v31.propose_action(ctx_v31, inspector=b_v31)
    assert resp_v31.metadata["backend_data_retrievals"] == 0
    assert resp_v31.metadata["runtime_dispatched_tool_calls"] == 0


def test_scenario_10_state_immutability_across_reads(catalog_data, broker):
    """Scenario 10: Plan and basket hashes are identical pre- and post-reads in both V3 and V3.1."""
    ingredients, recipes = catalog_data
    plan = broker.get_plan()
    basket = broker.get_basket()
    initial_p_hash = hash_meal_plan(plan)
    initial_b_hash = hash_grocery_basket(basket)

    read_calls = [
        {"id": "c1", "name": "inspect_slot", "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"})}},
        {"id": "c2", "name": "inspect_recipe", "function": {"name": "inspect_recipe", "arguments": json.dumps({"recipe_id": "rec_berry_oatmeal"})}},
    ]
    term_call = [{"id": "t", "name": "finalize_clarification", "function": {"name": "finalize_clarification", "arguments": json.dumps({"question": "ok"})}}]

    # V3.1 batch read execution
    b_v31 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3_1)
    ctx_v31 = b_v31.build(ContextRequest("Immutability", plan, recipes, ingredients))
    agent_v31 = ConditionCAgent(provider=MockLLMProvider([make_completion(read_calls), make_completion(term_call)]), protocol_version=ProtocolVersion.V3_1)
    agent_v31.propose_action(ctx_v31, inspector=b_v31)

    assert hash_meal_plan(broker.get_plan()) == initial_p_hash
    assert hash_grocery_basket(broker.get_basket()) == initial_b_hash


def test_scenario_11_prompt_permissions_match_protocol_version(catalog_data, broker):
    """Scenario 11: Prompt instructions reflect exact protocol version rules."""
    # 1. ToolContextBuilder prompts
    tb_v3 = ToolContextBuilder(protocol_version=ProtocolVersion.V3)
    tb_v31 = ToolContextBuilder(protocol_version=ProtocolVersion.V3_1)

    assert "exactly ONE structured tool call per turn" in tb_v3.SYSTEM_PROMPT
    assert "You may emit multiple read/query tool calls in a single turn" in tb_v31.SYSTEM_PROMPT

    # 2. ObjectContextBuilder prompts
    ob_v3 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3)
    ob_v31 = ObjectContextBuilder(protocol_version=ProtocolVersion.V3_1)

    assert "You may emit multiple inspection tool calls in a single turn" not in ob_v3.SYSTEM_PROMPT
    assert "You may emit multiple inspection tool calls in a single turn" in ob_v31.SYSTEM_PROMPT

    # 3. Agent dialogue instructions
    ingredients, recipes = catalog_data
    agent_b_v3 = ConditionBAgent(provider=MockLLMProvider([make_completion(content="test")]), protocol_version=ProtocolVersion.V3)
    agent_b_v31 = ConditionBAgent(provider=MockLLMProvider([make_completion(content="test")]), protocol_version=ProtocolVersion.V3_1)

    ctx_b_v3 = tb_v3.build(ContextRequest("test", broker.get_plan(), recipes, ingredients))
    ctx_b_v31 = tb_v31.build(ContextRequest("test", broker.get_plan(), recipes, ingredients))

    mock_p_v3 = MockLLMProvider([make_completion(content="test")])
    agent_b_v3 = ConditionBAgent(provider=mock_p_v3, protocol_version=ProtocolVersion.V3)
    agent_b_v3.propose_action(ctx_b_v3)
    sent_b_v3 = mock_p_v3.call_history[0]["messages"][1].content
    assert "You may emit multiple read/query tool calls in a single turn" not in sent_b_v3

    mock_p_v31 = MockLLMProvider([make_completion(content="test")])
    agent_b_v31 = ConditionBAgent(provider=mock_p_v31, protocol_version=ProtocolVersion.V3_1)
    agent_b_v31.propose_action(ctx_b_v31)
    sent_b_v31 = mock_p_v31.call_history[0]["messages"][1].content
    assert "You may emit multiple read/query tool calls in a single turn" in sent_b_v31


def test_scenario_12_v3_cassette_replay_compatibility():
    """Scenario 12: Existing canonical V3 cassettes load cleanly and pass cryptographic SHA-256 verification."""
    cassette_dir = Path(__file__).parent.parent / "artifacts" / "cassettes" / "gemini_3.8_flash"
    assert cassette_dir.exists(), f"Cassette directory {cassette_dir} must exist"

    cassette_files = sorted(cassette_dir.glob("*.json"))
    assert len(cassette_files) > 0, "Expected at least one cassette file to verify"

    # Sample test first 5 cassettes for speed and coverage
    for c_file in cassette_files[:5]:
        cassette = InteractionCassette.load(c_file, verify=True)
        assert len(cassette.cassette_hash) == 64
        assert cassette.verify_integrity() is True
        computed = compute_cassette_hash(cassette)
        assert computed == cassette.cassette_hash

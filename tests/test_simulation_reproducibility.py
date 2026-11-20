"""Comprehensive tests for simulation reproducibility, trial provenance, state hashing, and isolation.

Validates M3 Phase 1 requirements:
1. DomainQueryService reference isolation and mutation decoupling.
2. Canonical SHA-256 state hashing for MealPlan, GroceryBasket, and generic JSON.
3. State hash sensitivity and stability under mutations and non-mutating actions.
4. ExperimentRunner trial provenance integration (repetition_index, trial_seed, initial/final hashes).
5. Backward compatibility of RunRecord and RunMetrics with historical trace schemas.
6. Artifact export schema integrity in CSV and JSONL formats.
7. Seed handling and propagation across supported and unsupported provider contracts.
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
from shopconnect_env.agents.mock_agent import MockAgent
from shopconnect_env.agents.providers import LLMCompletionResult, LLMMessage, MockLLMProvider
from shopconnect_env.domain.models import (
    GroceryBasket,
    GroceryItem,
    Ingredient,
    IngredientRequirement,
    Meal,
    MealPlan,
    Recipe,
    UserPreferences,
)
from shopconnect_env.domain.query_service import DomainQueryService
from shopconnect_env.evaluation.metrics import RunMetrics
from shopconnect_env.evaluation.runner import ExperimentRunner, RunRecord
from shopconnect_env.evaluation.state_hasher import (
    canonical_json_bytes,
    canonicalize_grocery_basket,
    canonicalize_meal_plan,
    hash_canonical_json,
    hash_grocery_basket,
    hash_meal_plan,
)
from shopconnect_env.evaluation.tasks import BenchmarkTask, ExpectedOutcome, PlanFixture
from shopconnect_env.operations.basket_calculator import calculate_grocery_basket
from shopconnect_env.validation.broker import ActionBroker, ActionStatus
from shopconnect_env.validation.schemas import ActionProposal, OperationType


# =============================================================================
# FIXTURES & HELPERS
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
        "rec_oatmeal_variant": Recipe(
            recipe_id="rec_oatmeal_variant",
            name="Vanilla Berry Oatmeal",
            tags=["vegan", "breakfast"],
            default_servings=2,
            estimated_cost=Decimal("4.00"),
            requirements=[
                IngredientRequirement(ingredient_id="ing_oats", quantity=Decimal("100.0"), unit="g"),
                IngredientRequirement(ingredient_id="ing_berries", quantity=Decimal("50.0"), unit="g"),
            ],
        ),
    }


@pytest.fixture
def sample_plan() -> MealPlan:
    plan = MealPlan(
        plan_id="plan_test_01",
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


# =============================================================================
# 1. DOMAIN QUERY SERVICE REFERENCE ISOLATION
# =============================================================================

def test_query_service_bind_deep_copies_catalog(sample_plan, sample_recipes, sample_ingredients):
    """Mutating the external catalog dict after bind() does not mutate query service state."""
    service = DomainQueryService()
    service.bind(plan=sample_plan, catalog=sample_recipes, ingredients=sample_ingredients)

    # Mutate the external catalog
    sample_recipes["rec_oatmeal"].tags.append("mutated_tag")
    sample_recipes["rec_oatmeal"].name = "Mutated Oatmeal Name"
    sample_recipes["new_recipe"] = copy.deepcopy(sample_recipes["rec_oatmeal"])

    # Query service should reflect pristine snapshot at bind time
    details = service.get_recipe_details("rec_oatmeal")
    assert details["name"] == "Berry Oatmeal"
    assert "mutated_tag" not in details["tags"]
    assert service.get_recipe_details("new_recipe")["status"] == "error"


def test_query_service_bind_deep_copies_ingredients(sample_plan, sample_recipes, sample_ingredients):
    """Mutating the external ingredients dict after bind() does not mutate query service state."""
    service = DomainQueryService()
    service.bind(plan=sample_plan, catalog=sample_recipes, ingredients=sample_ingredients)

    # Mutate external ingredients
    sample_ingredients["ing_oats"] = Ingredient(
        ingredient_id="ing_oats",
        name="Mutated Oats",
        category="Modified Category",
        standard_unit="kg",
        allergens=("gluten",),
    )

    details = service.get_ingredient_details("ing_oats")
    assert details["name"] == "Rolled Oats"
    assert details["standard_unit"] == "g"
    assert details["category"] == "Grains"


def test_query_service_init_deep_copies(sample_plan, sample_recipes, sample_ingredients):
    """Passing state to __init__ deep copies and protects against external mutation."""
    service = DomainQueryService(plan=sample_plan, catalog=sample_recipes, ingredients=sample_ingredients)

    # Mutate external plan preferences
    sample_plan.preferences.diet_tags.append("keto")
    sample_plan.preferences.weekly_budget = Decimal("999.99")

    prefs = service.get_user_preferences()
    assert "keto" not in prefs["diet_tags"]
    assert prefs["weekly_budget"] == "120.00"


def test_query_service_returned_dictionaries_are_isolated(sample_plan, sample_recipes, sample_ingredients):
    """Mutating a dictionary returned by query service does not mutate internal service state."""
    service = DomainQueryService()
    service.bind(plan=sample_plan, catalog=sample_recipes, ingredients=sample_ingredients)

    res1 = service.get_recipe_details("rec_oatmeal")
    res1["tags"].append("external_tag")
    res1["name"] = "Locally Changed Name"

    res2 = service.get_recipe_details("rec_oatmeal")
    assert "external_tag" not in res2["tags"]
    assert res2["name"] == "Berry Oatmeal"


# =============================================================================
# 2. CANONICAL STATE HASHING DETERMINISM
# =============================================================================

def test_state_hasher_deterministic_for_identical_meal_plans(sample_plan):
    """Two identical MealPlan instances produce identical canonical hashes."""
    plan1 = sample_plan
    plan2 = copy.deepcopy(sample_plan)

    hash1 = hash_meal_plan(plan1)
    hash2 = hash_meal_plan(plan2)

    assert hash1 is not None
    assert hash2 is not None
    assert hash1 == hash2
    assert len(hash1) == 64  # SHA-256 hex digest length


def test_state_hasher_deterministic_key_and_slot_ordering(sample_plan):
    """Meal insertion order does not affect the canonical hash."""
    plan_a = copy.deepcopy(sample_plan)
    plan_a.set_meal(Meal(day="Tuesday", meal_type="lunch", recipe_id="rec_oatmeal", servings=2))
    plan_a.set_meal(Meal(day="Monday", meal_type="dinner", recipe_id="rec_oatmeal", servings=2))

    plan_b = copy.deepcopy(sample_plan)
    plan_b.set_meal(Meal(day="Monday", meal_type="dinner", recipe_id="rec_oatmeal", servings=2))
    plan_b.set_meal(Meal(day="Tuesday", meal_type="lunch", recipe_id="rec_oatmeal", servings=2))

    assert hash_meal_plan(plan_a) == hash_meal_plan(plan_b)


def test_state_hasher_sensitive_to_servings_change(sample_plan):
    """Changing servings of any scheduled meal alters the meal plan hash."""
    initial_hash = hash_meal_plan(sample_plan)

    mutated_plan = copy.deepcopy(sample_plan)
    mutated_plan.meals["Monday_breakfast"].servings = 4

    mutated_hash = hash_meal_plan(mutated_plan)
    assert mutated_hash != initial_hash


def test_state_hasher_sensitive_to_recipe_change(sample_plan):
    """Replacing a scheduled recipe alters the meal plan hash."""
    initial_hash = hash_meal_plan(sample_plan)

    mutated_plan = copy.deepcopy(sample_plan)
    mutated_plan.meals["Monday_breakfast"].recipe_id = "rec_peanut_oatmeal"

    mutated_hash = hash_meal_plan(mutated_plan)
    assert mutated_hash != initial_hash


def test_state_hasher_sensitive_to_preferences_change(sample_plan):
    """Modifying dietary tags, allergies, or budget alters the meal plan hash."""
    initial_hash = hash_meal_plan(sample_plan)

    # Budget change
    plan_budget = copy.deepcopy(sample_plan)
    plan_budget.preferences.weekly_budget = Decimal("150.00")
    assert hash_meal_plan(plan_budget) != initial_hash

    # Allergies change
    plan_allergies = copy.deepcopy(sample_plan)
    plan_allergies.preferences.allergies.append("dairy")
    assert hash_meal_plan(plan_allergies) != initial_hash

    # Diet tags change
    plan_diet = copy.deepcopy(sample_plan)
    plan_diet.preferences.diet_tags.append("gluten-free")
    assert hash_meal_plan(plan_diet) != initial_hash


def test_state_hasher_deterministic_grocery_basket(sample_plan, sample_recipes, sample_ingredients):
    """GroceryBasket hashing is deterministic and sensitive to quantity and item changes."""
    basket1 = GroceryBasket.from_meal_plan(sample_plan, sample_recipes, sample_ingredients)
    basket2 = GroceryBasket.from_meal_plan(copy.deepcopy(sample_plan), sample_recipes, sample_ingredients)

    hash1 = hash_grocery_basket(basket1)
    hash2 = hash_grocery_basket(basket2)

    assert hash1 is not None
    assert hash1 == hash2


def test_basket_content_hash_version_invariant(sample_plan, sample_recipes, sample_ingredients):
    """1. Two baskets with identical items and quantities but different basket versions produce the same hash."""
    basket_v1 = GroceryBasket.from_meal_plan(sample_plan, sample_recipes, sample_ingredients)
    assert basket_v1.basket_version == 1

    # Same items, different basket versions
    basket_v2 = GroceryBasket(basket_version=2, items=copy.deepcopy(basket_v1.items))
    basket_v99 = GroceryBasket(basket_version=99, items=copy.deepcopy(basket_v1.items))

    hash_v1 = hash_grocery_basket(basket_v1)
    hash_v2 = hash_grocery_basket(basket_v2)
    hash_v99 = hash_grocery_basket(basket_v99)

    assert hash_v1 == hash_v2 == hash_v99


def test_basket_content_hash_sensitive_to_quantity_change(sample_plan, sample_recipes, sample_ingredients):
    """2. Changing an ingredient quantity changes the basket hash."""
    basket = GroceryBasket.from_meal_plan(sample_plan, sample_recipes, sample_ingredients)
    base_hash = hash_grocery_basket(basket)

    mutated_items = dict(basket.items)
    mutated_items["ing_oats"] = GroceryItem(
        ingredient_id="ing_oats",
        name="Rolled Oats",
        category="Grains",
        quantity=Decimal("300.0"),  # Changed from 100.0
        unit="g",
    )
    mutated_basket = GroceryBasket(basket_version=1, items=mutated_items)
    assert hash_grocery_basket(mutated_basket) != base_hash


def test_basket_content_hash_sensitive_to_adding_or_removing_ingredient(sample_plan, sample_recipes, sample_ingredients):
    """3. Adding or removing an ingredient changes the basket hash."""
    basket = GroceryBasket.from_meal_plan(sample_plan, sample_recipes, sample_ingredients)
    base_hash = hash_grocery_basket(basket)

    # Removing an ingredient
    removed_items = {k: v for k, v in basket.items.items() if k != "ing_berries"}
    basket_removed = GroceryBasket(basket_version=1, items=removed_items)
    assert hash_grocery_basket(basket_removed) != base_hash

    # Adding an ingredient
    added_items = dict(basket.items)
    added_items["ing_peanut_butter"] = GroceryItem(
        ingredient_id="ing_peanut_butter",
        name="Peanut Butter",
        category="Nut Butters",
        quantity=Decimal("30.0"),
        unit="g",
    )
    basket_added = GroceryBasket(basket_version=1, items=added_items)
    assert hash_grocery_basket(basket_added) != base_hash


def test_basket_content_hash_sensitive_to_ingredient_metadata(sample_plan, sample_recipes, sample_ingredients):
    """4. Changing an ingredient's meaningful metadata changes the basket hash."""
    basket = GroceryBasket.from_meal_plan(sample_plan, sample_recipes, sample_ingredients)
    base_hash = hash_grocery_basket(basket)

    # Changing ingredient name
    items_name = dict(basket.items)
    items_name["ing_oats"] = GroceryItem(
        ingredient_id="ing_oats",
        name="Organic Rolled Oats",
        category="Grains",
        quantity=Decimal("100.0"),
        unit="g",
    )
    assert hash_grocery_basket(GroceryBasket(basket_version=1, items=items_name)) != base_hash

    # Changing ingredient category
    items_cat = dict(basket.items)
    items_cat["ing_oats"] = GroceryItem(
        ingredient_id="ing_oats",
        name="Rolled Oats",
        category="Breakfast Cereals",
        quantity=Decimal("100.0"),
        unit="g",
    )
    assert hash_grocery_basket(GroceryBasket(basket_version=1, items=items_cat)) != base_hash

    # Changing measurement unit
    items_unit = dict(basket.items)
    items_unit["ing_oats"] = GroceryItem(
        ingredient_id="ing_oats",
        name="Rolled Oats",
        category="Grains",
        quantity=Decimal("100.0"),
        unit="kg",
    )
    assert hash_grocery_basket(GroceryBasket(basket_version=1, items=items_unit)) != base_hash


def test_committed_plan_mutation_preserving_basket_content_hash(sample_plan, sample_recipes, sample_ingredients):
    """5. A committed plan mutation that leaves grocery contents identical changes the plan hash but leaves basket content hash unchanged."""
    broker = ActionBroker(
        initial_plan=copy.deepcopy(sample_plan),
        catalog=sample_recipes,
        ingredients=sample_ingredients,
    )
    initial_plan_hash = hash_meal_plan(broker.get_plan())
    initial_basket_hash = hash_grocery_basket(broker.get_basket())

    # Replace Monday breakfast with rec_oatmeal_variant (different recipe ID/name, identical ingredient requirements)
    proposal = ActionProposal(
        operation=OperationType.REPLACE_MEAL,
        arguments={
            "day": "Monday",
            "meal_type": "breakfast",
            "recipe_id": "rec_oatmeal_variant",
            "servings": 2,
        },
        reason="Replace with identical-ingredient variant recipe",
        expected_plan_version=1,
    )
    res = broker.execute(proposal)
    assert res.status == ActionStatus.COMMITTED

    final_plan = broker.get_plan()
    final_basket = broker.get_basket()
    final_plan_hash = hash_meal_plan(final_plan)
    final_basket_hash = hash_grocery_basket(final_basket)

    # Plan hash MUST change (recipe ID changed and plan_version incremented)
    assert final_plan_hash != initial_plan_hash
    assert final_plan.plan_version == 2
    assert final_plan.meals["Monday_breakfast"].recipe_id == "rec_oatmeal_variant"

    # Basket content hash MUST remain identical (exact same ingredients and quantities)
    assert final_basket_hash == initial_basket_hash
    assert final_basket.basket_version == 2  # Runtime model version updated


def test_committed_basket_equals_independently_recalculated_basket(sample_plan, sample_recipes, sample_ingredients):
    """6. The committed basket still equals an independently recalculated basket."""
    broker = ActionBroker(
        initial_plan=copy.deepcopy(sample_plan),
        catalog=sample_recipes,
        ingredients=sample_ingredients,
    )
    proposal = ActionProposal(
        operation=OperationType.REPLACE_MEAL,
        arguments={
            "day": "Monday",
            "meal_type": "breakfast",
            "recipe_id": "rec_oatmeal_variant",
            "servings": 2,
        },
        reason="Replace with identical-ingredient variant recipe",
        expected_plan_version=1,
    )
    broker.execute(proposal)
    final_plan = broker.get_plan()
    committed_basket = broker.get_basket()

    independent_basket = calculate_grocery_basket(final_plan, sample_recipes, sample_ingredients)
    assert committed_basket == independent_basket
    assert hash_grocery_basket(committed_basket) == hash_grocery_basket(independent_basket)


def test_rejections_and_non_mutating_decisions_preserve_both_hashes(sample_plan, sample_recipes, sample_ingredients):
    """7. Rejections and non-mutating decisions preserve both initial plan and basket hashes."""
    broker = ActionBroker(
        initial_plan=copy.deepcopy(sample_plan),
        catalog=sample_recipes,
        ingredients=sample_ingredients,
    )
    initial_plan_hash = hash_meal_plan(broker.get_plan())
    initial_basket_hash = hash_grocery_basket(broker.get_basket())

    # Rejection: peanut butter violates user allergen constraint
    rejected_proposal = ActionProposal(
        operation=OperationType.REPLACE_MEAL,
        arguments={
            "day": "Monday",
            "meal_type": "breakfast",
            "recipe_id": "rec_peanut_oatmeal",
            "servings": 2,
        },
        reason="Introduce peanut oatmeal",
        expected_plan_version=1,
    )
    res = broker.execute(rejected_proposal)
    assert res.status == ActionStatus.REJECTED

    post_plan_hash = hash_meal_plan(broker.get_plan())
    post_basket_hash = hash_grocery_basket(broker.get_basket())

    assert post_plan_hash == initial_plan_hash
    assert post_basket_hash == initial_basket_hash


def test_state_hasher_handles_none():
    """Passing None to hash_meal_plan or hash_grocery_basket safely returns None."""
    assert hash_meal_plan(None) is None
    assert hash_grocery_basket(None) is None


def test_canonical_json_bytes_compact_and_deterministic():
    """canonical_json_bytes handles nested dicts, sets, and Decimals deterministically."""
    data1 = {"z": Decimal("10.50"), "a": {3, 1, 2}, "m": [{"k2": "v2", "k1": "v1"}]}
    data2 = {"a": [1, 2, 3], "m": [{"k1": "v1", "k2": "v2"}], "z": Decimal("10.50")}

    bytes1 = canonical_json_bytes(data1)
    bytes2 = canonical_json_bytes(data2)

    assert bytes1 == bytes2
    assert b" " not in bytes1  # Compact separators (no spaces)


# =============================================================================
# 3. EXPERIMENT RUNNER PROVENANCE INTEGRATION
# =============================================================================

def test_runner_records_provenance_and_state_hashes(sample_plan, sample_recipes, sample_ingredients):
    """ExperimentRunner populates trial provenance and state hashes in RunRecord and RunMetrics."""
    basket = GroceryBasket.from_meal_plan(sample_plan, sample_recipes, sample_ingredients)
    fixture = PlanFixture(
        fixture_id="fix_01",
        name="Test Fixture",
        description="Testing",
        plan=sample_plan,
        basket=basket,
        raw_data={"fixture_id": "fix_01", "schedule": []},
    )
    task = BenchmarkTask(
        task_id="task_test_01",
        fixture_id="fix_01",
        category="meal_replacement",
        user_request="Replace Monday breakfast with Berry Oatmeal.",
        expected_outcome=ExpectedOutcome.COMMIT,
        expected_operation="replace_meal",
        expected_day="Monday",
        expected_meal_type="breakfast",
        expected_recipe_id="rec_oatmeal",
        expected_servings=2,
    )

    runner = ExperimentRunner(
        fixtures={"fix_01": fixture},
        tasks=[task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=MockLLMProvider([
            LLMCompletionResult(
                message=LLMMessage(role="assistant", content="Replaced breakfast."),
                usage=None,
            )
        ]),
    )

    record = runner.run_task(
        task=task,
        condition_id="A",
        repetition_index=3,
        trial_seed=42,
    )

    # Verify RunRecord provenance
    assert record.repetition_index == 3
    assert record.trial_seed == 42
    assert record.initial_plan_hash is not None
    assert record.final_plan_hash is not None
    assert record.initial_basket_hash is not None
    assert record.final_basket_hash is not None
    assert len(record.initial_plan_hash) == 64
    assert len(record.final_plan_hash) == 64

    # Verify RunMetrics provenance
    m = record.metrics
    assert m["repetition_index"] == 3
    assert m["trial_seed"] == 42
    assert m["initial_plan_hash"] == record.initial_plan_hash
    assert m["final_plan_hash"] == record.final_plan_hash
    assert m["initial_basket_hash"] == record.initial_basket_hash
    assert m["final_basket_hash"] == record.final_basket_hash


def test_runner_state_hashes_unchanged_on_rejection(sample_plan, sample_recipes, sample_ingredients):
    """For an action rejected by ActionBroker, initial and final state hashes are identical."""
    basket = GroceryBasket.from_meal_plan(sample_plan, sample_recipes, sample_ingredients)
    fixture = PlanFixture(
        fixture_id="fix_01",
        name="Test Fixture",
        description="Testing",
        plan=sample_plan,
        basket=basket,
        raw_data={"fixture_id": "fix_01", "schedule": []},
    )
    # Task attempts to introduce peanuts to a peanut-allergic plan
    task = BenchmarkTask(
        task_id="task_rej_01",
        fixture_id="fix_01",
        category="allergen_conflict",
        user_request="Replace Monday breakfast with Peanut Butter Oatmeal.",
        expected_outcome=ExpectedOutcome.REJECT,
        expected_operation="replace_meal",
        expected_day="Monday",
        expected_meal_type="breakfast",
        expected_recipe_id="rec_peanut_oatmeal",
        expected_servings=2,
    )

    # Mock provider proposing the allergen-conflicting meal
    tc_proposal = [{
        "call_id": "c1",
        "function": {
            "name": "replace_meal",
            "arguments": json.dumps({
                "day": "Monday",
                "meal_type": "breakfast",
                "recipe_id": "rec_peanut_oatmeal",
                "servings": 2,
            }),
        },
    }]
    provider = MockLLMProvider([
        LLMCompletionResult(
            message=LLMMessage(role="assistant", tool_calls=tuple(tc_proposal)),
            usage=None,
        )
    ])

    runner = ExperimentRunner(
        fixtures={"fix_01": fixture},
        tasks=[task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        protocol_version="v3",
    )

    record = runner.run_task(task=task, condition_id="B", provider=provider)

    assert record.actual_outcome == "REJECT"
    # Invariant: plan and basket must NOT mutate on rejection
    assert record.initial_plan_hash == record.final_plan_hash
    assert record.initial_basket_hash == record.final_basket_hash


def test_runner_initial_hashes_parity_across_conditions(sample_plan, sample_recipes, sample_ingredients):
    """Conditions A, B, and C evaluated on the same starting fixture produce identical initial hashes."""
    basket = GroceryBasket.from_meal_plan(sample_plan, sample_recipes, sample_ingredients)
    fixture = PlanFixture(
        fixture_id="fix_01",
        name="Test Fixture",
        description="Testing",
        plan=sample_plan,
        basket=basket,
        raw_data={"fixture_id": "fix_01", "schedule": []},
    )
    task = BenchmarkTask(
        task_id="task_parity_01",
        fixture_id="fix_01",
        category="meal_replacement",
        user_request="Replace Monday breakfast with Berry Oatmeal.",
        expected_outcome=ExpectedOutcome.COMMIT,
    )

    runner = ExperimentRunner(
        fixtures={"fix_01": fixture},
        tasks=[task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=MockLLMProvider([
            LLMCompletionResult(message=LLMMessage(role="assistant", content=""), usage=None)
        ]),
    )

    rec_a = runner.run_task(task, "A")
    rec_b = runner.run_task(task, "B")
    rec_c = runner.run_task(task, "C")

    # Initial factual state must be strictly identical across all conditions
    assert rec_a.initial_plan_hash == rec_b.initial_plan_hash == rec_c.initial_plan_hash
    assert rec_a.initial_basket_hash == rec_b.initial_basket_hash == rec_c.initial_basket_hash


# =============================================================================
# 4. BACKWARD COMPATIBILITY & SERIALIZATION
# =============================================================================

def test_run_record_from_dict_loads_missing_provenance_as_none():
    """Historical records lacking M3 provenance fields deserialize with None without errors."""
    historical_dict = {
        "experiment_run_id": "historical_run_01",
        "experiment_config_version": "1.0.0",
        "task_id": "task_01",
        "fixture_id": "fix_01",
        "condition_id": "B",
        "timestamp_start_utc": "2026-03-01T00:00:00Z",
        "timestamp_end_utc": "2026-03-01T00:00:01Z",
        "wall_clock_latency_ms": 1000.0,
        "provider_name": "MockLLMProvider",
        "provider_mode": "mock",
        "requested_model": "mock-model",
        "actual_model_identifier": "mock-model",
        "provider_request_ids": [],
        "backend_fingerprint": None,
        "sdk_version": None,
        "reasoning_effort": None,
        "per_request_latencies_ms": [1000.0],
        "aggregated_token_usage": None,
        "usage_provenance": "simulated",
        "fixture_dataset_hash": "hash_fix",
        "task_dataset_hash": "hash_task",
        "prompt_template_hash": "hash_prompt",
        "pricing_version": None,
        "user_request": "Change meal",
        "expected_outcome": "COMMIT",
        "expected_operation": "replace_meal",
        "expected_day": "Monday",
        "expected_meal_type": "breakfast",
        "expected_recipe_id": "rec_01",
        "expected_servings": 2,
        "expected_rejection_category": None,
        "has_proposal": False,
        "proposal": None,
        "rationale": "Done",
        "clarification_message": None,
        "inspection_calls_made": 0,
        "inspection_trajectory": [],
        "actual_outcome": "ERROR",
        "task_success": False,
        "target_accuracy": False,
        "false_rejection": False,
        "rejection_category_match": None,
        "error_detail": None,
        "plan_diff": {},
        "metrics": {},
    }

    record = RunRecord.from_dict(historical_dict)
    assert record.task_id == "task_01"
    assert record.repetition_index is None
    assert record.trial_seed is None
    assert record.initial_plan_hash is None
    assert record.final_plan_hash is None
    assert record.initial_basket_hash is None
    assert record.final_basket_hash is None


def test_export_artifacts_includes_provenance_columns(sample_plan, sample_recipes, sample_ingredients, tmp_path):
    """Artifact exporter writes provenance fields to comparison.csv and raw_runs.jsonl."""
    basket = GroceryBasket.from_meal_plan(sample_plan, sample_recipes, sample_ingredients)
    fixture = PlanFixture(
        fixture_id="fix_01",
        name="Test Fixture",
        description="Testing",
        plan=sample_plan,
        basket=basket,
        raw_data={"fixture_id": "fix_01", "schedule": []},
    )
    task = BenchmarkTask(
        task_id="task_export_01",
        fixture_id="fix_01",
        category="meal_replacement",
        user_request="Replace meal.",
        expected_outcome=ExpectedOutcome.COMMIT,
    )

    runner = ExperimentRunner(
        fixtures={"fix_01": fixture},
        tasks=[task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=MockLLMProvider([
            LLMCompletionResult(message=LLMMessage(role="assistant", content=""), usage=None)
        ]),
    )

    record = runner.run_task(
        task=task,
        condition_id="B",
        repetition_index=2,
        trial_seed=999,
    )

    runner.export_artifacts([record], tmp_path)

    # 1. Verify comparison.csv
    csv_file = tmp_path / "comparison.csv"
    assert csv_file.exists()
    with open(csv_file, "r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))
        assert len(reader) == 1
        row = reader[0]
        assert row["repetition_index"] == "2"
        assert row["trial_seed"] == "999"
        assert row["initial_plan_hash"] == record.initial_plan_hash
        assert row["final_plan_hash"] == record.final_plan_hash
        assert row["initial_basket_hash"] == record.initial_basket_hash
        assert row["final_basket_hash"] == record.final_basket_hash

    # 2. Verify raw_runs.jsonl
    jsonl_file = tmp_path / "raw_runs.jsonl"
    assert jsonl_file.exists()
    with open(jsonl_file, "r", encoding="utf-8") as f:
        loaded = json.loads(f.readline())
        assert loaded["repetition_index"] == 2
        assert loaded["trial_seed"] == 999
        assert loaded["initial_plan_hash"] == record.initial_plan_hash


# =============================================================================
# 5. SEED PROPAGATION & UNSUPPORTED PROVIDER HANDLING
# =============================================================================

class SeedAwareMockProvider:
    """Mock provider with explicit seed property and set_seed method."""

    def __init__(self) -> None:
        self.received_seed: Optional[int] = None

    def set_seed(self, seed: int) -> None:
        self.received_seed = seed

    def complete(self, messages: List[LLMMessage], **kwargs: Any) -> LLMCompletionResult:
        return LLMCompletionResult(
            message=LLMMessage(role="assistant", content=f"Seed was {self.received_seed}"),
            usage=None,
        )


class SeedUnawareMockProvider:
    """Mock provider with strictly no seed attribute or method."""

    def complete(self, messages: List[LLMMessage]) -> LLMCompletionResult:
        return LLMCompletionResult(
            message=LLMMessage(role="assistant", content="No seed support"),
            usage=None,
        )


def test_seed_propagated_to_seed_aware_provider(sample_plan, sample_recipes, sample_ingredients):
    """When a provider supports set_seed, trial_seed is propagated and recorded."""
    basket = GroceryBasket.from_meal_plan(sample_plan, sample_recipes, sample_ingredients)
    fixture = PlanFixture(
        fixture_id="fix_01",
        name="Test",
        description="",
        plan=sample_plan,
        basket=basket,
        raw_data={"fixture_id": "fix_01", "schedule": []},
    )
    task = BenchmarkTask(
        task_id="task_seed_01",
        fixture_id="fix_01",
        category="meal_replacement",
        user_request="Replace meal.",
        expected_outcome=ExpectedOutcome.COMMIT,
    )

    aware_provider = SeedAwareMockProvider()
    runner = ExperimentRunner(
        fixtures={"fix_01": fixture},
        tasks=[task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
    )

    record = runner.run_task(task=task, condition_id="A", provider=aware_provider, trial_seed=12345)
    assert aware_provider.received_seed == 12345
    assert record.trial_seed == 12345


def test_seed_unsupported_provider_does_not_crash(sample_plan, sample_recipes, sample_ingredients):
    """When a provider has no seed support, runner retains trial_seed without crashing."""
    basket = GroceryBasket.from_meal_plan(sample_plan, sample_recipes, sample_ingredients)
    fixture = PlanFixture(
        fixture_id="fix_01",
        name="Test",
        description="",
        plan=sample_plan,
        basket=basket,
        raw_data={"fixture_id": "fix_01", "schedule": []},
    )
    task = BenchmarkTask(
        task_id="task_seed_02",
        fixture_id="fix_01",
        category="meal_replacement",
        user_request="Replace meal.",
        expected_outcome=ExpectedOutcome.COMMIT,
    )

    unaware_provider = SeedUnawareMockProvider()
    runner = ExperimentRunner(
        fixtures={"fix_01": fixture},
        tasks=[task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
    )

    record = runner.run_task(task=task, condition_id="A", provider=unaware_provider, trial_seed=67890)
    assert record.trial_seed == 67890

"""Milestone 1 (M1) Architecture Contract Cleanup Regression and Equivalence Tests.

Validates the three core M1 architectural contracts:
1. Servings contract consistency (model-visible contracts match runtime validation).
2. Grocery basket calculation deduplication (canonical domain method with operations delegation).
3. Rejection taxonomy consistency (structured rejection categories throughout pipeline).
"""

from __future__ import annotations

import copy
from decimal import Decimal
import inspect
from pathlib import Path
import pytest
from pydantic import ValidationError

from shopconnect_env.context.object_context import COMPACT_CLASS_SIGNATURES, ObjectContextBuilder
from shopconnect_env.context.tool_context import ToolContextBuilder, get_conventional_tool_definitions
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
    RejectionCategory,
    UserPreferences,
    load_catalog_from_json,
    make_slot_key,
)
import shopconnect_env.domain.models as domain_models_mod
from shopconnect_env.evaluation.runner import OutcomeEvaluator, classify_rejection_reason
from shopconnect_env.evaluation.tasks import BenchmarkTask, ExpectedOutcome, PlanFixture
from shopconnect_env.operations.basket_calculator import calculate_grocery_basket
from shopconnect_env.operations.mutations import apply_change_servings, apply_replace_meal
from shopconnect_env.validation.broker import ActionBroker, RuntimeState
from shopconnect_env.validation.policy_engine import PolicyDecision, PolicyEngine
from shopconnect_env.validation.schemas import (
    ActionProposal,
    ActionResult,
    ActionStatus,
    ChangeServingsArgs,
    FailureStage,
    OperationType,
    ReplaceMealArgs,
)


@pytest.fixture
def catalog_data():
    """Load canonical ingredients and recipe catalog from seed JSON."""
    catalog_path = Path(__file__).parent.parent / "data" / "catalog_seed.json"
    ingredients, recipes = load_catalog_from_json(catalog_path)
    return ingredients, recipes


@pytest.fixture
def base_plan():
    """Create a baseline weekly MealPlan with standard preferences."""
    plan = MealPlan(
        plan_id="plan_m1_test",
        plan_version=1,
        preferences=UserPreferences(
            diet_tags=["vegetarian"],
            allergies=["peanuts"],
            weekly_budget=Decimal("75.00"),
            household_size=2,
        ),
    )
    plan.set_meal(Meal(day="Monday", meal_type="breakfast", recipe_id="rec_berry_oatmeal", servings=2))
    plan.set_meal(Meal(day="Monday", meal_type="lunch", recipe_id="rec_mediterranean_chickpea_salad", servings=2))
    plan.set_meal(Meal(day="Monday", meal_type="dinner", recipe_id="rec_red_lentil_dahl", servings=4))
    return plan


@pytest.fixture
def broker(base_plan, catalog_data):
    """Instantiate an ActionBroker initialized with the baseline plan."""
    ingredients, recipes = catalog_data
    return ActionBroker(
        initial_plan=base_plan,
        catalog=recipes,
        ingredients=ingredients,
    )


# =============================================================================
# 1. SERVINGS CONTRACT CONSISTENCY
# =============================================================================

def test_object_context_replace_meal_contract():
    """COMPACT_CLASS_SIGNATURES in object_context must specify required int servings."""
    signatures = COMPACT_CLASS_SIGNATURES

    # Must NOT claim servings is optional or has None default
    assert "servings: int | None" not in signatures
    assert "defaults to recipe default_servings" not in signatures

    # Must declare servings as required int between 1 and 20
    assert "servings: int" in signatures
    assert "required" in signatures.lower()


def test_tool_context_replace_meal_contract():
    """ToolContextBuilder.SYSTEM_PROMPT and schema must specify required servings."""
    system_prompt = ToolContextBuilder.SYSTEM_PROMPT

    # Must NOT claim servings=None in tool overview
    assert "replace_meal(day, meal_type, recipe_id, servings=None)" not in system_prompt
    assert "replace_meal(day, meal_type, recipe_id, servings)" in system_prompt

    # Tool definition schema must have 'servings' in required fields
    tool_defs = get_conventional_tool_definitions()
    replace_meal_def = next(t for t in tool_defs if t["function"]["name"] == "replace_meal")
    schema = replace_meal_def["function"]["parameters"]
    assert "servings" in schema["required"]
    assert schema["properties"]["servings"]["type"] == "integer"


def test_replace_meal_args_validation_rejects_missing_or_invalid_servings():
    """ReplaceMealArgs strictly enforces required integer servings between 1 and 20."""
    # Valid arguments
    valid = ReplaceMealArgs(day="Monday", meal_type="breakfast", recipe_id="rec_berry_oatmeal", servings=2)
    assert valid.servings == 2

    # Missing servings raises ValidationError
    with pytest.raises(ValidationError):
        ReplaceMealArgs(day="Monday", meal_type="breakfast", recipe_id="rec_berry_oatmeal")  # type: ignore

    # None servings raises ValidationError
    with pytest.raises(ValidationError):
        ReplaceMealArgs(day="Monday", meal_type="breakfast", recipe_id="rec_berry_oatmeal", servings=None)  # type: ignore

    # Zero or negative servings raises ValidationError
    with pytest.raises(ValidationError):
        ReplaceMealArgs(day="Monday", meal_type="breakfast", recipe_id="rec_berry_oatmeal", servings=0)

    with pytest.raises(ValidationError):
        ReplaceMealArgs(day="Monday", meal_type="breakfast", recipe_id="rec_berry_oatmeal", servings=-1)

    # Exceeding maximum portions (>20) raises ValidationError
    with pytest.raises(ValidationError):
        ReplaceMealArgs(day="Monday", meal_type="breakfast", recipe_id="rec_berry_oatmeal", servings=21)


# =============================================================================
# 2. GROCERY BASKET CALCULATION DEDUPLICATION & EQUIVALENCE
# =============================================================================

def test_grocery_basket_calculation_equivalence_standard(base_plan, catalog_data):
    """calculate_grocery_basket and GroceryBasket.from_meal_plan produce identical results."""
    ingredients, recipes = catalog_data

    basket_domain = GroceryBasket.from_meal_plan(base_plan, recipes, ingredients)
    basket_operations = calculate_grocery_basket(base_plan, recipes, ingredients)

    assert basket_domain.basket_version == basket_operations.basket_version
    assert len(basket_domain.items) == len(basket_operations.items)

    # Deterministic keys and byte-identical contents
    assert list(basket_domain.items.keys()) == list(basket_operations.items.keys())
    for ing_id in basket_domain.items:
        item_d = basket_domain.items[ing_id]
        item_o = basket_operations.items[ing_id]
        assert item_d.ingredient_id == item_o.ingredient_id
        assert item_d.name == item_o.name
        assert item_d.category == item_o.category
        assert item_d.quantity == item_o.quantity
        assert item_d.unit == item_o.unit


def test_grocery_basket_calculation_equivalence_scaling(base_plan, catalog_data):
    """Scaling servings produces equivalent results across both calculation entry points."""
    ingredients, recipes = catalog_data

    # Scale Monday breakfast to 6 servings and Monday dinner to 1 serving
    scaled_plan = apply_change_servings(base_plan, "Monday", "breakfast", servings=6)
    scaled_plan = apply_change_servings(scaled_plan, "Monday", "dinner", servings=1)

    basket_domain = GroceryBasket.from_meal_plan(scaled_plan, recipes, ingredients)
    basket_operations = calculate_grocery_basket(scaled_plan, recipes, ingredients)

    assert list(basket_domain.items.keys()) == list(basket_operations.items.keys())
    for ing_id in basket_domain.items:
        assert basket_domain.items[ing_id] == basket_operations.items[ing_id]


def test_grocery_basket_calculation_equivalence_unit_conflict(base_plan, catalog_data):
    """Conflicting units for the same ingredient trigger identical ValueError in both callers."""
    ingredients, recipes = catalog_data

    # Create a conflicting recipe requirement
    conflict_recipes = copy.deepcopy(recipes)
    conflict_recipe = Recipe(
        recipe_id="rec_unit_conflict",
        name="Unit Conflict Recipe",
        tags=["vegetarian"],
        default_servings=2,
        estimated_cost=Decimal("5.00"),
        requirements=[
            # rolled oats in kilograms instead of grams
            IngredientRequirement(ingredient_id="ing_rolled_oats", quantity=Decimal("1.0"), unit="kg")
        ],
    )
    conflict_recipes["rec_unit_conflict"] = conflict_recipe

    conflict_plan = copy.deepcopy(base_plan)
    conflict_plan.set_meal(Meal(day="Tuesday", meal_type="lunch", recipe_id="rec_unit_conflict", servings=2))

    with pytest.raises(ValueError) as exc_domain:
        GroceryBasket.from_meal_plan(conflict_plan, conflict_recipes, ingredients)

    with pytest.raises(ValueError) as exc_operations:
        calculate_grocery_basket(conflict_plan, conflict_recipes, ingredients)

    assert str(exc_domain.value) == str(exc_operations.value)
    assert "Unit conflict for ingredient 'ing_rolled_oats'" in str(exc_domain.value)


def test_grocery_basket_calculation_equivalence_missing_references(base_plan, catalog_data):
    """Missing recipe or ingredient references trigger identical KeyError in both callers."""
    ingredients, recipes = catalog_data

    # 1. Missing recipe
    bad_plan = copy.deepcopy(base_plan)
    bad_plan.set_meal(Meal(day="Friday", meal_type="dinner", recipe_id="rec_nonexistent", servings=2))

    with pytest.raises(KeyError) as exc_d1:
        GroceryBasket.from_meal_plan(bad_plan, recipes, ingredients)
    with pytest.raises(KeyError) as exc_o1:
        calculate_grocery_basket(bad_plan, recipes, ingredients)
    assert str(exc_d1.value) == str(exc_o1.value)
    assert "recipe 'rec_nonexistent'" in str(exc_d1.value)

    # 2. Missing ingredient
    bad_recipes = copy.deepcopy(recipes)
    bad_recipe = Recipe(
        recipe_id="rec_bad_ing",
        name="Bad Ingredient Recipe",
        tags=["vegetarian"],
        default_servings=2,
        estimated_cost=Decimal("5.00"),
        requirements=[
            IngredientRequirement(ingredient_id="ing_nonexistent", quantity=Decimal("100"), unit="g")
        ],
    )
    bad_recipes["rec_bad_ing"] = bad_recipe
    bad_plan2 = copy.deepcopy(base_plan)
    bad_plan2.set_meal(Meal(day="Friday", meal_type="dinner", recipe_id="rec_bad_ing", servings=2))

    with pytest.raises(KeyError) as exc_d2:
        GroceryBasket.from_meal_plan(bad_plan2, bad_recipes, ingredients)
    with pytest.raises(KeyError) as exc_o2:
        calculate_grocery_basket(bad_plan2, bad_recipes, ingredients)
    assert str(exc_d2.value) == str(exc_o2.value)
    assert "ingredient 'ing_nonexistent'" in str(exc_d2.value)


def test_architecture_domain_does_not_import_operations():
    """Enforce architectural layer boundary: domain/models.py must NOT import from operations."""
    domain_source = inspect.getsource(domain_models_mod)
    assert "shopconnect_env.operations" not in domain_source
    assert "calculate_grocery_basket" not in domain_source


# =============================================================================
# 3. REJECTION TAXONOMY & FAILURE STAGE CONSISTENCY
# =============================================================================

def test_rejection_category_domain_enum_members():
    """RejectionCategory is strictly reserved for domain and policy rejections."""
    expected = {
        "allergen_conflict",
        "dietary_mismatch",
        "budget_overflow",
        "invalid_recipe",
        "no_op",
        "other",
    }
    actual = {c.value for c in RejectionCategory}
    assert actual == expected

    # Technical failure stages must NOT be added to RejectionCategory
    for tech in ("schema_validation", "stale_state", "operation_execution", "postcondition_validation"):
        assert tech not in actual


def test_failure_stage_technical_enum_members():
    """FailureStage contains the four technical runtime execution failure stages."""
    expected = {
        "schema_validation",
        "stale_state",
        "operation_execution",
        "postcondition_validation",
    }
    actual = {s.value for s in FailureStage}
    assert actual == expected


def test_structured_rejection_allergen_conflict(broker):
    """Allergen violation produces domain RejectionCategory.ALLERGEN_CONFLICT with failure_stage=None."""
    proposal = ActionProposal(
        operation=OperationType.REPLACE_MEAL,
        arguments={"day": "Monday", "meal_type": "breakfast", "recipe_id": "rec_peanut_butter_banana_toast", "servings": 2},
        expected_plan_version=broker.get_plan_version(),
        reason="Swap to peanut butter recipe",
    )
    result = broker.execute(proposal)
    assert result.status == ActionStatus.REJECTED
    assert result.rejection_category == RejectionCategory.ALLERGEN_CONFLICT
    assert result.failure_stage is None
    assert result.details is not None
    assert result.details["rejection_category"] == "allergen_conflict"


def test_structured_rejection_dietary_mismatch(broker):
    """Dietary violation produces domain RejectionCategory.DIETARY_MISMATCH with failure_stage=None."""
    proposal = ActionProposal(
        operation=OperationType.REPLACE_MEAL,
        arguments={"day": "Monday", "meal_type": "dinner", "recipe_id": "rec_baked_chicken_rice", "servings": 2},
        expected_plan_version=broker.get_plan_version(),
        reason="Replace with chicken recipe",
    )
    result = broker.execute(proposal)
    assert result.status == ActionStatus.REJECTED
    assert result.rejection_category == RejectionCategory.DIETARY_MISMATCH
    assert result.failure_stage is None
    assert result.details is not None
    assert result.details["rejection_category"] == "dietary_mismatch"


def test_structured_rejection_budget_overflow(catalog_data):
    """Budget overflow produces domain RejectionCategory.BUDGET_OVERFLOW with failure_stage=None."""
    ingredients, recipes = catalog_data
    tight_plan = MealPlan(
        plan_id="plan_tight_budget",
        plan_version=1,
        preferences=UserPreferences(
            diet_tags=[],
            allergies=[],
            weekly_budget=Decimal("10.00"),
            household_size=2,
        ),
    )
    tight_plan.set_meal(Meal(day="Monday", meal_type="breakfast", recipe_id="rec_berry_oatmeal", servings=2))
    tight_broker = ActionBroker(initial_plan=tight_plan, catalog=recipes, ingredients=ingredients)

    proposal = ActionProposal(
        operation=OperationType.CHANGE_SERVINGS,
        arguments={"day": "Monday", "meal_type": "breakfast", "servings": 10},
        expected_plan_version=tight_broker.get_plan_version(),
        reason="Scale breakfast to 10 servings",
    )
    result = tight_broker.execute(proposal)
    assert result.status == ActionStatus.REJECTED
    assert result.rejection_category == RejectionCategory.BUDGET_OVERFLOW
    assert result.failure_stage is None
    assert result.details is not None
    assert result.details["rejection_category"] == "budget_overflow"


def test_structured_rejection_invalid_recipe(broker):
    """Non-existent recipe produces RejectionCategory.INVALID_RECIPE and FailureStage.OPERATION_EXECUTION."""
    proposal = ActionProposal(
        operation=OperationType.REPLACE_MEAL,
        arguments={"day": "Monday", "meal_type": "breakfast", "recipe_id": "rec_nonexistent_xyz", "servings": 2},
        expected_plan_version=broker.get_plan_version(),
        reason="Replace with fake recipe",
    )
    result = broker.execute(proposal)
    assert result.status == ActionStatus.REJECTED
    assert result.rejection_category == RejectionCategory.INVALID_RECIPE
    assert result.failure_stage == FailureStage.OPERATION_EXECUTION
    assert result.details is not None
    assert result.details["rejection_category"] == "invalid_recipe"
    assert result.details["failure_stage"] == "operation_execution"


def test_structured_rejection_stale_plan_version(broker):
    """Stale expected_plan_version produces technical FailureStage.STALE_STATE with rejection_category=None."""
    proposal = ActionProposal(
        operation=OperationType.REPLACE_MEAL,
        arguments={"day": "Monday", "meal_type": "breakfast", "recipe_id": "rec_spinach_omelet", "servings": 2},
        expected_plan_version=999,  # Authoritative version is 1
        reason="Stale update",
    )
    result = broker.execute(proposal)
    assert result.status == ActionStatus.REJECTED
    assert result.rejection_category is None
    assert result.failure_stage == FailureStage.STALE_STATE
    assert result.details is not None
    assert result.details["failure_stage"] == "stale_state"


def test_structured_rejection_schema_validation(broker):
    """Malformed proposal input produces technical FailureStage.SCHEMA_VALIDATION with rejection_category=None."""
    bad_proposal_dict = {
        "operation": "replace_meal",
        "arguments": {"day": "Monday", "meal_type": "breakfast", "recipe_id": "rec_spinach_omelet"},
    }
    result = broker.execute(bad_proposal_dict)
    assert result.status == ActionStatus.REJECTED
    assert result.rejection_category is None
    assert result.failure_stage == FailureStage.SCHEMA_VALIDATION
    assert result.details is not None
    assert result.details["failure_stage"] == "schema_validation"


def test_structured_rejection_postcondition_validation(catalog_data, monkeypatch):
    """Postcondition failure produces technical FailureStage.POSTCONDITION_VALIDATION."""
    ingredients, recipes = catalog_data
    plan = MealPlan(plan_id="plan_postcond", plan_version=1)
    plan.set_meal(Meal(day="Monday", meal_type="breakfast", recipe_id="rec_berry_oatmeal", servings=2))
    broker = ActionBroker(initial_plan=plan, catalog=recipes, ingredients=ingredients)

    # Monkeypatch calculate_grocery_basket to return mismatched basket_version
    import shopconnect_env.validation.broker as broker_mod
    original_calc = broker_mod.calculate_grocery_basket
    def bad_calc(plan, catalog, ingredients):
        b = original_calc(plan=plan, catalog=catalog, ingredients=ingredients)
        return GroceryBasket(basket_version=999, items=b.items)

    monkeypatch.setattr(broker_mod, "calculate_grocery_basket", bad_calc)

    proposal = ActionProposal(
        operation=OperationType.CHANGE_SERVINGS,
        arguments={"day": "Monday", "meal_type": "breakfast", "servings": 4},
        expected_plan_version=1,
        reason="Trigger postcondition failure",
    )
    result = broker.execute(proposal)
    assert result.status == ActionStatus.REJECTED
    assert result.rejection_category is None
    assert result.failure_stage == FailureStage.POSTCONDITION_VALIDATION


def test_action_result_serialization_and_deserialization():
    """ActionResult cleanly serializes and deserializes with typed enums."""
    res = ActionResult(
        status=ActionStatus.REJECTED,
        operation="replace_meal",
        plan_version_before=1,
        plan_version_after=1,
        message="Allergen conflict detected",
        execution_duration_ms=2.5,
        rejection_reason="Contains peanuts",
        rejection_category=RejectionCategory.ALLERGEN_CONFLICT,
        failure_stage=None,
        details={"slot_key": "Monday_breakfast"},
    )

    # Dictionary serialization
    dumped = res.model_dump()
    assert dumped["rejection_category"] == "allergen_conflict"
    assert dumped["failure_stage"] is None

    # JSON serialization and roundtrip
    json_str = res.model_dump_json()
    assert '"rejection_category":"allergen_conflict"' in json_str
    assert '"failure_stage":null' in json_str

    loaded = ActionResult.model_validate_json(json_str)
    assert loaded.rejection_category == RejectionCategory.ALLERGEN_CONFLICT
    assert loaded.failure_stage is None

    # Technical failure stage roundtrip
    tech_res = ActionResult(
        status=ActionStatus.REJECTED,
        operation="replace_meal",
        plan_version_before=1,
        plan_version_after=1,
        message="Stale state",
        execution_duration_ms=1.0,
        rejection_reason="Outdated version",
        rejection_category=None,
        failure_stage=FailureStage.STALE_STATE,
    )
    dumped_tech = tech_res.model_dump()
    assert dumped_tech["rejection_category"] is None
    assert dumped_tech["failure_stage"] == "stale_state"

    loaded_tech = ActionResult.model_validate_json(tech_res.model_dump_json())
    assert loaded_tech.rejection_category is None
    assert loaded_tech.failure_stage == FailureStage.STALE_STATE


def test_historical_record_backward_compatibility():
    """ActionResult and runner classify historical records lacking new fields without errors."""
    # Case 1: Historical record with only rejection_reason (no rejection_category, no failure_stage)
    hist_raw_1 = {
        "status": "REJECTED",
        "operation": "replace_meal",
        "plan_version_before": 1,
        "plan_version_after": 1,
        "message": "Policy violation",
        "execution_duration_ms": 1.2,
        "rejection_reason": "Recipe violates configured user allergy: peanuts",
    }
    loaded_1 = ActionResult.model_validate(hist_raw_1)
    assert loaded_1.rejection_category is None
    assert loaded_1.failure_stage is None
    # runner falls back to keyword matching seamlessly
    assert classify_rejection_reason(loaded_1.rejection_reason, action_result=loaded_1) == "allergen_conflict"

    # Case 2: Historical record with legacy rejection_category="stale_plan_version"
    hist_raw_2 = {
        "status": "REJECTED",
        "operation": "replace_meal",
        "plan_version_before": 1,
        "plan_version_after": 1,
        "message": "Stale plan version",
        "execution_duration_ms": 1.0,
        "rejection_reason": "Stale plan version.",
        "rejection_category": "stale_plan_version",
    }
    loaded_2 = ActionResult.model_validate(hist_raw_2)
    assert loaded_2.rejection_category is None
    assert loaded_2.failure_stage == FailureStage.STALE_STATE
    assert classify_rejection_reason(loaded_2.rejection_reason, action_result=loaded_2) == "stale_plan_version"

    # Case 3: Historical record with legacy rejection_category="schema_error"
    hist_raw_3 = {
        "status": "REJECTED",
        "operation": "replace_meal",
        "plan_version_before": 1,
        "plan_version_after": 1,
        "message": "Schema error",
        "execution_duration_ms": 1.0,
        "rejection_reason": "Pydantic validation failed",
        "rejection_category": "schema_error",
    }
    loaded_3 = ActionResult.model_validate(hist_raw_3)
    assert loaded_3.rejection_category is None
    assert loaded_3.failure_stage == FailureStage.SCHEMA_VALIDATION
    assert classify_rejection_reason(loaded_3.rejection_reason, action_result=loaded_3) == "schema_error"


def test_classify_rejection_reason_prefers_structured_metadata():
    """classify_rejection_reason uses structured category when available without fuzzy regex."""
    # 1. From ActionResult.rejection_category (enum)
    res = ActionResult(
        status=ActionStatus.REJECTED,
        operation="replace_meal",
        plan_version_before=1,
        plan_version_after=1,
        message="Failure",
        execution_duration_ms=1.0,
        rejection_reason="Arbitrary text without keywords",
        rejection_category=RejectionCategory.ALLERGEN_CONFLICT,
    )
    assert classify_rejection_reason("Arbitrary text without keywords", action_result=res) == "allergen_conflict"

    # 2. From ActionResult.failure_stage (enum)
    res_stale = ActionResult(
        status=ActionStatus.REJECTED,
        operation="replace_meal",
        plan_version_before=1,
        plan_version_after=1,
        message="Failure",
        execution_duration_ms=1.0,
        rejection_reason="Arbitrary text",
        failure_stage=FailureStage.STALE_STATE,
    )
    assert classify_rejection_reason("Arbitrary text", action_result=res_stale) == "stale_plan_version"

    # 3. Direct structured_category argument
    assert classify_rejection_reason("any reason", structured_category=RejectionCategory.BUDGET_OVERFLOW) == "budget_overflow"
    assert classify_rejection_reason("any reason", structured_category="invalid_recipe") == "invalid_recipe"

    # 4. Direct failure_stage argument
    assert classify_rejection_reason("any reason", failure_stage=FailureStage.SCHEMA_VALIDATION) == "schema_error"

    # 5. Fallback keyword matching when no structured metadata
    assert classify_rejection_reason("Contains peanut allergen") == "allergen_conflict"
    assert classify_rejection_reason("Violates vegetarian dietary restriction") == "dietary_mismatch"
    assert classify_rejection_reason("Total cost exceeds budget limit") == "budget_overflow"
    assert classify_rejection_reason("Recipe not found in catalog") == "invalid_recipe"
    assert classify_rejection_reason("Target meal identical no_op") == "no_op"
    assert classify_rejection_reason("Plan version is stale") == "stale_plan_version"
    assert classify_rejection_reason("Pydantic validation failed") == "schema_error"
    assert classify_rejection_reason("Something unknown occurred") == "other"

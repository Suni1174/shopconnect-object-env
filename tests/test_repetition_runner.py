"""Comprehensive tests for M3 Phase 3 Paired Repetition Runner.

Validates:
1. Seed Reproducibility:
   - Canonical 5 seeds [42, 123, 456, 789, 101112].
   - Deterministic schedule generation and ordering.
   - Explicit trial_seed and repetition_index recording on every RunRecord.
   - Seed propagation to providers supporting seed assignment.
2. Paired Scheduling & State Isolation:
   - Paired trial identity (task_id, trial_seed, repetition_index, paired_block_id).
   - Strict A/B/C grouping per task and seed.
   - Identical initial domain state (initial_plan_hash, initial_basket_hash) across A, B, C.
   - Complete state isolation: mutations in Condition A do not leak to B or C.
3. Statistical Aggregations & Protocol V3 Governance:
   - Co-primary decision rule evaluation (Non-inferiority margin -0.05 AND token superiority).
   - Token efficiency ratios and reduction percentages.
   - Variance and sample standard deviation across seeds.
   - Missing token measurements excluded from averages (never coerced to zero).
   - Infrastructure failures (infra_success=False) excluded from competence denominators.
   - Incomplete paired block detection and exclusion from matched paired metrics.
4. Artifact Integrity:
   - raw_runs.jsonl captures dialogue traces and paired_block_id.
   - comparison.csv contains paired_block_id without nested column corruption.
   - analysis.md includes executive summary, tables, and invariant checks.
   - manifest.json provides machine-readable seed, task, and aggregate data.
   - Offline re-aggregation yields identical outputs.
"""

from __future__ import annotations

import copy
import csv
import json
import statistics
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional

import pytest

from shopconnect_env.agents.base import AgentResponse
from shopconnect_env.agents.providers import LLMCompletionResult, LLMMessage, LLMUsage, MockLLMProvider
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
from shopconnect_env.evaluation.metrics import PricingConfig, calculate_percentile
from shopconnect_env.evaluation.repetition_runner import (
    CANONICAL_CONDITIONS,
    DEFAULT_SEEDS,
    NON_INFERIORITY_MARGIN,
    ConditionAggregateMetrics,
    PairedBlockIdentity,
    PairedBlockResult,
    PairedComparisonMetrics,
    PairedRepetitionRunner,
    PairedTrialItem,
    RepetitionExperimentResult,
    SeedSummary,
    SeedVarianceMetrics,
)
from shopconnect_env.evaluation.runner import ExperimentRunner, RunRecord
from shopconnect_env.evaluation.state_hasher import hash_grocery_basket, hash_meal_plan
from shopconnect_env.evaluation.tasks import BenchmarkTask, ExpectedOutcome, PlanFixture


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
        plan_id="plan_rep_01",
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
        fixture_id="fix_rep_01",
        name="Repetition Fixture",
        description="Testing paired repetition runner",
        plan=sample_plan,
        basket=basket,
        raw_data={"fixture_id": "fix_rep_01", "schedule": []},
    )


@pytest.fixture
def commit_task() -> BenchmarkTask:
    return BenchmarkTask(
        task_id="task_commit_01",
        fixture_id="fix_rep_01",
        category="meal_replacement",
        user_request="Change servings of Monday breakfast to 4.",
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
        fixture_id="fix_rep_01",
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
# 1. SEED REPRODUCIBILITY TESTS
# =============================================================================

def test_default_seeds_manifest():
    """Default seeds match the canonical 5 seeds [42, 123, 456, 789, 101112]."""
    assert DEFAULT_SEEDS == [42, 123, 456, 789, 101112]
    assert len(DEFAULT_SEEDS) == 5


def test_deterministic_schedule_generation(sample_fixture, commit_task, reject_task, sample_recipes, sample_ingredients):
    """generate_schedule produces deterministic, identical trial sequences across repeated calls."""
    runner = PairedRepetitionRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task, reject_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        seeds=[42, 123],
        conditions=["A", "B", "C"],
    )

    s1 = runner.generate_schedule()
    s2 = runner.generate_schedule()

    assert len(s1) == 2 * 2 * 3  # 2 seeds * 2 tasks * 3 conditions = 12 items
    assert len(s1) == len(s2)

    for i in range(len(s1)):
        item1 = s1[i]
        item2 = s2[i]
        assert item1.execution_order == item2.execution_order == i
        assert item1.block_identity == item2.block_identity
        assert item1.task.task_id == item2.task.task_id
        assert item1.condition_id == item2.condition_id


def test_seed_recorded_on_every_trial(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Every trial record faithfully records trial_seed, repetition_index, and paired_block_id."""
    runner = PairedRepetitionRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        seeds=[42, 123],
        conditions=["B"],
        default_provider=MockLLMProvider([
            LLMCompletionResult(
                message=LLMMessage(
                    role="assistant",
                    content=None,
                    tool_calls=[{
                        "id": "tc1",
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

    res = runner.run_repetition_experiment()
    assert len(res.records) == 2

    r0 = res.records[0]
    assert r0.trial_seed == 42
    assert r0.repetition_index == 0
    assert r0.paired_block_id == f"{commit_task.task_id}_s42_r0"

    r1 = res.records[1]
    assert r1.trial_seed == 123
    assert r1.repetition_index == 1
    assert r1.paired_block_id == f"{commit_task.task_id}_s123_r1"


# =============================================================================
# 2. PAIRED SCHEDULING & STATE ISOLATION TESTS
# =============================================================================

def test_paired_trial_schedule_invariants(sample_fixture, commit_task, reject_task, sample_recipes, sample_ingredients):
    """Every task in each seed block contains A, B, and C with identical initial state hashes."""
    runner = PairedRepetitionRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task, reject_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        seeds=[42],
        conditions=["A", "B", "C"],
    )

    sched = runner.generate_schedule()
    # Check pairing identities
    block_ids = [item.block_identity.paired_block_id for item in sched]
    # Each block ID should appear exactly 3 times (for A, B, C)
    assert block_ids.count(f"{commit_task.task_id}_s42_r0") == 3
    assert block_ids.count(f"{reject_task.task_id}_s42_r0") == 3


def test_state_mutation_isolation_across_paired_conditions(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Mutating state in Condition A, B, or C does not leak to subsequent conditions in the same block."""
    orig_plan_hash = hash_meal_plan(sample_fixture.plan)
    orig_basket_hash = hash_grocery_basket(sample_fixture.basket)

    # Condition A commits (servings: 2 -> 4)
    # Build 21 slots matching sample_fixture except servings=4
    slots = []
    for d in DAYS_OF_WEEK:
        for m in MEAL_TYPES:
            if d == "Monday" and m == "breakfast":
                slots.append({"day": d, "meal_type": m, "status": "assigned", "recipe_id": "rec_oatmeal", "servings": 4})
            else:
                slots.append({"day": d, "meal_type": m, "status": "unfilled", "recipe_id": None, "servings": 0})
    resp_a = json.dumps({"decision": "COMMIT", "schedule": slots})

    provider = MockLLMProvider([
        # Condition A
        LLMCompletionResult(message=LLMMessage(role="assistant", content=resp_a), usage=None),
        # Condition B
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "b_call",
                    "type": "function",
                    "function": {
                        "name": "change_servings",
                        "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4}),
                    },
                }],
            ),
            usage=None,
        ),
        # Condition C
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "c_call",
                    "type": "function",
                    "function": {
                        "name": "propose_change_servings",
                        "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4}),
                    },
                }],
            ),
            usage=None,
        ),
    ])

    runner = PairedRepetitionRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        seeds=[42],
        conditions=["A", "B", "C"],
        default_provider=provider,
    )

    block_result = runner.run_paired_block(task=commit_task, trial_seed=42, repetition_index=0)

    # Verify initial state equivalence: all three conditions started with identical hashes!
    assert block_result.initial_hashes_match is True
    assert block_result.initial_plan_hashes["A"] == orig_plan_hash
    assert block_result.initial_plan_hashes["B"] == orig_plan_hash
    assert block_result.initial_plan_hashes["C"] == orig_plan_hash

    # Verify that authoritative starting fixture was never mutated
    assert hash_meal_plan(sample_fixture.plan) == orig_plan_hash
    assert hash_grocery_basket(sample_fixture.basket) == orig_basket_hash


# =============================================================================
# 3. METRICS & STATISTICAL AGGREGATION TESTS
# =============================================================================

def test_token_efficiency_ratio_and_reduction_pct(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Computes exact token efficiency ratios and reduction percentages across conditions."""
    # Condition A: 1000 input tokens
    # Condition B: 500 input tokens
    # Condition C: 200 input tokens
    # Ratio C/B = 200/500 = 0.4000 (Reduction = 60.0%)
    slots = []
    for d in DAYS_OF_WEEK:
        for m in MEAL_TYPES:
            if d == "Monday" and m == "breakfast":
                slots.append({"day": d, "meal_type": m, "status": "assigned", "recipe_id": "rec_oatmeal", "servings": 4})
            else:
                slots.append({"day": d, "meal_type": m, "status": "unfilled", "recipe_id": None, "servings": 0})
    resp_a = json.dumps({"decision": "COMMIT", "schedule": slots})

    provider = MockLLMProvider([
        # Condition A
        LLMCompletionResult(
            message=LLMMessage(role="assistant", content=resp_a),
            usage=LLMUsage(input_tokens=1000, output_tokens=100, total_tokens=1100, is_provider_reported=True),
        ),
        # Condition B
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "b_call",
                    "type": "function",
                    "function": {"name": "change_servings", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4})},
                }],
            ),
            usage=LLMUsage(input_tokens=500, output_tokens=50, total_tokens=550, is_provider_reported=True),
        ),
        # Condition C
        LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content=None,
                tool_calls=[{
                    "id": "c_call",
                    "type": "function",
                    "function": {"name": "propose_change_servings", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4})},
                }],
            ),
            usage=LLMUsage(input_tokens=200, output_tokens=30, total_tokens=230, is_provider_reported=True),
        ),
    ])

    runner = PairedRepetitionRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        seeds=[42],
        conditions=["A", "B", "C"],
        default_provider=provider,
    )

    result = runner.run_repetition_experiment()
    pc = result.paired_comparison

    assert pc.matched_blocks_count == 1
    assert pc.input_token_efficiency_ratio_c_to_b == 0.4000
    assert pc.input_token_reduction_pct_c_to_b == 60.0
    assert pc.superiority_passed_c_vs_b is True
    assert pc.non_inferiority_passed_c_vs_b is True
    assert pc.joint_decision_rule_passed_c_vs_b is True


def test_missing_token_measurements_excluded_never_zero(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Runs with missing usage are excluded from token means and not counted as zero."""
    slots = []
    for d in DAYS_OF_WEEK:
        for m in MEAL_TYPES:
            if d == "Monday" and m == "breakfast":
                slots.append({"day": d, "meal_type": m, "status": "assigned", "recipe_id": "rec_oatmeal", "servings": 4})
            else:
                slots.append({"day": d, "meal_type": m, "status": "unfilled", "recipe_id": None, "servings": 0})
    resp_a = json.dumps({"decision": "COMMIT", "schedule": slots})

    # Run 1: has usage (input=600)
    # Run 2: missing usage (None)
    provider = MockLLMProvider([
        LLMCompletionResult(
            message=LLMMessage(role="assistant", content=resp_a),
            usage=LLMUsage(input_tokens=600, output_tokens=50, total_tokens=650, is_provider_reported=True),
        ),
        LLMCompletionResult(
            message=LLMMessage(role="assistant", content=resp_a),
            usage=None,  # Missing usage!
        ),
    ])

    runner = PairedRepetitionRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        seeds=[42, 123],
        conditions=["A"],
        default_provider=provider,
    )

    res = runner.run_repetition_experiment()
    agg_a = res.condition_aggregates["A"]

    assert agg_a.total_scheduled == 2
    assert agg_a.evaluable_runs == 2
    assert agg_a.usage_observation_count == 1
    assert agg_a.missing_usage_count == 1
    assert agg_a.mean_input_tokens == 600.0  # NOT (600 + 0) / 2 = 300!


def test_infrastructure_failure_excluded_from_competence_denominator(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Infrastructure failures (infra_success=False) are excluded from task success rate denominator."""
    # Simulate a provider network failure
    class FailingProvider:
        def complete(self, messages, **kwargs):
            raise RuntimeError("HTTP 503 Service Unavailable")

    runner = PairedRepetitionRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        seeds=[42],
        conditions=["B"],
        default_provider=FailingProvider(),
    )

    res = runner.run_repetition_experiment()
    agg_b = res.condition_aggregates["B"]

    assert agg_b.total_scheduled == 1
    assert agg_b.infrastructure_failures == 1
    assert agg_b.evaluable_runs == 0
    assert agg_b.infrastructure_success_rate == 0.0
    assert agg_b.task_success_rate == 0.0  # 0 evaluable runs


def test_seed_variance_and_standard_deviation(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Variance and standard deviation across seeds are calculated accurately using sample statistics."""
    import math
    from shopconnect_env.evaluation.repetition_runner import _calc_var_and_std

    # K=0: undefined sample variance
    var_0, std_0 = _calc_var_and_std([])
    assert var_0 is None
    assert std_0 is None

    # K=1: undefined sample variance (n - 1 = 0 degrees of freedom)
    var_1, std_1 = _calc_var_and_std([0.85])
    assert var_1 is None
    assert std_1 is None

    # K=2: sample variance with n-1 = 1 denominator
    # Mean = 0.85, deviations = [-0.05, +0.05], sum of squares = 0.005, variance = 0.005 / 1 = 0.005
    var_2, std_2 = _calc_var_and_std([0.80, 0.90])
    assert var_2 == 0.005
    assert round(std_2, 6) == round(math.sqrt(0.005), 6)

    # K=3: sample variance with n-1 = 2 denominator
    var_3, std_3 = _calc_var_and_std([0.80, 0.90, 1.00])
    assert var_3 == 0.01
    assert std_3 == 0.10

    # K=5: sample variance with n-1 = 4 denominator
    # Mean = 0.90, sum of squares = 0.025, variance = 0.025 / 4 = 0.00625
    var_5, std_5 = _calc_var_and_std([0.80, 0.85, 0.90, 0.95, 1.00])
    assert var_5 == 0.00625
    assert round(std_5, 6) == round(math.sqrt(0.00625), 6)

    # Return count option
    var_cnt, std_cnt, n = _calc_var_and_std([0.85], return_count=True)
    assert var_cnt is None
    assert std_cnt is None
    assert n == 1

    # End-to-end: scheduled 5-seed experiment with only 1 valid seed-level measurement
    # Seed 42 succeeds; Seeds 123, 456, 789, 101112 fail at infra level
    slots = []
    for d in DAYS_OF_WEEK:
        for m in MEAL_TYPES:
            if d == "Monday" and m == "breakfast":
                slots.append({"day": d, "meal_type": m, "status": "assigned", "recipe_id": "rec_oatmeal", "servings": 4})
            else:
                slots.append({"day": d, "meal_type": m, "status": "unfilled", "recipe_id": None, "servings": 0})
    resp_a = json.dumps({"decision": "COMMIT", "schedule": slots})

    class SingleSuccessProvider:
        def __init__(self):
            self.calls = 0
        def complete(self, messages, **kwargs):
            self.calls += 1
            if self.calls == 1:
                return LLMCompletionResult(
                    message=LLMMessage(role="assistant", content=resp_a),
                    usage=LLMUsage(input_tokens=100, output_tokens=50, total_tokens=150, is_provider_reported=True),
                )
            raise RuntimeError("Rate limit exceeded 429: quota exhausted")

    runner = PairedRepetitionRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        seeds=[42, 123, 456, 789, 101112],
        conditions=["A"],
        default_provider=SingleSuccessProvider(),
    )

    res = runner.run_repetition_experiment()
    var_a = res.seed_variances["A"]
    # Only 1 valid seed measurement -> variance and std must be None (NOT 0.0)
    assert var_a.success_rate_observation_count == 1
    assert var_a.success_rate_variance is None
    assert var_a.success_rate_std is None

    # Markdown report must display "N/A" rather than 0.0
    report = runner._generate_markdown_report(res)
    assert "| **Task Success Rate** | N/A |" in report


def test_paired_token_missingness_and_population_separation(sample_fixture, sample_recipes, sample_ingredients):
    """Token efficiency calculates numerator and denominator over exactly the same paired blocks, excluding missing observations."""
    def _make_task(tid: str) -> BenchmarkTask:
        return BenchmarkTask(
            task_id=tid,
            fixture_id="fix_rep_01",
            category="meal_replacement",
            user_request="Change servings of Monday breakfast to 4.",
            expected_outcome=ExpectedOutcome.COMMIT,
            expected_operation="change_servings",
            expected_day="Monday",
            expected_meal_type="breakfast",
            expected_recipe_id="rec_oatmeal",
            expected_servings=4,
        )

    t1 = _make_task("t1")
    t2 = _make_task("t2")
    t3 = _make_task("t3")
    t4 = _make_task("t4")
    t5 = _make_task("t5")

    # 5 tasks under 1 seed (42):
    # Block 1 (t1): Fully valid matched block. B input=500, C input=200. Both COMMIT.
    # Block 2 (t2): Missing tokens in B only. B usage=None, C input=200. Both COMMIT.
    # Block 3 (t3): Missing tokens in C only. B input=500, C usage=None. Both COMMIT.
    # Block 4 (t4): Missing tokens in both. B usage=None, C usage=None. Both COMMIT.
    # Block 5 (t5): Infra failure in B. B raises HTTP 429, C input=200 COMMIT.

    tc_b = {
        "id": "tc_b",
        "type": "function",
        "function": {"name": "change_servings", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4})},
    }
    tc_c = {
        "id": "tc_c",
        "type": "function",
        "function": {"name": "propose_change_servings", "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast", "servings": 4})},
    }

    class TargetedProvider:
        def __init__(self):
            self.task_idx = 0
            self.cond_turn = 0

        def complete(self, messages, **kwargs):
            # Sequence: t1(B, C), t2(B, C), t3(B, C), t4(B, C), t5(B, C)
            current_call = self.task_idx
            self.task_idx += 1

            # Call map:
            # 0: t1 B -> valid usage (500)
            # 1: t1 C -> valid usage (200)
            # 2: t2 B -> missing usage (None)
            # 3: t2 C -> valid usage (200)
            # 4: t3 B -> valid usage (500)
            # 5: t3 C -> missing usage (None)
            # 6: t4 B -> missing usage (None)
            # 7: t4 C -> missing usage (None)
            # 8: t5 B -> infra failure
            # 9: t5 C -> valid usage (200)

            if current_call == 0:
                return LLMCompletionResult(message=LLMMessage(role="assistant", content=None, tool_calls=[tc_b]), usage=LLMUsage(input_tokens=500, output_tokens=30, total_tokens=530, is_provider_reported=True))
            elif current_call == 1:
                return LLMCompletionResult(message=LLMMessage(role="assistant", content=None, tool_calls=[tc_c]), usage=LLMUsage(input_tokens=200, output_tokens=30, total_tokens=230, is_provider_reported=True))
            elif current_call == 2:
                return LLMCompletionResult(message=LLMMessage(role="assistant", content=None, tool_calls=[tc_b]), usage=None)
            elif current_call == 3:
                return LLMCompletionResult(message=LLMMessage(role="assistant", content=None, tool_calls=[tc_c]), usage=LLMUsage(input_tokens=200, output_tokens=30, total_tokens=230, is_provider_reported=True))
            elif current_call == 4:
                return LLMCompletionResult(message=LLMMessage(role="assistant", content=None, tool_calls=[tc_b]), usage=LLMUsage(input_tokens=500, output_tokens=30, total_tokens=530, is_provider_reported=True))
            elif current_call == 5:
                return LLMCompletionResult(message=LLMMessage(role="assistant", content=None, tool_calls=[tc_c]), usage=None)
            elif current_call == 6:
                return LLMCompletionResult(message=LLMMessage(role="assistant", content=None, tool_calls=[tc_b]), usage=None)
            elif current_call == 7:
                return LLMCompletionResult(message=LLMMessage(role="assistant", content=None, tool_calls=[tc_c]), usage=None)
            elif current_call == 8:
                raise RuntimeError("HTTP 429 Too Many Requests: Rate limit exceeded")
            elif current_call == 9:
                return LLMCompletionResult(message=LLMMessage(role="assistant", content=None, tool_calls=[tc_c]), usage=LLMUsage(input_tokens=200, output_tokens=30, total_tokens=230, is_provider_reported=True))
            raise RuntimeError(f"Unexpected call index {current_call}")

    runner = PairedRepetitionRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[t1, t2, t3, t4, t5],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        seeds=[42],
        conditions=["B", "C"],
        default_provider=TargetedProvider(),
    )

    res = runner.run_repetition_experiment()
    pc = res.paired_comparison

    # Verify Population 1: Infrastructure-complete matched blocks for C vs B
    # Blocks 1, 2, 3, 4 are infra complete for both B and C (4 blocks)
    # Block 5 has infra failure in B -> excluded from infra complete
    assert pc.infra_matched_blocks_count_c_to_b == 4

    # Verify Population 2: Token-valid matched blocks for C vs B
    # Only Block 1 is valid in BOTH B and C!
    # Block 2 excluded (missing in B)
    # Block 3 excluded (missing in C)
    # Block 4 excluded (missing in both)
    assert pc.token_matched_blocks_count_c_to_b == 1
    assert pc.missing_token_blocks_count_c_to_b == 3
    assert len(pc.excluded_token_block_ids_c_to_b) == 3
    assert "t2_s42_r0" in pc.excluded_token_block_ids_c_to_b
    assert "t3_s42_r0" in pc.excluded_token_block_ids_c_to_b
    assert "t4_s42_r0" in pc.excluded_token_block_ids_c_to_b

    # Verify Ratio: calculated over exactly the same paired block (Block 1 only!)
    # Numerator = 200, Denominator = 500 -> Ratio = 0.4000
    assert pc.input_token_efficiency_ratio_c_to_b == 0.4000
    assert pc.input_token_reduction_pct_c_to_b == 60.0

    # Verify Task Success (Efficacy): uses protocol-approved evaluable-run denominators
    # Condition C has 5 evaluable runs, 5 successes -> 1.0 (100%)
    # Condition B has 4 evaluable runs, 4 successes -> 1.0 (100%) (Block 5 excluded from competence denominator)
    # Difference = 1.0 - 1.0 = 0.0
    agg_c = res.condition_aggregates["C"]
    agg_b = res.condition_aggregates["B"]
    assert agg_c.evaluable_runs == 5
    assert agg_c.task_success_rate == 1.0
    assert agg_b.evaluable_runs == 4
    assert agg_b.task_success_rate == 1.0
    assert pc.task_success_diff_c_minus_b == 0.0
    assert pc.non_inferiority_passed_c_vs_b is True
    assert pc.superiority_passed_c_vs_b is True
    assert pc.joint_decision_rule_passed_c_vs_b is True


# =============================================================================
# 4. ARTIFACT INTEGRITY & RECONSTRUCTION TESTS
# =============================================================================

def test_artifact_export_and_file_generation(tmp_path, sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """Artifact export creates raw_runs.jsonl, comparison.csv, analysis.md, and manifest.json."""
    slots = []
    for d in DAYS_OF_WEEK:
        for m in MEAL_TYPES:
            if d == "Monday" and m == "breakfast":
                slots.append({"day": d, "meal_type": m, "status": "assigned", "recipe_id": "rec_oatmeal", "servings": 4})
            else:
                slots.append({"day": d, "meal_type": m, "status": "unfilled", "recipe_id": None, "servings": 0})
    resp_a = json.dumps({"decision": "COMMIT", "schedule": slots})

    runner = PairedRepetitionRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        seeds=[42, 123],
        conditions=["A"],
        default_provider=MockLLMProvider([
            LLMCompletionResult(
                message=LLMMessage(role="assistant", content=resp_a),
                usage=LLMUsage(input_tokens=100, output_tokens=50, total_tokens=150, is_provider_reported=True),
            ),
            LLMCompletionResult(
                message=LLMMessage(role="assistant", content=resp_a),
                usage=LLMUsage(input_tokens=100, output_tokens=50, total_tokens=150, is_provider_reported=True),
            ),
        ]),
    )

    result = runner.run_repetition_experiment(output_dir=tmp_path)

    # 1. raw_runs.jsonl
    raw_path = tmp_path / "raw_runs.jsonl"
    assert raw_path.exists()
    with open(raw_path, "r", encoding="utf-8") as f:
        lines = [json.loads(l) for l in f if l.strip()]
    assert len(lines) == 2
    assert lines[0]["paired_block_id"] == f"{commit_task.task_id}_s42_r0"
    assert lines[0]["trial_seed"] == 42
    assert "dialogue_trace" in lines[0]
    assert isinstance(lines[0]["dialogue_trace"], list)

    # 2. comparison.csv
    csv_path = tmp_path / "comparison.csv"
    assert csv_path.exists()
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))
    assert len(reader) == 2
    assert "paired_block_id" in reader[0]
    assert reader[0]["paired_block_id"] == f"{commit_task.task_id}_s42_r0"
    assert reader[1]["paired_block_id"] == f"{commit_task.task_id}_s123_r1"

    # 3. analysis.md
    analysis_path = tmp_path / "analysis.md"
    assert analysis_path.exists()
    content = analysis_path.read_text(encoding="utf-8")
    assert "# Paired Repetition Evaluation Report (Protocol V3)" in content
    assert "Executive Summary & Co-Primary Decision Rule" in content
    assert "Multi-Seed Stability and Variance" in content

    # 4. manifest.json
    manifest_path = tmp_path / "manifest.json"
    assert manifest_path.exists()
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    assert manifest["seeds"] == [42, 123]
    assert manifest["conditions"] == ["A"]
    assert "condition_aggregates" in manifest
    assert "seed_variances" in manifest


def test_offline_reaggregation_from_saved_records(sample_fixture, commit_task, sample_recipes, sample_ingredients):
    """compute_aggregates reproduces exact aggregate metrics offline from an arbitrary list of RunRecords."""
    slots = []
    for d in DAYS_OF_WEEK:
        for m in MEAL_TYPES:
            if d == "Monday" and m == "breakfast":
                slots.append({"day": d, "meal_type": m, "status": "assigned", "recipe_id": "rec_oatmeal", "servings": 4})
            else:
                slots.append({"day": d, "meal_type": m, "status": "unfilled", "recipe_id": None, "servings": 0})
    resp_a = json.dumps({"decision": "COMMIT", "schedule": slots})

    runner = PairedRepetitionRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        seeds=[42, 123],
        conditions=["A"],
        default_provider=MockLLMProvider([
            LLMCompletionResult(
                message=LLMMessage(role="assistant", content=resp_a),
                usage=LLMUsage(input_tokens=100, output_tokens=50, total_tokens=150, is_provider_reported=True),
            ),
            LLMCompletionResult(
                message=LLMMessage(role="assistant", content=resp_a),
                usage=LLMUsage(input_tokens=100, output_tokens=50, total_tokens=150, is_provider_reported=True),
            ),
        ]),
    )

    original_res = runner.run_repetition_experiment()

    # Reconstruct result purely from RunRecords
    reaggregated = runner.compute_aggregates(original_res.records)

    assert reaggregated.total_trials == original_res.total_trials
    assert reaggregated.condition_aggregates["A"].task_success_rate == original_res.condition_aggregates["A"].task_success_rate
    assert reaggregated.condition_aggregates["A"].mean_input_tokens == original_res.condition_aggregates["A"].mean_input_tokens
    assert reaggregated.seed_summaries[42].task_success_rates["A"] == original_res.seed_summaries[42].task_success_rates["A"]

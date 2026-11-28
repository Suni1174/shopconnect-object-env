"""Comprehensive regression tests for M3 Phase 4 — Offline Simulation & Deterministic Cache Replay.

Tests:
1. Deterministic request fingerprinting and credential sanitization.
2. InteractionCassette serialization, hashing, and tamper detection.
3. RecordingProvider proxying, timing, error capture, and sequence indexing.
4. CacheReplayProvider strict zero-network replay, typed error re-raising,
   fingerprint mismatch diagnostics, and cassette exhaustion.
5. End-to-end Condition A, B, and C offline simulation and trace parity.
6. Protocol V3 Section 13.2 task-level paired efficacy aggregation (resolving M3.3.2).
7. Protocol V3 Section 6.5 whole-block retry under infrastructure failures.
8. Artifact provenance verification (cassette_id, cassette_hash, replay_mode).
"""

from __future__ import annotations

import copy
import dataclasses
import json
import tempfile
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List

import pytest

from shopconnect_env.agents.condition_a_agent import ConditionAAgent
from shopconnect_env.agents.condition_b_agent import ConditionBAgent
from shopconnect_env.agents.condition_c_agent import ConditionCAgent
from shopconnect_env.agents.providers import (
    AuthenticationError,
    ConnectionError,
    LLMCompletionResult,
    LLMMessage,
    LLMProvider,
    LLMUsage,
    MockLLMProvider,
    ProviderError,
    RateLimitError,
    TimeoutError,
)
from shopconnect_env.domain.models import (
    GroceryBasket,
    Ingredient,
    IngredientRequirement,
    Meal,
    MealPlan,
    Recipe,
    UserPreferences,
)
from shopconnect_env.evaluation.dialogue_trace import ExecutionTracer, TraceEventType
from shopconnect_env.evaluation.repetition_runner import (
    DEFAULT_SEEDS,
    NON_INFERIORITY_MARGIN,
    PairedBlockIdentity,
    PairedBlockResult,
    PairedRepetitionRunner,
)
from shopconnect_env.evaluation.runner import ExperimentRunner, RunRecord
from shopconnect_env.evaluation.tasks import BenchmarkTask, ExpectedOutcome, PlanFixture
from shopconnect_env.providers import (
    CacheReplayProvider,
    CassetteExhaustionError,
    CassetteNotFoundError,
    InteractionCassette,
    RecordedInteraction,
    RecordingProvider,
    ReplayError,
    ReplayFingerprintMismatchError,
    canonicalize_message,
    canonicalize_request_data,
    canonicalize_tools,
    compute_cassette_hash,
    compute_request_fingerprint,
)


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
    sched = [
        {
            "day": "Monday",
            "meal_type": "breakfast",
            "recipe_id": "rec_oatmeal",
            "recipe_name": "Berry Oatmeal",
            "servings": 2,
            "cost_per_serving": "2.00",
        }
    ]
    return PlanFixture(
        fixture_id="fix_rep_01",
        name="Repetition Fixture",
        description="Testing paired repetition runner",
        plan=sample_plan,
        basket=basket,
        raw_data={"fixture_id": "fix_rep_01", "schedule": sched},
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
# 1. REQUEST FINGERPRINTING & CANONICALIZATION TESTS
# =============================================================================

def test_fingerprint_deterministic_and_order_independent():
    """Verify compute_request_fingerprint is invariant to dictionary key order."""
    msgs1 = [
        LLMMessage(role="user", content="Hello, replace Tuesday dinner"),
        LLMMessage(role="assistant", content="Acknowledged"),
    ]
    msgs2 = [
        {"content": "Hello, replace Tuesday dinner", "role": "user"},
        {"role": "assistant", "content": "Acknowledged"},
    ]

    tools = [
        {"type": "function", "function": {"name": "inspect_slot", "description": "desc1", "parameters": {"a": 1}}},
        {"type": "function", "function": {"name": "inspect_plan", "description": "desc2", "parameters": {"b": 2}}},
    ]
    tools_reversed = list(reversed(tools))

    fp1 = compute_request_fingerprint(msgs1, tools=tools, reasoning_effort="low", model="gpt-model")
    fp2 = compute_request_fingerprint(msgs2, tools=tools_reversed, reasoning_effort="low", model="gpt-model")

    assert fp1 == fp2
    assert len(fp1) == 64  # SHA-256 hex digest


def test_fingerprint_sanitizes_credentials():
    """Verify sensitive auth headers and API keys are strictly excluded from fingerprinting."""
    msgs = [LLMMessage(role="user", content="Test message")]

    fp_clean = compute_request_fingerprint(msgs, model="gpt-4o")
    fp_with_auth = compute_request_fingerprint(
        msgs,
        model="gpt-4o",
        api_key="sk-secret-12345",
        authorization="Bearer secret-token",
        token="hidden-key",
    )

    assert fp_clean == fp_with_auth


def test_fingerprint_sensitive_to_semantic_changes():
    """Verify any change in message content, role, tool definition, or parameters changes fingerprint."""
    msgs_base = [LLMMessage(role="user", content="Query 1")]
    msgs_diff = [LLMMessage(role="user", content="Query 2")]

    fp_base = compute_request_fingerprint(msgs_base)
    fp_diff = compute_request_fingerprint(msgs_diff)
    assert fp_base != fp_diff

    fp_effort = compute_request_fingerprint(msgs_base, reasoning_effort="high")
    assert fp_base != fp_effort

    fp_tokens = compute_request_fingerprint(msgs_base, max_output_tokens=1024)
    assert fp_base != fp_tokens


# =============================================================================
# 2. CASSETTE SERIALIZATION & CRYPTOGRAPHIC INTEGRITY TESTS
# =============================================================================

def test_cassette_serialization_roundtrip_and_integrity(tmp_path: Path):
    """Verify cassette save and load roundtrip with cryptographic SHA-256 verification."""
    cassette = InteractionCassette(
        cassette_id="trial_block_01",
        metadata={"task_id": "task_01", "seed": 42, "condition_id": "C"},
    )
    interaction = RecordedInteraction(
        sequence_index=0,
        request_fingerprint="abc123def456",
        canonical_request={"messages": [{"role": "user", "content": "test"}]},
        response={"message": {"role": "assistant", "content": "ok"}, "usage": {"input_tokens": 100, "output_tokens": 20}},
        latency_ms=125.5,
        timestamp_utc="2026-11-20T10:00:00Z",
    )
    cassette.add_interaction(interaction)
    c_hash = cassette.finalize()
    assert len(c_hash) == 64
    assert cassette.verify_integrity() is True

    cassette_file = tmp_path / "cassette.json"
    cassette.save(cassette_file)

    loaded = InteractionCassette.load(cassette_file, verify=True)
    assert loaded.cassette_id == "trial_block_01"
    assert loaded.cassette_hash == c_hash
    assert len(loaded.interactions) == 1
    assert loaded.interactions[0].latency_ms == 125.5
    assert loaded.verify_integrity() is True


def test_cassette_tamper_detection(tmp_path: Path):
    """Verify that tampering with any field in a cassette raises ValueError on load."""
    cassette = InteractionCassette(cassette_id="tamper_test")
    cassette.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint="fp1",
            canonical_request={},
            response={"message": {"role": "assistant", "content": "original"}},
        )
    )
    cassette.finalize()
    path = tmp_path / "tampered.json"
    cassette.save(path)

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    data["interactions"][0]["response"]["message"]["content"] = "tampered content"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)

    with pytest.raises(ValueError, match="Cassette integrity verification failed"):
        InteractionCassette.load(path, verify=True)


# =============================================================================
# 3. RECORDING PROVIDER PROXY TESTS
# =============================================================================

def test_recording_provider_records_calls_and_timing():
    """Verify RecordingProvider intercepts calls, records sequence indices and timing."""
    inner = MockLLMProvider([
        LLMCompletionResult(
            message=LLMMessage(role="assistant", content="Turn 1 answer"),
            usage=LLMUsage(input_tokens=100, output_tokens=50),
        ),
        LLMCompletionResult(
            message=LLMMessage(role="assistant", content="Turn 2 answer"),
            usage=LLMUsage(input_tokens=150, output_tokens=30),
        ),
    ])

    recorder = RecordingProvider(inner, cassette_id="rec_test_01")
    recorder.set_context(task_id="task_05", condition_id="B", seed=101)

    res1 = recorder.complete([LLMMessage(role="user", content="Turn 1")])
    assert res1.message.content == "Turn 1 answer"

    res2 = recorder.complete([LLMMessage(role="user", content="Turn 2")])
    assert res2.message.content == "Turn 2 answer"

    cassette = recorder.get_cassette()
    assert len(cassette.interactions) == 2
    assert cassette.interactions[0].sequence_index == 0
    assert cassette.interactions[1].sequence_index == 1
    assert cassette.interactions[0].latency_ms >= 0.0
    assert cassette.interactions[0].metadata["task_id"] == "task_05"
    assert cassette.interactions[0].metadata["seed"] == 101


def test_recording_provider_captures_errors_and_reraises():
    """Verify that RecordingProvider logs provider errors in cassette and re-raises them."""
    class FailingProvider:
        sdk_version = "fail_v1"
        is_execution_lock_enabled = False
        effective_reasoning_effort = "low"

        def complete(self, messages, **kwargs):
            raise RateLimitError("Rate limit exceeded: 429")

    recorder = RecordingProvider(FailingProvider(), cassette_id="error_rec")

    with pytest.raises(RateLimitError, match="Rate limit exceeded"):
        recorder.complete([LLMMessage(role="user", content="Trigger rate limit")])

    cassette = recorder.get_cassette()
    assert len(cassette.interactions) == 1
    it = cassette.interactions[0]
    assert it.response is None
    assert it.error is not None
    assert it.error["error_type"] == "RateLimitError"
    assert "Rate limit exceeded" in it.error["message"]


# =============================================================================
# 4. CACHE REPLAY PROVIDER STRICT ZERO-NETWORK TESTS
# =============================================================================

def test_cache_replay_provider_exact_reconstruction():
    """Verify CacheReplayProvider reconstructs exact completion results without network."""
    cassette = InteractionCassette(cassette_id="replay_exact")
    msg_req = [LLMMessage(role="user", content="Hello Replay")]
    fp = compute_request_fingerprint(msg_req)
    req_dict = canonicalize_request_data(msg_req)

    cassette.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint=fp,
            canonical_request=req_dict,
            response={
                "message": {"role": "assistant", "content": "Replayed Hello"},
                "usage": {"input_tokens": 80, "output_tokens": 15, "total_tokens": 95, "is_provider_reported": True},
                "model_identifier": "gpt-replayed",
                "finish_reason": "stop",
                "latency_ms": 42.0,
            },
        )
    )
    cassette.finalize()

    replay_provider = CacheReplayProvider(cassette=cassette)
    assert isinstance(replay_provider, LLMProvider)

    result = replay_provider.complete(msg_req)
    assert result.message.content == "Replayed Hello"
    assert result.usage.input_tokens == 80
    assert result.usage.output_tokens == 15
    assert result.usage.total_tokens == 95
    assert result.model_identifier == "gpt-replayed"


def test_cache_replay_provider_reraises_recorded_typed_errors():
    """Verify CacheReplayProvider re-raises the exact recorded typed error."""
    cassette = InteractionCassette(cassette_id="replay_error")
    msg_req = [LLMMessage(role="user", content="Fail turn")]
    fp = compute_request_fingerprint(msg_req)

    cassette.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint=fp,
            canonical_request=canonicalize_request_data(msg_req),
            error={"error_type": "TimeoutError", "message": "Gateway timeout 504", "status_code": 504},
        )
    )
    cassette.finalize()

    replay_provider = CacheReplayProvider(cassette=cassette)

    with pytest.raises(TimeoutError, match="Gateway timeout 504") as exc_info:
        replay_provider.complete(msg_req)
    assert getattr(exc_info.value, "status_code", None) == 504


def test_cache_replay_fingerprint_mismatch_error():
    """Verify that request deviation raises ReplayFingerprintMismatchError with diff."""
    cassette = InteractionCassette(cassette_id="mismatch_test")
    recorded_msgs = [LLMMessage(role="user", content="Expected question")]
    fp = compute_request_fingerprint(recorded_msgs)

    cassette.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint=fp,
            canonical_request=canonicalize_request_data(recorded_msgs),
            response={"message": {"role": "assistant", "content": "answer"}},
        )
    )
    cassette.finalize()

    replay_provider = CacheReplayProvider(cassette=cassette)

    different_msgs = [LLMMessage(role="user", content="Deviated question")]
    with pytest.raises(ReplayFingerprintMismatchError, match="Request fingerprint mismatch"):
        replay_provider.complete(different_msgs)


def test_cache_replay_exhaustion_error():
    """Verify CassetteExhaustionError when agent makes more requests than recorded."""
    cassette = InteractionCassette(cassette_id="exhaustion_test")
    msg1 = [LLMMessage(role="user", content="Turn 1")]
    cassette.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint=compute_request_fingerprint(msg1),
            canonical_request=canonicalize_request_data(msg1),
            response={"message": {"role": "assistant", "content": "Resp 1"}},
        )
    )
    cassette.finalize()

    replay_provider = CacheReplayProvider(cassette=cassette)
    replay_provider.complete(msg1)

    with pytest.raises(CassetteExhaustionError, match="exhausted at sequence index 1"):
        replay_provider.complete([LLMMessage(role="user", content="Turn 2")])


def test_cache_replay_multi_trial_context_registry(tmp_path: Path):
    """Verify registry loading and context switching by (task_id, condition_id, seed, rep)."""
    cassette_a = InteractionCassette(
        cassette_id="cass_task1_seed42",
        metadata={"task_id": "task_01", "condition_id": "B", "seed": 42, "repetition": 0},
    )
    msg_a = [LLMMessage(role="user", content="Task 1 message")]
    cassette_a.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint=compute_request_fingerprint(msg_a),
            canonical_request=canonicalize_request_data(msg_a),
            response={"message": {"role": "assistant", "content": "Task 1 Answer"}},
        )
    )
    cassette_a.finalize()

    cassette_b = InteractionCassette(
        cassette_id="cass_task2_seed42",
        metadata={"task_id": "task_02", "condition_id": "B", "seed": 42, "repetition": 0},
    )
    msg_b = [LLMMessage(role="user", content="Task 2 message")]
    cassette_b.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint=compute_request_fingerprint(msg_b),
            canonical_request=canonicalize_request_data(msg_b),
            response={"message": {"role": "assistant", "content": "Task 2 Answer"}},
        )
    )
    cassette_b.finalize()

    replay_provider = CacheReplayProvider()
    replay_provider.register_cassette(cassette_a)
    replay_provider.register_cassette(cassette_b)

    replay_provider.set_context(task_id="task_01", condition_id="B", seed=42, repetition=0)
    res_a = replay_provider.complete(msg_a)
    assert res_a.message.content == "Task 1 Answer"

    replay_provider.set_context(task_id="task_02", condition_id="B", seed=42, repetition=0)
    res_b = replay_provider.complete(msg_b)
    assert res_b.message.content == "Task 2 Answer"


# =============================================================================
# 5. FULL AGENT RECORD & REPLAY SIMULATION INTEGRATION TESTS
# =============================================================================

def test_full_agent_record_and_replay_parity(sample_ingredients, sample_recipes, sample_fixture, commit_task, tmp_path: Path):
    """Record an agent run with MockLLMProvider and replay it with CacheReplayProvider.

    Assert that the replayed run produces identical state diff, outcomes, and metrics.
    """
    task = commit_task

    propose_tc = [{
        "id": "call_propose_01",
        "type": "function",
        "function": {
            "name": "propose_change_servings",
            "arguments": json.dumps({
                "day": "Monday",
                "meal_type": "breakfast",
                "servings": 4,
                "expected_plan_version": 1,
                "reason": "Change servings to 4",
            }),
        },
    }]

    mock_c = MockLLMProvider([
        LLMCompletionResult(
            message=LLMMessage(role="assistant", tool_calls=tuple(propose_tc)),
            usage=LLMUsage(input_tokens=250, output_tokens=40),
            finish_reason="tool_calls",
        ),
    ])

    cassette = InteractionCassette(cassette_id="record_cond_c_trial")
    recording_provider = RecordingProvider(mock_c, cassette=cassette)

    runner = ExperimentRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=recording_provider,
        protocol_version="v3",
    )

    record_run = runner.run_task(
        task=task,
        condition_id="C",
        provider=recording_provider,
        trial_seed=42,
        repetition_index=0,
    )

    finalized_cassette = recording_provider.get_cassette()
    assert len(finalized_cassette.interactions) == 1
    cassette_path = tmp_path / "cond_c_cassette.json"
    finalized_cassette.save(cassette_path)

    loaded_cassette = InteractionCassette.load(cassette_path, verify=True)
    replay_provider = CacheReplayProvider(cassette=loaded_cassette)

    replay_run = runner.run_task(
        task=task,
        condition_id="C",
        provider=replay_provider,
        trial_seed=42,
        repetition_index=0,
    )

    assert replay_run.task_success == record_run.task_success
    assert replay_run.actual_outcome == record_run.actual_outcome
    assert replay_run.initial_plan_hash == record_run.initial_plan_hash
    assert replay_run.final_plan_hash == record_run.final_plan_hash
    assert replay_run.initial_basket_hash == record_run.initial_basket_hash
    assert replay_run.final_basket_hash == record_run.final_basket_hash
    assert replay_run.replay_mode == "replay"
    assert replay_run.cassette_id == "record_cond_c_trial"
    assert replay_run.cassette_hash == finalized_cassette.cassette_hash


# =============================================================================
# 6. PROTOCOL V3 SECTION 13.2 TASK-LEVEL PAIRED EFFICACY TESTS (RESOLVING M3.3.2)
# =============================================================================

def test_task_level_paired_efficacy_aggregation(sample_ingredients, sample_recipes, sample_fixture, commit_task, reject_task):
    """Verify task-level paired efficacy difference D_bar = mean(S_j^(C) - S_j^(B))."""
    runner = ExperimentRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task, reject_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
    )

    rep_runner = PairedRepetitionRunner(runner=runner, seeds=[42, 101], conditions=["B", "C"])

    blocks = {}
    records = []

    for seed in [42, 101]:
        for task in [commit_task, reject_task]:
            tid = task.task_id
            bid = f"{tid}_seed{seed}_rep0"
            b_id = PairedBlockIdentity.create(task_id=tid, trial_seed=seed, repetition_index=0)

            b_succ = True if (tid == "task_reject_01" or seed == 42) else False

            rec_b = RunRecord(
                experiment_run_id="test_exp",
                experiment_config_version="v3",
                task_id=tid,
                fixture_id="fix_rep_01",
                condition_id="B",
                timestamp_start_utc="",
                timestamp_end_utc="",
                wall_clock_latency_ms=100.0,
                provider_name="Mock",
                provider_mode="mock",
                requested_model="m",
                actual_model_identifier="m",
                provider_request_ids=[],
                backend_fingerprint="fp",
                sdk_version="v1",
                reasoning_effort="low",
                per_request_latencies_ms=[100.0],
                aggregated_token_usage={"input_tokens": 1000, "output_tokens": 100, "total_tokens": 1100},
                usage_provenance="provider_reported",
                fixture_dataset_hash="h1",
                task_dataset_hash="h2",
                prompt_template_hash="h3",
                pricing_version=None,
                user_request="",
                expected_outcome="COMMIT",
                expected_operation=None,
                expected_day=None,
                expected_meal_type=None,
                expected_recipe_id=None,
                expected_servings=None,
                expected_rejection_category=None,
                has_proposal=True,
                proposal=None,
                rationale="",
                clarification_message=None,
                inspection_calls_made=0,
                inspection_trajectory=[],
                actual_outcome="COMMIT" if b_succ else "ERROR",
                task_success=b_succ,
                target_accuracy=True,
                false_rejection=False,
                rejection_category_match=True,
                error_detail=None,
                plan_diff={},
                metrics={},
                trial_seed=seed,
                paired_block_id=bid,
                infra_success=True,
            )

            rec_c = dataclasses.replace(
                rec_b,
                condition_id="C",
                task_success=True,
                actual_outcome="COMMIT",
                aggregated_token_usage={"input_tokens": 400, "output_tokens": 100, "total_tokens": 500},
            )

            block_res = PairedBlockResult(
                block_identity=b_id,
                records={"B": rec_b, "C": rec_c},
                is_complete=True,
                has_infra_failure=False,
            )
            blocks[bid] = block_res
            records.extend([rec_b, rec_c])

    result = rep_runner.compute_aggregates(
        records=records,
        seeds=[42, 101],
        conditions=["B", "C"],
        tasks=[commit_task, reject_task],
        paired_blocks=blocks,
    )

    pc = result.paired_comparison
    assert pc.matched_task_count_c_to_b == 2
    assert pc.task_level_success_diffs_c_minus_b["task_commit_01"] == 0.5
    assert pc.task_level_success_diffs_c_minus_b["task_reject_01"] == 0.0
    assert pc.matched_task_success_diff_c_minus_b == 0.25
    assert pc.non_inferiority_passed_c_vs_b is True


# =============================================================================
# 7. PROTOCOL V3 SECTION 6.5 WHOLE-BLOCK RETRY TESTS
# =============================================================================

def test_whole_block_retry_under_transient_infrastructure_failure(sample_ingredients, sample_recipes, sample_fixture, commit_task):
    """Verify Section 6.5 whole-block retry: re-executes block on infra failure."""
    task = commit_task

    call_count = {"count": 0}

    class FlakyProvider:
        sdk_version = "v1"
        is_execution_lock_enabled = False
        effective_reasoning_effort = "low"

        def complete(self, messages, **kwargs):
            call_count["count"] += 1
            if call_count["count"] == 1:
                raise ConnectionError("503 Service Unavailable")
            # Return valid Condition A schedule
            sched = [
                {
                    "day": "Monday",
                    "meal_type": "breakfast",
                    "recipe_id": "rec_oatmeal",
                    "servings": 4,
                }
            ]
            return LLMCompletionResult(
                message=LLMMessage(role="assistant", content=json.dumps(sched)),
                usage=LLMUsage(input_tokens=100, output_tokens=20),
            )

    runner = ExperimentRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
    )
    rep_runner = PairedRepetitionRunner(runner=runner)

    flaky_prov = FlakyProvider()

    block_res = rep_runner.run_paired_block(
        task=task,
        trial_seed=42,
        repetition_index=0,
        conditions=["A"],
        provider=flaky_prov,
        max_block_reruns=1,
    )

    assert block_res.attempt_count == 2
    assert len(block_res.attempts) == 2
    assert block_res.attempts[0]["A"].infra_success is False
    assert block_res.attempts[1]["A"].infra_success is True
    assert block_res.has_infra_failure is False
    assert block_res.is_complete is True


# =============================================================================
# 8. ARTIFACT PROVENANCE EXPORT TESTS
# =============================================================================

def test_artifact_provenance_export(sample_ingredients, sample_recipes, sample_fixture, commit_task, tmp_path: Path):
    """Verify cassette_id, cassette_hash, and replay_mode are exported to CSV and manifest."""
    task = commit_task

    cassette = InteractionCassette(
        cassette_id="prov_export_cassette",
        metadata={"task_id": task.task_id, "condition_id": "A", "seed": 42},
    )
    sched = [dict(s) for s in sample_fixture.raw_data["schedule"]]
    msg = [LLMMessage(role="user", content=task.user_request)]
    cassette.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint=compute_request_fingerprint(msg),
            canonical_request=canonicalize_request_data(msg),
            response={
                "message": {"role": "assistant", "content": json.dumps(sched)},
                "usage": {"input_tokens": 150, "output_tokens": 300, "total_tokens": 450, "is_provider_reported": True},
            },
        )
    )
    c_hash = cassette.finalize()

    replay_provider = CacheReplayProvider(cassette=cassette)

    runner = ExperimentRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[commit_task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=replay_provider,
    )

    rep_runner = PairedRepetitionRunner(runner=runner, seeds=[42], conditions=["A"])
    output_dir = tmp_path / "artifacts_output"

    result = rep_runner.run_repetition_experiment(
        task_ids=[task.task_id],
        seeds=[42],
        conditions=["A"],
        provider=replay_provider,
        output_dir=output_dir,
    )

    csv_path = output_dir / "comparison.csv"
    assert csv_path.exists()
    content = csv_path.read_text(encoding="utf-8")
    assert "cassette_id" in content
    assert "cassette_hash" in content
    assert "replay_mode" in content
    assert "prov_export_cassette" in content
    assert c_hash in content
    assert "replay" in content

    manifest_path = output_dir / "manifest.json"
    assert manifest_path.exists()
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    assert "co_primary_evaluation" in manifest
    assert "matched_task_success_diff_c_minus_b" in manifest["co_primary_evaluation"]


# =============================================================================
# 9. M3.4.1 CORRECTIVE ACTION CLOSURE REGRESSION TESTS
# =============================================================================

# --- CA-01: Attempt-Level Cassette Identity & Cursor Isolation ---

def test_cache_replay_attempt_level_identity_and_cursor_isolation():
    """Verify (task_id, condition_id, seed, repetition, attempt_index) registry identity and cursor isolation."""
    msg = [LLMMessage(role="user", content="Ping attempt")]
    fp = compute_request_fingerprint(msg)
    req = canonicalize_request_data(msg)

    # Cassette for Attempt 0 (failed or single interaction)
    cassette_att0 = InteractionCassette(
        cassette_id="trial_att0",
        metadata={"task_id": "task_01", "condition_id": "B", "seed": 42, "repetition": 0, "attempt_index": 0},
    )
    cassette_att0.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint=fp,
            canonical_request=req,
            error={"error_type": "TimeoutError", "message": "Attempt 0 timed out"},
        )
    )
    cassette_att0.finalize()

    # Cassette for Attempt 1 (successful interaction)
    cassette_att1 = InteractionCassette(
        cassette_id="trial_att1",
        metadata={"task_id": "task_01", "condition_id": "B", "seed": 42, "repetition": 0, "attempt_index": 1},
    )
    cassette_att1.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint=fp,
            canonical_request=req,
            response={"message": {"role": "assistant", "content": "Attempt 1 success"}},
        )
    )
    cassette_att1.finalize()

    replay = CacheReplayProvider()
    replay.register_cassette(cassette_att0)
    replay.register_cassette(cassette_att1)

    # 1. Select Attempt 0 -> Re-raises recorded TimeoutError
    replay.set_context(task_id="task_01", condition_id="B", seed=42, repetition=0, attempt_index=0)
    with pytest.raises(TimeoutError, match="Attempt 0 timed out"):
        replay.complete(msg)

    # Cursor for Attempt 0 is now 1
    assert replay.current_cursor == 1

    # 2. Select Attempt 1 -> Cursor is isolated (0), returns success
    replay.set_context(task_id="task_01", condition_id="B", seed=42, repetition=0, attempt_index=1)
    assert replay.current_cursor == 0
    res = replay.complete(msg)
    assert res.message.content == "Attempt 1 success"
    assert replay.current_cursor == 1

    # 3. Switching back to Attempt 0 maintains isolated cursor (1)
    replay.set_context(task_id="task_01", condition_id="B", seed=42, repetition=0, attempt_index=0)
    assert replay.current_cursor == 1

    # 4. Requesting unregistered attempt (e.g. attempt 2) raises CassetteNotFoundError
    replay.set_context(task_id="task_01", condition_id="B", seed=42, repetition=0, attempt_index=2)
    with pytest.raises(CassetteNotFoundError):
        replay.complete(msg)


def test_cache_replay_backward_compatibility_no_attempt_index():
    """Verify legacy cassettes without attempt_index default to attempt 0 and replay cleanly."""
    msg = [LLMMessage(role="user", content="Legacy query")]
    fp = compute_request_fingerprint(msg)
    req = canonicalize_request_data(msg)

    legacy_cassette = InteractionCassette(
        cassette_id="legacy_cassette_01",
        metadata={"task_id": "task_legacy", "condition_id": "A", "seed": 99, "repetition": 0},
    )
    legacy_cassette.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint=fp,
            canonical_request=req,
            response={"message": {"role": "assistant", "content": "Legacy answer"}},
        )
    )
    legacy_cassette.finalize()

    replay = CacheReplayProvider()
    replay.register_cassette(legacy_cassette)

    # Context without attempt_index defaults to 0 and matches
    replay.set_context(task_id="task_legacy", condition_id="A", seed=99, repetition=0)
    res = replay.complete(msg)
    assert res.message.content == "Legacy answer"


def test_recording_provider_multi_attempt_preservation():
    """Verify RecordingProvider preserves failed attempt cassettes when retry occurs."""
    class FlakyProvider:
        def __init__(self):
            self.calls = 0

        def complete(self, messages, **kwargs):
            self.calls += 1
            if self.calls == 1:
                raise ConnectionError("Attempt 0 network drop")
            return LLMCompletionResult(
                message=LLMMessage(role="assistant", content=f"Call {self.calls} success"),
                usage=LLMUsage(input_tokens=10, output_tokens=10),
            )

    inner = FlakyProvider()
    recorder = RecordingProvider(inner, cassette_id="rec_flaky_test")

    # Attempt 0: fails
    recorder.set_context(task_id="task_flaky", condition_id="C", seed=77, repetition=0, attempt_index=0)
    with pytest.raises(ConnectionError, match="Attempt 0 network drop"):
        recorder.complete([LLMMessage(role="user", content="Ping")])

    cass_att0 = recorder.get_cassette(attempt_index=0)
    assert len(cass_att0.interactions) == 1
    assert cass_att0.interactions[0].error is not None
    assert cass_att0.metadata["attempt_index"] == 0

    # Attempt 1: succeeds
    recorder.set_context(task_id="task_flaky", condition_id="C", seed=77, repetition=0, attempt_index=1)
    res = recorder.complete([LLMMessage(role="user", content="Ping")])
    assert res.message.content == "Call 2 success"

    cass_att1 = recorder.get_cassette(attempt_index=1)
    assert len(cass_att1.interactions) == 1
    assert cass_att1.interactions[0].response is not None
    assert cass_att1.metadata["attempt_index"] == 1

    # Both cassettes are preserved independently
    all_cassettes = recorder.get_all_cassettes()
    assert len(all_cassettes) == 2
    assert all_cassettes[0].cassette_id != all_cassettes[1].cassette_id
    assert all_cassettes[0].verify_integrity() is True
    assert all_cassettes[1].verify_integrity() is True


# --- CA-02: Exception Message Credential Sanitization ---

def test_recording_provider_exception_sanitization_active_env_key(monkeypatch):
    """Verify that active environment API keys are scrubbed from exception messages in cassettes."""
    fake_key = "sk-live-super-secret-key-999999"
    monkeypatch.setenv("OPENAI_API_KEY", fake_key)

    class SecretLeakingProvider:
        def complete(self, messages, **kwargs):
            raise ProviderError(f"Authentication failed for key {fake_key} against provider")

    recorder = RecordingProvider(SecretLeakingProvider(), cassette_id="leak_test")
    # Verify original exception is re-raised intact
    with pytest.raises(ProviderError) as exc_info:
        recorder.complete([LLMMessage(role="user", content="Trigger")])
    assert fake_key in str(exc_info.value)

    # Verify cassette recorded sanitized message
    cassette = recorder.get_cassette()
    it = cassette.interactions[0]
    assert it.error is not None
    assert fake_key not in it.error["message"]
    assert "[REDACTED_API_KEY]" in it.error["message"]
    assert it.error["error_type"] == "ProviderError"


def test_recording_provider_exception_sanitization_bearer_token():
    """Verify that Authorization Bearer tokens are redacted in exception messages."""
    class BearerLeakingProvider:
        def complete(self, messages, **kwargs):
            raise AuthenticationError("HTTP 401 Unauthorized: Bearer secret_bearer_token_xyz_987654321")

    recorder = RecordingProvider(BearerLeakingProvider(), cassette_id="bearer_test")
    with pytest.raises(AuthenticationError) as exc_info:
        recorder.complete([LLMMessage(role="user", content="Trigger")])
    assert "secret_bearer_token_xyz_987654321" in str(exc_info.value)

    cassette = recorder.get_cassette()
    it = cassette.interactions[0]
    assert "secret_bearer_token_xyz_987654321" not in it.error["message"]
    assert "Bearer [REDACTED]" in it.error["message"]
    assert it.error["error_type"] == "AuthenticationError"


def test_recording_provider_exception_sanitization_credential_dict():
    """Verify that credentials inside dictionary-based exception payloads are redacted."""
    class DictLeakingProvider:
        def complete(self, messages, **kwargs):
            raise ProviderError({"api_key": "raw_secret_key_12345", "password": "supersecretpassword", "status": 401, "message": "invalid credentials"})

    recorder = RecordingProvider(DictLeakingProvider(), cassette_id="dict_test")
    with pytest.raises(ProviderError):
        recorder.complete([LLMMessage(role="user", content="Trigger")])

    cassette = recorder.get_cassette()
    it = cassette.interactions[0]
    assert "raw_secret_key_12345" not in it.error["message"]
    assert "supersecretpassword" not in it.error["message"]
    assert "[REDACTED]" in it.error["message"]
    assert "invalid credentials" in it.error["message"]


def test_recording_provider_exception_clean_error_preservation():
    """Verify clean diagnostic errors and status codes are preserved without corruption."""
    class CleanFailingProvider:
        def complete(self, messages, **kwargs):
            err = TimeoutError("Gateway timeout after 5000ms")
            setattr(err, "status_code", 504)
            raise err

    recorder = RecordingProvider(CleanFailingProvider(), cassette_id="clean_test")
    with pytest.raises(TimeoutError) as exc_info:
        recorder.complete([LLMMessage(role="user", content="Trigger")])
    assert getattr(exc_info.value, "status_code", None) == 504

    cassette = recorder.get_cassette()
    it = cassette.interactions[0]
    assert it.error["error_type"] == "TimeoutError"
    assert it.error["message"] == "Gateway timeout after 5000ms"
    assert it.error["status_code"] == 504


# --- CA-03: Condition B Record/Replay Parity Integration Testing ---

def test_condition_b_full_agent_record_and_replay_parity(sample_ingredients, sample_recipes, sample_fixture, commit_task, tmp_path: Path):
    """Explicit end-to-end Condition B recording/replay parity test exercising actual ConditionBAgent.

    Verifies:
    1. ConditionBAgent multi-turn execution (flat query -> terminal action).
    2. Tool results in role: 'tool' messages in multi-turn sequence.
    3. RecordingProvider captures all turns and finalizes cryptographic SHA-256 hash.
    4. CacheReplayProvider replays both turns with STRICTLY ZERO network calls.
    5. Exact state diff, initial/final hashes, and task success parity between record and replay.
    """
    task = commit_task

    # Turn 1: query tool call
    tc_query = [{
        "call_id": "call_query_01",
        "function": {
            "name": "get_schedule_slot",
            "arguments": json.dumps({"day": "Monday", "meal_type": "breakfast"}),
        },
    }]
    # Turn 2: terminal proposal tool call
    tc_terminal = [{
        "call_id": "call_terminal_01",
        "function": {
            "name": "change_servings",
            "arguments": json.dumps({
                "day": "Monday",
                "meal_type": "breakfast",
                "servings": 4,
            }),
        },
    }]

    mock_b = MockLLMProvider([
        LLMCompletionResult(
            message=LLMMessage(role="assistant", tool_calls=tuple(tc_query)),
            usage=LLMUsage(input_tokens=180, output_tokens=30),
            finish_reason="tool_calls",
        ),
        LLMCompletionResult(
            message=LLMMessage(role="assistant", tool_calls=tuple(tc_terminal)),
            usage=LLMUsage(input_tokens=260, output_tokens=45),
            finish_reason="tool_calls",
        ),
    ])

    cassette = InteractionCassette(
        cassette_id="cond_b_parity_cassette",
        metadata={"task_id": task.task_id, "condition_id": "B", "seed": 42, "repetition": 0, "attempt_index": 0},
    )
    recorder = RecordingProvider(mock_b, cassette=cassette)

    runner = ExperimentRunner(
        fixtures={"fix_rep_01": sample_fixture},
        tasks=[task],
        catalog=sample_recipes,
        ingredients=sample_ingredients,
        default_provider=recorder,
        protocol_version="v3",
    )

    # 1. Execute Condition B under RecordingProvider
    record_run = runner.run_task(
        task=task,
        condition_id="B",
        provider=recorder,
        repetition_index=0,
        trial_seed=42,
        attempt_index=0,
    )

    assert record_run.task_success is True
    assert record_run.actual_outcome == "COMMIT"
    assert record_run.attempt_index == 0
    assert record_run.target_accuracy is True

    # Save finalized cassette
    cassette_path = tmp_path / "cond_b_cassette.json"
    recorder.save_cassette(cassette_path)

    # Verify recorded cassette properties
    loaded_cassette = InteractionCassette.load(cassette_path, verify=True)
    assert len(loaded_cassette.interactions) == 2
    assert loaded_cassette.verify_integrity() is True

    # Interaction 0: Request had user prompt; response returned get_schedule_slot
    assert loaded_cassette.interactions[0].sequence_index == 0
    assert loaded_cassette.interactions[0].response["message"]["tool_calls"][0]["function"]["name"] == "get_schedule_slot"

    # Interaction 1: Request had tool result with role: 'tool'
    req_messages_1 = loaded_cassette.interactions[1].canonical_request["messages"]
    tool_result_msgs = [m for m in req_messages_1 if m.get("role") == "tool"]
    assert len(tool_result_msgs) >= 1
    assert "rec_oatmeal" in tool_result_msgs[0].get("content", "")
    assert loaded_cassette.interactions[1].response["message"]["tool_calls"][0]["function"]["name"] == "change_servings"

    # 2. Execute Condition B under CacheReplayProvider
    replay_provider = CacheReplayProvider(cassettes_dir=tmp_path)
    replay_run = runner.run_task(
        task=task,
        condition_id="B",
        provider=replay_provider,
        repetition_index=0,
        trial_seed=42,
        attempt_index=0,
    )

    # 3. Assert exact record vs replay parity
    assert replay_run.task_success is True
    assert replay_run.actual_outcome == record_run.actual_outcome == "COMMIT"
    assert replay_run.initial_plan_hash == record_run.initial_plan_hash
    assert replay_run.final_plan_hash == record_run.final_plan_hash
    assert replay_run.initial_basket_hash == record_run.initial_basket_hash
    assert replay_run.final_basket_hash == record_run.final_basket_hash
    assert replay_run.plan_diff == record_run.plan_diff
    assert replay_run.attempt_index == record_run.attempt_index == 0
    assert replay_run.cassette_id == record_run.cassette_id == "cond_b_parity_cassette"
    assert replay_run.cassette_hash == loaded_cassette.cassette_hash
    assert replay_run.replay_mode == "replay"

    # 4. Dialogue trace verification
    trace_event_types = [ev["event_type"] for ev in replay_run.dialogue_trace]
    assert TraceEventType.MODEL_REQUEST.value in trace_event_types
    assert TraceEventType.MODEL_RESPONSE.value in trace_event_types
    assert TraceEventType.TOOL_CALL.value in trace_event_types
    assert TraceEventType.TOOL_RESULT.value in trace_event_types
    assert TraceEventType.ACTION_PROPOSAL.value in trace_event_types
    assert TraceEventType.BROKER_DECISION.value in trace_event_types
    assert TraceEventType.TRIAL_TERMINATION.value in trace_event_types

"""Regression test suite for telemetry classification hardening (G4.10.1.3.6).

Verifies that DEF-AUDIT-01 is completely resolved and that tool classifications,
grouped read batch counts, terminal actions, and token accounting are derived
authoritatively from runtime capability registries and agree with the Task 01 forensic audit.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import pytest

from shopconnect_env.agents.interaction_budget import (
    CONDITION_B_QUERY_TOOLS,
    CONDITION_B_TERMINAL_TOOLS,
    CONDITION_C_QUERY_TOOLS,
    CONDITION_C_TERMINAL_TOOLS,
)
from shopconnect_env.providers import InteractionCassette, RecordedInteraction
from scripts.telemetry_classification import (
    CONDITION_B_CLARIFICATION_TOOLS,
    CONDITION_B_MUTATION_TOOLS,
    CONDITION_B_REJECTION_TOOLS,
    CONDITION_C_CLARIFICATION_TOOLS,
    CONDITION_C_MUTATION_TOOLS,
    CONDITION_C_REJECTION_TOOLS,
    CanonicalTrialTelemetry,
    classify_tool,
    extract_canonical_telemetry,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CASSETTE_BASE = PROJECT_ROOT / "artifacts" / "confirmatory_v3_1" / "task_01"


def test_runtime_capability_registry_parity():
    """Verify that reporting capability registries match runtime capability registries exactly."""
    # Condition B
    assert len(CONDITION_B_QUERY_TOOLS) == 6
    assert CONDITION_B_QUERY_TOOLS == {
        "get_schedule_slot",
        "get_recipe_details",
        "get_recipe_ingredients",
        "get_ingredient_details",
        "get_full_plan",
        "get_user_preferences",
    }
    assert len(CONDITION_B_TERMINAL_TOOLS) == 4
    assert CONDITION_B_TERMINAL_TOOLS == {
        "replace_meal",
        "change_servings",
        "decline_request",
        "request_clarification",
    }

    # Condition C
    assert len(CONDITION_C_QUERY_TOOLS) == 6
    assert CONDITION_C_QUERY_TOOLS == {
        "inspect_slot",
        "inspect_recipe",
        "inspect_recipe_ingredients",
        "inspect_ingredient",
        "inspect_plan",
        "inspect_preferences",
    }
    assert len(CONDITION_C_TERMINAL_TOOLS) == 4
    assert CONDITION_C_TERMINAL_TOOLS == {
        "propose_replace_meal",
        "propose_change_servings",
        "finalize_no_action",
        "finalize_clarification",
    }


def test_tool_sub_category_disjointness():
    """Verify that query, mutation, rejection, and clarification tools are strictly disjoint."""
    # Condition B
    assert CONDITION_B_QUERY_TOOLS.isdisjoint(CONDITION_B_TERMINAL_TOOLS)
    assert CONDITION_B_MUTATION_TOOLS.isdisjoint(CONDITION_B_REJECTION_TOOLS)
    assert CONDITION_B_MUTATION_TOOLS.isdisjoint(CONDITION_B_CLARIFICATION_TOOLS)
    assert CONDITION_B_REJECTION_TOOLS.isdisjoint(CONDITION_B_CLARIFICATION_TOOLS)
    assert (
        CONDITION_B_MUTATION_TOOLS | CONDITION_B_REJECTION_TOOLS | CONDITION_B_CLARIFICATION_TOOLS
    ) == CONDITION_B_TERMINAL_TOOLS

    # Condition C
    assert CONDITION_C_QUERY_TOOLS.isdisjoint(CONDITION_C_TERMINAL_TOOLS)
    assert CONDITION_C_MUTATION_TOOLS.isdisjoint(CONDITION_C_REJECTION_TOOLS)
    assert CONDITION_C_MUTATION_TOOLS.isdisjoint(CONDITION_C_CLARIFICATION_TOOLS)
    assert CONDITION_C_REJECTION_TOOLS.isdisjoint(CONDITION_C_CLARIFICATION_TOOLS)
    assert (
        CONDITION_C_MUTATION_TOOLS | CONDITION_C_REJECTION_TOOLS | CONDITION_C_CLARIFICATION_TOOLS
    ) == CONDITION_C_TERMINAL_TOOLS


def test_classify_tool_functions():
    """Test classify_tool for all known Condition B and C tools."""
    # Condition B
    cl_b_read = classify_tool("get_recipe_ingredients", "B")
    assert cl_b_read.is_query is True
    assert cl_b_read.is_terminal is False

    cl_b_term = classify_tool("replace_meal", "B")
    assert cl_b_term.is_query is False
    assert cl_b_term.is_terminal is True
    assert cl_b_term.is_mutation is True

    cl_b_clar = classify_tool("request_clarification", "B")
    assert cl_b_clar.is_terminal is True
    assert cl_b_clar.is_clarification is True

    cl_b_rej = classify_tool("decline_request", "B")
    assert cl_b_rej.is_terminal is True
    assert cl_b_rej.is_rejection is True

    # Condition C
    cl_c_read1 = classify_tool("inspect_recipe", "C")
    assert cl_c_read1.is_query is True
    assert cl_c_read1.is_terminal is False

    cl_c_read2 = classify_tool("inspect_recipe_ingredients", "C")
    assert cl_c_read2.is_query is True
    assert cl_c_read2.is_terminal is False

    cl_c_term = classify_tool("propose_replace_meal", "C")
    assert cl_c_term.is_query is False
    assert cl_c_term.is_terminal is True
    assert cl_c_term.is_mutation is True

    cl_c_clar = classify_tool("finalize_clarification", "C")
    assert cl_c_clar.is_terminal is True
    assert cl_c_clar.is_clarification is True

    cl_c_rej = classify_tool("finalize_no_action", "C")
    assert cl_c_rej.is_terminal is True
    assert cl_c_rej.is_rejection is True


def test_batch_accounting_semantics():
    """Verify that single read calls do not count as batches and multi-read batches count exactly once."""
    # Mock cassette with a single read turn and a terminal turn
    cass_single = InteractionCassette(
        cassette_id="mock_single",
        metadata={"condition": "B", "seed": 42, "attempt_index": 0},
    )
    cass_single.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint="fp1",
            canonical_request={"messages": []},
            response={
                "message": {
                    "tool_calls": [
                        {"function": {"name": "get_recipe_details", "arguments": "{}"}}
                    ]
                },
                "usage": {"input_tokens": 100, "output_tokens": 20},
            },
        )
    )
    cass_single.add_interaction(
        RecordedInteraction(
            sequence_index=1,
            request_fingerprint="fp2",
            canonical_request={"messages": []},
            response={
                "message": {
                    "tool_calls": [
                        {"function": {"name": "replace_meal", "arguments": "{}"}}
                    ]
                },
                "usage": {"input_tokens": 120, "output_tokens": 30},
            },
        )
    )

    t_single = extract_canonical_telemetry(cass_single, condition_id="B")
    assert t_single.model_turns == 2
    assert t_single.total_tool_calls == 2
    assert t_single.read_query_units == 1
    assert t_single.terminal_actions == 1
    assert t_single.grouped_read_batches == 0
    assert t_single.grouped_read_call_count == 0
    assert t_single.batch_sizes == []

    # Mock cassette with a 3-query batch in turn 1 and a terminal turn in turn 2
    cass_batch = InteractionCassette(
        cassette_id="mock_batch",
        metadata={"condition": "C", "seed": 456, "attempt_index": 0},
    )
    cass_batch.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint="fp3",
            canonical_request={"messages": []},
            response={
                "message": {
                    "tool_calls": [
                        {"function": {"name": "inspect_recipe", "arguments": "{}"}},
                        {"function": {"name": "inspect_recipe_ingredients", "arguments": "{}"}},
                        {"function": {"name": "inspect_slot", "arguments": "{}"}},
                    ]
                },
                "usage": {"input_tokens": 200, "output_tokens": 50},
            },
        )
    )
    cass_batch.add_interaction(
        RecordedInteraction(
            sequence_index=1,
            request_fingerprint="fp4",
            canonical_request={"messages": []},
            response={
                "message": {
                    "tool_calls": [
                        {"function": {"name": "propose_replace_meal", "arguments": "{}"}}
                    ]
                },
                "usage": {"input_tokens": 250, "output_tokens": 30},
            },
        )
    )

    t_batch = extract_canonical_telemetry(cass_batch, condition_id="C")
    assert t_batch.model_turns == 2
    assert t_batch.total_tool_calls == 4
    assert t_batch.read_query_units == 3
    assert t_batch.terminal_actions == 1
    assert t_batch.grouped_read_batches == 1
    assert t_batch.grouped_read_call_count == 3
    assert t_batch.batch_sizes == [3]
    assert t_batch.total_tool_calls == t_batch.read_query_units + t_batch.terminal_actions


def test_missing_telemetry_fields_remain_none():
    """Verify that absent usage fields in cassette do not become zero."""
    cass_no_usage = InteractionCassette(
        cassette_id="mock_no_usage",
        metadata={"condition": "A", "seed": 42, "attempt_index": 0},
    )
    cass_no_usage.add_interaction(
        RecordedInteraction(
            sequence_index=0,
            request_fingerprint="fp5",
            canonical_request={"messages": []},
            response={"message": {"content": "holistic plan"}},  # No usage key
        )
    )
    t = extract_canonical_telemetry(cass_no_usage, condition_id="A")
    assert t.prompt_tokens is None
    assert t.candidate_tokens is None
    assert t.thinking_tokens is None
    assert t.total_reported_tokens is None
    assert t.estimated_cost_usd is None


def test_real_task01_cassette_reconstruction_and_parity():
    """Parse all 15 real Task 01 cassettes from disk and verify exact parity with forensic audit."""
    assert CASSETTE_BASE.exists(), f"Cassette base directory missing: {CASSETTE_BASE}"

    seeds = [42, 123, 456, 789, 101112]
    conditions = ["A", "B", "C"]

    cond_aggregates = {
        "A": {"turns": [], "calls": [], "queries": [], "terminal": [], "batches": [], "batch_calls": []},
        "B": {"turns": [], "calls": [], "queries": [], "terminal": [], "batches": [], "batch_calls": []},
        "C": {"turns": [], "calls": [], "queries": [], "terminal": [], "batches": [], "batch_calls": []},
    }

    for seed in seeds:
        for cond in conditions:
            cass_path = CASSETTE_BASE / f"seed_{seed}" / f"cassette_task_01_{cond}_s{seed}_r0_att0.json"
            assert cass_path.exists(), f"Missing cassette: {cass_path}"
            cass = InteractionCassette.load(cass_path, verify=True)

            t = extract_canonical_telemetry(cass, condition_id=cond, trial_seed=seed, attempt_index=0)

            # Record aggregates
            cond_aggregates[cond]["turns"].append(t.model_turns)
            cond_aggregates[cond]["calls"].append(t.total_tool_calls)
            cond_aggregates[cond]["queries"].append(t.read_query_units)
            cond_aggregates[cond]["terminal"].append(t.terminal_actions)
            cond_aggregates[cond]["batches"].append(t.grouped_read_batches)
            cond_aggregates[cond]["batch_calls"].append(t.grouped_read_call_count)

            # Condition-specific trial assertions
            if cond == "A":
                assert t.model_turns == 1
                assert t.total_tool_calls == 0
                assert t.read_query_units == 0
                assert t.terminal_actions == 0
                assert t.grouped_read_batches == 0
            elif cond == "B":
                assert t.total_tool_calls == t.read_query_units + t.terminal_actions
                assert t.terminal_actions == 1
                assert t.mutation_actions == 1
                if seed in (42, 123, 789):
                    assert t.model_turns == 2
                    assert t.read_query_units == 2
                    assert t.grouped_read_batches == 1
                    assert t.grouped_read_call_count == 2
                    assert t.batch_sizes == [2]
                elif seed == 456:
                    assert t.model_turns == 2
                    assert t.read_query_units == 3
                    assert t.grouped_read_batches == 1
                    assert t.grouped_read_call_count == 3
                    assert t.batch_sizes == [3]
                elif seed == 101112:
                    assert t.model_turns == 3
                    assert t.read_query_units == 2
                    assert t.grouped_read_batches == 0
                    assert t.grouped_read_call_count == 0
            elif cond == "C":
                assert t.total_tool_calls == t.read_query_units + t.terminal_actions
                assert t.terminal_actions == 1
                assert t.mutation_actions == 1
                assert t.model_turns == 2
                if seed in (42, 456, 101112):
                    assert t.read_query_units == 2
                    assert t.grouped_read_batches == 1
                    assert t.grouped_read_call_count == 2
                    assert t.batch_sizes == [2]
                elif seed == 123:
                    assert t.read_query_units == 1
                    assert t.grouped_read_batches == 0
                    assert t.grouped_read_call_count == 0
                elif seed == 789:
                    assert t.read_query_units == 3
                    assert t.grouped_read_batches == 1
                    assert t.grouped_read_call_count == 3
                    assert t.batch_sizes == [3]

    # Verify Condition B totals
    assert sum(cond_aggregates["B"]["calls"]) == 16
    assert sum(cond_aggregates["B"]["queries"]) == 11
    assert sum(cond_aggregates["B"]["terminal"]) == 5
    assert sum(cond_aggregates["B"]["batches"]) == 4
    assert sum(cond_aggregates["B"]["batch_calls"]) == 9

    # Verify Condition C totals
    assert sum(cond_aggregates["C"]["calls"]) == 15
    assert sum(cond_aggregates["C"]["queries"]) == 10
    assert sum(cond_aggregates["C"]["terminal"]) == 5
    assert sum(cond_aggregates["C"]["batches"]) == 4
    assert sum(cond_aggregates["C"]["batch_calls"]) == 9


def test_reconstructed_totals_agree_with_forensic_audit_dataset():
    """Verify that reconstructed telemetry agrees with docs/g4_10_1_3_5_task01_v31_corrected_dataset.json."""
    corrected_ds_path = PROJECT_ROOT / "docs" / "g4_10_1_3_5_task01_v31_corrected_dataset.json"
    assert corrected_ds_path.exists(), f"Corrected dataset missing: {corrected_ds_path}"

    with open(corrected_ds_path, "r", encoding="utf-8") as f:
        ds = json.load(f)

    trials_map = {t["trial_id"]: t for t in ds["trials"]}
    assert len(trials_map) == 15

    seeds = [42, 123, 456, 789, 101112]
    conditions = ["A", "B", "C"]

    for seed in seeds:
        for cond in conditions:
            tid = f"task_01_{cond}_s{seed}_att0"
            cass_path = CASSETTE_BASE / f"seed_{seed}" / f"cassette_task_01_{cond}_s{seed}_r0_att0.json"
            cass = InteractionCassette.load(cass_path, verify=True)
            t = extract_canonical_telemetry(cass, condition_id=cond, trial_seed=seed, attempt_index=0)

            ref = trials_map[tid]
            assert t.model_turns == ref["api_request_count"]
            assert t.total_tool_calls == ref["tool_call_count"]
            assert t.read_query_units == ref["read_query_units"]
            assert t.terminal_actions == ref["terminal_actions"]
            assert t.grouped_read_batches == ref["grouped_read_batches"]
            assert t.batch_sizes == ref["batch_sizes"]

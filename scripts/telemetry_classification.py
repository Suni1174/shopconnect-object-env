"""Authoritative telemetry classification and trace extraction module.

Governed by:
- Protocol: docs/EXPERIMENTAL_PROTOCOL_V3_1.md
- Interaction Budget: src/shopconnect_env/agents/interaction_budget.py

Eliminates hardcoded tool name lists (DEF-AUDIT-01) by directly importing
authoritative capability registries from the runtime engine.
"""

from __future__ import annotations

import decimal
from dataclasses import asdict, dataclass, field
from decimal import Decimal
from typing import Any, Dict, List, Optional, Set, Tuple

from shopconnect_env.agents.interaction_budget import (
    CONDITION_B_QUERY_TOOLS,
    CONDITION_B_TERMINAL_TOOLS,
    CONDITION_C_QUERY_TOOLS,
    CONDITION_C_TERMINAL_TOOLS,
)
from shopconnect_env.evaluation.runner import RunRecord
from shopconnect_env.providers import InteractionCassette

# Sub-categories derived from authoritative runtime tool sets
CONDITION_B_CLARIFICATION_TOOLS: frozenset[str] = frozenset({"request_clarification"}) & CONDITION_B_TERMINAL_TOOLS
CONDITION_B_REJECTION_TOOLS: frozenset[str] = frozenset({"decline_request"}) & CONDITION_B_TERMINAL_TOOLS
CONDITION_B_MUTATION_TOOLS: frozenset[str] = CONDITION_B_TERMINAL_TOOLS - (
    CONDITION_B_CLARIFICATION_TOOLS | CONDITION_B_REJECTION_TOOLS
)

CONDITION_C_CLARIFICATION_TOOLS: frozenset[str] = frozenset({"finalize_clarification"}) & CONDITION_C_TERMINAL_TOOLS
CONDITION_C_REJECTION_TOOLS: frozenset[str] = frozenset({"finalize_no_action"}) & CONDITION_C_TERMINAL_TOOLS
CONDITION_C_MUTATION_TOOLS: frozenset[str] = CONDITION_C_TERMINAL_TOOLS - (
    CONDITION_C_CLARIFICATION_TOOLS | CONDITION_C_REJECTION_TOOLS
)

# Reference pricing rates per 1M tokens (Gemini 3.8 Flash)
RATE_UNCACHED_INPUT: Decimal = Decimal("0.75")
RATE_CACHED_INPUT: Decimal = Decimal("0.075")
RATE_OUTPUT: Decimal = Decimal("3.75")
ONE_MILLION: Decimal = Decimal("1000000")


def compute_execution_cost(
    uncached_input: Optional[int],
    cached_input: Optional[int],
    candidate_tokens: Optional[int],
    thinking_tokens: Optional[int],
) -> Optional[Decimal]:
    """Compute trial cost using the authoritative formula:
    Cost = (uncached_input * 0.75 + cached_input * 0.075 + (candidate_tokens + thinking_tokens) * 3.75) / 1,000,000
    """
    if uncached_input is None and candidate_tokens is None and thinking_tokens is None:
        return None
    u = Decimal(uncached_input or 0)
    c = Decimal(cached_input or 0)
    out = Decimal((candidate_tokens or 0) + (thinking_tokens or 0))
    return (u * RATE_UNCACHED_INPUT + c * RATE_CACHED_INPUT + out * RATE_OUTPUT) / ONE_MILLION


@dataclass(frozen=True)
class ToolClassification:
    """Classification of an individual tool call within an experimental condition."""
    tool_name: str
    condition_id: str
    is_query: bool
    is_terminal: bool
    is_mutation: bool
    is_rejection: bool
    is_clarification: bool
    is_known: bool


def classify_tool(tool_name: str, condition_id: str) -> ToolClassification:
    """Classify a tool name using the authoritative runtime capability registries."""
    cond = condition_id.upper()
    if cond == "B":
        is_query = tool_name in CONDITION_B_QUERY_TOOLS
        is_clarification = tool_name in CONDITION_B_CLARIFICATION_TOOLS
        is_rejection = tool_name in CONDITION_B_REJECTION_TOOLS
        is_mutation = tool_name in CONDITION_B_MUTATION_TOOLS
        is_terminal = tool_name in CONDITION_B_TERMINAL_TOOLS
        is_known = is_query or is_terminal
    elif cond == "C":
        is_query = tool_name in CONDITION_C_QUERY_TOOLS
        is_clarification = tool_name in CONDITION_C_CLARIFICATION_TOOLS
        is_rejection = tool_name in CONDITION_C_REJECTION_TOOLS
        is_mutation = tool_name in CONDITION_C_MUTATION_TOOLS
        is_terminal = tool_name in CONDITION_C_TERMINAL_TOOLS
        is_known = is_query or is_terminal
    else:
        # Condition A does not have tool calling
        is_query = False
        is_terminal = False
        is_mutation = False
        is_rejection = False
        is_clarification = False
        is_known = False

    return ToolClassification(
        tool_name=tool_name,
        condition_id=cond,
        is_query=is_query,
        is_terminal=is_terminal,
        is_mutation=is_mutation,
        is_rejection=is_rejection,
        is_clarification=is_clarification,
        is_known=is_known,
    )


@dataclass
class CanonicalTrialTelemetry:
    """Canonical telemetry metrics derived from cassette interaction traces and RunRecord."""
    trial_id: str
    condition_id: str
    seed: int
    attempt_index: int
    
    # Interaction structure
    model_turns: int
    total_tool_calls: int
    read_query_units: int
    terminal_actions: int
    mutation_actions: int
    rejection_proposals: int
    clarification_requests: int
    
    # Parallel batching metrics (model-issued groups evaluated against immutable snapshot)
    grouped_read_batches: int
    grouped_read_call_count: int
    batch_sizes: List[int] = field(default_factory=list)
    
    # Safety and errors
    protocol_errors: int = 0
    domain_rejections: int = 0
    is_structural_failure: bool = False
    infra_success: bool = True
    
    # Latency and tokens
    trial_wall_latency_ms: float = 0.0
    per_call_latencies_ms: List[float] = field(default_factory=list)
    prompt_tokens: Optional[int] = None
    candidate_tokens: Optional[int] = None
    thinking_tokens: Optional[int] = None
    cached_input_tokens: Optional[int] = None
    uncached_input_tokens: Optional[int] = None
    total_reported_tokens: Optional[int] = None
    estimated_cost_usd: Optional[float] = None
    
    # State outcomes and hashes
    task_success: bool = False
    actual_outcome: str = "UNKNOWN"
    initial_plan_hash: Optional[str] = None
    final_plan_hash: Optional[str] = None
    initial_basket_hash: Optional[str] = None
    final_basket_hash: Optional[str] = None
    committed_policy_violations: int = 0
    unintended_non_target_drift: int = 0
    
    # Tool call event log
    tool_call_events: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize canonical telemetry to dict with backward-compatibility aliases."""
        d = asdict(self)
        d["turn_count"] = self.model_turns
        d["tool_call_count"] = self.total_tool_calls
        return d


def extract_canonical_telemetry(
    cassette: InteractionCassette,
    run_record: Optional[RunRecord] = None,
    condition_id: Optional[str] = None,
    trial_seed: Optional[int] = None,
    attempt_index: Optional[int] = None,
) -> CanonicalTrialTelemetry:
    """Extract canonical telemetry metrics from raw cassette and RunRecord using authoritative schemas."""
    # Resolve condition_id
    cond = condition_id or (run_record.condition_id if run_record else None)
    if not cond:
        # Fallback to cassette metadata
        cond = cassette.metadata.get("condition_id") or cassette.metadata.get("condition") or "UNKNOWN"
    cond = cond.upper()

    seed = trial_seed if trial_seed is not None else (
        run_record.trial_seed if run_record and run_record.trial_seed is not None else (
            cassette.metadata.get("seed", 0)
        )
    )
    att = attempt_index if attempt_index is not None else (
        run_record.attempt_index if run_record and run_record.attempt_index is not None else (
            cassette.metadata.get("attempt_index", 0)
        )
    )
    trial_id = f"task_01_{cond}_s{seed}_att{att}"

    interactions = cassette.interactions
    turn_count = len(interactions)

    prompt_tokens = 0
    candidate_tokens = 0
    thinking_tokens = 0
    cached_input_tokens = 0
    uncached_input_tokens = 0
    total_reported_tokens = 0
    has_usage = False

    per_call_latencies: List[float] = []
    tool_call_events: List[Dict[str, Any]] = []

    total_tool_calls = 0
    read_query_units = 0
    terminal_actions = 0
    mutation_actions = 0
    rejection_proposals = 0
    clarification_requests = 0

    grouped_read_batches = 0
    grouped_read_call_count = 0
    batch_sizes: List[int] = []

    for inter_idx, inter in enumerate(interactions):
        per_call_latencies.append(inter.latency_ms or 0.0)
        resp = inter.response or {}
        usage = resp.get("usage")
        if usage:
            has_usage = True
            inp = usage.get("input_tokens") or 0
            out = usage.get("output_tokens") or 0
            th = usage.get("reasoning_tokens") or 0
            c_in = usage.get("cached_input_tokens") or 0
            tot = usage.get("total_tokens")

            prompt_tokens += inp
            candidate_tokens += out
            thinking_tokens += th
            cached_input_tokens += c_in
            uncached_input_tokens += (inp - c_in)
            if tot is not None:
                total_reported_tokens += tot
            else:
                total_reported_tokens += (inp + out + th)

        # Inspect tool calls in response message
        msg = resp.get("message") or {}
        tcalls = msg.get("tool_calls") or []
        n_calls = len(tcalls)
        total_tool_calls += n_calls

        turn_tool_events: List[Dict[str, Any]] = []
        turn_query_calls = 0

        for tc in tcalls:
            fname = tc.get("function", {}).get("name", "")
            fargs = tc.get("function", {}).get("arguments", "")
            cid = tc.get("id") or tc.get("call_id")
            has_ts = bool(tc.get("_gemini_content", {}).get("parts", [{}])[0].get("thought_signature"))

            cl = classify_tool(fname, cond)
            turn_tool_events.append({
                "turn_index": inter_idx,
                "tool_name": fname,
                "arguments": fargs,
                "call_id": cid,
                "classification": asdict(cl),
                "has_thought_signature": has_ts,
            })

            if cl.is_query:
                read_query_units += 1
                turn_query_calls += 1
            elif cl.is_terminal:
                terminal_actions += 1
                if cl.is_mutation:
                    mutation_actions += 1
                elif cl.is_rejection:
                    rejection_proposals += 1
                elif cl.is_clarification:
                    clarification_requests += 1

        tool_call_events.extend(turn_tool_events)

        # Grouped batch check: turn contains >= 2 calls and all are read-only
        if n_calls >= 2 and turn_query_calls == n_calls:
            grouped_read_batches += 1
            grouped_read_call_count += n_calls
            batch_sizes.append(n_calls)

    trial_wall_latency_ms = sum(per_call_latencies)

    if has_usage:
        cost = compute_execution_cost(
            uncached_input=uncached_input_tokens,
            cached_input=cached_input_tokens,
            candidate_tokens=candidate_tokens,
            thinking_tokens=thinking_tokens,
        )
        cost_usd = float(cost) if cost is not None else None
    else:
        prompt_tokens = None
        candidate_tokens = None
        thinking_tokens = None
        cached_input_tokens = None
        uncached_input_tokens = None
        total_reported_tokens = None
        cost_usd = None

    # Protocol errors & domain rejections
    if run_record:
        protocol_errors = getattr(run_record, "invalid_tool_calls", 0) or (
            1 if getattr(run_record, "is_model_tool_call_error", False) else 0
        )
        domain_rejections = 1 if (
            getattr(run_record, "broker_intercepted_rejection", False)
            or getattr(run_record, "agent_initiated_rejection", False)
        ) else (1 if rejection_proposals > 0 else 0)
        is_structural_failure = getattr(run_record, "is_structural_failure", False)
        infra_success = run_record.infra_success
        task_success = run_record.task_success
        actual_outcome = run_record.actual_outcome
        initial_plan_hash = run_record.initial_plan_hash
        final_plan_hash = run_record.final_plan_hash
        initial_basket_hash = run_record.initial_basket_hash
        final_basket_hash = run_record.final_basket_hash
        committed_policy_violations = run_record.committed_policy_violations
        unintended_non_target_drift = run_record.unintended_non_target_drift
    else:
        protocol_errors = 0
        domain_rejections = 1 if rejection_proposals > 0 else 0
        is_structural_failure = False
        infra_success = True
        task_success = True if terminal_actions > 0 and mutation_actions > 0 else False
        actual_outcome = "COMMIT" if mutation_actions > 0 else "UNKNOWN"
        initial_plan_hash = None
        final_plan_hash = None
        initial_basket_hash = None
        final_basket_hash = None
        committed_policy_violations = 0
        unintended_non_target_drift = 0

    # Invariance assertions for Conditions B and C
    if cond in ("B", "C"):
        assert total_tool_calls == read_query_units + terminal_actions, (
            f"Tool call balance violation in {trial_id}: "
            f"total_tool_calls ({total_tool_calls}) != "
            f"read_query_units ({read_query_units}) + terminal_actions ({terminal_actions})"
        )
        assert terminal_actions == mutation_actions + rejection_proposals + clarification_requests, (
            f"Terminal action balance violation in {trial_id}: "
            f"terminal_actions ({terminal_actions}) != "
            f"mutation ({mutation_actions}) + rejection ({rejection_proposals}) + clarification ({clarification_requests})"
        )

    return CanonicalTrialTelemetry(
        trial_id=trial_id,
        condition_id=cond,
        seed=seed,
        attempt_index=att,
        model_turns=turn_count,
        total_tool_calls=total_tool_calls,
        read_query_units=read_query_units,
        terminal_actions=terminal_actions,
        mutation_actions=mutation_actions,
        rejection_proposals=rejection_proposals,
        clarification_requests=clarification_requests,
        grouped_read_batches=grouped_read_batches,
        grouped_read_call_count=grouped_read_call_count,
        batch_sizes=batch_sizes,
        protocol_errors=protocol_errors,
        domain_rejections=domain_rejections,
        is_structural_failure=is_structural_failure,
        infra_success=infra_success,
        trial_wall_latency_ms=trial_wall_latency_ms,
        per_call_latencies_ms=per_call_latencies,
        prompt_tokens=prompt_tokens,
        candidate_tokens=candidate_tokens,
        thinking_tokens=thinking_tokens,
        cached_input_tokens=cached_input_tokens,
        uncached_input_tokens=uncached_input_tokens,
        total_reported_tokens=total_reported_tokens,
        estimated_cost_usd=cost_usd,
        task_success=task_success,
        actual_outcome=actual_outcome,
        initial_plan_hash=initial_plan_hash,
        final_plan_hash=final_plan_hash,
        initial_basket_hash=initial_basket_hash,
        final_basket_hash=final_basket_hash,
        committed_policy_violations=committed_policy_violations,
        unintended_non_target_drift=unintended_non_target_drift,
        tool_call_events=tool_call_events,
    )

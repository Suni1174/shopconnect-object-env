"""Shared interaction budget and telemetry accounting for benchmark agents.

Implements the authoritative interaction budget, ceiling enforcement, and
decoupled 11-counter telemetry specified in docs/EXPERIMENTAL_PROTOCOL_V3.md.
"""

from __future__ import annotations

import copy
import json
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Set, Tuple


# Canonical Condition C Tool Definitions
CONDITION_C_QUERY_TOOLS: frozenset[str] = frozenset({
    "inspect_slot",
    "inspect_recipe",
    "inspect_recipe_ingredients",
    "inspect_ingredient",
    "inspect_plan",
    "inspect_preferences",
})

CONDITION_C_TERMINAL_TOOLS: frozenset[str] = frozenset({
    "propose_replace_meal",
    "propose_change_servings",
    "finalize_no_action",
    "finalize_clarification",
})

# Canonical Condition B Tool Definitions
CONDITION_B_QUERY_TOOLS: frozenset[str] = frozenset({
    "get_schedule_slot",
    "get_recipe_details",
    "get_recipe_ingredients",
    "get_ingredient_details",
    "get_full_plan",
    "get_user_preferences",
})

CONDITION_B_TERMINAL_TOOLS: frozenset[str] = frozenset({
    "replace_meal",
    "change_servings",
    "decline_request",
    "request_clarification",
})


@dataclass
class TelemetryCounters:
    """The 11 decoupled telemetry counters specified in Protocol v3 Section 6.2.

    Counters:
        model_response_turns: Completed model assistant turns containing content or tool calls (<= 6).
        provider_api_attempts: Physical HTTP/SDK requests dispatched to backend (including failures).
        infrastructure_failures: Transient network drops, 5xx server errors, timeouts, or rate limits.
        model_issued_tool_calls: Cumulative tool invocations emitted by model across all turns (<= 6).
        runtime_dispatched_tool_calls: Tool calls passing syntax checks and dispatched to accessor/broker.
        successful_tool_operations: Dispatched tool calls completing with valid return data/state updates.
        model_issued_queries: Cumulative tool calls targeting a read/query function (<= 5).
        backend_data_retrievals: Query calls requiring fresh access to underlying domain objects.
        cache_hits: Duplicate queries resolved from the deterministic in-turn cache.
        invalid_tool_calls: Tool calls failing parsing, validation, or targeting unregistered operations.
        terminal_action_attempts: Tool calls targeting a terminal action tool (<= 1).
    """

    model_response_turns: int = 0
    provider_api_attempts: int = 0
    infrastructure_failures: int = 0
    model_issued_tool_calls: int = 0
    runtime_dispatched_tool_calls: int = 0
    successful_tool_operations: int = 0
    model_issued_queries: int = 0
    backend_data_retrievals: int = 0
    cache_hits: int = 0
    invalid_tool_calls: int = 0
    terminal_action_attempts: int = 0

    def to_dict(self) -> Dict[str, int]:
        """Serialize counters to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> TelemetryCounters:
        """Deserialize counters from dictionary."""
        return cls(
            model_response_turns=int(data.get("model_response_turns", 0)),
            provider_api_attempts=int(data.get("provider_api_attempts", 0)),
            infrastructure_failures=int(data.get("infrastructure_failures", 0)),
            model_issued_tool_calls=int(data.get("model_issued_tool_calls", 0)),
            runtime_dispatched_tool_calls=int(data.get("runtime_dispatched_tool_calls", 0)),
            successful_tool_operations=int(data.get("successful_tool_operations", 0)),
            model_issued_queries=int(data.get("model_issued_queries", 0)),
            backend_data_retrievals=int(data.get("backend_data_retrievals", 0)),
            cache_hits=int(data.get("cache_hits", 0)),
            invalid_tool_calls=int(data.get("invalid_tool_calls", 0)),
            terminal_action_attempts=int(data.get("terminal_action_attempts", 0)),
        )


class InteractionBudget:
    """Enforces interaction ceilings and tracks decoupled telemetry counters.

    Guarantees the strict invariant budget ceilings of Protocol v3:
    - Maximum Model Response Turns: 6
    - Maximum Attempted Read/Query Calls: 5
    - Maximum Attempted Terminal Actions: 1
    - Maximum Total Model-Issued Tool Calls: 6
    """

    MAX_MODEL_RESPONSE_TURNS: int = 6
    MAX_ATTEMPTED_QUERIES: int = 5
    MAX_TERMINAL_ACTIONS: int = 1
    MAX_TOTAL_TOOL_CALLS: int = 6

    def __init__(
        self,
        max_model_response_turns: int = MAX_MODEL_RESPONSE_TURNS,
        max_attempted_queries: int = MAX_ATTEMPTED_QUERIES,
        max_terminal_actions: int = MAX_TERMINAL_ACTIONS,
        max_total_tool_calls: int = MAX_TOTAL_TOOL_CALLS,
        query_tool_names: Optional[Set[str]] = None,
        terminal_tool_names: Optional[Set[str]] = None,
        enable_query_cache: bool = True,
    ) -> None:
        """Initialize interaction budget with configurable ceilings and tool categories."""
        self.max_model_response_turns = max_model_response_turns
        self.max_attempted_queries = max_attempted_queries
        self.max_terminal_actions = max_terminal_actions
        self.max_total_tool_calls = max_total_tool_calls
        self.query_tool_names: Set[str] = set(query_tool_names or ())
        self.terminal_tool_names: Set[str] = set(terminal_tool_names or ())
        self.enable_query_cache = enable_query_cache

        self.counters = TelemetryCounters()
        self._cache: Dict[Tuple[str, str, int], Dict[str, Any]] = {}

        # Legacy diagnostic counters for backward compatibility
        self.non_tool_responses: int = 0
        self.invalid_tool_responses: int = 0
        self.malformed_inspection_calls: int = 0
        self.rejected_inspection_calls: int = 0

    @classmethod
    def for_condition_c(
        cls,
        max_model_requests: Optional[int] = None,
        max_inspection_calls: Optional[int] = None,
        enable_query_cache: bool = True,
    ) -> InteractionBudget:
        """Factory for Condition C interaction budget."""
        max_turns = max_model_requests if max_model_requests is not None else cls.MAX_MODEL_RESPONSE_TURNS
        max_queries = max_inspection_calls if max_inspection_calls is not None else cls.MAX_ATTEMPTED_QUERIES
        max_total = max(max_turns, cls.MAX_TOTAL_TOOL_CALLS)
        return cls(
            max_model_response_turns=max_turns,
            max_attempted_queries=max_queries,
            max_terminal_actions=cls.MAX_TERMINAL_ACTIONS,
            max_total_tool_calls=max_total,
            query_tool_names=set(CONDITION_C_QUERY_TOOLS),
            terminal_tool_names=set(CONDITION_C_TERMINAL_TOOLS),
            enable_query_cache=enable_query_cache,
        )

    @classmethod
    def for_condition_b(
        cls,
        max_model_requests: Optional[int] = None,
        max_query_calls: Optional[int] = None,
        enable_query_cache: bool = True,
    ) -> InteractionBudget:
        """Factory for Condition B interaction budget."""
        max_turns = max_model_requests if max_model_requests is not None else cls.MAX_MODEL_RESPONSE_TURNS
        max_queries = max_query_calls if max_query_calls is not None else cls.MAX_ATTEMPTED_QUERIES
        max_total = max(max_turns, cls.MAX_TOTAL_TOOL_CALLS)
        return cls(
            max_model_response_turns=max_turns,
            max_attempted_queries=max_queries,
            max_terminal_actions=cls.MAX_TERMINAL_ACTIONS,
            max_total_tool_calls=max_total,
            query_tool_names=set(CONDITION_B_QUERY_TOOLS),
            terminal_tool_names=set(CONDITION_B_TERMINAL_TOOLS),
            enable_query_cache=enable_query_cache,
        )

    def is_query_tool(self, tool_name: str) -> bool:
        """Check if tool name belongs to query/read tools."""
        return (
            tool_name in self.query_tool_names
            or tool_name.startswith("inspect_")
            or tool_name.startswith("get_")
        )

    def is_terminal_tool(self, tool_name: str) -> bool:
        """Check if tool name belongs to terminal action tools."""
        return (
            tool_name in self.terminal_tool_names
            or tool_name.startswith("propose_")
            or tool_name.startswith("finalize_")
            or tool_name in ("replace_meal", "change_servings", "decline_request", "request_clarification")
        )

    def can_request_model(self) -> bool:
        """Check if model can be requested for another assistant turn."""
        if self.counters.model_response_turns >= self.max_model_response_turns:
            return False
        if self.counters.terminal_action_attempts >= self.max_terminal_actions:
            return False
        if self.counters.model_issued_tool_calls >= self.max_total_tool_calls:
            return False
        return True

    def is_terminal_only(self) -> bool:
        """Determine whether the prompt schema must strip query tools.

        Triggered when:
        1. Current model response turns is at max - 1 (the next turn is the final turn).
        2. Attempted queries ceiling has been reached.
        """
        turn_trigger = self.counters.model_response_turns >= (self.max_model_response_turns - 1)
        query_trigger = (
            self.counters.model_issued_queries >= self.max_attempted_queries
            or self.counters.backend_data_retrievals >= self.max_attempted_queries
        )
        return turn_trigger or query_trigger

    def turns_remaining(self) -> int:
        """Completed model assistant turns remaining in budget."""
        return max(0, self.max_model_response_turns - self.counters.model_response_turns)

    def queries_remaining(self) -> int:
        """Query calls remaining in budget."""
        return max(0, self.max_attempted_queries - self.counters.model_issued_queries)

    def tool_calls_remaining(self) -> int:
        """Total tool calls remaining in budget."""
        return max(0, self.max_total_tool_calls - self.counters.model_issued_tool_calls)

    # -------------------------------------------------------------------------
    # Operational Accounting Methods (Protocol v3 Section 6.3)
    # -------------------------------------------------------------------------

    def record_provider_attempt(self) -> None:
        """Record physical request dispatched to backend."""
        self.counters.provider_api_attempts += 1

    def record_infrastructure_failure(self, exc: Optional[Exception] = None) -> None:
        """Record network/5xx/rate-limit infrastructure failure.

        Does NOT increment model_response_turns.
        """
        self.counters.infrastructure_failures += 1

    def record_model_response(self) -> None:
        """Record completed model assistant turn containing content or tool calls."""
        self.counters.model_response_turns += 1

    def record_non_tool_response(self) -> None:
        """Record assistant response that contained no tool calls."""
        self.non_tool_responses += 1

    def record_multiple_tool_calls(self, tool_calls: List[Dict[str, Any]]) -> None:
        """Record multiple tool calls emitted in a single turn.

        Every emitted tool invocation consumes model_issued_tool_calls and
        the appropriate category counter. Violates atomic single-tool contract.
        """
        m = len(tool_calls)
        self.counters.model_issued_tool_calls += m
        self.counters.invalid_tool_calls += m
        self.invalid_tool_responses += 1

        for tc in tool_calls:
            fn_name = tc.get("function", {}).get("name") or tc.get("name", "")
            if self.is_query_tool(fn_name):
                self.counters.model_issued_queries += 1
                self.rejected_inspection_calls += 1
            elif self.is_terminal_tool(fn_name):
                self.counters.terminal_action_attempts += 1

    def record_unknown_tool_call(self, tool_name: str) -> None:
        """Record tool call targeting an unregistered function."""
        self.counters.model_issued_tool_calls += 1
        self.counters.invalid_tool_calls += 1
        self.invalid_tool_responses += 1

    def record_malformed_query(self, tool_name: str) -> None:
        """Record read tool call with unparseable JSON arguments."""
        self.counters.model_issued_tool_calls += 1
        self.counters.model_issued_queries += 1
        self.counters.invalid_tool_calls += 1
        self.malformed_inspection_calls += 1
        self.invalid_tool_responses += 1

    def record_invalid_query_arguments(self, tool_name: str) -> None:
        """Record read tool call with invalid schema arguments."""
        self.counters.model_issued_tool_calls += 1
        self.counters.model_issued_queries += 1
        self.counters.invalid_tool_calls += 1
        self.invalid_tool_responses += 1

    def record_forbidden_or_exceeded_query(self, tool_name: str) -> None:
        """Record query emitted when query limit is reached or terminal-only mode is active."""
        self.counters.model_issued_tool_calls += 1
        self.counters.model_issued_queries += 1
        self.counters.invalid_tool_calls += 1
        self.rejected_inspection_calls += 1
        self.invalid_tool_responses += 1

    def check_query_cache(
        self,
        tool_name: str,
        args_dict: Dict[str, Any],
        plan_version: int,
    ) -> Optional[Dict[str, Any]]:
        """Look up deterministic version-aware query cache.

        Key = (tool_name, canonical_json_arguments, plan_version)
        """
        if not self.enable_query_cache:
            return None
        canonical_args = json.dumps(args_dict, sort_keys=True)
        key = (tool_name, canonical_args, plan_version)
        if key in self._cache:
            return copy.deepcopy(self._cache[key])
        return None

    def record_cached_query_hit(self, tool_name: str) -> None:
        """Record duplicate query served from in-turn cache.

        Consumes 1 query attempt and 1 total tool-call allowance,
        increments cache_hits, but does NOT increment backend_data_retrievals.
        """
        self.counters.model_issued_tool_calls += 1
        self.counters.model_issued_queries += 1
        self.counters.runtime_dispatched_tool_calls += 1
        self.counters.successful_tool_operations += 1
        self.counters.cache_hits += 1

    def record_backend_data_retrieval(
        self,
        tool_name: str,
        args_dict: Dict[str, Any],
        plan_version: int,
        result_payload: Dict[str, Any],
        is_success: bool = True,
    ) -> None:
        """Record fresh query retrieval from underlying domain objects.

        If successful, caches the result for deterministic replay.
        """
        self.counters.model_issued_tool_calls += 1
        self.counters.model_issued_queries += 1
        self.counters.runtime_dispatched_tool_calls += 1
        self.counters.backend_data_retrievals += 1

        if is_success and "error" not in result_payload:
            self.counters.successful_tool_operations += 1
            if self.enable_query_cache:
                canonical_args = json.dumps(args_dict, sort_keys=True)
                key = (tool_name, canonical_args, plan_version)
                self._cache[key] = copy.deepcopy(result_payload)

    def record_valid_terminal_action(self, tool_name: str) -> None:
        """Record valid terminal action proposal. Loop terminates."""
        self.counters.model_issued_tool_calls += 1
        self.counters.terminal_action_attempts += 1
        self.counters.runtime_dispatched_tool_calls += 1
        self.counters.successful_tool_operations += 1

    def record_invalid_terminal_action(self, tool_name: str) -> None:
        """Record invalid terminal action (e.g. schema/argument failure).

        Consumes terminal attempt and terminates interaction immediately.
        """
        self.counters.model_issued_tool_calls += 1
        self.counters.terminal_action_attempts += 1
        self.counters.invalid_tool_calls += 1
        self.invalid_tool_responses += 1

    # -------------------------------------------------------------------------
    # Telemetry and Invariant Metadata Export
    # -------------------------------------------------------------------------

    def to_metadata_dict(self) -> Dict[str, Any]:
        """Export all 11 decoupled counters and backward-compatible aliases."""
        return {
            # Protocol v3 Decoupled Telemetry Counters
            "model_response_turns": self.counters.model_response_turns,
            "provider_api_attempts": self.counters.provider_api_attempts,
            "infrastructure_failures": self.counters.infrastructure_failures,
            "model_issued_tool_calls": self.counters.model_issued_tool_calls,
            "runtime_dispatched_tool_calls": self.counters.runtime_dispatched_tool_calls,
            "successful_tool_operations": self.counters.successful_tool_operations,
            "model_issued_queries": self.counters.model_issued_queries,
            "backend_data_retrievals": self.counters.backend_data_retrievals,
            "cache_hits": self.counters.cache_hits,
            "invalid_tool_calls": self.counters.invalid_tool_calls,
            "terminal_action_attempts": self.counters.terminal_action_attempts,
            # Backward-Compatible Diagnostic Aliases
            "total_model_requests": self.counters.provider_api_attempts,
            "provider_requests": self.counters.provider_api_attempts,
            "inspection_calls_count": self.counters.backend_data_retrievals,
            "distinct_inspections": self.counters.backend_data_retrievals,
            "inspection_attempts": self.counters.model_issued_queries,
            "malformed_inspection_calls": self.malformed_inspection_calls,
            "rejected_inspection_calls": self.rejected_inspection_calls,
            "non_tool_responses": self.non_tool_responses,
            "invalid_tool_responses": self.invalid_tool_responses,
        }

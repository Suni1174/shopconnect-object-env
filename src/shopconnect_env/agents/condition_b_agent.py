"""Condition B: Conventional Flat Tool-Calling Agent.

Implements the standard tool-calling baseline where the agent receives flat function
specifications alongside a structured state snapshot.

Enforces Protocol v3 interaction budget, ceilings, and decoupled telemetry:
1. Supplies flat tool definitions (6 read/query tools + 4 terminal actions).
2. Multi-turn interaction loop governed by InteractionBudget.for_condition_b().
3. Budget ceilings:
   - Maximum model response turns: 6
   - Maximum attempted read/query calls: 5
   - Maximum attempted terminal actions: 1
   - Maximum total model-issued tool calls: 6
4. Turn 6 & query exhaustion dynamic schema stripping (terminal-only mode).
5. Single-tool atomic contract: multiple tool calls in a turn are rejected and trial terminated.
6. Deterministic in-turn query caching parity with Condition C.
7. Routes proposals through the trusted ActionBroker with strict expected_plan_version.
8. Decoupled 11-counter telemetry emission alongside backward-compatible aliases.
"""

from __future__ import annotations

import copy
import inspect
import json
from typing import Any, Dict, List, Optional, Tuple

from pydantic import ValidationError

from shopconnect_env.agents.base import AgentResponse, BaseAgent, FlatQueryAccessor, ObjectInspector
from shopconnect_env.agents.interaction_budget import InteractionBudget
from shopconnect_env.agents.providers import (
    LLMMessage,
    LLMProvider,
    LLMUsage,
    aggregate_usages,
    usage_to_dict,
)
from shopconnect_env.context.base import ContextResult
from shopconnect_env.context.tool_context import (
    get_condition_b_tools,
    get_conventional_tool_definitions,
)
from shopconnect_env.domain.models import RejectionCategory
from shopconnect_env.validation.broker import ActionBroker, ActionResult, ActionStatus
from shopconnect_env.validation.schemas import (
    ActionProposal,
    ChangeServingsArgs,
    OperationType,
    ReplaceMealArgs,
)


def _extract_plan_version(serialized_context: str) -> Optional[int]:
    """Strictly extract integer plan_version >= 1 from context JSON."""
    try:
        data = json.loads(serialized_context)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(data, dict):
        return None
    v = data.get("plan_version")
    if isinstance(v, bool) or not isinstance(v, int) or v < 1:
        return None
    return v


def _provider_supports_parallel_tool_calls(provider: Any) -> bool:
    """Check if provider complete method explicitly accepts parallel_tool_calls."""
    try:
        sig = inspect.signature(provider.complete)
        return "parallel_tool_calls" in sig.parameters
    except Exception:
        return False


class FlatQueryAdapter:
    """Adapts an ObjectInspector or generic accessor to the FlatQueryAccessor protocol."""

    def __init__(self, inspector: Any) -> None:
        self.inspector = inspector

    def get_schedule_slot(self, day: str, meal_type: str) -> Dict[str, Any]:
        if hasattr(self.inspector, "get_schedule_slot"):
            return self.inspector.get_schedule_slot(day, meal_type)
        if hasattr(self.inspector, "inspect_slot"):
            return self.inspector.inspect_slot(day, meal_type)
        return {"status": "error", "error": "unsupported", "message": "Inspector does not support slot queries."}

    def get_recipe_details(self, recipe_id: str) -> Dict[str, Any]:
        if hasattr(self.inspector, "get_recipe_details"):
            return self.inspector.get_recipe_details(recipe_id)
        if hasattr(self.inspector, "inspect_recipe"):
            return self.inspector.inspect_recipe(recipe_id)
        return {"status": "error", "error": "unsupported", "message": "Inspector does not support recipe queries."}

    def get_recipe_ingredients(self, recipe_id: str) -> Dict[str, Any]:
        if hasattr(self.inspector, "get_recipe_ingredients"):
            return self.inspector.get_recipe_ingredients(recipe_id)
        if hasattr(self.inspector, "inspect_recipe_ingredients"):
            return self.inspector.inspect_recipe_ingredients(recipe_id)
        return {"status": "error", "error": "unsupported", "message": "Inspector does not support recipe ingredient queries."}

    def get_ingredient_details(self, ingredient_id: str) -> Dict[str, Any]:
        if hasattr(self.inspector, "get_ingredient_details"):
            return self.inspector.get_ingredient_details(ingredient_id)
        if hasattr(self.inspector, "inspect_ingredient"):
            return self.inspector.inspect_ingredient(ingredient_id)
        return {"status": "error", "error": "unsupported", "message": "Inspector does not support ingredient queries."}

    def get_full_plan(self) -> Dict[str, Any]:
        if hasattr(self.inspector, "get_full_plan"):
            return self.inspector.get_full_plan()
        if hasattr(self.inspector, "inspect_plan"):
            return self.inspector.inspect_plan()
        return {"status": "error", "error": "unsupported", "message": "Inspector does not support plan queries."}

    def get_user_preferences(self) -> Dict[str, Any]:
        if hasattr(self.inspector, "get_user_preferences"):
            return self.inspector.get_user_preferences()
        if hasattr(self.inspector, "inspect_preferences"):
            return self.inspector.inspect_preferences()
        return {"status": "error", "error": "unsupported", "message": "Inspector does not support preference queries."}


class ConditionBAgent(BaseAgent):
    """Conventional tool agent interfacing with LLMProvider under Condition B."""

    def __init__(
        self,
        provider: LLMProvider,
        max_model_requests: Optional[int] = None,
        max_query_calls: Optional[int] = None,
    ) -> None:
        """Initialize ConditionBAgent with an LLMProvider and configurable interaction ceilings."""
        self.provider = provider
        self.max_model_requests = (
            max_model_requests
            if max_model_requests is not None
            else InteractionBudget.MAX_MODEL_RESPONSE_TURNS
        )
        self.max_query_calls = (
            max_query_calls
            if max_query_calls is not None
            else InteractionBudget.MAX_ATTEMPTED_QUERIES
        )

    def propose_action(
        self,
        context: ContextResult,
        inspector: Optional[Any] = None,
    ) -> AgentResponse:
        """Multi-turn interaction loop formulation under Condition B interaction budget."""
        # 1. Validate plan version
        plan_version = _extract_plan_version(context.serialized_context)
        if plan_version is None:
            return AgentResponse(
                proposal=None,
                rationale="Invalid or missing plan_version in context.",
                raw_output="",
                metadata={"status": "invalid_plan_version", "condition_id": "B"},
            )

        # 2. Adapt inspector/accessor to FlatQueryAccessor if needed
        query_accessor = inspector
        if query_accessor is not None and not hasattr(query_accessor, "get_schedule_slot"):
            query_accessor = FlatQueryAdapter(query_accessor)

        # 3. Prepare initial conversation messages
        messages: List[LLMMessage] = [
            LLMMessage(role="system", content=context.system_prompt),
            LLMMessage(
                role="user",
                content=(
                    f"User Request:\n{context.task_prompt}\n\n"
                    f"Current Schedule and State Snapshot:\n{context.serialized_context}\n\n"
                    "Instructions:\n"
                    "1. Use read/query tools if you need details on specific slots, recipes, ingredients, or preferences (e.g. get_recipe_details requires 'recipe_id').\n"
                    "2. When proposing a meal replacement, call replace_meal with 'day', 'meal_type', 'recipe_id', and explicit 'servings'.\n"
                    "3. When changing servings, call change_servings with 'day', 'meal_type', and 'servings'.\n"
                    "4. If the task cannot be accomplished or violates rules/allergies, call decline_request with BOTH 'rejection_category' (e.g. 'allergen_conflict') and 'reason'.\n"
                    "5. If the task is ambiguous or missing required parameters, call request_clarification with 'question'."
                ),
            ),
        ]

        budget = InteractionBudget.for_condition_b(
            max_model_requests=self.max_model_requests,
            max_query_calls=self.max_query_calls,
        )
        query_steps: List[Dict[str, Any]] = []

        usages: List[Optional[LLMUsage]] = []
        request_ids: List[str] = []
        latencies: List[float] = []
        fingerprints: List[str] = []
        model_ids: List[str] = []

        final_proposal: Optional[ActionProposal] = None
        final_rationale: str = ""
        final_clarification: Optional[str] = None
        rejection_category: Optional[str] = None
        agent_initiated_rejection: bool = False
        last_raw_output: str = ""
        status_override: Optional[str] = None
        primary_tool_name: Optional[str] = None
        primary_call_id: Optional[str] = None
        all_calls_summary: List[Dict[str, Any]] = []

        # Multi-turn interaction loop
        while budget.can_request_model():
            use_terminal_only = budget.is_terminal_only()
            current_tools = get_condition_b_tools(terminal_only=use_terminal_only)

            complete_kwargs: Dict[str, Any] = {
                "messages": messages,
                "tools": current_tools,
                "tool_choice": "auto",
            }
            if _provider_supports_parallel_tool_calls(self.provider):
                complete_kwargs["parallel_tool_calls"] = False

            budget.record_provider_attempt()
            try:
                completion = self.provider.complete(**complete_kwargs)
            except Exception as exc:
                budget.record_infrastructure_failure(exc)
                aggregated_usage = aggregate_usages(usages) if usages else None
                err_metadata = budget.to_metadata_dict()
                err_metadata.update({
                    "condition_id": "B",
                    "plan_version": plan_version,
                    "status": "error",
                    "error": str(exc),
                    "usage": usage_to_dict(aggregated_usage) if aggregated_usage else None,
                    "model_identifier": model_ids[-1] if model_ids else None,
                    "system_fingerprint": fingerprints[-1] if fingerprints else None,
                    "provider_request_ids": tuple(request_ids),
                    "per_request_latencies_ms": tuple(latencies),
                    "query_steps": tuple(query_steps),
                    "total_model_requests": budget.counters.model_response_turns,
                    "provider_requests": budget.counters.provider_api_attempts,
                })
                return AgentResponse(
                    proposal=None,
                    rationale=f"Agent exception during interaction: {exc}",
                    raw_output=last_raw_output,
                    metadata=err_metadata,
                )

            budget.record_model_response()
            last_raw_output = completion.message.content or ""
            usages.append(completion.usage)
            if completion.provider_request_id:
                request_ids.append(completion.provider_request_id)
            if completion.system_fingerprint:
                fingerprints.append(completion.system_fingerprint)
            if completion.latency_ms:
                latencies.append(completion.latency_ms)
            if completion.model_identifier:
                model_ids.append(completion.model_identifier)

            tool_calls = completion.message.tool_calls
            if not tool_calls:
                budget.record_non_tool_response()
                content = last_raw_output.strip()
                is_clarify = bool(content) and (
                    "clarif" in content.lower()
                    or "question" in content.lower()
                    or "which" in content.lower()
                    or "unclear" in content.lower()
                    or "ambiguous" in content.lower()
                    or "specify" in content.lower()
                )
                if is_clarify:
                    final_clarification = content
                    status_override = "clarification_requested"
                final_rationale = last_raw_output or "No tool call was emitted by the model."
                break

            # Build all_calls_summary for tracking
            current_turn_summary: List[Dict[str, Any]] = []
            for tc in tool_calls:
                tc_cid = tc.get("call_id") or tc.get("id") or ""
                tc_fn = tc.get("function", {})
                tc_name = tc_fn.get("name") or tc.get("name", "")
                tc_args = tc_fn.get("arguments") or tc.get("arguments", "{}")
                current_turn_summary.append({
                    "call_id": tc_cid,
                    "name": tc_name,
                    "arguments": tc_args,
                })
            all_calls_summary = current_turn_summary

            # Atomic Single-Tool Contract: Enforce len(tool_calls) == 1
            if len(tool_calls) > 1:
                budget.record_multiple_tool_calls(list(tool_calls))
                status_override = "unsupported_multiple_tool_calls"
                final_rationale = (
                    f"Multiple tool calls ({len(tool_calls)}) returned in a single turn. "
                    "Multi-action responses are unsupported under the atomic ActionBroker contract; "
                    "exactly one tool call is required."
                )
                break

            # Single primary tool call
            primary_tc = tool_calls[0]
            cid = primary_tc.get("call_id") or primary_tc.get("id") or ""
            fn_dict = primary_tc.get("function", {})
            tool_name = fn_dict.get("name") or primary_tc.get("name", "")
            raw_args = fn_dict.get("arguments") or primary_tc.get("arguments", "{}")

            primary_tool_name = tool_name
            primary_call_id = cid

            try:
                args_dict = json.loads(raw_args) if isinstance(raw_args, str) else (raw_args or {})
            except Exception as json_err:
                if budget.is_query_tool(tool_name):
                    budget.record_malformed_query(tool_name)
                    messages.append(
                        LLMMessage(
                            role="assistant",
                            content=completion.message.content,
                            tool_calls=completion.message.tool_calls,
                        )
                    )
                    messages.append(
                        LLMMessage(
                            role="tool",
                            tool_call_id=cid,
                            content=json.dumps({
                                "error": f"MALFORMED_ARGUMENTS: Could not parse JSON arguments for read tool '{tool_name}': {json_err}"
                            }),
                        )
                    )
                    continue
                elif budget.is_terminal_tool(tool_name):
                    budget.record_invalid_terminal_action(tool_name)
                    status_override = "protocol_error"
                    final_rationale = f"Malformed tool arguments JSON for terminal action '{tool_name}': {json_err}"
                    break
                else:
                    budget.record_unknown_tool_call(tool_name)
                    messages.append(
                        LLMMessage(
                            role="assistant",
                            content=completion.message.content,
                            tool_calls=completion.message.tool_calls,
                        )
                    )
                    messages.append(
                        LLMMessage(
                            role="tool",
                            tool_call_id=cid,
                            content=json.dumps({
                                "error": f"UNKNOWN_TOOL: Tool '{tool_name}' is not recognized."
                            }),
                        )
                    )
                    continue

            # -----------------------------------------------------------------
            # Terminal Tools (Condition B)
            # -----------------------------------------------------------------
            if tool_name == "replace_meal":
                try:
                    val_args = ReplaceMealArgs.model_validate(args_dict)
                except ValidationError as err:
                    budget.record_invalid_terminal_action(tool_name)
                    status_override = "protocol_error"
                    final_rationale = f"Invalid arguments for replace_meal: {err}"
                    break

                budget.record_valid_terminal_action(tool_name)
                final_proposal = ActionProposal(
                    operation=OperationType.REPLACE_MEAL,
                    arguments={
                        "day": val_args.day,
                        "meal_type": val_args.meal_type,
                        "recipe_id": val_args.recipe_id,
                        "servings": val_args.servings,
                    },
                    reason=f"Tool call replace_meal({val_args.day}, {val_args.meal_type}, {val_args.recipe_id}, servings={val_args.servings})",
                    expected_plan_version=plan_version,
                )
                final_rationale = final_proposal.reason
                break

            elif tool_name == "change_servings":
                try:
                    val_serv = ChangeServingsArgs.model_validate(args_dict)
                except ValidationError as err:
                    budget.record_invalid_terminal_action(tool_name)
                    status_override = "protocol_error"
                    final_rationale = f"Invalid arguments for change_servings: {err}"
                    break

                budget.record_valid_terminal_action(tool_name)
                final_proposal = ActionProposal(
                    operation=OperationType.CHANGE_SERVINGS,
                    arguments={
                        "day": val_serv.day,
                        "meal_type": val_serv.meal_type,
                        "servings": val_serv.servings,
                    },
                    reason=f"Tool call change_servings({val_serv.day}, {val_serv.meal_type}, {val_serv.servings})",
                    expected_plan_version=plan_version,
                )
                final_rationale = final_proposal.reason
                break

            elif tool_name == "decline_request":
                reason = str(args_dict.get("reason", "Request declined by agent.")).strip() or "Request declined by agent."
                cat_raw = args_dict.get("rejection_category")
                if not reason or not cat_raw:
                    budget.record_invalid_terminal_action(tool_name)
                    status_override = "protocol_error"
                    final_rationale = "Invalid decline_request invocation: 'rejection_category' and 'reason' are required."
                    break

                try:
                    cat_enum = RejectionCategory(str(cat_raw).strip())
                    rejection_category = cat_enum.value
                except ValueError:
                    rejection_category = "other"

                budget.record_valid_terminal_action(tool_name)
                agent_initiated_rejection = True
                final_rationale = reason
                break

            elif tool_name == "request_clarification":
                q = (
                    args_dict.get("question")
                    or args_dict.get("clarification")
                    or ""
                )
                q_clean = str(q).strip()
                if not q_clean:
                    budget.record_invalid_terminal_action(tool_name)
                    status_override = "protocol_error"
                    final_rationale = "Invalid request_clarification: 'question' is required and must not be empty."
                    break

                final_clarification = q_clean
                budget.record_valid_terminal_action(tool_name)
                final_rationale = f"Clarification requested: {final_clarification}"
                break

            # -----------------------------------------------------------------
            # Read / Query Tools (Condition B)
            # -----------------------------------------------------------------
            elif budget.is_query_tool(tool_name):
                if use_terminal_only:
                    budget.record_forbidden_or_exceeded_query(tool_name)
                    messages.append(
                        LLMMessage(
                            role="assistant",
                            content=completion.message.content,
                            tool_calls=completion.message.tool_calls,
                        )
                    )
                    messages.append(
                        LLMMessage(
                            role="tool",
                            tool_call_id=cid,
                            content=json.dumps({
                                "error": (
                                    "QUERY_FORBIDDEN: Query limit reached or final turn active. "
                                    "You must call a terminal tool (replace_meal, change_servings, "
                                    "decline_request, request_clarification)."
                                )
                            }),
                        )
                    )
                    continue

                cached_result = budget.check_query_cache(tool_name, args_dict, plan_version)
                if cached_result is not None:
                    budget.record_cached_query_hit(tool_name)
                    query_result = cached_result
                else:
                    if budget.counters.backend_data_retrievals >= self.max_query_calls:
                        budget.record_forbidden_or_exceeded_query(tool_name)
                        messages.append(
                            LLMMessage(
                                role="assistant",
                                content=completion.message.content,
                                tool_calls=completion.message.tool_calls,
                            )
                        )
                        messages.append(
                            LLMMessage(
                                role="tool",
                                tool_call_id=cid,
                                content=json.dumps({
                                    "error": (
                                        f"MAX_DISTINCT_QUERIES_EXCEEDED: Reached maximum of {self.max_query_calls} "
                                        "distinct queries. You must call a terminal action."
                                    )
                                }),
                            )
                        )
                        continue

                    try:
                        query_result = self._dispatch_query(query_accessor, tool_name, args_dict)
                    except Exception as exc:
                        aggregated_usage = aggregate_usages(usages) if usages else None
                        err_metadata = budget.to_metadata_dict()
                        err_metadata.update({
                            "condition_id": "B",
                            "plan_version": plan_version,
                            "status": "error",
                            "error": f"Query dispatch error: {exc}",
                            "usage": usage_to_dict(aggregated_usage) if aggregated_usage else None,
                            "model_identifier": model_ids[-1] if model_ids else None,
                            "system_fingerprint": fingerprints[-1] if fingerprints else None,
                            "provider_request_ids": tuple(request_ids),
                            "per_request_latencies_ms": tuple(latencies),
                            "query_steps": tuple(query_steps),
                            "total_model_requests": budget.counters.model_response_turns,
                            "provider_requests": budget.counters.provider_api_attempts,
                        })
                        return AgentResponse(
                            proposal=None,
                            rationale=f"Query exception during interaction: {exc}",
                            raw_output=last_raw_output,
                            metadata=err_metadata,
                        )

                    is_success = not (isinstance(query_result, dict) and "error" in query_result)
                    budget.record_backend_data_retrieval(
                        tool_name,
                        args_dict,
                        plan_version,
                        query_result,
                        is_success=is_success,
                    )
                    query_steps.append({
                        "step": budget.counters.backend_data_retrievals,
                        "tool": tool_name,
                        "arguments": args_dict,
                        "result_chars": len(json.dumps(query_result)),
                    })

                messages.append(
                    LLMMessage(
                        role="assistant",
                        content=completion.message.content,
                        tool_calls=completion.message.tool_calls,
                    )
                )
                messages.append(
                    LLMMessage(
                        role="tool",
                        tool_call_id=cid,
                        content=json.dumps(query_result),
                    )
                )
                continue

            else:
                # Unknown / unauthorized tool
                budget.record_unknown_tool_call(tool_name)
                messages.append(
                    LLMMessage(
                        role="assistant",
                        content=completion.message.content,
                        tool_calls=completion.message.tool_calls,
                    )
                )
                messages.append(
                    LLMMessage(
                        role="tool",
                        tool_call_id=cid,
                        content=json.dumps({
                            "error": f"UNKNOWN_TOOL: Tool '{tool_name}' is not recognized."
                        }),
                    )
                )
                continue

        if (
            (budget.counters.model_response_turns >= self.max_model_requests or not budget.can_request_model())
            and final_proposal is None
            and not final_rationale
        ):
            final_rationale = (
                f"MAX_MODEL_REQUESTS_EXCEEDED: Reached limit of {self.max_model_requests} "
                "requests without producing a final action proposal."
            )

        # Invariant check
        assert budget.counters.model_issued_queries == (
            budget.counters.backend_data_retrievals
            + budget.counters.cache_hits
            + budget.malformed_inspection_calls
            + budget.rejected_inspection_calls
        )

        aggregated_usage = aggregate_usages(usages)

        if final_proposal is not None:
            status = "ok"
        elif final_clarification is not None:
            status = "clarification_requested"
        elif agent_initiated_rejection:
            status = "agent_rejected"
        elif status_override:
            status = status_override
        elif "multiple tool calls" in final_rationale.lower():
            status = "unsupported_multiple_tool_calls"
        elif budget.counters.terminal_action_attempts > 0:
            status = "protocol_error"
        elif (
            budget.counters.invalid_tool_calls > 0
            and budget.counters.invalid_tool_calls == budget.counters.model_issued_tool_calls
        ):
            status = "unknown_tool"
        elif budget.counters.model_response_turns >= self.max_model_requests:
            status = "max_requests_exceeded"
        else:
            status = "no_proposal"

        metadata: Dict[str, Any] = budget.to_metadata_dict()
        metadata.update({
            "status": status,
            "condition_id": "B",
            "plan_version": plan_version,
            "tool_name": primary_tool_name,
            "call_id": primary_call_id,
            "tool_calls_count": len(all_calls_summary) if all_calls_summary else budget.counters.model_issued_tool_calls,
            "all_tool_calls": all_calls_summary,
            "query_steps": tuple(query_steps),
            "rejection_category": rejection_category,
            "agent_initiated_rejection": agent_initiated_rejection,
            "usage": usage_to_dict(aggregated_usage),
            "model_identifier": model_ids[-1] if model_ids else None,
            "system_fingerprint": fingerprints[-1] if fingerprints else None,
            "provider_request_ids": tuple(request_ids),
            "per_request_latencies_ms": tuple(latencies),
            # Legacy backward compatibility aliases
            "total_model_requests": budget.counters.model_response_turns,
            "provider_requests": budget.counters.provider_api_attempts,
            "inspection_calls_made": budget.counters.backend_data_retrievals,
            "query_calls_made": budget.counters.backend_data_retrievals,
        })

        return AgentResponse(
            proposal=final_proposal,
            rationale=final_rationale or "Interaction completed.",
            raw_output=last_raw_output or (final_proposal.model_dump_json() if final_proposal else ""),
            clarification_message=final_clarification,
            inspection_calls_made=budget.counters.backend_data_retrievals,
            metadata=metadata,
        )

    def _dispatch_query(
        self,
        accessor: Optional[Any],
        tool_name: str,
        args: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Dispatch query to FlatQueryAccessor preserving domain immutability."""
        if accessor is None:
            return {"error": "Domain query accessor is not available in current execution context."}

        if tool_name == "get_schedule_slot":
            return accessor.get_schedule_slot(str(args.get("day", "")), str(args.get("meal_type", "")))
        elif tool_name == "get_recipe_details":
            return accessor.get_recipe_details(str(args.get("recipe_id", "")))
        elif tool_name == "get_recipe_ingredients":
            return accessor.get_recipe_ingredients(str(args.get("recipe_id", "")))
        elif tool_name == "get_ingredient_details":
            return accessor.get_ingredient_details(str(args.get("ingredient_id", "")))
        elif tool_name == "get_full_plan":
            return accessor.get_full_plan()
        elif tool_name == "get_user_preferences":
            return accessor.get_user_preferences()
        return {"error": f"Unhandled query tool: {tool_name}"}

    def execute(
        self,
        context: ContextResult,
        broker: ActionBroker,
        inspector: Optional[Any] = None,
    ) -> ActionResult:
        """Formulate proposal and execute it through the trusted ActionBroker."""
        response = self.propose_action(context, inspector=inspector)
        if not response.has_proposal or response.proposal is None:
            return ActionResult(
                status=ActionStatus.REJECTED,
                operation=str(response.metadata.get("operation", OperationType.REPLACE_MEAL.value)),
                plan_version_before=broker.get_plan_version(),
                plan_version_after=broker.get_plan_version(),
                message=response.rationale,
                execution_duration_ms=0.0,
                rejection_reason=response.rationale,
            )
        return broker.execute(response.proposal)

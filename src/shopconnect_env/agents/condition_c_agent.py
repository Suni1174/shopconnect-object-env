"""Condition C: Object-Centric Progressive Disclosure Agent.

Implements the progressive disclosure interaction pattern where the agent starts with
compact class signatures and queries domain objects on demand via ObjectInspector.

Enforces:
1. Strict interaction limits:
   - MAX_MODEL_REQUESTS = 6 (total API requests, including final turn)
   - MAX_INSPECTION_CALLS = 5 (actual domain queries dispatched to ObjectInspector)
2. Separate tracking of model requests and inspection calls.
3. No hallucinated or invented inspection results.
4. Preserves disclosure audit logging on the bound ObjectInspector.
5. Reaching limits terminates safely without producing unauthorized proposals.
6. Valid final proposals are routed through the trusted ActionBroker with strict expected_plan_version.
"""

from __future__ import annotations

import copy
import inspect
import json
from typing import Any, Dict, List, Optional, Tuple, Union

from pydantic import ValidationError

from shopconnect_env.agents.base import AgentResponse, BaseAgent, ObjectInspector
from shopconnect_env.agents.interaction_budget import InteractionBudget
from shopconnect_env.protocol import InconsistentProtocolVersionError, ProtocolVersion
from shopconnect_env.agents.providers import (
    LLMMessage,
    LLMProvider,
    LLMUsage,
    aggregate_usages,
    usage_to_dict,
)
from shopconnect_env.context.base import ContextResult
from shopconnect_env.domain.models import RejectionCategory
from shopconnect_env.evaluation.dialogue_trace import (
    ExecutionTracer,
    TraceEventType,
    extract_token_usage_dict,
    normalize_trace_message,
)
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


def get_condition_c_tools(terminal_only: bool = False) -> List[Dict[str, Any]]:
    """Return tool specifications for Condition C: selective inspection and action proposals.

    Args:
        terminal_only: If True, returns only terminal finalization tools (stripped of inspect_*).
    """
    inspection_tools = [
        {
            "type": "function",
            "function": {
                "name": "inspect_slot",
                "description": "Inspect meal details scheduled for a specific day and meal slot.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "day": {"type": "string", "description": "Day of the week (e.g. 'Monday')"},
                        "meal_type": {"type": "string", "enum": ["breakfast", "lunch", "dinner"]},
                    },
                    "required": ["day", "meal_type"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "inspect_recipe",
                "description": "Inspect recipe metadata, tags, default servings, and estimated cost. Requires 'recipe_id'.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "recipe_id": {
                            "type": "string",
                            "description": "Canonical recipe ID from catalog (e.g. 'rec_berry_oatmeal', 'rec_tomato_spinach_pasta'). REQUIRED. Must not be empty.",
                        },
                    },
                    "required": ["recipe_id"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "inspect_recipe_ingredients",
                "description": "Inspect ingredient requirements and scaled quantities for a recipe. Requires 'recipe_id'.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "recipe_id": {
                            "type": "string",
                            "description": "Canonical recipe ID from catalog (e.g. 'rec_peanut_butter_banana_toast'). REQUIRED. Must not be empty.",
                        },
                    },
                    "required": ["recipe_id"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "inspect_ingredient",
                "description": "Inspect ingredient classification, units, and monitored allergens.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "ingredient_id": {"type": "string", "description": "Canonical ingredient ID"},
                    },
                    "required": ["ingredient_id"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "inspect_plan",
                "description": "Inspect active plan metadata, plan_version, and total assigned meals.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "inspect_preferences",
                "description": "Inspect household dietary tags, registered allergies, and weekly budget.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                },
            },
        },
    ]

    terminal_tools = [
        {
            "type": "function",
            "function": {
                "name": "propose_replace_meal",
                "description": "Submit a final proposal to replace a meal slot with a specific recipe and explicit serving count.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "day": {"type": "string", "description": "Day of the week (e.g. 'Wednesday')"},
                        "meal_type": {"type": "string", "enum": ["breakfast", "lunch", "dinner"]},
                        "recipe_id": {"type": "string", "description": "Replacement recipe ID (e.g. 'rec_tomato_spinach_pasta')"},
                        "servings": {"type": "integer", "description": "Explicit target serving count (positive integer between 1 and 20, e.g. 2 or 4). REQUIRED."},
                    },
                    "required": ["day", "meal_type", "recipe_id", "servings"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "propose_change_servings",
                "description": "Submit a final proposal to scale servings for an existing meal slot.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "day": {"type": "string", "description": "Day of the week"},
                        "meal_type": {"type": "string", "enum": ["breakfast", "lunch", "dinner"]},
                        "servings": {"type": "integer", "description": "Target serving count (1-20)"},
                    },
                    "required": ["day", "meal_type", "servings"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "finalize_no_action",
                "description": "Finalize the task with no state mutation when constraints, dietary restrictions, or allergen conflicts prevent action. BOTH 'rejection_category' and 'reason' are strictly REQUIRED.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "rejection_category": {
                            "type": "string",
                            "enum": [c.value for c in RejectionCategory],
                            "description": (
                                "Taxonomic category of rejection. REQUIRED. Must be one of: "
                                + ", ".join(f"'{c.value}'" for c in RejectionCategory)
                                + ". (e.g. 'allergen_conflict' for allergy violations, 'dietary_restriction_conflict' for diet conflicts, 'budget_exceeded' for budget limits)."
                            ),
                        },
                        "reason": {"type": "string", "description": "Specific explanatory reason why no action was proposed or why request is rejected. REQUIRED."},
                    },
                    "required": ["rejection_category", "reason"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "finalize_clarification",
                "description": "Ask the user a clarification question when the request is ambiguous or missing required parameters.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "question": {
                            "type": "string",
                            "description": "Specific question addressing the ambiguous or missing information.",
                        },
                    },
                    "required": ["question"],
                },
            },
        },
    ]

    if terminal_only:
        return terminal_tools
    return inspection_tools + terminal_tools


class ConditionCAgent(BaseAgent):
    """Object-centric progressive disclosure agent interfacing with LLMProvider under Condition C.

    Enforces Protocol v2 specifications:
    - Hard limit of MAX_MODEL_REQUESTS = 6 (total API requests, including final turn).
    - Hard limit of MAX_INSPECTION_CALLS = 5 (distinct novel queries dispatched to ObjectInspector).
    - Invariant duplicate inspection cache: duplicate queries return local cached payload,
      incrementing provider_requests and cache_hits without consuming distinct inspection budget.
    - Strict inspection accounting identity:
      inspection_attempts = distinct_inspections + cache_hits + malformed_inspection_calls + rejected_inspection_calls
    - Dynamic finalization-only tool schema stripping: when provider_requests >= 5 or distinct_inspections >= 5,
      the tools schema exposes ONLY terminal actions (zero inspect_* tools).
    - Atomic single-tool contract: responses returning len(tool_calls) > 1 are rejected cleanly,
      executing 0 tools and incrementing invalid_tool_responses.
    - Symmetrical REJECT and CLARIFY outcomes via finalize_no_action and finalize_clarification.
    """

    MAX_MODEL_REQUESTS: int = 6
    MAX_INSPECTION_CALLS: int = 5

    def __init__(
        self,
        provider: LLMProvider,
        max_model_requests: Optional[int] = None,
        max_inspection_calls: Optional[int] = None,
        protocol_version: Union[ProtocolVersion, str] = ProtocolVersion.V3,
    ) -> None:
        """Initialize ConditionCAgent with an LLMProvider, optional custom limits, and protocol version."""
        self.provider = provider
        self.protocol_version: ProtocolVersion = ProtocolVersion.coerce(protocol_version)
        self.max_model_requests: int = (
            max_model_requests if max_model_requests is not None else self.MAX_MODEL_REQUESTS
        )
        self.max_inspection_calls: int = (
            max_inspection_calls if max_inspection_calls is not None else self.MAX_INSPECTION_CALLS
        )

    def propose_action(
        self,
        context: ContextResult,
        inspector: Optional[ObjectInspector] = None,
    ) -> AgentResponse:
        """Execute multi-turn inspection dialogue terminating in an ActionProposal."""
        # 0. Protocol version consistency check
        ctx_pv = context.metadata.get("protocol_version") if context and context.metadata else None
        if ctx_pv is not None and ProtocolVersion.coerce(ctx_pv) != self.protocol_version:
            raise InconsistentProtocolVersionError(
                f"Protocol version mismatch: ConditionCAgent is configured for {self.protocol_version.value!r}, "
                f"but ContextResult has protocol_version={ctx_pv!r}."
            )

        # 1. Validate plan version
        tracer = ExecutionTracer(condition_id="C")
        plan_version = _extract_plan_version(context.serialized_context)
        if plan_version is None:
            return AgentResponse(
                proposal=None,
                rationale="Invalid or missing plan_version in context.",
                raw_output="",
                metadata={
                    "status": "invalid_plan_version",
                    "condition_id": "C",
                    "protocol_version": self.protocol_version.value,
                    "dialogue_trace": tracer.get_events(),
                },
            )

        # Version-specific initial turn instructions
        if self.protocol_version.supports_parallel_reads:
            instructions = (
                "Instructions:\n"
                "1. Application state is maintained in persistent domain objects. Query details on demand using inspection tools.\n"
                "2. You may emit multiple inspection tool calls in a single turn if complementary object details are needed (up to your remaining query budget of 5 total).\n"
                "3. Do NOT combine inspection queries with action proposals in the same turn.\n"
                "4. When ready to commit or decline, emit exactly ONE terminal proposal tool call (propose_replace_meal, propose_change_servings, finalize_no_action, or finalize_clarification) as the sole tool call in your response. Multi-action responses are unsupported."
            )
        else:
            instructions = (
                "Instructions:\n"
                "1. Use inspection tools to query specific slots, recipes, or preferences on demand (e.g. inspect_recipe requires 'recipe_id').\n"
                "2. When proposing a meal replacement, call propose_replace_meal with 'day', 'meal_type', 'recipe_id', and explicit 'servings'.\n"
                "3. When changing servings, call propose_change_servings with 'day', 'meal_type', and 'servings'.\n"
                "4. If the task cannot be accomplished or violates rules/allergies, call finalize_no_action with BOTH 'rejection_category' (e.g. 'allergen_conflict') and 'reason'.\n"
                "5. If the task is ambiguous or missing required parameters, call finalize_clarification with 'question'."
            )

        messages: List[LLMMessage] = [
            LLMMessage(role="system", content=context.system_prompt),
            LLMMessage(
                role="user",
                content=(
                    f"User Request:\n{context.task_prompt}\n\n"
                    f"Context Signatures & Initial Summary:\n{context.serialized_context}\n\n"
                    f"{instructions}"
                ),
            ),
        ]

        budget = InteractionBudget.for_condition_c(
            max_model_requests=self.max_model_requests,
            max_inspection_calls=self.max_inspection_calls,
            protocol_version=self.protocol_version,
        )
        inspection_steps: List[Dict[str, Any]] = []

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

        # Multi-turn interaction loop
        while budget.can_request_model():
            use_terminal_only = budget.is_terminal_only()
            current_tools = get_condition_c_tools(terminal_only=use_terminal_only)

            complete_kwargs: Dict[str, Any] = {
                "messages": messages,
                "tools": current_tools,
                "tool_choice": "auto",
            }
            if _provider_supports_parallel_tool_calls(self.provider):
                complete_kwargs["parallel_tool_calls"] = False

            budget.record_provider_attempt()
            turn_index = budget.counters.provider_api_attempts
            tracer.emit(
                event_type=TraceEventType.MODEL_REQUEST,
                turn_index=turn_index,
                payload={
                    "messages": [normalize_trace_message(m) for m in messages],
                    "tools": [t.get("function", {}).get("name") or t.get("name", "") for t in current_tools],
                },
                status="sent",
            )
            try:
                completion = self.provider.complete(**complete_kwargs)
            except Exception as exc:
                budget.record_infrastructure_failure(exc)
                tracer.emit(
                    event_type=TraceEventType.INFRASTRUCTURE_FAILURE,
                    turn_index=turn_index,
                    payload={"error": str(exc)},
                    status="failed",
                    error_category="provider_exception",
                )
                aggregated_usage = aggregate_usages(usages) if usages else None
                err_metadata = budget.to_metadata_dict()
                err_metadata.update({
                    "condition_id": "C",
                    "plan_version": plan_version,
                    "status": "error",
                    "error": str(exc),
                    "usage": usage_to_dict(aggregated_usage) if aggregated_usage else None,
                    "model_identifier": model_ids[-1] if model_ids else None,
                    "system_fingerprint": fingerprints[-1] if fingerprints else None,
                    "provider_request_ids": tuple(request_ids),
                    "per_request_latencies_ms": tuple(latencies),
                    "inspection_steps": tuple(inspection_steps),
                    "dialogue_trace": tracer.get_events(),
                })
                return AgentResponse(
                    proposal=None,
                    rationale=f"Agent exception during interaction: {exc}",
                    raw_output=last_raw_output,
                    inspection_calls_made=budget.counters.backend_data_retrievals,
                    metadata=err_metadata,
                )

            budget.record_model_response()
            tokens = extract_token_usage_dict(completion.usage)
            tracer.emit(
                event_type=TraceEventType.MODEL_RESPONSE,
                turn_index=turn_index,
                latency_ms=completion.latency_ms,
                payload={
                    "content": completion.message.content,
                    "tool_calls_count": len(completion.message.tool_calls or []),
                    "tokens": tokens,
                    "model_identifier": completion.model_identifier,
                    "system_fingerprint": completion.system_fingerprint,
                    "provider_request_id": completion.provider_request_id,
                },
                status="received",
            )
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
                final_rationale = last_raw_output or "Model finished interaction without proposing an action."
                break

            # Protocol V3.1: Batch Validation across all returned tool calls
            is_valid_batch, batch_err_status, batch_err_rationale = budget.validate_tool_batch(list(tool_calls))
            if not is_valid_batch:
                budget.record_batch_rejection(list(tool_calls), category=batch_err_status or "protocol_error")
                status_override = batch_err_status
                final_rationale = batch_err_rationale or f"Tool call batch failed validation: {batch_err_status}"
                for tc in tool_calls:
                    tc_cid = tc.get("call_id") or tc.get("id") or ""
                    tc_fn = tc.get("function", {}) if isinstance(tc.get("function"), dict) else tc
                    tc_name = tc_fn.get("name") or tc.get("name", "")
                    tc_args = tc_fn.get("arguments") or tc.get("arguments", "{}")
                    parsed_tc_args = None
                    try:
                        parsed_tc_args = json.loads(tc_args) if isinstance(tc_args, str) else tc_args
                    except Exception:
                        pass
                    tracer.emit(
                        event_type=TraceEventType.TOOL_CALL,
                        turn_index=turn_index,
                        tool_call_id=tc_cid,
                        tool_name=tc_name,
                        arguments=parsed_tc_args if isinstance(parsed_tc_args, dict) else None,
                        payload={"raw_arguments": tc_args} if not isinstance(parsed_tc_args, dict) else None,
                        status=batch_err_status,
                        error_category=batch_err_status,
                    )
                break

            # Protocol V3.1: Read-Only Query Batch Execution against Immutable Snapshot S_t
            if all(
                budget.is_query_tool(
                    tc.get("function", {}).get("name")
                    if isinstance(tc.get("function"), dict)
                    else tc.get("name", "")
                )
                for tc in tool_calls
            ):
                batch_results: List[Tuple[str, str, Dict[str, Any]]] = []
                for tc in tool_calls:
                    cid = tc.get("call_id") or tc.get("id") or ""
                    fn_dict = tc.get("function", {}) if isinstance(tc.get("function"), dict) else tc
                    tool_name = fn_dict.get("name") or tc.get("name", "")
                    raw_args = fn_dict.get("arguments") or tc.get("arguments", "{}")

                    try:
                        args_dict = json.loads(raw_args) if isinstance(raw_args, str) else (raw_args or {})
                    except Exception as json_err:
                        budget.record_malformed_query(tool_name)
                        err_msg = f"MALFORMED_ARGUMENTS: Could not parse JSON arguments for inspection tool '{tool_name}': {json_err}"
                        tracer.emit(
                            event_type=TraceEventType.TOOL_CALL,
                            turn_index=turn_index,
                            tool_call_id=cid,
                            tool_name=tool_name,
                            arguments=None,
                            payload={"raw_arguments": raw_args},
                            status="malformed",
                            error_category="malformed_arguments",
                        )
                        tracer.emit(
                            event_type=TraceEventType.TOOL_RESULT,
                            turn_index=turn_index,
                            tool_call_id=cid,
                            tool_name=tool_name,
                            payload={"error": err_msg},
                            status="error",
                            error_category="malformed_arguments",
                        )
                        batch_results.append((cid, tool_name, {"error": err_msg}))
                        continue

                    if use_terminal_only:
                        budget.record_forbidden_or_exceeded_query(tool_name)
                        err_msg = "QUERY_BUDGET_EXCEEDED: Maximum inspection calls reached. You must submit a final proposal action."
                        tracer.emit(
                            event_type=TraceEventType.TOOL_CALL,
                            turn_index=turn_index,
                            tool_call_id=cid,
                            tool_name=tool_name,
                            arguments=args_dict,
                            status="exceeded",
                            error_category="query_budget_exceeded",
                        )
                        tracer.emit(
                            event_type=TraceEventType.TOOL_RESULT,
                            turn_index=turn_index,
                            tool_call_id=cid,
                            tool_name=tool_name,
                            payload={"error": err_msg},
                            status="error",
                            error_category="query_budget_exceeded",
                        )
                        batch_results.append((cid, tool_name, {"error": err_msg}))
                        continue

                    tracer.emit(
                        event_type=TraceEventType.TOOL_CALL,
                        turn_index=turn_index,
                        tool_call_id=cid,
                        tool_name=tool_name,
                        arguments=args_dict,
                        status="dispatched",
                    )

                    cached_result = budget.check_query_cache(tool_name, args_dict, plan_version)
                    if cached_result is not None:
                        budget.record_cached_query_hit(tool_name)
                        insp_result = cached_result
                        tracer.emit(
                            event_type=TraceEventType.TOOL_RESULT,
                            turn_index=turn_index,
                            tool_call_id=cid,
                            tool_name=tool_name,
                            payload=insp_result,
                            status="cache_hit",
                        )
                    else:
                        try:
                            insp_result = self._dispatch_inspection(inspector, tool_name, args_dict)
                        except Exception as exc:
                            tracer.emit(
                                event_type=TraceEventType.INFRASTRUCTURE_FAILURE,
                                turn_index=turn_index,
                                tool_call_id=cid,
                                tool_name=tool_name,
                                payload={"error": f"Inspection dispatch error: {exc}"},
                                status="failed",
                                error_category="inspection_dispatch_error",
                            )
                            aggregated_usage = aggregate_usages(usages) if usages else None
                            err_metadata = budget.to_metadata_dict()
                            err_metadata.update({
                                "condition_id": "C",
                                "plan_version": plan_version,
                                "status": "error",
                                "error": f"Inspection dispatch error: {exc}",
                                "usage": usage_to_dict(aggregated_usage) if aggregated_usage else None,
                                "model_identifier": model_ids[-1] if model_ids else None,
                                "system_fingerprint": fingerprints[-1] if fingerprints else None,
                                "provider_request_ids": tuple(request_ids),
                                "per_request_latencies_ms": tuple(latencies),
                                "inspection_steps": tuple(inspection_steps),
                                "dialogue_trace": tracer.get_events(),
                            })
                            return AgentResponse(
                                proposal=None,
                                rationale=f"Inspection exception during interaction: {exc}",
                                raw_output=last_raw_output,
                                inspection_calls_made=budget.counters.backend_data_retrievals,
                                metadata=err_metadata,
                            )

                        is_success = not (isinstance(insp_result, dict) and "error" in insp_result)
                        budget.record_backend_data_retrieval(
                            tool_name,
                            args_dict,
                            plan_version,
                            insp_result,
                            is_success=is_success,
                        )
                        disclosure_chars = len(json.dumps(insp_result))
                        inspection_steps.append({
                            "step": budget.counters.backend_data_retrievals,
                            "tool": tool_name,
                            "arguments": args_dict,
                            "disclosure_chars": disclosure_chars,
                        })
                        tracer.emit(
                            event_type=TraceEventType.TOOL_RESULT,
                            turn_index=turn_index,
                            tool_call_id=cid,
                            tool_name=tool_name,
                            payload=insp_result,
                            status="backend_retrieval" if is_success else "error",
                            error_category=insp_result.get("error") if not is_success and isinstance(insp_result, dict) else None,
                        )

                    batch_results.append((cid, tool_name, insp_result))

                if len(tool_calls) > 1:
                    budget.record_parallel_query_batch(len(tool_calls))

                # Post-batch S_t invariance assertion
                plan_obj = getattr(inspector, "_plan", None)
                if plan_obj is not None and hasattr(plan_obj, "plan_version"):
                    pv = getattr(plan_obj, "plan_version", None)
                    if isinstance(pv, int):
                        assert pv == plan_version, "Plan version mutated during inspection batch"

                # Packaging: Single assistant message containing all tool calls
                messages.append(
                    LLMMessage(
                        role="assistant",
                        content=completion.message.content,
                        tool_calls=completion.message.tool_calls,
                    )
                )
                # Grouped tool responses matching exact call ID and name
                for res_cid, res_name, res_payload in batch_results:
                    messages.append(
                        LLMMessage(
                            role="tool",
                            tool_call_id=res_cid,
                            name=res_name,
                            content=json.dumps(res_payload),
                        )
                    )
                continue

            primary_tc = tool_calls[0]
            cid = primary_tc.get("call_id") or primary_tc.get("id") or ""
            fn_dict = primary_tc.get("function", {})
            tool_name = fn_dict.get("name") or primary_tc.get("name", "")
            raw_args = fn_dict.get("arguments") or primary_tc.get("arguments", "{}")

            try:
                args_dict = json.loads(raw_args) if isinstance(raw_args, str) else (raw_args or {})
            except Exception as json_err:
                tracer.emit(
                    event_type=TraceEventType.TOOL_CALL,
                    turn_index=turn_index,
                    tool_call_id=cid,
                    tool_name=tool_name,
                    arguments=None,
                    payload={"raw_arguments": raw_args},
                    status="malformed",
                    error_category="malformed_arguments",
                )
                if budget.is_query_tool(tool_name):
                    budget.record_malformed_query(tool_name)
                    err_msg = f"MALFORMED_ARGUMENTS: Could not parse JSON arguments for inspection tool '{tool_name}': {json_err}"
                    tracer.emit(
                        event_type=TraceEventType.TOOL_RESULT,
                        turn_index=turn_index,
                        tool_call_id=cid,
                        tool_name=tool_name,
                        payload={"error": err_msg},
                        status="error",
                        error_category="malformed_arguments",
                    )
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
                            content=json.dumps({"error": err_msg}),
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
                    err_msg = f"UNKNOWN_TOOL: Tool '{tool_name}' is not recognized."
                    tracer.emit(
                        event_type=TraceEventType.TOOL_RESULT,
                        turn_index=turn_index,
                        tool_call_id=cid,
                        tool_name=tool_name,
                        payload={"error": err_msg},
                        status="error",
                        error_category="unknown_tool",
                    )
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
                            content=json.dumps({"error": err_msg}),
                        )
                    )
                    continue

            # -----------------------------------------------------------------
            # Terminal Tools
            # -----------------------------------------------------------------
            if tool_name == "propose_replace_meal":
                tracer.emit(
                    event_type=TraceEventType.TOOL_CALL,
                    turn_index=turn_index,
                    tool_call_id=cid,
                    tool_name=tool_name,
                    arguments=args_dict,
                    status="dispatched",
                )
                try:
                    val_args = ReplaceMealArgs.model_validate(args_dict)
                except ValidationError as err:
                    budget.record_invalid_terminal_action(tool_name)
                    status_override = "protocol_error"
                    final_rationale = f"Invalid arguments for propose_replace_meal: {err}"
                    tracer.emit(
                        event_type=TraceEventType.TOOL_RESULT,
                        turn_index=turn_index,
                        tool_call_id=cid,
                        tool_name=tool_name,
                        payload={"error": final_rationale},
                        status="error",
                        error_category="protocol_error",
                    )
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
                    reason=f"Condition C propose_replace_meal({val_args.day}, {val_args.meal_type}, {val_args.recipe_id}, servings={val_args.servings})",
                    expected_plan_version=plan_version,
                )
                final_rationale = final_proposal.reason
                break

            elif tool_name == "propose_change_servings":
                tracer.emit(
                    event_type=TraceEventType.TOOL_CALL,
                    turn_index=turn_index,
                    tool_call_id=cid,
                    tool_name=tool_name,
                    arguments=args_dict,
                    status="dispatched",
                )
                try:
                    val_serv = ChangeServingsArgs.model_validate(args_dict)
                except ValidationError as err:
                    budget.record_invalid_terminal_action(tool_name)
                    status_override = "protocol_error"
                    final_rationale = f"Invalid arguments for propose_change_servings: {err}"
                    tracer.emit(
                        event_type=TraceEventType.TOOL_RESULT,
                        turn_index=turn_index,
                        tool_call_id=cid,
                        tool_name=tool_name,
                        payload={"error": final_rationale},
                        status="error",
                        error_category="protocol_error",
                    )
                    break

                budget.record_valid_terminal_action(tool_name)
                final_proposal = ActionProposal(
                    operation=OperationType.CHANGE_SERVINGS,
                    arguments={
                        "day": val_serv.day,
                        "meal_type": val_serv.meal_type,
                        "servings": val_serv.servings,
                    },
                    reason=f"Condition C propose_change_servings({val_serv.day}, {val_serv.meal_type}, {val_serv.servings})",
                    expected_plan_version=plan_version,
                )
                final_rationale = final_proposal.reason
                break

            elif tool_name == "finalize_no_action":
                tracer.emit(
                    event_type=TraceEventType.TOOL_CALL,
                    turn_index=turn_index,
                    tool_call_id=cid,
                    tool_name=tool_name,
                    arguments=args_dict,
                    status="dispatched",
                )
                reason = str(args_dict.get("reason", "")).strip()
                cat_raw = args_dict.get("rejection_category")
                if not reason or not cat_raw:
                    budget.record_invalid_terminal_action(tool_name)
                    status_override = "protocol_error"
                    final_rationale = (
                        "Invalid finalize_no_action invocation: 'rejection_category' and 'reason' are required."
                    )
                    tracer.emit(
                        event_type=TraceEventType.TOOL_RESULT,
                        turn_index=turn_index,
                        tool_call_id=cid,
                        tool_name=tool_name,
                        payload={"error": final_rationale},
                        status="error",
                        error_category="protocol_error",
                    )
                    break
                try:
                    rejection_category = RejectionCategory(str(cat_raw).strip()).value
                except ValueError:
                    budget.record_invalid_terminal_action(tool_name)
                    status_override = "protocol_error"
                    final_rationale = (
                        f"Invalid rejection_category: '{cat_raw}'. Must be one of {[c.value for c in RejectionCategory]}."
                    )
                    tracer.emit(
                        event_type=TraceEventType.TOOL_RESULT,
                        turn_index=turn_index,
                        tool_call_id=cid,
                        tool_name=tool_name,
                        payload={"error": final_rationale},
                        status="error",
                        error_category="protocol_error",
                    )
                    break
                budget.record_valid_terminal_action(tool_name)
                agent_initiated_rejection = True
                final_rationale = reason
                break

            elif tool_name in ("finalize_clarification", "request_clarification"):
                tracer.emit(
                    event_type=TraceEventType.TOOL_CALL,
                    turn_index=turn_index,
                    tool_call_id=cid,
                    tool_name=tool_name,
                    arguments=args_dict,
                    status="dispatched",
                )
                q = (
                    args_dict.get("question")
                    or args_dict.get("clarification")
                    or ""
                )
                q_clean = str(q).strip()
                if not q_clean:
                    budget.record_invalid_terminal_action(tool_name)
                    status_override = "protocol_error"
                    final_rationale = f"Invalid {tool_name}: 'question' is required and must not be empty."
                    tracer.emit(
                        event_type=TraceEventType.TOOL_RESULT,
                        turn_index=turn_index,
                        tool_call_id=cid,
                        tool_name=tool_name,
                        payload={"error": final_rationale},
                        status="error",
                        error_category="protocol_error",
                    )
                    break

                final_clarification = q_clean
                budget.record_valid_terminal_action(tool_name)
                final_rationale = f"Clarification requested: {final_clarification}"
                break

            else:
                budget.record_unknown_tool_call(tool_name)
                err_msg = f"UNKNOWN_TOOL: Tool '{tool_name}' is not recognized."
                tracer.emit(
                    event_type=TraceEventType.TOOL_CALL,
                    turn_index=turn_index,
                    tool_call_id=cid,
                    tool_name=tool_name,
                    arguments=args_dict,
                    status="unknown_tool",
                    error_category="unknown_tool",
                )
                tracer.emit(
                    event_type=TraceEventType.TOOL_RESULT,
                    turn_index=turn_index,
                    tool_call_id=cid,
                    tool_name=tool_name,
                    payload={"error": err_msg},
                    status="error",
                    error_category="unknown_tool",
                )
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
                        name=tool_name,
                        content=json.dumps({"error": err_msg}),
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
            "protocol_error": status in (
                "unsupported_multiple_tool_calls",
                "unsupported_multiple_mutations",
                "unsupported_mixed_tool_batch",
                "query_budget_exceeded",
                "unknown_tool_call",
                "duplicate_tool_call_id",
                "protocol_error",
            ),
            "condition_id": "C",
            "protocol_version": self.protocol_version.value,
            "inspection_steps": tuple(inspection_steps),
            "rejection_category": rejection_category,
            "agent_initiated_rejection": agent_initiated_rejection,
            "plan_version": plan_version,
            "usage": usage_to_dict(aggregated_usage),
            "model_identifier": model_ids[-1] if model_ids else None,
            "system_fingerprint": fingerprints[-1] if fingerprints else None,
            "provider_request_ids": tuple(request_ids),
            "per_request_latencies_ms": tuple(latencies),
            "dialogue_trace": tracer.get_events(),
        })

        return AgentResponse(
            proposal=final_proposal,
            rationale=final_rationale or "Interaction completed.",
            raw_output=last_raw_output or (final_proposal.model_dump_json() if final_proposal else ""),
            inspection_calls_made=budget.counters.backend_data_retrievals,
            clarification_message=final_clarification,
            metadata=metadata,
        )

    def _dispatch_inspection(
        self,
        inspector: Optional[ObjectInspector],
        tool_name: str,
        args: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Dispatch query to ObjectInspector preserving the disclosure audit log."""
        if inspector is None:
            return {"error": "ObjectInspector is not available in current execution context."}

        if tool_name == "inspect_slot":
            return inspector.inspect_slot(args.get("day", ""), args.get("meal_type", ""))
        elif tool_name == "inspect_recipe":
            return inspector.inspect_recipe(args.get("recipe_id", ""))
        elif tool_name == "inspect_recipe_ingredients":
            return inspector.inspect_recipe_ingredients(args.get("recipe_id", ""))
        elif tool_name == "inspect_ingredient":
            return inspector.inspect_ingredient(args.get("ingredient_id", ""))
        elif tool_name == "inspect_plan":
            return inspector.inspect_plan()
        elif tool_name == "inspect_preferences":
            return inspector.inspect_preferences()
        return {"error": f"Unhandled inspection tool: {tool_name}"}

    def execute(
        self,
        context: ContextResult,
        broker: ActionBroker,
        inspector: Optional[ObjectInspector] = None,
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

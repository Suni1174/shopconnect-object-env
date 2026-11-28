"""Deterministic request fingerprinting and canonicalization for provider interactions.

Ensures that LLM requests are fingerprinted based on the complete semantically
relevant request (messages, tool definitions, tool choices, schemas, model,
and generation hyperparameters), while strictly excluding credentials, API keys,
and host-specific authentication headers.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List, Optional, Sequence, Union

from shopconnect_env.agents.providers import LLMMessage
from shopconnect_env.evaluation.dialogue_trace import sanitize_trace_data


def canonicalize_message(msg: Union[LLMMessage, Dict[str, Any]]) -> Dict[str, Any]:
    """Canonicalize a conversation message turn into a deterministic dictionary."""
    if isinstance(msg, LLMMessage):
        role = msg.role
        content = msg.content
        tool_calls = msg.tool_calls
        tool_call_id = msg.tool_call_id
        name = msg.name
    elif isinstance(msg, dict):
        role = msg.get("role", "")
        content = msg.get("content")
        tool_calls = msg.get("tool_calls")
        tool_call_id = msg.get("tool_call_id")
        name = msg.get("name")
    else:
        role = str(getattr(msg, "role", ""))
        content = getattr(msg, "content", None)
        tool_calls = getattr(msg, "tool_calls", None)
        tool_call_id = getattr(msg, "tool_call_id", None)
        name = getattr(msg, "name", None)

    canonical_tc: Optional[List[Dict[str, Any]]] = None
    if tool_calls:
        canonical_tc = []
        for tc in tool_calls:
            if isinstance(tc, dict):
                tc_id = tc.get("id", "")
                tc_type = tc.get("type", "function")
                func = tc.get("function", {})
                func_name = func.get("name", "") if isinstance(func, dict) else ""
                func_args = func.get("arguments", "") if isinstance(func, dict) else ""
                if isinstance(func_args, str):
                    try:
                        func_args = json.loads(func_args)
                    except Exception:
                        pass
                tc_dict = {
                    "id": tc_id,
                    "type": tc_type,
                    "function": {
                        "name": func_name,
                        "arguments": func_args,
                    },
                }
                if "_gemini_content" in tc:
                    tc_dict["_gemini_content"] = tc["_gemini_content"]
                canonical_tc.append(tc_dict)
            else:
                canonical_tc.append(sanitize_trace_data(tc))

    out: Dict[str, Any] = {
        "role": role,
        "content": content,
    }
    if canonical_tc is not None:
        out["tool_calls"] = canonical_tc
    if tool_call_id is not None:
        out["tool_call_id"] = tool_call_id
    if name is not None:
        out["name"] = name
    return out


def canonicalize_tools(tools: Optional[Sequence[Dict[str, Any]]]) -> Optional[List[Dict[str, Any]]]:
    """Canonicalize tool definitions sorted by tool name for deterministic hashing."""
    if not tools:
        return None

    canonical_list: List[Dict[str, Any]] = []
    for t in tools:
        if not isinstance(t, dict):
            continue
        t_type = t.get("type", "function")
        func = t.get("function", {})
        if isinstance(func, dict):
            func_name = func.get("name", "")
            func_desc = func.get("description", "")
            func_params = func.get("parameters", {})
            canonical_list.append({
                "type": t_type,
                "function": {
                    "name": func_name,
                    "description": func_desc,
                    "parameters": func_params,
                },
            })
        else:
            canonical_list.append(dict(t))

    # Sort tools deterministically by function name
    canonical_list.sort(key=lambda x: x.get("function", {}).get("name", ""))
    return canonical_list


def canonicalize_request_data(
    messages: Sequence[Union[LLMMessage, Dict[str, Any]]],
    tools: Optional[Sequence[Dict[str, Any]]] = None,
    tool_choice: Optional[Union[str, Dict[str, Any]]] = None,
    response_format: Optional[Dict[str, Any]] = None,
    reasoning_effort: str = "low",
    max_output_tokens: Optional[int] = None,
    model: Optional[str] = None,
    parallel_tool_calls: Optional[bool] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    """Build a complete, sanitized, canonical request dictionary."""
    canonical_msgs = [canonicalize_message(m) for m in messages]
    canonical_t = canonicalize_tools(tools)

    # Sanitize any kwargs to eliminate authentication tokens, API keys, or headers
    sanitized_kwargs: Dict[str, Any] = {}
    forbidden_keys = {
        "api_key", "apikey", "authorization", "auth", "token", "headers",
        "secret", "password", "client_secret", "bearer",
    }
    for k, v in kwargs.items():
        if k.lower() in forbidden_keys:
            continue
        sanitized_kwargs[k] = sanitize_trace_data(v)

    req: Dict[str, Any] = {
        "messages": canonical_msgs,
        "tools": canonical_t,
        "tool_choice": tool_choice,
        "response_format": response_format,
        "reasoning_effort": reasoning_effort,
        "max_output_tokens": max_output_tokens,
        "model": model,
        "parallel_tool_calls": parallel_tool_calls,
    }
    if sanitized_kwargs:
        req["extra_parameters"] = sanitized_kwargs

    return req


def compute_request_fingerprint(
    messages: Sequence[Union[LLMMessage, Dict[str, Any]]],
    tools: Optional[Sequence[Dict[str, Any]]] = None,
    tool_choice: Optional[Union[str, Dict[str, Any]]] = None,
    response_format: Optional[Dict[str, Any]] = None,
    reasoning_effort: str = "low",
    max_output_tokens: Optional[int] = None,
    model: Optional[str] = None,
    parallel_tool_calls: Optional[bool] = None,
    **kwargs: Any,
) -> str:
    """Compute deterministic SHA-256 hex digest of the canonical request."""
    req_dict = canonicalize_request_data(
        messages=messages,
        tools=tools,
        tool_choice=tool_choice,
        response_format=response_format,
        reasoning_effort=reasoning_effort,
        max_output_tokens=max_output_tokens,
        model=model,
        parallel_tool_calls=parallel_tool_calls,
        **kwargs,
    )
    raw_bytes = json.dumps(req_dict, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw_bytes).hexdigest()

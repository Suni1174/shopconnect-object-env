"""Canonical dialogue and execution tracing for reproducible simulation trials.

Provides a provider-independent, deterministic, chronological event schema
and tracer to reconstruct experimental trials across Conditions A, B, and C.

Supported Event Types:
1. model_request
2. model_response
3. tool_call
4. tool_result
5. action_proposal
6. broker_decision
7. policy_rejection
8. infrastructure_failure
9. trial_termination
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import Any, Dict, List, Mapping, Optional, Sequence, Union


class TraceEventType(str, Enum):
    """Canonical taxonomy of execution trace events."""

    MODEL_REQUEST = "model_request"
    MODEL_RESPONSE = "model_response"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    ACTION_PROPOSAL = "action_proposal"
    BROKER_DECISION = "broker_decision"
    POLICY_REJECTION = "policy_rejection"
    INFRASTRUCTURE_FAILURE = "infrastructure_failure"
    TRIAL_TERMINATION = "trial_termination"


# Credential key names to redact in dictionary and mapping payloads
SENSITIVE_KEY_NAMES = {
    "api_key",
    "apikey",
    "x_api_key",
    "x-api-key",
    "authorization",
    "proxy_authorization",
    "bearer",
    "password",
    "passwd",
    "pwd",
    "secret",
    "client_secret",
    "secret_key",
    "private_key",
    "privatekey",
    "access_token",
    "auth_token",
    "refresh_token",
    "id_token",
    "session_token",
    "api_token",
    "bearer_token",
}

# Explicitly safe token metric keys that must never be treated as credentials
SAFE_TOKEN_KEYS = {
    "input_tokens",
    "output_tokens",
    "cached_input_tokens",
    "reasoning_tokens",
    "total_tokens",
    "prompt_tokens",
    "completion_tokens",
    "token_usage",
    "token_count",
    "tokens",
    "usage",
}

# Environment variable keys whose active values must be scrubbed from string payloads
KNOWN_SECRET_ENV_VARS = (
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "GROQ_API_KEY",
    "OPENROUTER_API_KEY",
    "ANTHROPIC_API_KEY",
)

BEARER_TOKEN_PATTERN = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9_\-\.]{8,}\b")


def is_sensitive_key(key: str, val: Any = None) -> bool:
    """Determine whether a dictionary/mapping key represents a sensitive credential.

    Distinguishes legitimate token usage metrics from authentication tokens.
    """
    norm = str(key).strip().lower().replace("-", "_")
    if norm in SAFE_TOKEN_KEYS:
        return False
    if norm in SENSITIVE_KEY_NAMES:
        return True
    if any(
        norm.endswith(f"_{term}")
        for term in (
            "api_key",
            "apikey",
            "password",
            "passwd",
            "pwd",
            "secret",
            "private_key",
            "auth_token",
            "access_token",
        )
    ):
        return True
    if norm == "token":
        # Numbers are safe usage counters; non-numeric values are credentials
        return not isinstance(val, (int, float))
    return False


def sanitize_string_value(text: str) -> str:
    """Sanitize sensitive credentials in string values according to security policy.

    Security Policy:
    - Verbatim Raw Fidelity: Raw tool arguments, queries, and LLM text are preserved
      verbatim without altering syntax, structure, or scientific reconstruction data.
    - Active Secret Redaction: Any substring matching active environment credentials
      (e.g., OPENAI_API_KEY, GEMINI_API_KEY, GROQ_API_KEY, OPENROUTER_API_KEY) or
      explicit Bearer tokens is redacted to prevent accidental secret leakage.
    """
    if not text:
        return text

    # Redact active environment secrets if present (minimum 8 chars to avoid false positives)
    sanitized = text
    for env_var in KNOWN_SECRET_ENV_VARS:
        secret = os.environ.get(env_var)
        if secret and len(secret) >= 8 and secret in sanitized:
            sanitized = sanitized.replace(secret, "[REDACTED_API_KEY]")

    # Redact Authorization Bearer token strings
    if "bearer" in sanitized.lower():
        sanitized = BEARER_TOKEN_PATTERN.sub("Bearer [REDACTED]", sanitized)

    return sanitized


def sanitize_trace_data(val: Any) -> Any:
    """Recursively convert values into JSON-serializable primitives.

    Converts Decimals, Enums, mappings, sequences, dataclasses, and Pydantic models
    without mutating inputs or leaking credentials.

    Security Policy:
    1. Structured Credential Redaction: Any dictionary or mapping key matching known credential
       patterns (e.g., api_key, authorization, bearer, password, client_secret, private_key,
       access_token, auth_token) has its value redacted to '[REDACTED]'.
    2. Numeric Metric Preservation: Token usage metrics (e.g., input_tokens, output_tokens,
       cached_input_tokens, reasoning_tokens, total_tokens) are explicitly preserved as numeric
       integers or None, never redacted or coerced to zero.
    3. String Payload Fidelity: Raw string arguments (e.g., malformed JSON syntax, prompt text,
       query strings) are preserved verbatim for exact scientific reconstruction, except where
       active environment secrets (OPENAI_API_KEY, GEMINI_API_KEY, GROQ_API_KEY, OPENROUTER_API_KEY)
       or explicit Bearer token patterns are detected, in which case the sensitive substrings
       are redacted to prevent credential leakage.
    """
    if val is None:
        return None
    if isinstance(val, bool):
        return val
    if isinstance(val, (int, float)):
        return val
    if isinstance(val, str):
        return sanitize_string_value(val)
    if isinstance(val, Decimal):
        return str(val)
    if isinstance(val, Enum):
        return val.value
    if isinstance(val, (list, tuple, set, frozenset)):
        return [sanitize_trace_data(item) for item in val]
    if isinstance(val, Mapping):
        out: Dict[str, Any] = {}
        for k, v in val.items():
            str_k = str(k)
            if is_sensitive_key(str_k, v):
                out[str_k] = "[REDACTED]"
            else:
                out[str_k] = sanitize_trace_data(v)
        return out
    if hasattr(val, "to_dict") and callable(val.to_dict):
        return sanitize_trace_data(val.to_dict())
    if hasattr(val, "model_dump") and callable(val.model_dump):
        return sanitize_trace_data(val.model_dump(mode="json"))
    if hasattr(val, "__dict__"):
        return sanitize_trace_data(val.__dict__)
    return sanitize_string_value(str(val))


def normalize_trace_message(msg: Any) -> Dict[str, Any]:
    """Normalize a provider message (LLMMessage or dict) into a sanitized trace dict."""
    if hasattr(msg, "role") and hasattr(msg, "content"):
        out: Dict[str, Any] = {
            "role": getattr(msg, "role"),
            "content": getattr(msg, "content"),
        }
        tool_calls = getattr(msg, "tool_calls", None)
        if tool_calls:
            out["tool_calls"] = sanitize_trace_data(tool_calls)
        tool_call_id = getattr(msg, "tool_call_id", None)
        if tool_call_id:
            out["tool_call_id"] = tool_call_id
        name = getattr(msg, "name", None)
        if name:
            out["name"] = name
        return out
    if isinstance(msg, Mapping):
        out = {
            "role": msg.get("role", "unknown"),
            "content": msg.get("content"),
        }
        if "tool_calls" in msg and msg["tool_calls"]:
            out["tool_calls"] = sanitize_trace_data(msg["tool_calls"])
        if "tool_call_id" in msg and msg["tool_call_id"]:
            out["tool_call_id"] = msg["tool_call_id"]
        if "name" in msg and msg["name"]:
            out["name"] = msg["name"]
        return out
    return {"role": "unknown", "content": str(msg)}


def extract_token_usage_dict(usage: Optional[Any]) -> Optional[Dict[str, Any]]:
    """Extract token usage preserving None for missing values (never converting to 0)."""
    if usage is None:
        return None
    if isinstance(usage, Mapping):
        return {
            "input_tokens": usage.get("input_tokens"),
            "output_tokens": usage.get("output_tokens"),
            "cached_input_tokens": usage.get("cached_input_tokens"),
            "reasoning_tokens": usage.get("reasoning_tokens"),
            "total_tokens": usage.get("total_tokens"),
        }
    return {
        "input_tokens": getattr(usage, "input_tokens", None),
        "output_tokens": getattr(usage, "output_tokens", None),
        "cached_input_tokens": getattr(usage, "cached_input_tokens", None),
        "reasoning_tokens": getattr(usage, "reasoning_tokens", None),
        "total_tokens": getattr(usage, "total_tokens", None),
    }


@dataclass(frozen=True)
class TraceEvent:
    """Canonical representation of an individual chronological trace event."""

    sequence_index: int
    event_type: str
    condition_id: Optional[str] = None
    turn_index: Optional[int] = None
    tool_call_id: Optional[str] = None
    tool_name: Optional[str] = None
    arguments: Optional[Dict[str, Any]] = None
    payload: Optional[Dict[str, Any]] = None
    latency_ms: Optional[float] = None
    status: Optional[str] = None
    error_category: Optional[str] = None

    def __post_init__(self) -> None:
        if isinstance(self.event_type, TraceEventType):
            object.__setattr__(self, "event_type", self.event_type.value)
        elif isinstance(self.event_type, str):
            try:
                ev = TraceEventType(self.event_type)
                object.__setattr__(self, "event_type", ev.value)
            except ValueError:
                valid_types = [e.value for e in TraceEventType]
                raise ValueError(
                    f"Invalid trace event_type: {self.event_type!r}. Must be a valid TraceEventType or one of: {valid_types}"
                )
        else:
            raise ValueError(
                f"Invalid trace event_type type: {type(self.event_type)!r}. Expected TraceEventType or str."
            )

    def to_dict(self) -> Dict[str, Any]:
        """Convert trace event to a clean, serializable dictionary."""
        return {
            "sequence_index": self.sequence_index,
            "event_type": self.event_type,
            "condition_id": self.condition_id,
            "turn_index": self.turn_index,
            "tool_call_id": self.tool_call_id,
            "tool_name": self.tool_name,
            "arguments": sanitize_trace_data(self.arguments),
            "payload": sanitize_trace_data(self.payload),
            "latency_ms": self.latency_ms,
            "status": self.status,
            "error_category": self.error_category,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> TraceEvent:
        """Construct a TraceEvent from a dictionary or mapping."""
        return cls(
            sequence_index=int(data["sequence_index"]),
            event_type=str(data["event_type"]),
            condition_id=data.get("condition_id"),
            turn_index=data.get("turn_index"),
            tool_call_id=data.get("tool_call_id"),
            tool_name=data.get("tool_name"),
            arguments=data.get("arguments"),
            payload=data.get("payload"),
            latency_ms=data.get("latency_ms"),
            status=data.get("status"),
            error_category=data.get("error_category"),
        )


class ExecutionTracer:
    """Deterministic, chronological execution tracer for an experimental trial."""

    def __init__(
        self,
        condition_id: Optional[str] = None,
        initial_events: Optional[Union[Sequence[Any], Mapping[str, Any]]] = None,
    ) -> None:
        self.condition_id = condition_id
        self._events: List[Dict[str, Any]] = []
        if initial_events:
            if isinstance(initial_events, Sequence):
                for ev in initial_events:
                    if isinstance(ev, TraceEvent):
                        self._events.append(ev.to_dict())
                    elif isinstance(ev, Mapping):
                        trace_ev = TraceEvent.from_dict(ev)
                        self._events.append(trace_ev.to_dict())
        self._next_sequence_index: int = len(self._events)

    @property
    def next_sequence_index(self) -> int:
        """Current monotonic sequence index for the next emitted event."""
        return self._next_sequence_index

    def emit(
        self,
        event_type: Union[TraceEventType, str],
        turn_index: Optional[int] = None,
        tool_call_id: Optional[str] = None,
        tool_name: Optional[str] = None,
        arguments: Optional[Dict[str, Any]] = None,
        payload: Optional[Dict[str, Any]] = None,
        latency_ms: Optional[float] = None,
        status: Optional[str] = None,
        error_category: Optional[str] = None,
        condition_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Emit a canonical trace event and append it chronologically.

        Args:
            event_type: A canonical TraceEventType instance or valid canonical string value.
            turn_index: Turn index of the interaction.
            tool_call_id: Associated tool call identifier.
            tool_name: Associated tool name.
            arguments: Tool arguments dictionary.
            payload: Structured event payload.
            latency_ms: Execution duration in milliseconds.
            status: Status outcome of the event.
            error_category: Error taxonomic category.
            condition_id: Condition override if distinct from tracer default.

        Returns:
            The serialized event dictionary as appended to the trace.

        Raises:
            ValueError: If event_type is not a canonical TraceEventType or recognized string.
        """
        if isinstance(event_type, TraceEventType):
            canonical_type = event_type
        elif isinstance(event_type, str):
            try:
                canonical_type = TraceEventType(event_type)
            except ValueError:
                valid_types = [e.value for e in TraceEventType]
                raise ValueError(
                    f"Invalid trace event_type: {event_type!r}. Must be a valid TraceEventType or one of: {valid_types}"
                )
        else:
            raise ValueError(
                f"Invalid trace event_type type: {type(event_type)!r}. Expected TraceEventType or str."
            )

        event = TraceEvent(
            sequence_index=self._next_sequence_index,
            event_type=canonical_type.value,
            condition_id=condition_id or self.condition_id,
            turn_index=turn_index,
            tool_call_id=tool_call_id,
            tool_name=tool_name,
            arguments=sanitize_trace_data(arguments),
            payload=sanitize_trace_data(payload),
            latency_ms=latency_ms,
            status=status,
            error_category=error_category,
        )
        self._next_sequence_index += 1
        d = event.to_dict()
        self._events.append(d)
        return d

    def get_events(self) -> List[Dict[str, Any]]:
        """Return a defensive copy of all recorded events in chronological order."""
        return [dict(e) for e in self._events]

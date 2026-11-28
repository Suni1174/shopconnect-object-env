"""Versioned interaction cassette format for deterministic recording and replay.

Implements:
- RecordedInteraction: serializable container for a single provider call turn
- InteractionCassette: collection of interactions with metadata, sequence indexing,
  and cryptographic SHA-256 integrity hashing.
"""

from __future__ import annotations

import datetime
import hashlib
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple, Union

from shopconnect_env.agents.providers import LLMCompletionResult, LLMMessage, LLMUsage, usage_to_dict
from shopconnect_env.evaluation.dialogue_trace import sanitize_trace_data


@dataclass
class RecordedInteraction:
    """Serializable record of a single LLM request-response exchange.

    Attributes:
        sequence_index: 0-based monotonic sequence within the cassette/trial.
        request_fingerprint: SHA-256 hex digest of the canonical request.
        canonical_request: Full sanitized, canonicalized request payload.
        response: Serialized completion result dictionary (if successful).
        error: Serialized exception dictionary (if call failed).
        latency_ms: Request latency in milliseconds.
        timestamp_utc: ISO 8601 UTC timestamp of interaction.
        metadata: Additional contextual metadata (e.g. agent turn index, retry count).
    """

    sequence_index: int
    request_fingerprint: str
    canonical_request: Dict[str, Any]
    response: Optional[Dict[str, Any]] = None
    error: Optional[Dict[str, Any]] = None
    latency_ms: float = 0.0
    timestamp_utc: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert interaction to serializable dict."""
        return {
            "sequence_index": self.sequence_index,
            "request_fingerprint": self.request_fingerprint,
            "canonical_request": self.canonical_request,
            "response": self.response,
            "error": self.error,
            "latency_ms": self.latency_ms,
            "timestamp_utc": self.timestamp_utc,
            "metadata": sanitize_trace_data(self.metadata),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> RecordedInteraction:
        """Construct interaction from serialized dict."""
        return cls(
            sequence_index=int(data.get("sequence_index", 0)),
            request_fingerprint=str(data.get("request_fingerprint", "")),
            canonical_request=dict(data.get("canonical_request", {})),
            response=data.get("response"),
            error=data.get("error"),
            latency_ms=float(data.get("latency_ms", 0.0)),
            timestamp_utc=str(data.get("timestamp_utc", "")),
            metadata=dict(data.get("metadata", {})),
        )


def completion_result_to_response_dict(result: LLMCompletionResult) -> Dict[str, Any]:
    """Convert LLMCompletionResult to serializable dictionary."""
    tool_calls = None
    if result.message.tool_calls:
        tool_calls = [
            tc if isinstance(tc, dict) else sanitize_trace_data(tc)
            for tc in result.message.tool_calls
        ]

    return {
        "message": {
            "role": result.message.role,
            "content": result.message.content,
            "tool_calls": tool_calls,
            "tool_call_id": result.message.tool_call_id,
            "name": result.message.name,
        },
        "usage": usage_to_dict(result.usage),
        "model_identifier": result.model_identifier,
        "system_fingerprint": result.system_fingerprint,
        "provider_request_id": result.provider_request_id,
        "latency_ms": result.latency_ms,
        "finish_reason": result.finish_reason,
        "raw_response": dict(result.raw_response) if result.raw_response else {},
    }


def response_dict_to_completion_result(data: Dict[str, Any]) -> LLMCompletionResult:
    """Reconstruct an LLMCompletionResult from a serialized response dictionary."""
    msg_data = data.get("message", {})
    tool_calls_raw = msg_data.get("tool_calls")
    tool_calls: Optional[Tuple[Any, ...]] = (
        tuple(tool_calls_raw) if tool_calls_raw is not None else None
    )

    message = LLMMessage(
        role=msg_data.get("role", "assistant"),
        content=msg_data.get("content"),
        tool_calls=tool_calls,
        tool_call_id=msg_data.get("tool_call_id"),
        name=msg_data.get("name"),
    )

    usage_data = data.get("usage")
    usage: Optional[LLMUsage] = None
    if usage_data:
        usage = LLMUsage(
            input_tokens=usage_data.get("input_tokens", 0),
            output_tokens=usage_data.get("output_tokens", 0),
            total_tokens=usage_data.get("total_tokens"),
            cached_input_tokens=usage_data.get("cached_input_tokens"),
            reasoning_tokens=usage_data.get("reasoning_tokens"),
            is_provider_reported=usage_data.get("is_provider_reported", True),
            cache_write_tokens=usage_data.get("cache_write_tokens"),
            cache_write_tokens_30m=usage_data.get("cache_write_tokens_30m"),
            cache_write_tokens_12h=usage_data.get("cache_write_tokens_12h"),
            derived_total_tokens=usage_data.get("derived_total_tokens"),
        )

    return LLMCompletionResult(
        message=message,
        usage=usage,
        model_identifier=data.get("model_identifier"),
        system_fingerprint=data.get("system_fingerprint"),
        provider_request_id=data.get("provider_request_id"),
        latency_ms=float(data.get("latency_ms", 0.0)),
        finish_reason=str(data.get("finish_reason", "stop")),
        raw_response=dict(data.get("raw_response", {})),
    )


@dataclass
class InteractionCassette:
    """Container for recorded provider interactions belonging to a trial or session."""

    cassette_id: str
    schema_version: str = "v1"
    created_at_utc: str = field(
        default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()
    )
    metadata: Dict[str, Any] = field(default_factory=dict)
    interactions: List[RecordedInteraction] = field(default_factory=list)
    cassette_hash: str = ""

    def add_interaction(self, interaction: RecordedInteraction) -> None:
        """Append an interaction and update hash."""
        self.interactions.append(interaction)

    def finalize(self) -> str:
        """Compute and set the deterministic cassette integrity hash."""
        self.cassette_hash = compute_cassette_hash(self)
        return self.cassette_hash

    def verify_integrity(self) -> bool:
        """Check whether the recorded cassette_hash matches computed hash."""
        if not self.cassette_hash:
            return False
        return self.cassette_hash == compute_cassette_hash(self)

    def to_dict(self) -> Dict[str, Any]:
        """Convert cassette to full dictionary."""
        return {
            "cassette_id": self.cassette_id,
            "schema_version": self.schema_version,
            "created_at_utc": self.created_at_utc,
            "metadata": sanitize_trace_data(self.metadata),
            "interactions": [it.to_dict() for it in self.interactions],
            "cassette_hash": self.cassette_hash,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any], verify: bool = False) -> InteractionCassette:
        """Reconstruct cassette from dict, optionally verifying integrity."""
        interactions = [
            RecordedInteraction.from_dict(it)
            for it in data.get("interactions", [])
        ]
        cassette = cls(
            cassette_id=str(data.get("cassette_id", "")),
            schema_version=str(data.get("schema_version", "v1")),
            created_at_utc=str(data.get("created_at_utc", "")),
            metadata=dict(data.get("metadata", {})),
            interactions=interactions,
            cassette_hash=str(data.get("cassette_hash", "")),
        )
        if verify and not cassette.verify_integrity():
            computed = compute_cassette_hash(cassette)
            raise ValueError(
                f"Cassette integrity verification failed for '{cassette.cassette_id}': "
                f"recorded hash={cassette.cassette_hash}, computed hash={computed}"
            )
        return cassette

    def save(self, path: Union[str, Path]) -> None:
        """Save cassette to JSON file."""
        if not self.cassette_hash:
            self.finalize()
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, sort_keys=True)

    @classmethod
    def load(cls, path: Union[str, Path], verify: bool = True) -> InteractionCassette:
        """Load cassette from JSON file with integrity check."""
        p = Path(path)
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls.from_dict(data, verify=verify)


def compute_cassette_hash(cassette: InteractionCassette) -> str:
    """Compute deterministic SHA-256 integrity hash of a cassette.

    The hash covers cassette_id, schema_version, metadata, and all interactions
    (sorted by sequence_index), strictly omitting the cassette_hash itself.
    """
    canonical_dict = {
        "cassette_id": cassette.cassette_id,
        "schema_version": cassette.schema_version,
        "metadata": sanitize_trace_data(cassette.metadata),
        "interactions": [
            {
                "sequence_index": it.sequence_index,
                "request_fingerprint": it.request_fingerprint,
                "canonical_request": it.canonical_request,
                "response": it.response,
                "error": it.error,
            }
            for it in sorted(cassette.interactions, key=lambda x: x.sequence_index)
        ],
    }
    raw_bytes = json.dumps(canonical_dict, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw_bytes).hexdigest()

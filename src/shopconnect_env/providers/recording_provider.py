"""Recording provider proxy that captures all LLM interactions into versioned cassettes.

Wraps any compliant LLMProvider, intercepting calls to complete() to capture:
- Complete sanitized request parameters & canonical fingerprint
- Output completion result (messages, tool calls, token usage, finish reasons)
- Latency & ISO 8601 timestamps
- Provider errors and exceptions
"""

from __future__ import annotations

import datetime
import json
import re
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Union

from shopconnect_env.agents.providers import LLMCompletionResult, LLMMessage, LLMProvider
from shopconnect_env.evaluation.dialogue_trace import sanitize_string_value, sanitize_trace_data
from shopconnect_env.providers.cassette import (
    InteractionCassette,
    RecordedInteraction,
    completion_result_to_response_dict,
)
from shopconnect_env.providers.fingerprint import (
    canonicalize_request_data,
    compute_request_fingerprint,
)


def sanitize_exception_info(exc: Exception) -> Dict[str, Any]:
    """Extract and sanitize error information from an exception.

    Preserves exception type, HTTP status, and safe diagnostics.
    Strictly removes credentials, auth headers, Bearer tokens, and secrets.
    """
    if exc.args and isinstance(exc.args[0], dict):
        clean_dict = sanitize_trace_data(exc.args[0])
        msg = json.dumps(clean_dict)
    else:
        msg = str(exc)

    # Redact active env secrets and Bearer tokens via dialogue_trace utilities
    msg = sanitize_string_value(msg)

    # Redact common credential patterns in exception strings (e.g. api_key='...', password=...)
    cred_pattern = re.compile(
        r"(?i)(api[_-]?key|password|passwd|pwd|client_secret|secret_key|secret|auth[_-]?token|access[_-]?token|bearer[_-]?token)\s*([:=])\s*['\"]?[^\s,'\"}]+['\"]?"
    )
    msg = cred_pattern.sub(r"\1\2'[REDACTED]'", msg)

    status_code = getattr(exc, "status_code", None)
    if status_code is None and hasattr(exc, "code"):
        status_code = getattr(exc, "code")

    return {
        "error_type": type(exc).__name__,
        "message": msg,
        "module": type(exc).__module__,
        "status_code": status_code,
    }


class RecordingProvider:
    """Transparent proxy that records all provider interactions into an InteractionCassette."""

    def __init__(
        self,
        inner_provider: LLMProvider,
        cassette: Optional[InteractionCassette] = None,
        cassette_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.inner_provider = inner_provider
        self._base_cassette_id = cassette_id or f"cassette_{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d_%H%M%S_%f')}"
        initial_metadata = dict(metadata or {})
        initial_metadata.setdefault("attempt_index", 0)

        # CA-04: Record generation parameters in cassette metadata
        gen_params: Dict[str, Any] = {}
        if hasattr(self.inner_provider, "temperature") and getattr(self.inner_provider, "temperature") is not None:
            gen_params["temperature"] = getattr(self.inner_provider, "temperature")
        if hasattr(self.inner_provider, "max_output_tokens") and getattr(self.inner_provider, "max_output_tokens") is not None:
            gen_params["max_output_tokens"] = getattr(self.inner_provider, "max_output_tokens")
        eff_reasoning = getattr(self.inner_provider, "effective_reasoning_effort", None)
        if eff_reasoning is not None:
            gen_params["reasoning_effort"] = eff_reasoning
        if gen_params:
            initial_metadata.setdefault("generation_parameters", gen_params)
            for gk, gv in gen_params.items():
                initial_metadata.setdefault(gk, gv)

        self.cassette = cassette or InteractionCassette(
            cassette_id=self._base_cassette_id,
            metadata=initial_metadata,
        )
        self._cassettes_by_attempt: Dict[int, InteractionCassette] = {
            self.cassette.metadata.get("attempt_index", 0): self.cassette
        }
        self._cassettes_by_key: Dict[Tuple[str, int], InteractionCassette] = {
            (self.cassette.metadata.get("condition_id", ""), self.cassette.metadata.get("attempt_index", 0)): self.cassette
        }
        self._lock = threading.Lock()
        self._current_context: Dict[str, Any] = dict(self.cassette.metadata)

    @property
    def retry_after_seconds(self) -> Optional[float]:
        return getattr(self.inner_provider, "retry_after_seconds", None)

    @property
    def rate_limit_reset_tokens(self) -> Optional[float]:
        return getattr(self.inner_provider, "rate_limit_reset_tokens", None)

    @property
    def last_response_headers(self) -> Dict[str, str]:
        return getattr(self.inner_provider, "last_response_headers", {})

    @property
    def sdk_version(self) -> Optional[str]:
        return getattr(self.inner_provider, "sdk_version", None)

    @property
    def is_execution_lock_enabled(self) -> bool:
        return bool(getattr(self.inner_provider, "is_execution_lock_enabled", False))

    @property
    def effective_reasoning_effort(self) -> Optional[str]:
        return getattr(self.inner_provider, "effective_reasoning_effort", None)

    @property
    def model(self) -> Optional[str]:
        return getattr(self.inner_provider, "model", None)

    def set_context(
        self,
        task_id: Optional[str] = None,
        condition_id: Optional[str] = None,
        seed: Optional[int] = None,
        repetition: Optional[int] = None,
        attempt_index: Optional[int] = None,
        **kwargs: Any,
    ) -> None:
        """Update active contextual metadata tagged on subsequent recorded interactions.

        Supports multi-attempt retry tracking without cassette overwrite. When a new
        attempt_index is supplied, finalizes the prior attempt cassette and creates
        or restores a dedicated cassette for the new attempt.
        """
        with self._lock:
            att = attempt_index if attempt_index is not None else self._current_context.get("attempt_index", 0)
            current_att = self.cassette.metadata.get("attempt_index", 0)
            cond = condition_id if condition_id is not None else self._current_context.get("condition_id", "")
            current_cond = self.cassette.metadata.get("condition_id", "")

            # If attempt_index or condition_id changed (and previous cassette has context/interactions)
            key_changed = (
                (attempt_index is not None and attempt_index != current_att) or
                (condition_id is not None and current_cond and condition_id != current_cond)
            )

            if key_changed:
                if not self.cassette.cassette_hash:
                    self.cassette.finalize()
                self._cassettes_by_attempt[current_att] = self.cassette
                self._cassettes_by_key[(current_cond, current_att)] = self.cassette

                key = (cond, att)
                if key in self._cassettes_by_key:
                    self.cassette = self._cassettes_by_key[key]
                elif att in self._cassettes_by_attempt and not condition_id:
                    self.cassette = self._cassettes_by_attempt[att]
                else:
                    cond_part = f"_{cond}" if cond else ""
                    new_cid = f"{self._base_cassette_id}{cond_part}_attempt_{att}"
                    new_meta = dict(self._current_context)
                    if cond:
                        new_meta["condition_id"] = cond
                    new_meta["attempt_index"] = att
                    self.cassette = InteractionCassette(
                        cassette_id=new_cid,
                        metadata=new_meta,
                    )
                    self._cassettes_by_attempt[att] = self.cassette
                    self._cassettes_by_key[key] = self.cassette

            if task_id is not None:
                self._current_context["task_id"] = task_id
                self.cassette.metadata["task_id"] = task_id
            if condition_id is not None:
                self._current_context["condition_id"] = condition_id
                self.cassette.metadata["condition_id"] = condition_id
            if seed is not None:
                self._current_context["seed"] = seed
                self.cassette.metadata["seed"] = seed
            if repetition is not None:
                self._current_context["repetition"] = repetition
                self.cassette.metadata["repetition"] = repetition
            if attempt_index is not None:
                self._current_context["attempt_index"] = attempt_index
                self.cassette.metadata["attempt_index"] = attempt_index
            else:
                self._current_context.setdefault("attempt_index", 0)
                self.cassette.metadata.setdefault("attempt_index", 0)

            for k, v in kwargs.items():
                self._current_context[k] = v
                self.cassette.metadata[k] = v

    def complete(
        self,
        messages: List[LLMMessage],
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[Union[str, Dict[str, Any]]] = None,
        response_format: Optional[Dict[str, Any]] = None,
        reasoning_effort: str = "low",
        max_output_tokens: Optional[int] = None,
        parallel_tool_calls: Optional[bool] = None,
        **kwargs: Any,
    ) -> LLMCompletionResult:
        """Forward completion request to inner provider, recording request and response."""
        model_name = getattr(self.inner_provider, "model", None) or kwargs.get("model")

        canonical_req = canonicalize_request_data(
            messages=messages,
            tools=tools,
            tool_choice=tool_choice,
            response_format=response_format,
            reasoning_effort=reasoning_effort,
            max_output_tokens=max_output_tokens,
            model=model_name,
            parallel_tool_calls=parallel_tool_calls,
            **kwargs,
        )
        fingerprint = compute_request_fingerprint(
            messages=messages,
            tools=tools,
            tool_choice=tool_choice,
            response_format=response_format,
            reasoning_effort=reasoning_effort,
            max_output_tokens=max_output_tokens,
            model=model_name,
            parallel_tool_calls=parallel_tool_calls,
            **kwargs,
        )

        start_time = time.perf_counter()
        timestamp_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
        try:
            result = self.inner_provider.complete(
                messages=messages,
                tools=tools,
                tool_choice=tool_choice,
                response_format=response_format,
                reasoning_effort=reasoning_effort,
                max_output_tokens=max_output_tokens,
                parallel_tool_calls=parallel_tool_calls,
                **kwargs,
            )
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0

            with self._lock:
                seq_idx = len(self.cassette.interactions)
                response_dict = completion_result_to_response_dict(result)
                interaction = RecordedInteraction(
                    sequence_index=seq_idx,
                    request_fingerprint=fingerprint,
                    canonical_request=canonical_req,
                    response=response_dict,
                    error=None,
                    latency_ms=elapsed_ms,
                    timestamp_utc=timestamp_utc,
                    metadata=dict(self._current_context),
                )
                self.cassette.add_interaction(interaction)

            return result

        except Exception as exc:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            with self._lock:
                seq_idx = len(self.cassette.interactions)
                error_dict = sanitize_exception_info(exc)
                interaction = RecordedInteraction(
                    sequence_index=seq_idx,
                    request_fingerprint=fingerprint,
                    canonical_request=canonical_req,
                    response=None,
                    error=error_dict,
                    latency_ms=elapsed_ms,
                    timestamp_utc=timestamp_utc,
                    metadata=dict(self._current_context),
                )
                self.cassette.add_interaction(interaction)

            raise exc

    def get_cassette(
        self,
        attempt_index: Optional[int] = None,
        condition_id: Optional[str] = None,
    ) -> InteractionCassette:
        """Return the finalized cassette for the active or specified context."""
        with self._lock:
            if condition_id is not None and attempt_index is not None:
                key = (condition_id, attempt_index)
                if key in self._cassettes_by_key:
                    cass = self._cassettes_by_key[key]
                    cass.finalize()
                    return cass
            elif condition_id is not None:
                for (c, _), cass in self._cassettes_by_key.items():
                    if c == condition_id:
                        cass.finalize()
                        return cass
            if attempt_index is not None and attempt_index in self._cassettes_by_attempt:
                cass = self._cassettes_by_attempt[attempt_index]
                cass.finalize()
                return cass
            self.cassette.finalize()
            return self.cassette

    def get_all_cassettes(self) -> List[InteractionCassette]:
        """Return all finalized cassettes across all recorded attempts and conditions."""
        with self._lock:
            self.cassette.finalize()
            seen = {}
            for c in self._cassettes_by_attempt.values():
                c.finalize()
                seen[c.cassette_id] = c
            for c in self._cassettes_by_key.values():
                c.finalize()
                seen[c.cassette_id] = c
            seen[self.cassette.cassette_id] = self.cassette
            return list(seen.values())

    def save_cassette(
        self,
        path: Union[str, Path],
        attempt_index: Optional[int] = None,
        condition_id: Optional[str] = None,
    ) -> None:
        """Save finalized cassette to disk."""
        cassette = self.get_cassette(attempt_index=attempt_index, condition_id=condition_id)
        cassette.save(path)

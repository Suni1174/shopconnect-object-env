"""Deterministic cache replay provider implementing zero live network fallback.

Provides offline simulation for Conditions A, B, and C by replaying recorded
interaction cassettes with exact request fingerprint verification, sequence indexing,
error re-raising, and comprehensive diagnostics.
"""

from __future__ import annotations

import difflib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from shopconnect_env.agents.providers import (
    AuthenticationError,
    ConfigurationError,
    ConnectionError,
    LLMCompletionResult,
    LLMMessage,
    LLMProvider,
    MalformedResponseError,
    ProviderError,
    RateLimitError,
    TimeoutError,
)
from shopconnect_env.providers.cassette import (
    InteractionCassette,
    RecordedInteraction,
    response_dict_to_completion_result,
)
from shopconnect_env.providers.fingerprint import (
    canonicalize_request_data,
    compute_request_fingerprint,
)


class ReplayError(ProviderError):
    """Base exception for all replay-related failures."""
    pass


class ReplayFingerprintMismatchError(ReplayError):
    """Raised when an incoming request's fingerprint differs from the recorded interaction."""
    pass


class CassetteExhaustionError(ReplayError):
    """Raised when a request is made after all recorded interactions in a cassette have been replayed."""
    pass


class CassetteNotFoundError(ReplayError):
    """Raised when no recorded cassette is found for the active trial or context."""
    pass


ERROR_TYPE_MAP: Dict[str, type] = {
    "ProviderError": ProviderError,
    "ConfigurationError": ConfigurationError,
    "AuthenticationError": AuthenticationError,
    "RateLimitError": RateLimitError,
    "TimeoutError": TimeoutError,
    "ConnectionError": ConnectionError,
    "MalformedResponseError": MalformedResponseError,
    "ValueError": ValueError,
    "RuntimeError": RuntimeError,
    "TimeoutException": TimeoutError,
    "ConnectionException": ConnectionError,
}


def _reconstruct_error(error_data: Dict[str, Any]) -> Exception:
    """Reconstruct an Exception from serialized error dictionary."""
    err_type_name = str(error_data.get("error_type", "ProviderError"))
    msg = str(error_data.get("message", "Replayed provider error"))
    err_cls = ERROR_TYPE_MAP.get(err_type_name, ProviderError)
    err = err_cls(msg)
    if "status_code" in error_data and error_data["status_code"] is not None:
        setattr(err, "status_code", error_data["status_code"])
    return err


class CacheReplayProvider:
    """LLMProvider implementation that replays recorded interactions deterministically.

    Guarantees STRICTLY ZERO live network calls. All requests must match recorded
    fingerprints and sequence indices.
    """

    def __init__(
        self,
        cassette: Optional[InteractionCassette] = None,
        cassettes_dir: Optional[Union[str, Path]] = None,
        verify_integrity_on_load: bool = True,
    ) -> None:
        self._cassettes_by_key: Dict[Tuple[str, str, int, int, int], InteractionCassette] = {}
        self._cursors_by_key: Dict[Tuple[str, str, int, int, int], int] = {}
        self._single_cassette: Optional[InteractionCassette] = cassette
        self._verify_integrity_on_load = verify_integrity_on_load

        # Tracking state
        self._cursor: int = 0
        self._active_key: Optional[Tuple[str, str, int, int, int]] = None
        self._active_cassette: Optional[InteractionCassette] = cassette

        if cassette is not None:
            self.register_cassette(cassette)

        if cassettes_dir:
            self.load_directory(cassettes_dir)

    @property
    def sdk_version(self) -> Optional[str]:
        cassette = self._get_effective_cassette()
        if cassette and "sdk_version" in cassette.metadata:
            return str(cassette.metadata["sdk_version"])
        return "cache_replay_v1"

    @property
    def is_execution_lock_enabled(self) -> bool:
        return False

    @property
    def effective_reasoning_effort(self) -> Optional[str]:
        cassette = self._get_effective_cassette()
        if cassette and "effective_reasoning_effort" in cassette.metadata:
            return str(cassette.metadata["effective_reasoning_effort"])
        return "low"

    @property
    def model(self) -> Optional[str]:
        cassette = self._get_effective_cassette()
        if cassette and "model" in cassette.metadata:
            return str(cassette.metadata["model"])
        return None

    def _get_effective_cassette(self) -> Optional[InteractionCassette]:
        if self._active_cassette is not None:
            return self._active_cassette
        if self._active_key is None and self._single_cassette is not None:
            return self._single_cassette
        return None

    def register_cassette(
        self,
        cassette: InteractionCassette,
        task_id: Optional[str] = None,
        condition_id: Optional[str] = None,
        seed: Optional[int] = None,
        repetition: Optional[int] = None,
        attempt_index: Optional[int] = None,
    ) -> None:
        """Register a cassette under an explicit multi-trial key: (task_id, condition_id, seed, repetition, attempt_index)."""
        t_id = task_id or cassette.metadata.get("task_id", "")
        c_id = condition_id or cassette.metadata.get("condition_id", "")
        s = seed if seed is not None else cassette.metadata.get("seed", 0)
        r = repetition if repetition is not None else cassette.metadata.get("repetition", 0)
        att = attempt_index if attempt_index is not None else cassette.metadata.get("attempt_index", 0)

        key = (str(t_id), str(c_id), int(s), int(r), int(att))
        self._cassettes_by_key[key] = cassette
        if self._single_cassette is None:
            self._single_cassette = cassette

    def load_directory(self, path: Union[str, Path]) -> int:
        """Load and register all .json cassettes in a directory."""
        p = Path(path)
        if not p.exists() or not p.is_dir():
            return 0

        loaded_count = 0
        for f in p.glob("**/*.json"):
            try:
                cassette = InteractionCassette.load(f, verify=self._verify_integrity_on_load)
                self.register_cassette(cassette)
                loaded_count += 1
            except Exception:
                # Skip non-cassette JSON files gracefully
                continue
        return loaded_count

    def set_context(
        self,
        task_id: Optional[str] = None,
        condition_id: Optional[str] = None,
        seed: Optional[int] = None,
        repetition: Optional[int] = None,
        attempt_index: Optional[int] = None,
        cassette: Optional[InteractionCassette] = None,
        reset_cursor: bool = False,
        **kwargs: Any,
    ) -> None:
        """Set active trial context and restore/reset the sequence cursor."""
        if cassette is not None:
            self._active_cassette = cassette
            self._active_key = None
            self._cursor = 0
            return

        t_id = str(task_id or "")
        c_id = str(condition_id or "")
        s = int(seed if seed is not None else 0)
        r = int(repetition if repetition is not None else 0)
        att = int(attempt_index if attempt_index is not None else 0)
        key = (t_id, c_id, s, r, att)
        self._active_key = key

        if key in self._cassettes_by_key:
            self._active_cassette = self._cassettes_by_key[key]
        elif (attempt_index is None or attempt_index == 0) and (t_id, c_id, s, r, 0) in self._cassettes_by_key:
            self._active_cassette = self._cassettes_by_key[(t_id, c_id, s, r, 0)]
        elif not self._cassettes_by_key and self._single_cassette is not None:
            self._active_cassette = self._single_cassette
        else:
            self._active_cassette = None

        # Cursor isolation per attempt key
        if reset_cursor or key not in self._cursors_by_key:
            self._cursor = 0
            self._cursors_by_key[key] = 0
        else:
            self._cursor = self._cursors_by_key[key]

    def reset(self, all_cursors: bool = False) -> None:
        """Reset sequence cursor to 0."""
        self._cursor = 0
        if all_cursors:
            self._cursors_by_key.clear()
        elif self._active_key is not None:
            self._cursors_by_key[self._active_key] = 0

    @property
    def current_cursor(self) -> int:
        return self._cursor

    @property
    def active_cassette(self) -> Optional[InteractionCassette]:
        return self._get_effective_cassette()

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
        """Deterministically replay the next recorded interaction for this request.

        Strictly ZERO live network calls. Raises ReplayError subclasses on mismatch or exhaustion.
        """
        cassette = self._get_effective_cassette()
        if cassette is None:
            raise CassetteNotFoundError(
                f"No cassette available for replay (active context: {self._active_key}). "
                "Ensure cassette was loaded or registered before executing."
            )

        if self._cursor >= len(cassette.interactions):
            raise CassetteExhaustionError(
                f"Cassette '{cassette.cassette_id}' exhausted at sequence index {self._cursor}. "
                f"Total recorded interactions: {len(cassette.interactions)}. "
                "The agent attempted an additional completion request not present in the cassette."
            )

        recorded = cassette.interactions[self._cursor]
        model_name = getattr(self, "model", None) or kwargs.get("model")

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
        actual_fingerprint = compute_request_fingerprint(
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

        if actual_fingerprint != recorded.request_fingerprint:
            # Produce rich diagnostics highlighting request mismatch
            expected_json = json.dumps(recorded.canonical_request, sort_keys=True, indent=2)
            actual_json = json.dumps(canonical_req, sort_keys=True, indent=2)
            diff = "".join(
                difflib.unified_diff(
                    expected_json.splitlines(keepends=True),
                    actual_json.splitlines(keepends=True),
                    fromfile="recorded_request",
                    tofile="actual_request",
                )
            )
            raise ReplayFingerprintMismatchError(
                f"Request fingerprint mismatch in cassette '{cassette.cassette_id}' "
                f"at sequence index {self._cursor}.\n"
                f"Expected fingerprint: {recorded.request_fingerprint}\n"
                f"Actual fingerprint:   {actual_fingerprint}\n"
                f"Diff:\n{diff}"
            )

        # Advance cursor after fingerprint validation succeeds
        self._cursor += 1
        if self._active_key is not None:
            self._cursors_by_key[self._active_key] = self._cursor

        # Check if interaction was a recorded error
        if recorded.error is not None:
            raise _reconstruct_error(recorded.error)

        if recorded.response is None:
            raise ReplayError(
                f"Recorded interaction at sequence index {recorded.sequence_index} "
                "contains neither response nor error."
            )

        return response_dict_to_completion_result(recorded.response)

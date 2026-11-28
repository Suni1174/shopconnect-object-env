"""Deterministic caching, interaction recording, and replay provider subsystem."""

from shopconnect_env.providers.cassette import (
    InteractionCassette,
    RecordedInteraction,
    completion_result_to_response_dict,
    compute_cassette_hash,
    response_dict_to_completion_result,
)
from shopconnect_env.providers.cache_replay_provider import (
    CacheReplayProvider,
    CassetteExhaustionError,
    CassetteNotFoundError,
    ReplayError,
    ReplayFingerprintMismatchError,
)
from shopconnect_env.providers.fingerprint import (
    canonicalize_message,
    canonicalize_request_data,
    canonicalize_tools,
    compute_request_fingerprint,
)
from shopconnect_env.providers.recording_provider import RecordingProvider

__all__ = [
    "canonicalize_message",
    "canonicalize_tools",
    "canonicalize_request_data",
    "compute_request_fingerprint",
    "RecordedInteraction",
    "InteractionCassette",
    "compute_cassette_hash",
    "completion_result_to_response_dict",
    "response_dict_to_completion_result",
    "RecordingProvider",
    "CacheReplayProvider",
    "ReplayError",
    "ReplayFingerprintMismatchError",
    "CassetteExhaustionError",
    "CassetteNotFoundError",
]

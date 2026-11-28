"""Formal Protocol Versioning and Consistency Enforcement for ShopConnect Benchmark.

Defines the typed ProtocolVersion enum and validation mechanisms across:
- Protocol V1: Single-turn monolithic generation baseline.
- Protocol V2: Decoupled metrics, strict schema validation, and broker interception.
- Protocol V3: Confirmatory benchmark specification; atomic single-tool turns.
- Protocol V3.1: Parallel read-only batching amendment for Conditions B and C.

Default behavior: Protocol V3.
Any caller omitting the protocol version retains Protocol V3 semantics.
Unsupported or invalid protocol versions fail immediately without silent fallback.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, Optional


class InconsistentProtocolVersionError(ValueError):
    """Raised when runtime components disagree on the active ProtocolVersion."""
    pass


class ProtocolVersion(str, Enum):
    """Canonical enumeration of ShopConnect experimental protocol versions."""

    V1 = "v1"
    V2 = "v2"
    V3 = "v3"
    V3_1 = "v3.1"

    @classmethod
    def coerce(cls, val: Any) -> "ProtocolVersion":
        """Coerce an input into a valid ProtocolVersion enum.

        Rules:
        - If None, defaults to ProtocolVersion.V3.
        - If already a ProtocolVersion, returns it.
        - If a string, normalizes and maps to the appropriate enum member.
        - If invalid or unsupported, raises ValueError immediately (no silent fallback).
        """
        if val is None:
            return cls.V3

        if isinstance(val, cls):
            return val

        if isinstance(val, str):
            clean = val.strip().lower()
            if clean in ("v3", "3", "3.0", "v3.0"):
                return cls.V3
            if clean in ("v3.1", "v3_1", "3.1"):
                return cls.V3_1
            if clean in ("v2", "2"):
                return cls.V2
            if clean in ("v1", "1"):
                return cls.V1
            try:
                return cls(clean)
            except ValueError:
                pass

        supported = [v.value for v in cls]
        raise ValueError(
            f"Unsupported or invalid protocol version: {val!r}. "
            f"Must be one of {supported}."
        )

    @property
    def supports_parallel_reads(self) -> bool:
        """Whether this protocol version permits parallel read-only tool queries."""
        return self == ProtocolVersion.V3_1

    @property
    def is_v3(self) -> bool:
        """Whether this protocol version is canonical Protocol V3."""
        return self == ProtocolVersion.V3

    @property
    def is_v3_1(self) -> bool:
        """Whether this protocol version is Protocol V3.1 amendment."""
        return self == ProtocolVersion.V3_1


def validate_protocol_versions(
    expected_version: ProtocolVersion,
    **components: Any,
) -> None:
    """Validate that all provided runtime components share the expected ProtocolVersion.

    Args:
        expected_version: The authoritative ProtocolVersion governing the trial.
        **components: Named keyword arguments mapping component names to objects.

    Raises:
        InconsistentProtocolVersionError: If any component possesses a differing
            `protocol_version` attribute.
    """
    coerced_expected = ProtocolVersion.coerce(expected_version)

    for name, comp in components.items():
        if comp is None:
            continue

        comp_ver = getattr(comp, "protocol_version", None)
        if comp_ver is not None:
            try:
                coerced_comp_ver = ProtocolVersion.coerce(comp_ver)
            except ValueError as exc:
                raise InconsistentProtocolVersionError(
                    f"Component {name!r} has invalid protocol version {comp_ver!r}: {exc}"
                ) from exc

            if coerced_comp_ver != coerced_expected:
                raise InconsistentProtocolVersionError(
                    f"Protocol version mismatch: authoritative version is {coerced_expected.value!r}, "
                    f"but component {name!r} has protocol_version={coerced_comp_ver.value!r}."
                )

"""ShopConnect Object-Centric Intelligence Environment.

A research environment for evaluating persistent Python domain objects
against LLM-based state manipulation paradigms.
"""

__version__ = "0.1.0"

from shopconnect_env.protocol import (
    InconsistentProtocolVersionError,
    ProtocolVersion,
    validate_protocol_versions,
)

__all__ = [
    "ProtocolVersion",
    "InconsistentProtocolVersionError",
    "validate_protocol_versions",
]

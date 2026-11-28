"""Agent interfaces, response containers, providers, and mock implementations.

Exports BaseAgent, AgentResponse, ObjectInspector, MockAgent, LLMProvider,
MockLLMProvider, OpenAIProvider, and associated exceptions/contracts.
"""

from shopconnect_env.agents.base import (
    AgentResponse,
    BaseAgent,
    FlatQueryAccessor,
    ObjectInspector,
)
from shopconnect_env.agents.condition_a_agent import ConditionAAgent
from shopconnect_env.agents.condition_b_agent import ConditionBAgent
from shopconnect_env.agents.condition_c_agent import ConditionCAgent
from shopconnect_env.agents.interaction_budget import (
    InteractionBudget,
    TelemetryCounters,
)
from shopconnect_env.agents.mock_agent import MockAgent
from shopconnect_env.agents.providers import (
    AuthenticationError,
    ConfigurationError,
    ConnectionError,
    GeminiProvider,
    GroqProvider,
    LLMCompletionResult,
    LLMMessage,
    LLMProvider,
    LLMUsage,
    MalformedResponseError,
    ModelToolCallValidationError,
    MockLLMProvider,
    OllamaProvider,
    OpenAIProvider,
    OpenRouterProvider,
    ProviderError,
    RateLimitError,
    StructuralQuotaExceededError,
    TimeoutError,
    aggregate_usages,
    convert_to_chat_completions_messages,
    convert_to_chat_completions_tools,
    convert_to_gemini_tools,
    convert_to_responses_api_tools,
    parse_chat_completions_response,
    sanitize_gemini_schema,
    usage_to_dict,
)

__all__ = [
    "AgentResponse",
    "AuthenticationError",
    "BaseAgent",
    "ConditionAAgent",
    "ConditionBAgent",
    "ConditionCAgent",
    "ConfigurationError",
    "ConnectionError",
    "FlatQueryAccessor",
    "GeminiProvider",
    "GroqProvider",
    "InteractionBudget",
    "LLMCompletionResult",
    "LLMMessage",
    "LLMProvider",
    "LLMUsage",
    "MalformedResponseError",
    "MockAgent",
    "MockLLMProvider",
    "ModelToolCallValidationError",
    "ObjectInspector",
    "OllamaProvider",
    "OpenAIProvider",
    "OpenRouterProvider",
    "ProviderError",
    "RateLimitError",
    "StructuralQuotaExceededError",
    "TelemetryCounters",
    "TimeoutError",
    "aggregate_usages",
    "convert_to_chat_completions_messages",
    "convert_to_chat_completions_tools",
    "convert_to_gemini_tools",
    "convert_to_responses_api_tools",
    "parse_chat_completions_response",
    "sanitize_gemini_schema",
    "usage_to_dict",
]

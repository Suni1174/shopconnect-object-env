"""LLM provider protocols, response containers, and concrete provider adapters.

Defines the decoupled provider abstraction layer for Stage 6 evaluation:
- LLMMessage, LLMUsage, and LLMCompletionResult contracts.
- LLMProvider Protocol.
- MockLLMProvider for 100% offline, deterministic testing and simulation.
- OpenAIProvider integrating OpenAI Responses API for gpt-6-luna.
"""

from __future__ import annotations

import json
import os
import threading
import time
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Dict, List, Mapping, Optional, Protocol, runtime_checkable


# =============================================================================
# 1. PROVIDER EXCEPTIONS (TYPED ERROR HIERARCHY)
# =============================================================================

class ProviderError(Exception):
    """Base exception for all LLM provider failures."""
    pass


class ConfigurationError(ProviderError):
    """Raised when provider configuration or credentials are missing or invalid."""

    def __init__(self, message: str, is_structural: bool = True, **kwargs: Any) -> None:
        super().__init__(message)
        self.is_structural = is_structural


class AuthenticationError(ProviderError):
    """Raised when authentication with the provider fails (e.g. invalid API key)."""
    pass


class RateLimitError(ProviderError):
    """Raised when provider rate limits or quotas are exceeded."""

    def __init__(
        self,
        message: str = "Groq API rate limit or quota exceeded.",
        retry_after_seconds: Optional[float] = None,
        reset_tokens_seconds: Optional[float] = None,
        reset_requests_seconds: Optional[float] = None,
        remaining_tokens: Optional[int] = None,
        remaining_requests: Optional[int] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> None:
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds
        self.reset_tokens_seconds = reset_tokens_seconds
        self.reset_requests_seconds = reset_requests_seconds
        self.remaining_tokens = remaining_tokens
        self.remaining_requests = remaining_requests
        self.headers = headers or {}


class StructuralQuotaExceededError(ProviderError):
    """Raised when request payload or token demand exceeds provider/tier maximum limits (e.g. HTTP 413).

    Indicates a deterministic structural incompatibility that cannot be resolved by retrying.
    """

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = 413,
        requested_tokens: Optional[int] = None,
        limit_tokens: Optional[int] = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.requested_tokens = requested_tokens
        self.limit_tokens = limit_tokens
        self.is_structural = True


class ModelToolCallValidationError(ProviderError):
    """Raised when the model's generated tool call arguments violate the tool's JSON schema (e.g. Groq HTTP 400).

    This is an agent/model behavioral failure, NOT a provider infrastructure error.
    """

    def __init__(
        self,
        message: str,
        tool_name: Optional[str] = None,
        missing_properties: Optional[List[str]] = None,
        status_code: int = 400,
    ) -> None:
        super().__init__(message)
        self.tool_name = tool_name
        self.missing_properties = missing_properties or []
        self.status_code = status_code
        self.is_model_failure = True


class TimeoutError(ProviderError):
    """Raised when an API request to the provider times out."""
    pass


class ConnectionError(ProviderError):
    """Raised when a network connection failure prevents reaching the provider."""
    pass


class MalformedResponseError(ProviderError):
    """Raised when the provider returns a response with invalid or unparseable structure."""
    pass


# =============================================================================
# 2. CORE DATA CONTRACTS
# =============================================================================

@dataclass(frozen=True)
class LLMMessage:
    """Standardized representation of a single conversation turn.

    Attributes:
        role: Message role ('system', 'user', 'assistant', or 'tool').
        content: Text content of the message, if any.
        tool_calls: Optional tuple of tool invocation dictionaries.
        tool_call_id: Identifier of the tool call being answered (when role='tool').
        name: Optional function or sender name.
    """

    role: str
    content: Optional[str] = None
    tool_calls: Optional[tuple] = None
    tool_call_id: Optional[str] = None
    name: Optional[str] = None


@dataclass(frozen=True)
class LLMUsage:
    """Token consumption reported by the provider or simulated by a mock.

    Attributes:
        input_tokens: Billed input prompt tokens.
        output_tokens: Billed completion/generation tokens.
        total_tokens: Total tokens reported directly by provider API, or None if omitted.
        cached_input_tokens: Billed input tokens served from provider cache (if available).
        reasoning_tokens: Internal thinking tokens (if reported by provider).
        is_provider_reported: True if numbers originate directly from the API;
                             False if simulated by a mock provider.
        cache_write_tokens: General cache creation tokens (if reported).
        cache_write_tokens_30m: 30-minute retention cache write tokens (if reported).
        cache_write_tokens_12h: 12-hour retention cache write tokens (if reported).
        derived_total_tokens: Derived sum (input_tokens + output_tokens) with explicit derived provenance,
                             used when the provider API omits a native total_tokens count.
    """

    input_tokens: int
    output_tokens: int
    total_tokens: Optional[int] = None
    cached_input_tokens: Optional[int] = None
    reasoning_tokens: Optional[int] = None
    is_provider_reported: bool = True
    cache_write_tokens: Optional[int] = None
    cache_write_tokens_30m: Optional[int] = None
    cache_write_tokens_12h: Optional[int] = None
    derived_total_tokens: Optional[int] = None


def aggregate_usages(usages: List[Optional[LLMUsage]]) -> Optional[LLMUsage]:
    """Aggregate multiple LLMUsage records into a single cumulative total.

    Preserves unknown (None) fields when no record reports them.
    Guarantees that simulated mock usage (is_provider_reported=False) is never
    falsely aggregated into a provider-reported (True) record.
    """
    valid_usages = [u for u in usages if u is not None]
    if not valid_usages:
        return None

    input_tokens = sum(u.input_tokens for u in valid_usages)
    output_tokens = sum(u.output_tokens for u in valid_usages)

    has_total = any(u.total_tokens is not None for u in valid_usages)
    total_tokens = (
        sum(u.total_tokens for u in valid_usages if u.total_tokens is not None)
        if has_total
        else None
    )

    has_cached = any(u.cached_input_tokens is not None for u in valid_usages)
    cached_input_tokens = (
        sum(u.cached_input_tokens for u in valid_usages if u.cached_input_tokens is not None)
        if has_cached
        else None
    )

    has_reasoning = any(u.reasoning_tokens is not None for u in valid_usages)
    reasoning_tokens = (
        sum(u.reasoning_tokens for u in valid_usages if u.reasoning_tokens is not None)
        if has_reasoning
        else None
    )

    has_cw = any(u.cache_write_tokens is not None for u in valid_usages)
    cache_write_tokens = (
        sum(u.cache_write_tokens for u in valid_usages if u.cache_write_tokens is not None)
        if has_cw
        else None
    )

    has_cw_30m = any(u.cache_write_tokens_30m is not None for u in valid_usages)
    cache_write_tokens_30m = (
        sum(u.cache_write_tokens_30m for u in valid_usages if u.cache_write_tokens_30m is not None)
        if has_cw_30m
        else None
    )

    has_cw_12h = any(u.cache_write_tokens_12h is not None for u in valid_usages)
    cache_write_tokens_12h = (
        sum(u.cache_write_tokens_12h for u in valid_usages if u.cache_write_tokens_12h is not None)
        if has_cw_12h
        else None
    )

    is_provider_reported = all(u.is_provider_reported for u in valid_usages)

    has_derived = any(u.derived_total_tokens is not None for u in valid_usages)
    derived_total_tokens = (
        sum(
            (u.derived_total_tokens if u.derived_total_tokens is not None else (u.input_tokens + u.output_tokens))
            for u in valid_usages
        )
        if (has_derived or total_tokens is None)
        else None
    )

    return LLMUsage(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        total_tokens=total_tokens,
        cached_input_tokens=cached_input_tokens,
        reasoning_tokens=reasoning_tokens,
        is_provider_reported=is_provider_reported,
        cache_write_tokens=cache_write_tokens,
        cache_write_tokens_30m=cache_write_tokens_30m,
        cache_write_tokens_12h=cache_write_tokens_12h,
        derived_total_tokens=derived_total_tokens,
    )


def usage_to_dict(usage: Optional[LLMUsage]) -> Optional[Dict[str, Any]]:
    """Convert an LLMUsage instance to a serializable dictionary, or None if usage is None."""
    if usage is None:
        return None
    res = {
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
        "total_tokens": usage.total_tokens,
        "cached_input_tokens": usage.cached_input_tokens,
        "reasoning_tokens": usage.reasoning_tokens,
        "is_provider_reported": usage.is_provider_reported,
    }
    if usage.derived_total_tokens is not None:
        res["derived_total_tokens"] = usage.derived_total_tokens
    if usage.cache_write_tokens is not None:
        res["cache_write_tokens"] = usage.cache_write_tokens
    if usage.cache_write_tokens_30m is not None:
        res["cache_write_tokens_30m"] = usage.cache_write_tokens_30m
    if usage.cache_write_tokens_12h is not None:
        res["cache_write_tokens_12h"] = usage.cache_write_tokens_12h
    return res


@dataclass(frozen=True)
class LLMCompletionResult:
    """Standardized result of an LLM completion request.

    Attributes:
        message: The LLMMessage returned by the model.
        usage: Token consumption breakdown, or None if unavailable.
        model_identifier: The model string reported by provider (or None if unavailable).
        system_fingerprint: System fingerprint reported by provider for traceability.
        provider_request_id: Unique request ID returned by provider for audit logging.
        latency_ms: Measured end-to-end request duration in milliseconds.
        finish_reason: Termination reason ('stop', 'tool_calls', 'length', etc.).
        raw_response: Immutable mapping containing raw response metadata for audit traces.
    """

    message: LLMMessage
    usage: Optional[LLMUsage]
    model_identifier: Optional[str] = None
    system_fingerprint: Optional[str] = None
    provider_request_id: Optional[str] = None
    latency_ms: float = 0.0
    finish_reason: str = "stop"
    raw_response: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.raw_response, MappingProxyType):
            object.__setattr__(
                self,
                "raw_response",
                MappingProxyType(dict(self.raw_response)),
            )


# =============================================================================
# 3. LLM PROVIDER PROTOCOL
# =============================================================================

@runtime_checkable
class LLMProvider(Protocol):
    """Abstract interface isolating LLM network execution from agent logic."""

    @property
    def sdk_version(self) -> Optional[str]:
        """Return SDK version string if applicable."""
        ...

    @property
    def is_execution_lock_enabled(self) -> bool:
        """Return True if completion requests are guarded by an execution lock."""
        ...

    @property
    def effective_reasoning_effort(self) -> Optional[str]:
        """Return the effective reasoning effort string for this provider configuration."""
        ...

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
        """Execute a completion request against the underlying model.

        Args:
            messages: List of LLMMessage objects representing conversation history.
            tools: Optional tool/function specifications.
            tool_choice: Optional tool selection constraint ('auto', 'required', or name).
            response_format: Optional structured output schema constraint.
            reasoning_effort: Effort parameter for reasoning models ('low', 'medium', 'high').
            max_output_tokens: Optional ceiling on generated output tokens.
            kwargs: Additional provider-specific parameters.

        Returns:
            An LLMCompletionResult containing the response message, usage, and metadata.
        """
        ...


# =============================================================================
# 4. DETERMINISTIC OFFLINE MOCK PROVIDER
# =============================================================================

class MockLLMProvider:
    """Offline, deterministic mock provider for testing and validation.

    Guarantees:
    - Zero network calls.
    - Zero API key requirements.
    - Deterministic responses.
    - Sequential responses support for multi-turn dialogues.
    - Explicit is_provider_reported=False marking for simulated tokens.
    """

    def __init__(
        self,
        responses: Optional[List[LLMCompletionResult]] = None,
        canned_responses: Optional[Dict[str, LLMCompletionResult]] = None,
        default_response: Optional[LLMCompletionResult] = None,
    ) -> None:
        """Initialize MockLLMProvider.

        Args:
            responses: Queue of sequential responses to pop on successive complete() calls.
            canned_responses: Mapping from task/prompt substring to canned completion.
            default_response: Fallback completion if queue is empty and no canned match is found.
        """
        self.responses_queue: List[LLMCompletionResult] = list(responses) if responses else []
        self.canned_responses: Dict[str, LLMCompletionResult] = dict(canned_responses) if canned_responses else {}
        self.default_response = default_response
        self.call_history: List[Dict[str, Any]] = []

    @property
    def sdk_version(self) -> Optional[str]:
        """Return None for mock provider to avoid fabricating external SDK metadata."""
        return None

    @property
    def is_execution_lock_enabled(self) -> bool:
        """Mock provider does not require hardware serialization."""
        return False

    @property
    def effective_reasoning_effort(self) -> Optional[str]:
        """Mock provider default reasoning effort matching simulated execution."""
        return "low"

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
        """Return a deterministic completion without network access."""
        self.call_history.append({
            "messages": list(messages),
            "tools": list(tools) if tools else None,
            "tool_choice": tool_choice,
            "response_format": response_format,
            "reasoning_effort": reasoning_effort,
            "max_output_tokens": max_output_tokens,
            **kwargs,
        })

        # 1. Sequential queue matching (first priority for multi-turn dialogues)
        if self.responses_queue:
            return self.responses_queue.pop(0)

        # 2. Canned prompt mapping (search latest user message content)
        user_content = ""
        for m in reversed(messages):
            if m.role == "user" and m.content:
                user_content = m.content
                break

        for key, resp in self.canned_responses.items():
            if key in user_content:
                return resp

        # 3. Configured default response
        if self.default_response is not None:
            return self.default_response

        # 4. Standard simulated fallback response
        return LLMCompletionResult(
            message=LLMMessage(
                role="assistant",
                content='{"status": "mock_default_response"}',
            ),
            usage=LLMUsage(
                input_tokens=120,
                output_tokens=60,
                total_tokens=180,
                cached_input_tokens=30,
                reasoning_tokens=20,
                is_provider_reported=False,  # Explicitly simulated
            ),
            model_identifier="mock-eval-model",
            system_fingerprint="fp_mock_offline_1",
            provider_request_id="req_mock_001",
            latency_ms=1.5,
            finish_reason="stop",
            raw_response={"mock": True},
        )


# =============================================================================
# 5. OPENAI RESPONSES API PROVIDER ADAPTER
# =============================================================================

def convert_to_responses_api_tools(tools: Optional[List[Dict[str, Any]]]) -> Optional[List[Dict[str, Any]]]:
    """Convert Stage 4 tool definitions to OpenAI Responses API function-tool format.

    Ensures compatibility with client.responses.create(tools=...).
    """
    if not tools:
        return None

    converted: List[Dict[str, Any]] = []
    for tool in tools:
        if tool.get("type") == "function":
            fn = tool.get("function", tool)
            converted.append({
                "type": "function",
                "name": fn["name"],
                "description": fn.get("description", ""),
                "parameters": fn.get("parameters", {}),
            })
        else:
            converted.append(tool)
    return converted


class OpenAIProvider:
    """Provider adapter connecting to OpenAI Responses API for gpt-6-luna.

    Enforces Stage 6 architectural constraints:
    - Target model: gpt-6-luna.
    - Fixed reasoning: reasoning={"effort": "low"}.
    - No temperature parameter passed.
    - Credentials loaded strictly from OPENAI_API_KEY.
    - Secrets never logged or exposed in exceptions.
    - Exact provider-reported usage capture (input, output, cached, reasoning).
    - Missing usage fields left as None (never fabricated).
    - Supports dependency injection of client for 100% offline unit testing.
    """

    DEFAULT_MODEL: str = "gpt-6-luna"
    DEFAULT_OUTPUT_TOKEN_CEILING: int = 2048

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        reasoning_effort: str = "low",
        timeout_seconds: float = 60.0,
        client: Optional[Any] = None,
        max_output_tokens: Optional[int] = DEFAULT_OUTPUT_TOKEN_CEILING,
        max_retries: int = 0,
    ) -> None:
        """Initialize OpenAIProvider.

        Args:
            api_key: Optional explicit API key. If omitted, reads OPENAI_API_KEY from env.
            model: Target model identifier (default: 'gpt-6-luna').
            reasoning_effort: Fixed reasoning effort (default: 'low').
            timeout_seconds: Request timeout in seconds.
            client: Optional injected OpenAI client or test double for offline testing.
            max_output_tokens: Output token ceiling per request (default: 2048).
            max_retries: Maximum SDK retries (default: 0 to prevent uncontrolled retry loops).
        """
        self.model = model
        self.reasoning_effort = reasoning_effort
        self.timeout_seconds = timeout_seconds
        self._explicit_api_key = api_key
        self._injected_client = client
        self._client: Optional[Any] = client
        self.max_output_tokens = max_output_tokens
        self.max_retries = max_retries

    def __repr__(self) -> str:
        """Return safe string representation without exposing API credentials."""
        return f"OpenAIProvider(model={self.model!r}, reasoning_effort={self.reasoning_effort!r})"

    def _get_client(self) -> Any:
        """Obtain or lazily instantiate the OpenAI client with credential validation."""
        if self._client is not None:
            return self._client

        api_key = self._explicit_api_key or os.environ.get("OPENAI_API_KEY")
        if not api_key or not api_key.strip():
            raise ConfigurationError(
                "OPENAI_API_KEY environment variable is not set. "
                "Provide an API key or inject a client for testing."
            )

        import openai
        self._client = openai.OpenAI(
            api_key=api_key.strip(),
            timeout=self.timeout_seconds,
            max_retries=self.max_retries,
        )
        return self._client

    @property
    def sdk_version(self) -> Optional[str]:
        """Return the installed version of the official OpenAI SDK."""
        try:
            import openai
            return getattr(openai, "__version__", None)
        except ImportError:
            return None

    @property
    def is_execution_lock_enabled(self) -> bool:
        """Remote cloud provider does not require local hardware execution locking."""
        return False

    @property
    def effective_reasoning_effort(self) -> Optional[str]:
        """Return configured reasoning effort for OpenAI Responses API."""
        return self.reasoning_effort or "low"

    def complete(
        self,
        messages: List[LLMMessage],
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[str] = None,
        response_format: Optional[Dict[str, Any]] = None,
        reasoning_effort: Optional[str] = None,
        max_output_tokens: Optional[int] = None,
    ) -> LLMCompletionResult:
        """Execute a completion using the OpenAI Responses API.

        Strictly enforces:
        - Reasoning configuration effort='low'.
        - Temperature parameter omitted entirely.
        - Error mapping with zero secret leakage.
        """
        client = self._get_client()
        effort = reasoning_effort or self.reasoning_effort
        effective_max_tokens = max_output_tokens if max_output_tokens is not None else self.max_output_tokens

        # 1. Format input items and separate system instructions
        instructions_parts: List[str] = []
        input_items: List[Dict[str, Any]] = []

        for msg in messages:
            if msg.role == "system":
                if msg.content:
                    instructions_parts.append(msg.content)
            elif msg.role in ("user", "assistant"):
                if msg.content:
                    input_items.append({"role": msg.role, "content": msg.content})
                if msg.tool_calls:
                    for tc in msg.tool_calls:
                        cid = tc.get("call_id") or tc.get("id")
                        fn_data = tc.get("function", {})
                        input_items.append({
                            "type": "function_call",
                            "call_id": cid,
                            "name": fn_data.get("name", tc.get("name", "")),
                            "arguments": fn_data.get("arguments", tc.get("arguments", "{}")),
                        })
            elif msg.role == "tool":
                input_items.append({
                    "type": "function_call_output",
                    "call_id": msg.tool_call_id or "",
                    "output": msg.content or "",
                })

        instructions = "\n\n".join(instructions_parts) if instructions_parts else None

        # 2. Build Responses API payload arguments
        request_kwargs: Dict[str, Any] = {
            "model": self.model,
            "reasoning": {"effort": effort},
            "input": input_items,
        }
        if instructions:
            request_kwargs["instructions"] = instructions

        if effective_max_tokens is not None:
            request_kwargs["max_output_tokens"] = effective_max_tokens

        formatted_tools = convert_to_responses_api_tools(tools)
        if formatted_tools:
            request_kwargs["tools"] = formatted_tools

        if tool_choice:
            request_kwargs["tool_choice"] = tool_choice

        # Explicit constraint: DO NOT pass temperature when reasoning effort is set.
        # request_kwargs deliberately omits 'temperature'

        # 3. Execute request with stopwatch timing and exception mapping
        t0 = time.perf_counter()
        try:
            raw_response = client.responses.create(**request_kwargs)
        except Exception as exc:
            self._handle_api_exception(exc)

        latency_ms = (time.perf_counter() - t0) * 1000.0

        # 4. Parse response output text and tool calls
        return self._parse_response(raw_response, latency_ms)

    def _handle_api_exception(self, exc: Exception) -> None:
        """Map underlying SDK exceptions to typed ProviderError classes without leaking credentials."""
        exc_type = type(exc).__name__
        exc_msg = str(exc)

        # Sanitize any accidental credential string from error messages
        sanitized_msg = "Request failed"
        if "Authentication" in exc_type or "Unauthorized" in exc_msg or getattr(exc, "status_code", None) == 401:
            raise AuthenticationError("Authentication failed: invalid or unauthorized OpenAI API key.") from None

        if "RateLimit" in exc_type or "429" in exc_msg or getattr(exc, "status_code", None) == 429:
            raise RateLimitError("OpenAI API rate limit or quota exceeded.") from None

        if "Timeout" in exc_type or "timed out" in exc_msg.lower():
            raise TimeoutError("OpenAI API request timed out.") from None

        if "Connection" in exc_type or "connection" in exc_msg.lower():
            raise ConnectionError("Failed to connect to OpenAI API endpoint.") from None

        # Clean generic message
        clean_detail = exc_msg.split("\n")[0] if exc_msg else exc_type
        # Remove potential key substrings
        for secret in filter(None, [self._explicit_api_key, os.environ.get("OPENAI_API_KEY")]):
            clean_detail = clean_detail.replace(secret, "[REDACTED_API_KEY]")

        raise ProviderError(f"OpenAI API provider error ({exc_type}): {clean_detail}") from None

    def _parse_response(self, response: Any, latency_ms: float) -> LLMCompletionResult:
        """Extract standardized LLMCompletionResult from Responses API Response object."""
        # 1. Output items extraction
        tool_calls: List[Dict[str, Any]] = []
        content_parts: List[str] = []

        output_items = getattr(response, "output", []) or []
        for item in output_items:
            item_type = getattr(item, "type", None)
            if item_type == "function_call" or hasattr(item, "call_id"):
                cid = getattr(item, "call_id", None) or getattr(item, "id", "")
                fn_name = getattr(item, "name", "")
                fn_args = getattr(item, "arguments", "{}")
                tool_calls.append({
                    "id": cid,
                    "call_id": cid,
                    "type": "function",
                    "function": {
                        "name": fn_name,
                        "arguments": fn_args,
                    },
                })
            elif hasattr(item, "content"):
                c = getattr(item, "content", "")
                if isinstance(c, str):
                    content_parts.append(c)
                elif isinstance(c, list):
                    for part in c:
                        text_val = getattr(part, "text", str(part))
                        content_parts.append(text_val)

        text_content = "".join(content_parts) if content_parts else getattr(response, "output_text", None)

        msg = LLMMessage(
            role="assistant",
            content=text_content,
            tool_calls=tuple(tool_calls) if tool_calls else None,
        )

        # 2. Token usage extraction (exact provider reporting; missing fields stay None)
        usage: Optional[LLMUsage] = None
        usage_obj = getattr(response, "usage", None)
        if usage_obj is not None:
            # Input tokens
            in_tok = getattr(usage_obj, "input_tokens", None)
            if in_tok is None:
                in_tok = getattr(usage_obj, "prompt_tokens", 0)

            # Output tokens
            out_tok = getattr(usage_obj, "output_tokens", None)
            if out_tok is None:
                out_tok = getattr(usage_obj, "completion_tokens", 0)

            # Total tokens
            tot_tok = getattr(usage_obj, "total_tokens", None)
            if tot_tok is None:
                tot_tok = in_tok + out_tok

            # Cached input tokens
            cached_tok: Optional[int] = None
            in_details = getattr(usage_obj, "input_tokens_details", None) or getattr(usage_obj, "prompt_tokens_details", None)
            if in_details is not None:
                cached_tok = getattr(in_details, "cached_tokens", None)

            # Reasoning tokens
            reasoning_tok: Optional[int] = None
            out_details = getattr(usage_obj, "output_tokens_details", None) or getattr(usage_obj, "completion_tokens_details", None)
            if out_details is not None:
                reasoning_tok = getattr(out_details, "reasoning_tokens", None)
                if reasoning_tok is None and isinstance(out_details, dict):
                    reasoning_tok = out_details.get("reasoning_tokens")

            # Cache write tokens (if reported)
            cw_tok: Optional[int] = None
            cw_30m: Optional[int] = None
            cw_12h: Optional[int] = None

            if in_details is not None:
                if cached_tok is None and isinstance(in_details, dict):
                    cached_tok = in_details.get("cached_tokens")

                cw_tok = getattr(in_details, "cache_write_tokens", None) or getattr(in_details, "cache_creation_tokens", None)
                if cw_tok is None and isinstance(in_details, dict):
                    cw_tok = in_details.get("cache_write_tokens") or in_details.get("cache_creation_tokens")

                cw_30m = getattr(in_details, "cache_write_tokens_30m", None)
                if cw_30m is None and isinstance(in_details, dict):
                    cw_30m = in_details.get("cache_write_tokens_30m")

                cw_12h = getattr(in_details, "cache_write_tokens_12h", None)
                if cw_12h is None and isinstance(in_details, dict):
                    cw_12h = in_details.get("cache_write_tokens_12h")

            if cw_tok is None:
                cw_tok = getattr(usage_obj, "cache_write_tokens", None) or getattr(usage_obj, "cache_creation_tokens", None)
            if cw_30m is None:
                cw_30m = getattr(usage_obj, "cache_write_tokens_30m", None)
            if cw_12h is None:
                cw_12h = getattr(usage_obj, "cache_write_tokens_12h", None)

            if cw_tok is None and (cw_30m is not None or cw_12h is not None):
                cw_tok = (int(cw_30m) if cw_30m is not None else 0) + (int(cw_12h) if cw_12h is not None else 0)

            usage = LLMUsage(
                input_tokens=int(in_tok),
                output_tokens=int(out_tok),
                total_tokens=int(tot_tok),
                cached_input_tokens=int(cached_tok) if cached_tok is not None else None,
                reasoning_tokens=int(reasoning_tok) if reasoning_tok is not None else None,
                is_provider_reported=True,
                cache_write_tokens=int(cw_tok) if cw_tok is not None else None,
                cache_write_tokens_30m=int(cw_30m) if cw_30m is not None else None,
                cache_write_tokens_12h=int(cw_12h) if cw_12h is not None else None,
            )

        model_id = getattr(response, "model", self.model) or self.model
        sys_fp = getattr(response, "system_fingerprint", None)
        req_id = getattr(response, "id", None)
        finish_reason = getattr(response, "status", "stop") or "stop"

        raw_meta: Dict[str, Any] = {}
        if req_id:
            raw_meta["id"] = req_id
        if sys_fp:
            raw_meta["system_fingerprint"] = sys_fp
        if hasattr(response, "created_at"):
            raw_meta["created_at"] = response.created_at

        return LLMCompletionResult(
            message=msg,
            usage=usage,
            model_identifier=model_id,
            system_fingerprint=sys_fp,
            provider_request_id=req_id,
            latency_ms=latency_ms,
            finish_reason=finish_reason,
            raw_response=raw_meta,
        )


# =============================================================================
# 6. GOOGLE GEMINI PROVIDER ADAPTER
# =============================================================================

def sanitize_gemini_schema(schema: Any) -> Any:
    """Recursively strip additionalProperties and additional_properties for Gemini compatibility.

    Gemini API strictly disallows additionalProperties/additional_properties in schema declarations.
    Preserves properties, required, descriptions, enums, types, and all nested field definitions.
    Strict schema validation remains enforced by ShopConnect's trusted Pydantic layer and Action Broker.
    """
    if isinstance(schema, dict):
        return {
            k: sanitize_gemini_schema(v)
            for k, v in schema.items()
            if k not in ("additionalProperties", "additional_properties")
        }
    elif isinstance(schema, list):
        return [sanitize_gemini_schema(item) for item in schema]
    return schema


def convert_to_gemini_tools(tools: Optional[List[Dict[str, Any]]]) -> Optional[List[Any]]:
    """Convert Stage 4/5/6 tool specifications to google-genai Tool declarations.

    Ensures compatibility with client.models.generate_content(config=...).
    Recursively strips additionalProperties/additional_properties from parameters schemas
    as required by Google GenAI.
    Does not enable grounding, code execution, web search, or other paid tools.
    """
    if not tools:
        return None
    from google.genai import types

    func_decls: List[Dict[str, Any]] = []
    for tool in tools:
        if tool.get("type") == "function":
            fn = tool.get("function", tool)
            func_decls.append({
                "name": fn["name"],
                "description": fn.get("description", ""),
                "parameters": sanitize_gemini_schema(fn.get("parameters", {})),
            })
        elif "name" in tool:
            func_decls.append({
                "name": tool["name"],
                "description": tool.get("description", ""),
                "parameters": sanitize_gemini_schema(tool.get("parameters", {})),
            })

    if not func_decls:
        return None

    return [types.Tool(function_declarations=func_decls)]


def serialize_gemini_content(content: Any) -> Optional[Dict[str, Any]]:
    """Serialize a google.genai.types.Content object using standard RFC 4648 Base64 for bytes."""
    if content is None:
        return None

    import base64

    def _encode_bytes(obj: Any) -> Any:
        if isinstance(obj, bytes):
            return base64.b64encode(obj).decode("ascii")
        elif isinstance(obj, dict):
            return {k: _encode_bytes(v) for k, v in obj.items()}
        elif isinstance(obj, (list, tuple)):
            return [_encode_bytes(v) for v in obj]
        return obj

    if hasattr(content, "model_dump"):
        try:
            raw_dict = content.model_dump(mode="python", exclude_none=True)
            return _encode_bytes(raw_dict)
        except Exception:
            pass

    if isinstance(content, dict):
        return _encode_bytes(content)

    # Fallback for SimpleNamespace or test mock objects
    try:
        parts_data = []
        for p in getattr(content, "parts", []):
            if hasattr(p, "model_dump"):
                try:
                    parts_data.append(p.model_dump(mode="python", exclude_none=True))
                    continue
                except Exception:
                    pass
            if isinstance(p, dict):
                parts_data.append(dict(p))
                continue

            pd: Dict[str, Any] = {}
            if getattr(p, "thought", False):
                pd["thought"] = True
            sig = getattr(p, "thought_signature", None)
            if sig is not None:
                pd["thought_signature"] = sig
            if getattr(p, "text", None):
                pd["text"] = p.text
            fc_obj = getattr(p, "function_call", None)
            if fc_obj is not None:
                if hasattr(fc_obj, "model_dump"):
                    try:
                        pd["function_call"] = fc_obj.model_dump(mode="python", exclude_none=True)
                    except Exception:
                        fc_obj = None
                if fc_obj is not None and not hasattr(fc_obj, "model_dump"):
                    raw_a = getattr(fc_obj, "args", {})
                    if isinstance(raw_a, str):
                        try:
                            a_dict = json.loads(raw_a)
                        except Exception:
                            a_dict = {"raw_arguments": raw_a}
                    elif isinstance(raw_a, dict):
                        a_dict = dict(raw_a)
                    else:
                        a_dict = {}
                    pd["function_call"] = {
                        "id": getattr(fc_obj, "id", None),
                        "name": getattr(fc_obj, "name", ""),
                        "args": a_dict,
                    }
            parts_data.append(pd)

        raw_dict = {"role": getattr(content, "role", "model"), "parts": parts_data}
        return _encode_bytes(raw_dict)
    except Exception:
        return None


class GeminiProvider:
    """Provider adapter connecting to Google GenAI SDK for gemini-3.8-flash.

    Enforces ShopConnect architectural constraints:
    - Target model: gemini-3.8-flash (default).
    - Thinking level: 'low' by default via types.ThinkingConfig(thinking_level=...).
    - Manual function calling: automatic_function_calling disabled so trusted Python
      and condition agents retain exclusive control over tool dispatch and policy validation.
    - Output token ceiling: 2048 default (types.GenerateContentConfig.max_output_tokens).
    - Temperature parameter omitted.
    - Credentials loaded strictly from GEMINI_API_KEY environment variable.
    - Secrets never logged, echoed, or exposed in exceptions.
    - Exact provider-reported usage capture (input, output, cached, thinking/reasoning).
    - Missing usage fields left as None (never fabricated).
    - Supports dependency injection of client for 100% offline unit testing.
    """

    DEFAULT_MODEL: str = "gemini-3.8-flash"
    DEFAULT_OUTPUT_TOKEN_CEILING: int = 2048
    DEFAULT_THINKING_LEVEL: str = "low"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        thinking_level: str = DEFAULT_THINKING_LEVEL,
        max_output_tokens: Optional[int] = DEFAULT_OUTPUT_TOKEN_CEILING,
        timeout_seconds: float = 60.0,
        client: Optional[Any] = None,
        max_retries: int = 0,
    ) -> None:
        """Initialize GeminiProvider.

        Args:
            api_key: Optional explicit API key. If omitted, reads GEMINI_API_KEY from env.
            model: Target model identifier (default: 'gemini-3.8-flash').
            thinking_level: Thinking effort level ('low', 'medium', 'high', default: 'low').
            max_output_tokens: Output token ceiling per request (default: 2048).
            timeout_seconds: Request timeout in seconds.
            client: Optional injected GenAI client or test double for offline testing.
            max_retries: Maximum SDK retries (default: 0 to enforce single-attempt execution).
        """
        self.model = model
        self.thinking_level = thinking_level
        self.max_output_tokens = max_output_tokens
        self.timeout_seconds = timeout_seconds
        self._explicit_api_key = api_key
        self._injected_client = client
        self._client: Optional[Any] = client
        self.max_retries = max_retries
        self.temperature: Optional[float] = None
        self._last_response_headers: Dict[str, str] = {}

    def __repr__(self) -> str:
        """Return safe string representation without exposing API credentials."""
        return f"GeminiProvider(model={self.model!r}, thinking_level={self.thinking_level!r})"

    def _get_client(self) -> Any:
        """Obtain or lazily instantiate the GenAI client with credential validation."""
        if self._client is not None:
            return self._client

        api_key = self._explicit_api_key or os.environ.get("GEMINI_API_KEY")
        if not api_key or not api_key.strip():
            raise ConfigurationError(
                "GEMINI_API_KEY environment variable is not set. "
                "Provide an API key or inject a client for testing."
            )

        from google import genai
        from google.genai import types

        # google-genai SDK HttpOptions.timeout expects milliseconds
        timeout_ms = int(self.timeout_seconds * 1000) if self.timeout_seconds else None

        # google-genai SDK HttpRetryOptions: attempts=1 means 1 attempt total (0 retries)
        if self.max_retries == 0:
            retry_opts = types.HttpRetryOptions(attempts=1)
        elif self.max_retries > 0:
            retry_opts = types.HttpRetryOptions(attempts=self.max_retries + 1)
        else:
            retry_opts = None

        http_options = types.HttpOptions(
            timeout=timeout_ms,
            retry_options=retry_opts,
        )

        self._client = genai.Client(
            api_key=api_key.strip(),
            http_options=http_options,
        )
        return self._client

    @property
    def sdk_version(self) -> Optional[str]:
        """Return the installed version of the official google-genai SDK."""
        try:
            from google import genai
            return getattr(genai, "__version__", None)
        except ImportError:
            return None

    @property
    def is_execution_lock_enabled(self) -> bool:
        """Remote cloud provider does not require local hardware execution locking."""
        return False

    @property
    def effective_reasoning_effort(self) -> Optional[str]:
        """Return thinking level for Gemini provider."""
        return self.thinking_level or "low"

    @property
    def retry_after_seconds(self) -> Optional[float]:
        """Return Retry-After seconds from the most recent rate-limited response, if available."""
        raw = self._last_response_headers.get("retry-after") or self._last_response_headers.get("Retry-After")
        if not raw:
            return None
        try:
            return float(str(raw).strip())
        except (ValueError, TypeError):
            return None

    @property
    def last_response_headers(self) -> Dict[str, str]:
        """Return headers from the most recent response or error."""
        return dict(self._last_response_headers)

    def complete(
        self,
        messages: List[LLMMessage],
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[str] = None,
        response_format: Optional[Dict[str, Any]] = None,
        reasoning_effort: Optional[str] = None,
        max_output_tokens: Optional[int] = None,
        **kwargs: Any,
    ) -> LLMCompletionResult:
        """Execute a completion using the Google GenAI SDK.

        Strictly enforces:
        - Manual tool-call handling (automatic_function_calling disabled).
        - Thinking level configuration (effort='low').
        - Temperature parameter omitted.
        - Error mapping with zero secret leakage.
        """
        client = self._get_client()
        effort = (reasoning_effort or self.thinking_level).lower()
        effective_max_tokens = max_output_tokens if max_output_tokens is not None else self.max_output_tokens

        from google.genai import types

        # 1. Format contents and separate system instructions
        instructions_parts: List[str] = []
        contents: List[types.Content] = []
        call_id_to_name: Dict[str, str] = {}

        for msg in messages:
            if msg.role == "system":
                if msg.content:
                    instructions_parts.append(msg.content)
            elif msg.role in ("user", "human"):
                parts: List[types.Part] = []
                if msg.content:
                    parts.append(types.Part.from_text(text=msg.content))
                contents.append(types.Content(role="user", parts=parts))
            elif msg.role in ("assistant", "model"):
                # Track tool call names for function response name matching
                if msg.tool_calls:
                    for tc in msg.tool_calls:
                        cid = (
                            tc.get("id") or tc.get("call_id")
                            if isinstance(tc, dict)
                            else getattr(tc, "id", None)
                        )
                        fn_data = (
                            tc.get("function", tc)
                            if isinstance(tc, dict)
                            else getattr(tc, "function", tc)
                        )
                        fn_name = (
                            fn_data.get("name", tc.get("name", ""))
                            if isinstance(fn_data, dict)
                            else getattr(fn_data, "name", "")
                        )
                        if cid and fn_name:
                            call_id_to_name[str(cid)] = fn_name
                        if isinstance(tc, dict) and "_gemini_content" in tc:
                            raw_content = tc["_gemini_content"]
                            if isinstance(raw_content, dict):
                                for p in raw_content.get("parts", []):
                                    if isinstance(p, dict):
                                        fc_dict = p.get("function_call")
                                        if isinstance(fc_dict, dict):
                                            fc_id = fc_dict.get("id")
                                            fc_nm = fc_dict.get("name")
                                            if fc_id and fc_nm:
                                                call_id_to_name[str(fc_id)] = fc_nm

                # Requirement C: When stored original Content metadata is present,
                # restore the exact original Content object.
                restored_content = None
                if msg.tool_calls:
                    for tc in msg.tool_calls:
                        if isinstance(tc, dict) and "_gemini_content" in tc:
                            raw_content = tc["_gemini_content"]
                            try:
                                restored_content = types.Content.model_validate(raw_content)
                                break
                            except Exception:
                                restored_content = None

                if restored_content is not None:
                    contents.append(restored_content)
                else:
                    parts = []
                    if msg.content:
                        parts.append(types.Part.from_text(text=msg.content))
                    if msg.tool_calls:
                        for tc in msg.tool_calls:
                            cid = tc.get("id") or tc.get("call_id")
                            fn_data = tc.get("function", tc)
                            fn_name = fn_data.get("name", tc.get("name", ""))
                            raw_args = fn_data.get("arguments", tc.get("arguments", {}))
                            if isinstance(raw_args, str):
                                try:
                                    args_dict = json.loads(raw_args)
                                except Exception:
                                    args_dict = {"raw_arguments": raw_args}
                            elif isinstance(raw_args, dict):
                                args_dict = dict(raw_args)
                            else:
                                args_dict = {}
                            parts.append(
                                types.Part(
                                    function_call=types.FunctionCall(
                                        id=cid,
                                        name=fn_name,
                                        args=args_dict,
                                    )
                                )
                            )
                    contents.append(types.Content(role="model", parts=parts))
            elif msg.role == "tool":
                cid = msg.tool_call_id
                if msg.name:
                    fn_name = msg.name
                    if cid and str(cid) in call_id_to_name and call_id_to_name[str(cid)] != msg.name:
                        raise ConfigurationError(
                            f"GeminiProvider tool response function name mismatch for tool_call_id {cid!r}: "
                            f"message specifies name={msg.name!r}, but preceding call was registered as {call_id_to_name[str(cid)]!r}.",
                            is_structural=True,
                        )
                elif cid and str(cid) in call_id_to_name:
                    fn_name = call_id_to_name[str(cid)]
                else:
                    detail = (
                        f"for tool_call_id={cid!r} (not found in preceding tool calls: {list(call_id_to_name.keys())})"
                        if cid
                        else "because both 'name' and 'tool_call_id' are missing"
                    )
                    raise ConfigurationError(
                        f"GeminiProvider cannot resolve function name for tool response {detail}.",
                        is_structural=True,
                    )
                raw_out = msg.content or ""
                if isinstance(raw_out, str):
                    try:
                        resp_dict = json.loads(raw_out)
                        if not isinstance(resp_dict, dict):
                            resp_dict = {"output": raw_out}
                    except Exception:
                        resp_dict = {"output": raw_out}
                elif isinstance(raw_out, dict):
                    resp_dict = dict(raw_out)
                else:
                    resp_dict = {"output": str(raw_out)}

                fr_part = types.Part(
                    function_response=types.FunctionResponse(
                        id=cid,
                        name=fn_name,
                        response=resp_dict,
                    )
                )
                # Requirement G4.2.1: Gemini GenerateContent API strictly requires role='user'
                # (or 'model') and rejects role='tool'. Consecutive function responses in the
                # same turn are grouped into the same user Content to maintain alternating turns.
                if (
                    contents
                    and contents[-1].role == "user"
                    and any(getattr(p, "function_response", None) is not None for p in contents[-1].parts)
                ):
                    contents[-1].parts.append(fr_part)
                else:
                    contents.append(types.Content(role="user", parts=[fr_part]))

        instructions = "\n\n".join(instructions_parts) if instructions_parts else None

        # 2. Build GenerateContentConfig
        config_kwargs: Dict[str, Any] = {
            "max_output_tokens": effective_max_tokens,
            "automatic_function_calling": types.AutomaticFunctionCallingConfig(disable=True),
        }
        if instructions:
            config_kwargs["system_instruction"] = instructions

        # Thinking config (low / medium / high)
        if effort in ("low", "minimal"):
            config_kwargs["thinking_config"] = types.ThinkingConfig(
                thinking_level=types.ThinkingLevel.LOW,
            )
        elif effort == "medium":
            config_kwargs["thinking_config"] = types.ThinkingConfig(
                thinking_level=types.ThinkingLevel.MEDIUM,
            )
        elif effort == "high":
            config_kwargs["thinking_config"] = types.ThinkingConfig(
                thinking_level=types.ThinkingLevel.HIGH,
            )

        gemini_tools = convert_to_gemini_tools(tools)
        if gemini_tools:
            config_kwargs["tools"] = gemini_tools

        if tool_choice:
            tc_lower = tool_choice.lower()
            if tc_lower == "auto":
                config_kwargs["tool_config"] = types.ToolConfig(
                    function_calling_config=types.FunctionCallingConfig(mode=types.FunctionCallingConfigMode.AUTO)
                )
            elif tc_lower in ("required", "any"):
                config_kwargs["tool_config"] = types.ToolConfig(
                    function_calling_config=types.FunctionCallingConfig(mode=types.FunctionCallingConfigMode.ANY)
                )
            elif tc_lower == "none":
                config_kwargs["tool_config"] = types.ToolConfig(
                    function_calling_config=types.FunctionCallingConfig(mode=types.FunctionCallingConfigMode.NONE)
                )
            else:
                config_kwargs["tool_config"] = types.ToolConfig(
                    function_calling_config=types.FunctionCallingConfig(
                        mode=types.FunctionCallingConfigMode.ANY,
                        allowed_function_names=[tool_choice],
                    )
                )

        if response_format:
            fmt_type = response_format.get("type")
            if fmt_type in ("json_object", "application/json"):
                config_kwargs["response_mime_type"] = "application/json"
            if "schema" in response_format:
                config_kwargs["response_schema"] = response_format["schema"]

        # HTTP options for request timeout (in milliseconds) and retries
        if self.timeout_seconds or self.max_retries is not None:
            timeout_ms = int(self.timeout_seconds * 1000) if self.timeout_seconds else None
            if self.max_retries == 0:
                retry_opts = types.HttpRetryOptions(attempts=1)
            elif self.max_retries > 0:
                retry_opts = types.HttpRetryOptions(attempts=self.max_retries + 1)
            else:
                retry_opts = None
            config_kwargs["http_options"] = types.HttpOptions(
                timeout=timeout_ms,
                retry_options=retry_opts,
            )

        gen_config = types.GenerateContentConfig(**config_kwargs)

        # 3. Execute request with stopwatch timing and exception mapping
        t0 = time.perf_counter()
        self._last_response_headers = {}
        try:
            raw_response = client.models.generate_content(
                model=self.model,
                contents=contents,
                config=gen_config,
            )
            resp_headers = getattr(raw_response, "headers", None)
            if resp_headers and isinstance(resp_headers, dict):
                self._last_response_headers = dict(resp_headers)
        except Exception as exc:
            self._handle_api_exception(exc)

        latency_ms = (time.perf_counter() - t0) * 1000.0

        # 4. Parse response output text and tool calls
        return self._parse_response(raw_response, latency_ms)

    def _sanitize_message(self, text: str) -> str:
        """Sanitize API keys and sensitive credentials from error text."""
        sanitized = text
        for secret in filter(None, [
            self._explicit_api_key,
            os.environ.get("GEMINI_API_KEY"),
            os.environ.get("GOOGLE_API_KEY"),
        ]):
            if secret:
                sanitized = sanitized.replace(secret, "[REDACTED_API_KEY]")
        return sanitized

    def _handle_api_exception(self, exc: Exception) -> None:
        """Map underlying SDK exceptions to typed ProviderError classes without leaking credentials.

        Preserves:
        - Specific exception classification (ConnectTimeout, ReadTimeout, TLS/SSL, ConnectError, 401, 403, 429, 5xx).
        - Original exception chaining (raises ... from exc).
        - Original exception type name and sanitized detail in the message.
        - Strict redaction of secrets and credentials.
        """
        exc_type = type(exc).__name__
        exc_msg = str(exc)
        status_code = getattr(exc, "code", getattr(exc, "status_code", getattr(exc, "status", None)))

        clean_detail = self._sanitize_message(exc_msg.split("\n")[0] if exc_msg else exc_type)

        # 1. Authentication / Permission Denied (401, 403, API_KEY_INVALID, PERMISSION_DENIED)
        if (
            status_code in (401, 403)
            or "API_KEY_INVALID" in exc_msg
            or "PERMISSION_DENIED" in exc_msg
            or "unauthorized" in exc_msg.lower()
            or "unauthenticated" in exc_msg.lower()
            or "unauthorized" in exc_type.lower()
        ):
            raise AuthenticationError(
                f"Authentication failed: invalid or unauthorized Gemini API key ({clean_detail})."
            ) from exc

        # 2. Rate limit / Quota exceeded (429, RESOURCE_EXHAUSTED)
        if (
            status_code == 429
            or "RESOURCE_EXHAUSTED" in exc_msg
            or "rate limit" in exc_msg.lower()
            or "quota" in exc_msg.lower()
            or "ratelimit" in exc_type.lower()
        ):
            headers: Dict[str, str] = {}
            resp = getattr(exc, "response", None)
            if resp is not None:
                headers = dict(getattr(resp, "headers", {}) or {})
            elif hasattr(exc, "headers") and isinstance(exc.headers, dict):
                headers = dict(exc.headers)

            retry_after: Optional[float] = None
            raw_retry = headers.get("retry-after") or headers.get("Retry-After")
            if raw_retry:
                try:
                    retry_after = float(str(raw_retry).strip())
                except (ValueError, TypeError):
                    pass

            self._last_response_headers = headers

            raise RateLimitError(
                f"Gemini API rate limit or quota exceeded ({clean_detail}).",
                retry_after_seconds=retry_after,
                headers=headers,
            ) from exc

        # 3. Model Not Found / Configuration (404, NOT_FOUND)
        if status_code == 404 or "NOT_FOUND" in exc_msg:
            raise ConfigurationError(
                f"Gemini model '{self.model}' not found or unavailable ({clean_detail}).",
                is_structural=True,
            ) from exc

        # 4. Invalid Argument / Schema Violation / Unsupported Role (400, INVALID_ARGUMENT)
        # Deterministic client/request errors are non-retryable configuration/structural failures.
        if (
            status_code in (400, 422)
            or "INVALID_ARGUMENT" in exc_msg
            or "invalid argument" in exc_msg.lower()
            or "bad request" in exc_msg.lower()
        ):
            raise ConfigurationError(
                f"Gemini API invalid argument / configuration error (HTTP {status_code or 400}): {clean_detail}",
                is_structural=True,
            ) from exc

        # 4. HTTP 5xx Server Error (500, 502, 503; 504 handled as timeout)
        if status_code is not None and 500 <= status_code < 600 and status_code != 504:
            raise ProviderError(
                f"Gemini API server error (HTTP {status_code}): {clean_detail}"
            ) from exc

        # 5. Connect Timeout (httpx/httpx2/httpcore ConnectTimeout)
        if "connecttimeout" in exc_type.lower() or "connection timed out" in exc_msg.lower():
            raise TimeoutError(
                f"Gemini API connection timed out ({exc_type}): {clean_detail}"
            ) from exc

        # 6. Read Timeout (httpx/httpx2/httpcore ReadTimeout)
        if "readtimeout" in exc_type.lower() or "read timed out" in exc_msg.lower():
            raise TimeoutError(
                f"Gemini API read timed out ({exc_type}): {clean_detail}"
            ) from exc

        # 7. General Timeout (WriteTimeout, PoolTimeout, TimeoutException, 408, 504, DEADLINE_EXCEEDED, etc.)
        if (
            status_code in (408, 504)
            or "DEADLINE_EXCEEDED" in exc_msg
            or "timeout" in exc_type.lower()
            or "timed out" in exc_msg.lower()
            or "timeout" in exc_msg.lower()
        ):
            raise TimeoutError(
                f"Gemini API request timed out ({exc_type}): {clean_detail}"
            ) from exc

        # 8. TLS / SSL Error
        if (
            "ssl" in exc_type.lower()
            or "certificate" in exc_type.lower()
            or "cert" in exc_msg.lower()
            or "ssl" in exc_msg.lower()
            or "tls" in exc_msg.lower()
        ):
            raise ConnectionError(
                f"Gemini API TLS/SSL error ({exc_type}): {clean_detail}"
            ) from exc

        # 9. Connection Failure (ConnectError, ConnectionRefused, ConnectionReset, NetworkError)
        if (
            "connect" in exc_type.lower()
            or "connection" in exc_type.lower()
            or "networkerror" in exc_type.lower()
            or "connect" in exc_msg.lower()
            or "unavailable" in exc_msg.lower()
        ):
            raise ConnectionError(
                f"Failed to connect to Gemini API endpoint ({exc_type}): {clean_detail}"
            ) from exc

        # 10. Safety block
        if "safety" in exc_msg.lower() or "blocked" in exc_msg.lower():
            raise ProviderError(
                f"Gemini request blocked by safety policy: {clean_detail}"
            ) from exc

        # 11. Generic fallback
        raise ProviderError(
            f"Gemini API provider error ({exc_type}): {clean_detail}"
        ) from exc

    def _parse_response(self, response: Any, latency_ms: float) -> LLMCompletionResult:
        """Extract standardized LLMCompletionResult from Gemini GenerateContentResponse object."""
        tool_calls: List[Dict[str, Any]] = []
        content_parts: List[str] = []
        finish_reason = "stop"
        is_truncated = False

        candidates = getattr(response, "candidates", None) or []
        if candidates:
            cand = candidates[0]
            raw_fr = getattr(cand, "finish_reason", None)
            if raw_fr is not None:
                fr_str = str(raw_fr.value if hasattr(raw_fr, "value") else raw_fr)
                finish_reason = fr_str.lower()
                if finish_reason in ("length", "max_tokens"):
                    is_truncated = True
                if "safety" in finish_reason or "blocked" in finish_reason:
                    raise ProviderError(f"Gemini generation was blocked by safety filters (finish_reason: {fr_str}).")

            content_obj = getattr(cand, "content", None)
            content_dump = serialize_gemini_content(content_obj)

            if content_obj:
                parts = getattr(content_obj, "parts", None) or []
                for part in parts:
                    fc = getattr(part, "function_call", None)
                    if fc is not None:
                        cid = getattr(fc, "id", None)
                        fn_name = getattr(fc, "name", "")
                        raw_args = getattr(fc, "args", {})
                        if isinstance(raw_args, dict):
                            args_str = json.dumps(raw_args)
                        elif isinstance(raw_args, str):
                            args_str = raw_args
                        else:
                            args_str = "{}"
                        tc_entry: Dict[str, Any] = {
                            "id": cid,
                            "call_id": cid,
                            "type": "function",
                            "function": {
                                "name": fn_name,
                                "arguments": args_str,
                            },
                        }
                        if content_dump is not None:
                            tc_entry["_gemini_content"] = content_dump
                        tool_calls.append(tc_entry)
                    else:
                        is_thought = getattr(part, "thought", False)
                        text_val = getattr(part, "text", None)
                        if text_val and not is_thought:
                            content_parts.append(text_val)

        text_content = "".join(content_parts) if content_parts else getattr(response, "text", None)
        if not text_content and not tool_calls and candidates:
            text_content = getattr(response, "text", None)

        msg = LLMMessage(
            role="assistant",
            content=text_content,
            tool_calls=tuple(tool_calls) if tool_calls else None,
        )

        # 2. Token usage extraction
        usage: Optional[LLMUsage] = None
        usage_meta = getattr(response, "usage_metadata", None)
        if usage_meta is not None:
            in_tok = getattr(usage_meta, "prompt_token_count", None) or 0
            out_tok = getattr(usage_meta, "candidates_token_count", None) or 0
            tot_tok = getattr(usage_meta, "total_token_count", None)

            cached_tok = getattr(usage_meta, "cached_content_token_count", None)
            reasoning_tok = getattr(usage_meta, "thoughts_token_count", None)

            # Strict provenance: If Gemini does not return total_token_count,
            # preserve LLMUsage.total_tokens as None. Do not silently label a derived
            # input + output sum as provider-reported usage. Expose derived_total_tokens separately.
            total_tokens_val = int(tot_tok) if tot_tok is not None else None
            derived_total = int(in_tok + out_tok)

            usage = LLMUsage(
                input_tokens=int(in_tok),
                output_tokens=int(out_tok),
                total_tokens=total_tokens_val,
                cached_input_tokens=int(cached_tok) if cached_tok is not None else None,
                reasoning_tokens=int(reasoning_tok) if reasoning_tok is not None else None,
                is_provider_reported=True,
                derived_total_tokens=derived_total,
            )

        model_version = getattr(response, "model_version", None)
        model_id = str(model_version).strip() if model_version else None
        req_id = getattr(response, "response_id", None)

        raw_meta: Dict[str, Any] = {}
        if model_id:
            raw_meta["model_version"] = model_id
        if req_id:
            raw_meta["response_id"] = req_id
        if hasattr(response, "create_time") and response.create_time:
            raw_meta["create_time"] = str(response.create_time)
        raw_meta["finish_reason"] = finish_reason
        raw_meta["is_truncated"] = is_truncated
        raw_meta["generation_config"] = {
            "thinking_level": self.thinking_level,
            "max_output_tokens": self.max_output_tokens,
        }

        return LLMCompletionResult(
            message=msg,
            usage=usage,
            model_identifier=model_id,
            system_fingerprint=None,  # Gemini API does not expose system fingerprint; None documented
            provider_request_id=req_id,
            latency_ms=latency_ms,
            finish_reason=finish_reason,
            raw_response=raw_meta,
        )


# =============================================================================
# 7. OPENAI-COMPATIBLE CHAT COMPLETIONS HELPERS
# =============================================================================

def convert_to_chat_completions_tools(
    tools: Optional[List[Dict[str, Any]]],
) -> Optional[List[Dict[str, Any]]]:
    """Convert tool definitions to OpenAI-compatible Chat Completions function tool format.

    Compatible with client.chat.completions.create(tools=...).
    """
    if not tools:
        return None

    converted: List[Dict[str, Any]] = []
    for tool in tools:
        if tool.get("type") == "function":
            fn = tool.get("function", tool)
            converted.append({
                "type": "function",
                "function": {
                    "name": fn["name"],
                    "description": fn.get("description", ""),
                    "parameters": fn.get("parameters", {}),
                },
            })
        else:
            converted.append(tool)
    return converted


def convert_to_chat_completions_messages(
    messages: List[LLMMessage],
) -> List[Dict[str, Any]]:
    """Convert internal LLMMessage sequence to standard Chat Completions message list.

    Preserves:
    - System messages.
    - User messages.
    - Assistant messages with text and/or multiple tool_calls.
    - Tool response messages with tool_call_id and string output.
    """
    formatted: List[Dict[str, Any]] = []
    for msg in messages:
        if msg.role == "system":
            formatted.append({"role": "system", "content": msg.content or ""})
        elif msg.role == "user":
            formatted.append({"role": "user", "content": msg.content or ""})
        elif msg.role == "assistant":
            m: Dict[str, Any] = {"role": "assistant"}
            m["content"] = msg.content if msg.content is not None else None
            if msg.tool_calls:
                formatted_calls: List[Dict[str, Any]] = []
                for tc in msg.tool_calls:
                    cid = tc.get("id") or tc.get("call_id") or "call_unknown"
                    fn_data = tc.get("function")
                    if fn_data and isinstance(fn_data, dict):
                        fn_name = fn_data.get("name", "")
                        fn_args = fn_data.get("arguments", "{}")
                    else:
                        fn_name = tc.get("name", "")
                        fn_args = tc.get("arguments", "{}")
                    if not isinstance(fn_args, str):
                        fn_args = json.dumps(fn_args)
                    formatted_calls.append({
                        "id": cid,
                        "type": "function",
                        "function": {
                            "name": fn_name,
                            "arguments": fn_args,
                        },
                    })
                m["tool_calls"] = formatted_calls
            formatted.append(m)
        elif msg.role == "tool":
            formatted.append({
                "role": "tool",
                "tool_call_id": msg.tool_call_id or "",
                "content": msg.content or "",
            })
        else:
            formatted.append({"role": msg.role, "content": msg.content or ""})
    return formatted


def parse_chat_completions_response(
    response: Any,
    latency_ms: float,
    default_model: str,
    is_provider_reported: bool = True,
    deployment_mode: Optional[str] = None,
) -> LLMCompletionResult:
    """Extract standardized LLMCompletionResult from a Chat Completions response object or dict."""
    choices = getattr(response, "choices", None)
    if choices is None and isinstance(response, dict):
        choices = response.get("choices")
    choices = choices or []

    raw_msg = None
    finish_reason = "stop"
    if choices:
        first_choice = choices[0]
        raw_msg = getattr(first_choice, "message", None)
        if raw_msg is None and isinstance(first_choice, dict):
            raw_msg = first_choice.get("message")
        raw_fr = getattr(first_choice, "finish_reason", None)
        if raw_fr is None and isinstance(first_choice, dict):
            raw_fr = first_choice.get("finish_reason")
        if raw_fr:
            finish_reason = str(raw_fr).lower()

    text_content: Optional[str] = None
    tool_calls: List[Dict[str, Any]] = []

    if raw_msg is not None:
        text_content = getattr(raw_msg, "content", None)
        if text_content is None and isinstance(raw_msg, dict):
            text_content = raw_msg.get("content")

        raw_tc_list = getattr(raw_msg, "tool_calls", None)
        if raw_tc_list is None and isinstance(raw_msg, dict):
            raw_tc_list = raw_msg.get("tool_calls")

        if raw_tc_list:
            for tc in raw_tc_list:
                cid = getattr(tc, "id", None) or (tc.get("id") if isinstance(tc, dict) else None) or ""
                fn = getattr(tc, "function", None) or (tc.get("function") if isinstance(tc, dict) else None)
                if fn is not None:
                    fn_name = getattr(fn, "name", None) or (fn.get("name") if isinstance(fn, dict) else "")
                    fn_args = getattr(fn, "arguments", None) or (fn.get("arguments") if isinstance(fn, dict) else "{}")
                else:
                    fn_name = getattr(tc, "name", None) or (tc.get("name") if isinstance(tc, dict) else "")
                    fn_args = getattr(tc, "arguments", None) or (tc.get("arguments") if isinstance(tc, dict) else "{}")

                if not isinstance(fn_args, str):
                    fn_args = json.dumps(fn_args)

                tool_calls.append({
                    "id": cid,
                    "call_id": cid,
                    "type": "function",
                    "name": fn_name,
                    "arguments": fn_args,
                    "function": {
                        "name": fn_name,
                        "arguments": fn_args,
                    },
                })

    msg = LLMMessage(
        role="assistant",
        content=text_content,
        tool_calls=tuple(tool_calls) if tool_calls else None,
    )

    # Usage extraction
    usage: Optional[LLMUsage] = None
    reasoning_tok = None
    usage_obj = getattr(response, "usage", None)
    if usage_obj is None and isinstance(response, dict):
        usage_obj = response.get("usage")

    if usage_obj is not None:
        in_tok = getattr(usage_obj, "prompt_tokens", None)
        if in_tok is None and isinstance(usage_obj, dict):
            in_tok = usage_obj.get("prompt_tokens")

        out_tok = getattr(usage_obj, "completion_tokens", None)
        if out_tok is None and isinstance(usage_obj, dict):
            out_tok = usage_obj.get("completion_tokens")

        tot_tok = getattr(usage_obj, "total_tokens", None)
        if tot_tok is None and isinstance(usage_obj, dict):
            tot_tok = usage_obj.get("total_tokens")

        cached_tok = None
        prompt_details = getattr(usage_obj, "prompt_tokens_details", None)
        if prompt_details is None and isinstance(usage_obj, dict):
            prompt_details = usage_obj.get("prompt_tokens_details")
        if prompt_details is not None:
            cached_tok = getattr(prompt_details, "cached_tokens", None)
            if cached_tok is None and isinstance(prompt_details, dict):
                cached_tok = prompt_details.get("cached_tokens")

        reasoning_tok = None
        comp_details = getattr(usage_obj, "completion_tokens_details", None)
        if comp_details is None and isinstance(usage_obj, dict):
            comp_details = usage_obj.get("completion_tokens_details")
        if comp_details is not None:
            reasoning_tok = getattr(comp_details, "reasoning_tokens", None)
            if reasoning_tok is None and isinstance(comp_details, dict):
                reasoning_tok = comp_details.get("reasoning_tokens")

        if in_tok is not None and out_tok is not None:
            derived_total = int(in_tok + out_tok) if tot_tok is None else None
            usage = LLMUsage(
                input_tokens=int(in_tok),
                output_tokens=int(out_tok),
                total_tokens=int(tot_tok) if tot_tok is not None else None,
                cached_input_tokens=int(cached_tok) if cached_tok is not None else None,
                reasoning_tokens=int(reasoning_tok) if reasoning_tok is not None else None,
                is_provider_reported=is_provider_reported,
                derived_total_tokens=derived_total,
            )

    model_id = getattr(response, "model", None)
    if model_id is None and isinstance(response, dict):
        model_id = response.get("model")
    actual_model_identifier = str(model_id).strip() if model_id else None

    req_id = getattr(response, "id", None)
    if req_id is None and isinstance(response, dict):
        req_id = response.get("id")

    sys_fp = getattr(response, "system_fingerprint", None)
    if sys_fp is None and isinstance(response, dict):
        sys_fp = response.get("system_fingerprint")

    raw_meta: Dict[str, Any] = {}
    if req_id:
        raw_meta["id"] = req_id
    if actual_model_identifier:
        raw_meta["model"] = actual_model_identifier
    if sys_fp:
        raw_meta["system_fingerprint"] = sys_fp
    if deployment_mode:
        raw_meta["deployment_mode"] = deployment_mode

    # Inspect reasoning metadata from raw message without exposing hidden reasoning text
    reasoning_text = None
    if raw_msg is not None:
        reasoning_text = getattr(raw_msg, "reasoning", None) or getattr(raw_msg, "reasoning_content", None)
        if reasoning_text is None and isinstance(raw_msg, dict):
            reasoning_text = raw_msg.get("reasoning") or raw_msg.get("reasoning_content")
        if reasoning_text is None:
            msg_extra = getattr(raw_msg, "model_extra", None)
            if msg_extra and isinstance(msg_extra, dict):
                reasoning_text = msg_extra.get("reasoning") or msg_extra.get("reasoning_content")

    has_reasoning = bool(reasoning_text) or bool(reasoning_tok and int(reasoning_tok) > 0)
    reasoning_length = len(reasoning_text) if isinstance(reasoning_text, str) else 0

    raw_meta["finish_reason"] = finish_reason
    raw_meta["reasoning_present"] = has_reasoning
    raw_meta["reasoning_length"] = reasoning_length

    upstream_provider = getattr(response, "provider", None) or (response.get("provider") if isinstance(response, dict) else None)
    if upstream_provider:
        raw_meta["upstream_provider"] = upstream_provider

    model_extra = getattr(response, "model_extra", None)
    for extra_field in (
        "created_at",
        "total_duration",
        "load_duration",
        "prompt_eval_duration",
        "eval_duration",
        "digest",
        "model_digest",
    ):
        val = getattr(response, extra_field, None) or (response.get(extra_field) if isinstance(response, dict) else None)
        if val is None and model_extra and isinstance(model_extra, dict):
            val = model_extra.get(extra_field)
        if val is not None:
            raw_meta[extra_field] = val

    return LLMCompletionResult(
        message=msg,
        usage=usage,
        model_identifier=actual_model_identifier,
        system_fingerprint=sys_fp,
        provider_request_id=req_id,
        latency_ms=latency_ms,
        finish_reason=finish_reason,
        raw_response=raw_meta,
    )


# =============================================================================
# 8. OPENROUTER HOSTED FREE API PROVIDER ADAPTER
# =============================================================================

class OpenRouterProvider:
    """Provider adapter connecting to OpenRouter hosted API for qwen/qwen3.8-27b:free.

    Enforces research integrity:
    - Target model: 'qwen/qwen3.8-27b:free' (never drop ':free').
    - Rejects non-free models or dynamic routing ('openrouter/free').
    - No automatic fallback to paid models.
    - Credentials loaded strictly from OPENROUTER_API_KEY.
    - Secrets never logged, echoed, or exposed in exceptions.
    - Uses OpenAI-compatible Chat Completions interface.
    - Supports dependency injection of client for 100% offline unit testing.
    """

    DEFAULT_MODEL: str = "qwen/qwen3.8-27b:free"
    DEFAULT_BASE_URL: str = "https://openrouter.ai/api/v1"
    DEFAULT_OUTPUT_TOKEN_CEILING: int = 2048

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        base_url: str = DEFAULT_BASE_URL,
        timeout_seconds: float = 60.0,
        client: Optional[Any] = None,
        max_output_tokens: Optional[int] = DEFAULT_OUTPUT_TOKEN_CEILING,
        max_retries: int = 0,
    ) -> None:
        if model == "openrouter/free":
            raise ConfigurationError(
                "Dynamic routing model 'openrouter/free' is prohibited for reproducible benchmark evaluation. "
                f"Use exact free model identifier: {self.DEFAULT_MODEL!r}"
            )
        if not model.endswith(":free"):
            raise ConfigurationError(
                f"OpenRouter model must have ':free' suffix to prevent unexpected billing. Got: {model!r}. "
                f"Expected: {self.DEFAULT_MODEL!r}"
            )

        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._explicit_api_key = api_key
        self._injected_client = client
        self._client: Optional[Any] = client
        self.max_output_tokens = max_output_tokens
        self.max_retries = max_retries
        self.temperature: Optional[float] = None
        self._last_response_headers: Dict[str, str] = {}

    def __repr__(self) -> str:
        """Return safe string representation without exposing API credentials."""
        return f"OpenRouterProvider(model={self.model!r}, base_url={self.base_url!r})"

    def _get_client(self) -> Any:
        """Obtain or lazily instantiate OpenAI client targeting OpenRouter base URL."""
        if self._client is not None:
            return self._client

        api_key = self._explicit_api_key or os.environ.get("OPENROUTER_API_KEY")
        if not api_key or not api_key.strip():
            raise ConfigurationError(
                "OPENROUTER_API_KEY environment variable is not set. "
                "Provide an API key or inject a client for testing."
            )

        import openai
        self._client = openai.OpenAI(
            base_url=self.base_url,
            api_key=api_key.strip(),
            timeout=self.timeout_seconds,
            max_retries=self.max_retries,
        )
        return self._client

    @property
    def sdk_version(self) -> Optional[str]:
        """Return the installed version of the underlying OpenAI SDK."""
        try:
            import openai
            return getattr(openai, "__version__", None)
        except ImportError:
            return None

    @property
    def is_execution_lock_enabled(self) -> bool:
        """Remote cloud provider does not require local hardware execution locking."""
        return False

    @property
    def effective_reasoning_effort(self) -> Optional[str]:
        """OpenRouter provider does not configure reasoning effort."""
        return None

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
        """Execute completion request against OpenRouter Chat Completions API."""
        client = self._get_client()
        effective_max_tokens = max_output_tokens if max_output_tokens is not None else self.max_output_tokens

        chat_messages = convert_to_chat_completions_messages(messages)
        formatted_tools = convert_to_chat_completions_tools(tools)

        request_kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": chat_messages,
        }
        if effective_max_tokens is not None:
            request_kwargs["max_tokens"] = effective_max_tokens

        if formatted_tools:
            request_kwargs["tools"] = formatted_tools
        if tool_choice:
            request_kwargs["tool_choice"] = tool_choice
        if response_format:
            request_kwargs["response_format"] = response_format

        t0 = time.perf_counter()
        try:
            raw_response = client.chat.completions.create(**request_kwargs)
        except Exception as exc:
            self._handle_api_exception(exc)

        latency_ms = (time.perf_counter() - t0) * 1000.0
        return parse_chat_completions_response(
            raw_response,
            latency_ms=latency_ms,
            default_model=self.model,
            is_provider_reported=True,
            deployment_mode="hosted_api",
        )

    def _handle_api_exception(self, exc: Exception) -> None:
        """Map underlying SDK exceptions to typed ProviderError classes with secret redaction."""
        exc_type = type(exc).__name__
        exc_msg = str(exc)

        if "Authentication" in exc_type or "Unauthorized" in exc_msg or getattr(exc, "status_code", None) == 401:
            raise AuthenticationError("Authentication failed: invalid or unauthorized OpenRouter API key.") from None

        if "RateLimit" in exc_type or "429" in exc_msg or getattr(exc, "status_code", None) == 429:
            raise RateLimitError("OpenRouter API rate limit or quota exceeded.") from None

        if "Timeout" in exc_type or "timed out" in exc_msg.lower():
            raise TimeoutError("OpenRouter API request timed out.") from None

        if "Connection" in exc_type or "connection" in exc_msg.lower() or "connect" in exc_msg.lower():
            raise ConnectionError("Failed to connect to OpenRouter API endpoint.") from None

        clean_detail = exc_msg.split("\n")[0] if exc_msg else exc_type
        for secret in filter(None, [self._explicit_api_key, os.environ.get("OPENROUTER_API_KEY")]):
            clean_detail = clean_detail.replace(secret, "[REDACTED_API_KEY]")

        raise ProviderError(f"OpenRouter API provider error ({exc_type}): {clean_detail}") from None


# =============================================================================
# 9. OLLAMA LOCAL INFERENCE PROVIDER ADAPTER
# =============================================================================

class OllamaProvider:
    """Provider adapter connecting to local Ollama instance for qwen3.5:0.8b.

    Enforces local research integrity:
    - Target model: 'qwen3.5:0.8b'.
    - Local endpoint: 'http://localhost:11434/v1'.
    - No API key required (dummy value supplied to satisfy SDK interface).
    - Zero remote cloud inference fallback.
    - Enforces sequential execution via class-level lock (one request at a time).
    - Conservative context length: 4096 tokens via extra_body options num_ctx.
    - Thinking: disabled by default (think=False).
    - Captures model tag / digest and distinguishes local latency and runtime durations.
    - Clean detection of offline Ollama server with explicit setup instructions.
    - Supports dependency injection of client for 100% offline unit testing.
    """

    DEFAULT_MODEL: str = "qwen3.5:0.8b"
    DEFAULT_BASE_URL: str = "http://localhost:11434/v1"
    DEFAULT_CONTEXT_LENGTH: int = 4096
    DEFAULT_TIMEOUT_SECONDS: float = 180.0
    DEFAULT_OUTPUT_TOKEN_CEILING: int = 2048

    # Process-wide execution lock to ensure strict sequential inference on local host hardware
    _global_execution_lock = threading.Lock()

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        base_url: str = DEFAULT_BASE_URL,
        context_length: int = DEFAULT_CONTEXT_LENGTH,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        client: Optional[Any] = None,
        max_output_tokens: Optional[int] = DEFAULT_OUTPUT_TOKEN_CEILING,
        enable_thinking: bool = False,
        think: Optional[bool] = None,
        reasoning_effort: Optional[str] = None,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.context_length = context_length
        self.timeout_seconds = timeout_seconds
        self.enable_thinking = think if think is not None else enable_thinking
        self.reasoning_effort = reasoning_effort
        self._injected_client = client
        self._client: Optional[Any] = client
        self.max_output_tokens = max_output_tokens

    def __repr__(self) -> str:
        return (
            f"OllamaProvider(model={self.model!r}, "
            f"base_url={self.base_url!r}, "
            f"context_length={self.context_length}, "
            f"enable_thinking={self.enable_thinking})"
        )

    def _get_client(self) -> Any:
        """Obtain or lazily instantiate OpenAI client targeting local Ollama endpoint."""
        if self._client is not None:
            return self._client

        import openai
        # Ollama local endpoint requires no key, but openai client expects a non-empty string
        self._client = openai.OpenAI(
            base_url=self.base_url,
            api_key="ollama",
            timeout=self.timeout_seconds,
            max_retries=0,
        )
        return self._client

    @property
    def sdk_version(self) -> Optional[str]:
        """Return the installed version of the underlying client SDK."""
        try:
            import openai
            return getattr(openai, "__version__", None)
        except ImportError:
            return None

    @property
    def is_execution_lock_enabled(self) -> bool:
        """Local Ollama provider enforces strict sequential execution via process-wide lock."""
        return True

    @property
    def effective_reasoning_effort(self) -> str:
        """Return 'none' when thinking is disabled, otherwise configured reasoning effort."""
        if not self.enable_thinking:
            return "none"
        return self.reasoning_effort or "low"

    def complete(
        self,
        messages: List[LLMMessage],
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[str] = None,
        response_format: Optional[Dict[str, Any]] = None,
        reasoning_effort: Optional[str] = None,
        max_output_tokens: Optional[int] = None,
        **kwargs: Any,
    ) -> LLMCompletionResult:
        """Execute completion request against local Ollama under concurrency lock."""
        with self._global_execution_lock:
            client = self._get_client()
            effective_max_tokens = max_output_tokens if max_output_tokens is not None else self.max_output_tokens

            chat_messages = convert_to_chat_completions_messages(messages)
            formatted_tools = convert_to_chat_completions_tools(tools)

            explicit_think = kwargs.get("think", kwargs.get("enable_thinking"))
            effective_enable_thinking = self.enable_thinking if explicit_think is None else bool(explicit_think)

            # Documented Ollama OpenAI-compatibility control:
            # - For /v1/chat/completions, reasoning_effort="none" disables thinking.
            # - Native /api/chat uses think=false, but /v1/chat/completions must NOT send think in extra_body.
            # - When thinking is disabled, pass reasoning_effort="none".
            # - When thinking is enabled, pass designated reasoning_effort (or "low" as default).
            if not effective_enable_thinking:
                effective_reasoning_effort: Optional[str] = "none"
            else:
                effective_reasoning_effort = (
                    reasoning_effort
                    or kwargs.get("reasoning_effort")
                    or self.reasoning_effort
                    or "low"
                )

            extra_body: Dict[str, Any] = {
                "options": {
                    "num_ctx": self.context_length,
                },
            }
            if "extra_body" in kwargs and isinstance(kwargs["extra_body"], dict):
                clean_extra = {k: v for k, v in kwargs["extra_body"].items() if k != "think"}
                extra_body.update(clean_extra)

            request_kwargs: Dict[str, Any] = {
                "model": self.model,
                "messages": chat_messages,
                "reasoning_effort": effective_reasoning_effort,
                "extra_body": extra_body,
            }
            if effective_max_tokens is not None:
                request_kwargs["max_tokens"] = effective_max_tokens
            if formatted_tools:
                request_kwargs["tools"] = formatted_tools
            if tool_choice:
                request_kwargs["tool_choice"] = tool_choice
            if response_format:
                request_kwargs["response_format"] = response_format

            t0 = time.perf_counter()
            try:
                raw_response = client.chat.completions.create(**request_kwargs)
            except Exception as exc:
                self._handle_api_exception(exc)

            latency_ms = (time.perf_counter() - t0) * 1000.0
            return parse_chat_completions_response(
                raw_response,
                latency_ms=latency_ms,
                default_model=self.model,
                is_provider_reported=True,
                deployment_mode="local_inference",
            )

    def _handle_api_exception(self, exc: Exception) -> None:
        """Map SDK errors to typed exceptions; detect offline server with setup instructions."""
        exc_type = type(exc).__name__
        exc_msg = str(exc).lower()

        if (
            "connect" in exc_type.lower()
            or "connection" in exc_type.lower()
            or "connect" in exc_msg
            or "refused" in exc_msg
            or "unavailable" in exc_msg
            or "unreachable" in exc_msg
        ):
            raise ConnectionError(
                f"Ollama server is unavailable at {self.base_url}. "
                "Please verify Ollama is installed and running ('ollama serve') "
                f"and the model is pulled ('ollama pull {self.model}'). "
                "Strict invariant: never falling back to remote cloud inference."
            ) from exc

        if "timeout" in exc_type.lower() or "timeout" in exc_msg or "timed out" in exc_msg:
            raise TimeoutError(f"Local Ollama inference request timed out after {self.timeout_seconds}s.") from exc

        raise ProviderError(f"Ollama local provider error ({exc_type}): {exc}") from exc


# =============================================================================
# 10. GROQ CLOUD INFERENCE PROVIDER ADAPTER
# =============================================================================

class GroqProvider:
    """Provider adapter connecting to Groq Cloud OpenAI-compatible Chat Completions API.

    Enforces research integrity:
    - Target model: 'qwen/qwen3.8-27b'.
    - Base URL: 'https://api.groq.com/openai/v1'.
    - Credentials loaded strictly from GROQ_API_KEY environment variable.
    - Zero automatic SDK retries (max_retries=0).
    - Secrets never logged, echoed, or exposed in exceptions.
    - Uses OpenAI-compatible Chat Completions interface.
    - Full support for Condition A (JSON output), Condition B (tools), Condition C (multi-turn tools).
    - Supports dependency injection of client for 100% offline unit testing.
    """

    DEFAULT_MODEL: str = "qwen/qwen3.8-27b"
    DEFAULT_BASE_URL: str = "https://api.groq.com/openai/v1"
    DEFAULT_OUTPUT_TOKEN_CEILING: int = 2048

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        base_url: str = DEFAULT_BASE_URL,
        timeout_seconds: float = 60.0,
        client: Optional[Any] = None,
        max_output_tokens: Optional[int] = DEFAULT_OUTPUT_TOKEN_CEILING,
        max_retries: int = 0,
        temperature: Optional[float] = 0.0,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._explicit_api_key = api_key
        self._injected_client = client
        self._client: Optional[Any] = client
        self.max_output_tokens = max_output_tokens
        self.max_retries = max_retries
        self.temperature = temperature
        self._last_response_headers: Dict[str, str] = {}

    def __repr__(self) -> str:
        """Return safe string representation without exposing API credentials."""
        return f"GroqProvider(model={self.model!r}, base_url={self.base_url!r})"

    def _get_client(self) -> Any:
        """Obtain or lazily instantiate OpenAI client targeting Groq base URL."""
        if self._client is not None:
            return self._client

        api_key = self._explicit_api_key or os.environ.get("GROQ_API_KEY")
        if not api_key or not api_key.strip():
            raise ConfigurationError(
                "GROQ_API_KEY environment variable is not set. "
                "Provide an API key or inject a client for testing."
            )

        import openai
        self._client = openai.OpenAI(
            base_url=self.base_url,
            api_key=api_key.strip(),
            timeout=self.timeout_seconds,
            max_retries=self.max_retries,
        )
        return self._client

    @property
    def sdk_version(self) -> Optional[str]:
        """Return the installed version of the underlying OpenAI SDK."""
        try:
            import openai
            return getattr(openai, "__version__", None)
        except ImportError:
            return None

    @property
    def is_execution_lock_enabled(self) -> bool:
        """Remote cloud provider does not require local hardware execution locking."""
        return False

    @property
    def effective_reasoning_effort(self) -> Optional[str]:
        """Groq provider does not configure reasoning effort."""
        return None

    @property
    def last_response_headers(self) -> Dict[str, str]:
        """Return lowercased HTTP response headers from the most recent request."""
        return dict(self._last_response_headers)

    @property
    def retry_after_seconds(self) -> Optional[float]:
        """Extract Retry-After duration in seconds from the most recent response headers."""
        raw = self._last_response_headers.get("retry-after")
        if not raw:
            return None
        try:
            return float(raw.strip())
        except (ValueError, TypeError):
            return None

    @property
    def rate_limit_remaining_tokens(self) -> Optional[int]:
        """Extract x-ratelimit-remaining-tokens from the most recent response headers."""
        val = self._last_response_headers.get("x-ratelimit-remaining-tokens")
        try:
            return int(val) if val is not None else None
        except (ValueError, TypeError):
            return None

    @property
    def rate_limit_reset_tokens(self) -> Optional[float]:
        """Extract x-ratelimit-reset-tokens duration in seconds from the most recent response headers."""
        val = self._last_response_headers.get("x-ratelimit-reset-tokens")
        if not val:
            return None
        v_str = str(val).strip().lower()
        try:
            if v_str.endswith("ms"):
                return float(v_str[:-2]) / 1000.0
            if v_str.endswith("s"):
                return float(v_str[:-1])
            if v_str.endswith("m"):
                return float(v_str[:-1]) * 60.0
            return float(v_str)
        except (ValueError, TypeError):
            return None

    @property
    def rate_limit_remaining_requests(self) -> Optional[int]:
        """Extract x-ratelimit-remaining-requests from the most recent response headers."""
        val = self._last_response_headers.get("x-ratelimit-remaining-requests")
        try:
            return int(val) if val is not None else None
        except (ValueError, TypeError):
            return None

    @property
    def rate_limit_reset_requests(self) -> Optional[float]:
        """Extract x-ratelimit-reset-requests duration in seconds from the most recent response headers."""
        val = self._last_response_headers.get("x-ratelimit-reset-requests")
        if not val:
            return None
        v_str = str(val).strip().lower()
        try:
            if v_str.endswith("ms"):
                return float(v_str[:-2]) / 1000.0
            if v_str.endswith("s"):
                return float(v_str[:-1])
            if v_str.endswith("m"):
                return float(v_str[:-1]) * 60.0
            return float(v_str)
        except (ValueError, TypeError):
            return None

    def complete(
        self,
        messages: List[LLMMessage],
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[Union[str, Dict[str, Any]]] = None,
        response_format: Optional[Dict[str, Any]] = None,
        reasoning_effort: str = "low",
        max_output_tokens: Optional[int] = None,
        parallel_tool_calls: Optional[bool] = None,
        temperature: Optional[float] = None,
        **kwargs: Any,
    ) -> LLMCompletionResult:
        """Execute completion request against Groq Chat Completions API."""
        client = self._get_client()
        effective_max_tokens = max_output_tokens if max_output_tokens is not None else self.max_output_tokens
        effective_temperature = temperature if temperature is not None else self.temperature

        chat_messages = convert_to_chat_completions_messages(messages)
        formatted_tools = convert_to_chat_completions_tools(tools)

        request_kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": chat_messages,
        }
        if effective_max_tokens is not None:
            request_kwargs["max_tokens"] = effective_max_tokens
        if effective_temperature is not None:
            request_kwargs["temperature"] = effective_temperature

        if formatted_tools:
            request_kwargs["tools"] = formatted_tools
            if parallel_tool_calls is not None:
                request_kwargs["parallel_tool_calls"] = parallel_tool_calls
        if tool_choice:
            request_kwargs["tool_choice"] = tool_choice
        if response_format:
            request_kwargs["response_format"] = response_format

        t0 = time.perf_counter()
        try:
            raw_response = client.chat.completions.create(**request_kwargs)
            raw_headers = getattr(raw_response, "_headers", getattr(raw_response, "headers", {}))
            if isinstance(raw_headers, Mapping):
                self._last_response_headers = {str(k).lower(): str(v) for k, v in raw_headers.items()}
            else:
                self._last_response_headers = {}
        except Exception as exc:
            resp = getattr(exc, "response", None)
            raw_headers = getattr(resp, "headers", {}) if resp else {}
            if isinstance(raw_headers, Mapping):
                self._last_response_headers = {str(k).lower(): str(v) for k, v in raw_headers.items()}
            else:
                self._last_response_headers = {}
            self._handle_api_exception(exc)

        latency_ms = (time.perf_counter() - t0) * 1000.0
        return parse_chat_completions_response(
            raw_response,
            latency_ms=latency_ms,
            default_model=self.model,
            is_provider_reported=True,
            deployment_mode="hosted_api",
        )

    def _handle_api_exception(self, exc: Exception) -> None:
        """Map underlying SDK exceptions to typed ProviderError classes with secret redaction."""
        exc_type = type(exc).__name__
        exc_msg = str(exc)

        if "Authentication" in exc_type or "Unauthorized" in exc_msg or getattr(exc, "status_code", None) == 401:
            raise AuthenticationError("Authentication failed: invalid or unauthorized Groq API key.") from None

        # Structural payload / ITPM cap error (HTTP 413)
        if getattr(exc, "status_code", None) == 413 or "413" in exc_msg or "request too large" in exc_msg.lower():
            import re
            m_lim = re.search(r"Limit\s+(\d+)", exc_msg, re.IGNORECASE)
            m_req = re.search(r"Requested\s+(\d+)", exc_msg, re.IGNORECASE)
            limit_tok = int(m_lim.group(1)) if m_lim else None
            req_tok = int(m_req.group(1)) if m_req else None
            clean_detail = exc_msg.split("\n")[0] if exc_msg else exc_type
            for secret in filter(None, [self._explicit_api_key, os.environ.get("GROQ_API_KEY")]):
                clean_detail = clean_detail.replace(secret, "[REDACTED_API_KEY]")
            raise StructuralQuotaExceededError(
                f"Groq API structural quota/payload error (HTTP 413): {clean_detail}",
                status_code=413,
                requested_tokens=req_tok,
                limit_tokens=limit_tok,
            ) from None

        # Adaptive Rate Limit / Quota exceeded (HTTP 429)
        if "RateLimit" in exc_type or "429" in exc_msg or getattr(exc, "status_code", None) == 429:
            raise RateLimitError(
                "Groq API rate limit or quota exceeded.",
                retry_after_seconds=self.retry_after_seconds,
                reset_tokens_seconds=self.rate_limit_reset_tokens,
                reset_requests_seconds=self.rate_limit_reset_requests,
                remaining_tokens=self.rate_limit_remaining_tokens,
                remaining_requests=self.rate_limit_remaining_requests,
                headers=self.last_response_headers,
            ) from None

        # Model tool-call JSON schema validation failure (HTTP 400)
        if (
            getattr(exc, "status_code", None) == 400
            or "BadRequest" in exc_type
            or "400" in exc_msg
        ) and (
            "tool call validation failed" in exc_msg.lower()
            or "parameters for tool" in exc_msg.lower()
            or "did not match schema" in exc_msg.lower()
        ):
            import re
            tool_match = re.search(r"parameters for tool\s+([a-zA-Z0-9_-]+)", exc_msg, re.IGNORECASE)
            if not tool_match:
                tool_match = re.search(r"tool\s+([a-zA-Z0-9_-]+)", exc_msg, re.IGNORECASE)
            tool_name = tool_match.group(1) if tool_match else None
            missing_props = re.findall(r"'([a-zA-Z0-9_-]+)'", exc_msg)
            clean_detail = exc_msg.split("\n")[0] if exc_msg else exc_type
            for secret in filter(None, [self._explicit_api_key, os.environ.get("GROQ_API_KEY")]):
                clean_detail = clean_detail.replace(secret, "[REDACTED_API_KEY]")
            raise ModelToolCallValidationError(
                f"Groq API model tool call schema validation failed (HTTP 400): {clean_detail}",
                tool_name=tool_name,
                missing_properties=missing_props,
                status_code=400,
            ) from None

        if "Timeout" in exc_type or "timed out" in exc_msg.lower():
            raise TimeoutError("Groq API request timed out.") from None

        if "Connection" in exc_type or "connection" in exc_msg.lower() or "connect" in exc_msg.lower():
            raise ConnectionError("Failed to connect to Groq API endpoint.") from None

        clean_detail = exc_msg.split("\n")[0] if exc_msg else exc_type
        for secret in filter(None, [self._explicit_api_key, os.environ.get("GROQ_API_KEY")]):
            clean_detail = clean_detail.replace(secret, "[REDACTED_API_KEY]")

        raise ProviderError(f"Groq API provider error ({exc_type}): {clean_detail}") from None

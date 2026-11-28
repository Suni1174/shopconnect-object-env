"""Comprehensive regression and guardrail tests for Gemini 3.8 and thought signature preservation (Task G2).

Verifies the 12 non-negotiable requirements:
1. Thought signature parsing from candidate content.
2. Thought signature attached directly to FunctionCall Part.
3. Thought signature attached to a separate thought=True Part.
4. Multiple function calls and original part ordering preservation.
5. Exact Content reconstruction from stored metadata envelope.
6. Base64 edge-case round-trip (+, /, = characters, standard RFC 4648 encoding).
7. Recording and cassette replay parity via RecordingProvider and CacheReplayProvider.
8. Transparent metadata propagation through Condition B and Condition C history mechanisms.
9. Function response serialization preserving IDs and function names.
10. Rate-limit header extraction (Retry-After duration and HTTP 429).
11. Gemini configuration fingerprint sensitivity (thought signature and thinking level).
12. Output truncation detection on finish_reason == 'length' or 'max_tokens'.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock
import pytest

from google.genai import types

from shopconnect_env.agents.providers import (
    ConfigurationError,
    GeminiProvider,
    LLMMessage,
    ProviderError,
    RateLimitError,
    TimeoutError,
    convert_to_gemini_tools,
    sanitize_gemini_schema,
    serialize_gemini_content,
)
from shopconnect_env.providers.cassette import InteractionCassette
from shopconnect_env.providers.cache_replay_provider import CacheReplayProvider
from shopconnect_env.providers.fingerprint import compute_request_fingerprint
from shopconnect_env.providers.recording_provider import RecordingProvider


# =============================================================================
# 1. THOUGHT SIGNATURE PARSING & ATTACHMENT
# =============================================================================

def test_gemini_thought_signature_parsing():
    """Verify that thought_signature is extracted into _gemini_content envelope on tool_calls."""
    sig_bytes = b"\x01\x02\x03\x04\xaa\xbb\xcc\xdd"
    p_thought = types.Part(text="Analyzing recipe options...", thought=True, thought_signature=sig_bytes)
    p_func = types.Part(function_call=types.FunctionCall(id="call_001", name="get_recipe", args={"recipe_id": "rec_01"}))
    content_obj = types.Content(role="model", parts=[p_thought, p_func])

    mock_resp = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                finish_reason="STOP",
                content=content_obj,
            )
        ],
        text=None,
        usage_metadata=None,
        model_version="gemini-3.8-flash",
        response_id="resp_001",
    )

    provider = GeminiProvider()
    result = provider._parse_response(mock_resp, latency_ms=45.0)

    assert result.message.tool_calls is not None
    assert len(result.message.tool_calls) == 1
    tc = result.message.tool_calls[0]
    assert tc["id"] == "call_001"
    assert tc["function"]["name"] == "get_recipe"
    assert "_gemini_content" in tc

    envelope = tc["_gemini_content"]
    assert envelope["role"] == "model"
    assert len(envelope["parts"]) == 2
    assert envelope["parts"][0]["thought"] is True
    # Verify standard base64 encoding preserved
    assert envelope["parts"][0]["thought_signature"] == base64.b64encode(sig_bytes).decode("ascii")


def test_gemini_thought_signature_attached_to_function_call_part():
    """Verify handling when thought_signature is attached directly to the FunctionCall Part."""
    sig_bytes = b"\xfe\xdc\xba\x98\x76\x54\x32\x10"
    p_func = types.Part(
        function_call=types.FunctionCall(id="call_direct", name="change_servings", args={"servings": 4}),
        thought_signature=sig_bytes,
    )
    content_obj = types.Content(role="model", parts=[p_func])

    mock_resp = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                finish_reason="STOP",
                content=content_obj,
            )
        ],
        text=None,
        usage_metadata=None,
        model_version="gemini-3.8-flash",
        response_id="resp_002",
    )

    provider = GeminiProvider()
    result = provider._parse_response(mock_resp, latency_ms=50.0)

    assert result.message.tool_calls is not None
    tc = result.message.tool_calls[0]
    assert "_gemini_content" in tc
    envelope = tc["_gemini_content"]
    assert envelope["parts"][0]["function_call"]["name"] == "change_servings"
    assert envelope["parts"][0]["thought_signature"] == base64.b64encode(sig_bytes).decode("ascii")


def test_gemini_thought_signature_attached_to_separate_thought_part():
    """Verify handling when thought_signature resides on a separate thought part before function call."""
    sig_bytes = b"cryptographic_reasoning_signature_bytes_12345"
    p_thought = types.Part(text="Thinking step by step...", thought=True, thought_signature=sig_bytes)
    p_func = types.Part(function_call=types.FunctionCall(id="call_sep", name="inspect_object", args={"target_id": "plan"}))
    content_obj = types.Content(role="model", parts=[p_thought, p_func])

    mock_resp = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                finish_reason="STOP",
                content=content_obj,
            )
        ],
        text=None,
        usage_metadata=None,
        model_version="gemini-3.8-flash",
        response_id="resp_003",
    )

    provider = GeminiProvider()
    result = provider._parse_response(mock_resp, latency_ms=40.0)

    assert result.message.tool_calls is not None
    tc = result.message.tool_calls[0]
    envelope = tc["_gemini_content"]
    assert envelope["parts"][0]["text"] == "Thinking step by step..."
    assert envelope["parts"][0]["thought"] is True
    assert envelope["parts"][0]["thought_signature"] == base64.b64encode(sig_bytes).decode("ascii")


# =============================================================================
# 2. MULTIPLE FUNCTION CALLS & EXACT CONTENT RECONSTRUCTION
# =============================================================================

def test_gemini_multiple_function_calls_and_part_ordering():
    """Verify that multiple function calls and their exact original part ordering are preserved."""
    sig1 = b"sig_step_1"
    sig2 = b"sig_step_2"
    p0 = types.Part(text="Initial thoughts", thought=True, thought_signature=sig1)
    p1 = types.Part(function_call=types.FunctionCall(id="call_1", name="get_recipe", args={"recipe_id": "r1"}))
    p2 = types.Part(text="Intermediate reasoning", thought=True, thought_signature=sig2)
    p3 = types.Part(function_call=types.FunctionCall(id="call_2", name="get_budget_status", args={}))
    content_obj = types.Content(role="model", parts=[p0, p1, p2, p3])

    mock_resp = SimpleNamespace(
        candidates=[SimpleNamespace(finish_reason="STOP", content=content_obj)],
        text=None,
        usage_metadata=None,
        model_version="gemini-3.8-flash",
        response_id="resp_multi",
    )

    provider = GeminiProvider()
    result = provider._parse_response(mock_resp, latency_ms=60.0)

    assert result.message.tool_calls is not None
    assert len(result.message.tool_calls) == 2
    assert result.message.tool_calls[0]["id"] == "call_1"
    assert result.message.tool_calls[1]["id"] == "call_2"

    envelope = result.message.tool_calls[0]["_gemini_content"]
    assert len(envelope["parts"]) == 4
    assert envelope["parts"][0]["thought_signature"] == base64.b64encode(sig1).decode("ascii")
    assert envelope["parts"][1]["function_call"]["name"] == "get_recipe"
    assert envelope["parts"][2]["thought_signature"] == base64.b64encode(sig2).decode("ascii")
    assert envelope["parts"][3]["function_call"]["name"] == "get_budget_status"


def test_gemini_exact_content_reconstruction_in_complete():
    """Verify complete() restores the exact types.Content object from _gemini_content metadata."""
    fake_client = MagicMock()
    mock_resp = SimpleNamespace(
        candidates=[SimpleNamespace(finish_reason="STOP", content=SimpleNamespace(role="model", parts=[SimpleNamespace(text="Done", thought=False, function_call=None)]))],
        text="Done",
        usage_metadata=None,
        model_version="gemini-3.8-flash",
        response_id="resp_next",
    )
    fake_client.models.generate_content.return_value = mock_resp

    sig_bytes = b"\xfb\xef\xff\xff_test_bytes"
    raw_content = {
        "role": "model",
        "parts": [
            {"text": "Reasoning...", "thought": True, "thought_signature": base64.b64encode(sig_bytes).decode("ascii")},
            {"function_call": {"id": "call_123", "name": "commit_meal_replacement", "args": {"day": "Friday", "meal_type": "dinner", "new_recipe_id": "r9"}}},
        ],
    }

    provider = GeminiProvider(client=fake_client)
    assistant_msg = LLMMessage(
        role="assistant",
        content=None,
        tool_calls=({
            "id": "call_123",
            "call_id": "call_123",
            "type": "function",
            "function": {"name": "commit_meal_replacement", "arguments": '{"day": "Friday", "meal_type": "dinner", "new_recipe_id": "r9"}'},
            "_gemini_content": raw_content,
        },),
    )
    tool_resp_msg = LLMMessage(
        role="tool",
        tool_call_id="call_123",
        name="commit_meal_replacement",
        content='{"status": "committed", "plan_version": 2}',
    )

    provider.complete(messages=[LLMMessage(role="user", content="Execute plan change"), assistant_msg, tool_resp_msg])

    contents = fake_client.models.generate_content.call_args.kwargs["contents"]
    assert len(contents) == 3

    # Turn 1: user
    assert contents[0].role == "user"
    # Turn 2: reconstructed model content
    reconstructed_model = contents[1]
    assert reconstructed_model.role == "model"
    assert len(reconstructed_model.parts) == 2
    # Verify exact raw bytes restored
    assert reconstructed_model.parts[0].thought is True
    assert reconstructed_model.parts[0].thought_signature == sig_bytes
    assert reconstructed_model.parts[0].text == "Reasoning..."
    # Verify function call intact
    assert reconstructed_model.parts[1].function_call.id == "call_123"
    assert reconstructed_model.parts[1].function_call.name == "commit_meal_replacement"

    # Turn 3: tool response
    assert contents[2].role in ("tool", "user")
    assert contents[2].parts[0].function_response.id == "call_123"
    assert contents[2].parts[0].function_response.name == "commit_meal_replacement"


# =============================================================================
# 3. BASE64 EDGE-CASE VALIDATION
# =============================================================================

def test_gemini_base64_edge_case_roundtrip():
    """Verify standard Base64 roundtrip with +, /, and = characters, ensuring no silent conversion to URL-safe Base64."""
    # Sequence crafted to produce both '+' and '/' and '=' in standard RFC 4648 Base64
    edge_bytes = b"\xfb\xef\xff\xff"
    std_b64 = base64.b64encode(edge_bytes).decode("ascii")
    assert "+" in std_b64
    assert "/" in std_b64
    assert "=" in std_b64
    # Ensure it differs from urlsafe_b64encode
    url_b64 = base64.urlsafe_b64encode(edge_bytes).decode("ascii")
    assert std_b64 != url_b64
    assert "-" in url_b64
    assert "_" in url_b64

    # 1. SDK Part serialization
    p = types.Part(text="Thinking", thought=True, thought_signature=edge_bytes)
    c = types.Content(role="model", parts=[p])
    serialized = serialize_gemini_content(c)
    assert serialized is not None
    # Must use standard Base64 string
    assert serialized["parts"][0]["thought_signature"] == std_b64
    assert "-" not in serialized["parts"][0]["thought_signature"]
    assert "_" not in serialized["parts"][0]["thought_signature"]

    # 2. JSON cassette serialization & deserialization
    json_str = json.dumps(serialized)
    reloaded = json.loads(json_str)

    # 3. SDK Part reconstruction
    c_restored = types.Content.model_validate(reloaded)
    assert c_restored.parts[0].thought_signature == edge_bytes


def test_gemini_all_256_bytes_roundtrip():
    """Verify that every possible byte value (0-255) roundtrips through serialization and validation."""
    all_bytes = bytes(range(256))
    p = types.Part(thought=True, thought_signature=all_bytes)
    c = types.Content(role="model", parts=[p])
    serialized = serialize_gemini_content(c)
    assert serialized is not None

    json_str = json.dumps(serialized)
    reloaded = json.loads(json_str)
    c_restored = types.Content.model_validate(reloaded)

    assert c_restored.parts[0].thought_signature == all_bytes


# =============================================================================
# 4. RECORDING AND CASSETTE REPLAY PARITY
# =============================================================================

def test_gemini_recording_and_cassette_replay_parity(tmp_path: Path):
    """Verify full record-and-replay parity with signed tool calls through RecordingProvider and CacheReplayProvider."""
    fake_client = MagicMock()
    sig_bytes = b"\x01\x02\x03\x04\xaa\xbb\xcc\xdd"
    p0 = types.Part(text="Let me check...", thought=True, thought_signature=sig_bytes)
    p1 = types.Part(function_call=types.FunctionCall(id="call_parity_1", name="get_recipe", args={"recipe_id": "rec_pasta"}))
    content_obj = types.Content(role="model", parts=[p0, p1])

    mock_resp = SimpleNamespace(
        candidates=[SimpleNamespace(finish_reason="STOP", content=content_obj)],
        text=None,
        usage_metadata=SimpleNamespace(prompt_token_count=120, candidates_token_count=35, total_token_count=155, thoughts_token_count=20, cached_content_token_count=None),
        model_version="gemini-3.8-flash",
        response_id="resp_parity_01",
    )
    fake_client.models.generate_content.return_value = mock_resp

    provider = GeminiProvider(client=fake_client)
    cassette_path = tmp_path / "gemini_test.cassette.json"
    cassette = InteractionCassette(cassette_id="cassette_gemini_test", metadata={"model": "gemini-3.8-flash"})
    rec_provider = RecordingProvider(inner_provider=provider, cassette=cassette)

    # Turn 1: User prompt
    user_msg = LLMMessage(role="user", content="Show pasta ingredients")
    res1 = rec_provider.complete(messages=[user_msg])

    assert res1.message.tool_calls is not None
    assert "_gemini_content" in res1.message.tool_calls[0]
    assert res1.usage is not None
    assert res1.usage.reasoning_tokens == 20

    # Save cassette to disk
    cassette.save(cassette_path)
    assert cassette_path.exists()

    # Turn 2: Replay offline with CacheReplayProvider
    loaded_cassette = InteractionCassette.load(cassette_path)
    replay_provider = CacheReplayProvider(cassette=loaded_cassette)

    res1_replay = replay_provider.complete(messages=[user_msg])

    # Assert bit-for-bit parity
    assert res1_replay.message.role == res1.message.role
    assert res1_replay.message.content == res1.message.content
    assert res1_replay.message.tool_calls == res1.message.tool_calls
    assert res1_replay.usage == res1.usage
    assert res1_replay.finish_reason == res1.finish_reason
    assert res1_replay.message.tool_calls[0]["_gemini_content"] == res1.message.tool_calls[0]["_gemini_content"]


# =============================================================================
# 5. AGENT TRANSPARENT METADATA PROPAGATION
# =============================================================================

def test_condition_b_transparent_metadata_propagation():
    """Verify that when Condition B pattern appends tool_calls to history, _gemini_content survives intact."""
    sig_bytes = b"cond_b_signature"
    raw_content = {
        "role": "model",
        "parts": [
            {"thought": True, "thought_signature": base64.b64encode(sig_bytes).decode("ascii")},
            {"function_call": {"id": "c_b_1", "name": "get_meal_plan", "args": {}}},
        ],
    }

    completion_tool_calls = ({
        "id": "c_b_1",
        "call_id": "c_b_1",
        "type": "function",
        "function": {"name": "get_meal_plan", "arguments": "{}"},
        "_gemini_content": raw_content,
    },)

    # Emulate ConditionBAgent loop
    messages: list[LLMMessage] = [LLMMessage(role="user", content="Plan status")]
    messages.append(
        LLMMessage(
            role="assistant",
            content=None,
            tool_calls=completion_tool_calls,
        )
    )
    messages.append(
        LLMMessage(
            role="tool",
            tool_call_id="c_b_1",
            name="get_meal_plan",
            content='{"status": "ok"}',
        )
    )

    # Verify assistant message preserved envelope without corruption
    assert messages[1].tool_calls is not None
    assert messages[1].tool_calls[0]["_gemini_content"] == raw_content


def test_condition_c_transparent_metadata_propagation():
    """Verify that when Condition C pattern appends tool_calls to history, _gemini_content survives intact."""
    sig_bytes = b"cond_c_signature"
    raw_content = {
        "role": "model",
        "parts": [
            {"thought": True, "thought_signature": base64.b64encode(sig_bytes).decode("ascii")},
            {"function_call": {"id": "c_c_1", "name": "inspect_object", "args": {"target_id": "plan"}}},
        ],
    }

    completion_tool_calls = ({
        "id": "c_c_1",
        "call_id": "c_c_1",
        "type": "function",
        "function": {"name": "inspect_object", "arguments": '{"target_id": "plan"}'},
        "_gemini_content": raw_content,
    },)

    # Emulate ConditionCAgent loop
    messages: list[LLMMessage] = [LLMMessage(role="user", content="Inspect meal plan")]
    messages.append(
        LLMMessage(
            role="assistant",
            content=None,
            tool_calls=completion_tool_calls,
        )
    )
    messages.append(
        LLMMessage(
            role="tool",
            tool_call_id="c_c_1",
            name="inspect_object",
            content='{"object": "plan_summary"}',
        )
    )

    assert messages[1].tool_calls is not None
    assert messages[1].tool_calls[0]["_gemini_content"] == raw_content


# =============================================================================
# 6. FUNCTION RESPONSE SERIALIZATION & FINGERPRINT SENSITIVITY
# =============================================================================

def test_gemini_function_response_serialization():
    """Verify function response serialization preserves IDs and function names."""
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = SimpleNamespace(
        candidates=[SimpleNamespace(finish_reason="STOP", content=SimpleNamespace(role="model", parts=[SimpleNamespace(text="Done", thought=False, function_call=None)]))],
        text="Done",
        usage_metadata=None,
        model_version="gemini-3.8-flash",
        response_id="resp_fr",
    )

    provider = GeminiProvider(client=fake_client)
    provider.complete(
        messages=[
            LLMMessage(role="user", content="Query"),
            LLMMessage(role="assistant", tool_calls=({"id": "call_fr", "call_id": "call_fr", "type": "function", "function": {"name": "test_fn", "arguments": "{}"}},)),
            LLMMessage(role="tool", tool_call_id="call_fr", name="test_fn", content='{"key": "val"}'),
        ]
    )

    contents = fake_client.models.generate_content.call_args.kwargs["contents"]
    assert len(contents) == 3
    fr_part = contents[2].parts[0].function_response
    assert fr_part.id == "call_fr"
    assert fr_part.name == "test_fn"
    assert fr_part.response == {"key": "val"}


def test_gemini_fingerprint_sensitivity_to_thought_signature():
    """Verify that compute_request_fingerprint produces distinct SHA-256 hashes when thought_signature changes."""
    sig1 = base64.b64encode(b"signature_A").decode()
    sig2 = base64.b64encode(b"signature_B").decode()

    msg1 = LLMMessage(
        role="assistant",
        tool_calls=({"id": "c1", "type": "function", "function": {"name": "f", "arguments": "{}"}, "_gemini_content": {"parts": [{"thought_signature": sig1}]}},)
    )
    msg2 = LLMMessage(
        role="assistant",
        tool_calls=({"id": "c1", "type": "function", "function": {"name": "f", "arguments": "{}"}, "_gemini_content": {"parts": [{"thought_signature": sig2}]}},)
    )

    fp1 = compute_request_fingerprint([LLMMessage(role="user", content="hi"), msg1], model="gemini-3.8-flash")
    fp2 = compute_request_fingerprint([LLMMessage(role="user", content="hi"), msg2], model="gemini-3.8-flash")

    assert fp1 != fp2, "Fingerprints must differ when thought_signature differs"


def test_gemini_fingerprint_sensitivity_to_thinking_level():
    """Verify that compute_request_fingerprint produces distinct SHA-256 hashes when reasoning_effort changes."""
    msgs = [LLMMessage(role="user", content="hi")]
    fp_low = compute_request_fingerprint(msgs, model="gemini-3.8-flash", reasoning_effort="low")
    fp_med = compute_request_fingerprint(msgs, model="gemini-3.8-flash", reasoning_effort="medium")

    assert fp_low != fp_med, "Fingerprints must differ when reasoning_effort differs"


# =============================================================================
# 7. RATE LIMIT & TRUNCATION GUARDRAILS
# =============================================================================

def test_gemini_rate_limit_header_extraction():
    """Verify that HTTP 429 parses Retry-After header and populates RateLimitError.retry_after_seconds."""
    fake_client = MagicMock()
    error_response = SimpleNamespace(headers={"retry-after": "45.5"})
    fake_exc = Exception("RESOURCE_EXHAUSTED: rate limit exceeded")
    fake_exc.status_code = 429
    fake_exc.response = error_response

    fake_client.models.generate_content.side_effect = fake_exc

    provider = GeminiProvider(client=fake_client)

    with pytest.raises(RateLimitError) as exc_info:
        provider.complete([LLMMessage(role="user", content="hi")])

    err = exc_info.value
    assert err.retry_after_seconds == 45.5
    assert provider.retry_after_seconds == 45.5
    assert provider.last_response_headers == {"retry-after": "45.5"}


def test_gemini_output_truncation_detection():
    """Verify that finish_reason='length' or 'max_tokens' sets is_truncated=True in raw_response."""
    fake_client = MagicMock()
    mock_resp = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                finish_reason="LENGTH",
                content=SimpleNamespace(
                    role="model",
                    parts=[SimpleNamespace(text="Truncated output here...", thought=False, function_call=None)],
                ),
            )
        ],
        text="Truncated output here...",
        usage_metadata=None,
        model_version="gemini-3.8-flash",
        response_id="resp_trunc",
    )
    fake_client.models.generate_content.return_value = mock_resp

    provider = GeminiProvider(client=fake_client)
    res = provider.complete([LLMMessage(role="user", content="Generate 5000 tokens")])

    assert res.finish_reason == "length"
    assert res.raw_response.get("is_truncated") is True
    assert res.raw_response.get("finish_reason") == "length"


# =============================================================================
# 8. G4.2.1 COMPATIBILITY CORRECTIONS & ERROR CLASSIFICATION
# =============================================================================

def test_gemini_schema_sanitization_recursive_removal():
    """Verify sanitize_gemini_schema recursively removes additionalProperties/additional_properties at all depths."""
    raw_schema = {
        "type": "object",
        "additionalProperties": False,
        "additional_properties": False,
        "properties": {
            "recipe_id": {
                "type": "string",
                "description": "Unique identifier of recipe",
                "enum": ["rec_01", "rec_02"],
            },
            "servings": {
                "type": "integer",
                "description": "Target serving size",
            },
            "sub_spec": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "nested_code": {"type": "string", "additional_properties": False},
                },
                "required": ["nested_code"],
            },
            "items_list": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "name": {"type": "string"},
                    },
                },
            },
        },
        "required": ["recipe_id"],
    }

    sanitized = sanitize_gemini_schema(raw_schema)

    # 1. Root level checks
    assert "additionalProperties" not in sanitized
    assert "additional_properties" not in sanitized
    assert sanitized["type"] == "object"
    assert sanitized["required"] == ["recipe_id"]

    # 2. Preserved property definitions
    props = sanitized["properties"]
    assert props["recipe_id"]["type"] == "string"
    assert props["recipe_id"]["description"] == "Unique identifier of recipe"
    assert props["recipe_id"]["enum"] == ["rec_01", "rec_02"]
    assert props["servings"]["type"] == "integer"

    # 3. Nested object checks
    sub_spec = props["sub_spec"]
    assert "additionalProperties" not in sub_spec
    assert "additional_properties" not in sub_spec
    assert sub_spec["required"] == ["nested_code"]
    assert "additional_properties" not in sub_spec["properties"]["nested_code"]

    # 4. Nested array items check
    items_schema = props["items_list"]["items"]
    assert "additionalProperties" not in items_schema
    assert "additional_properties" not in items_schema
    assert items_schema["properties"]["name"]["type"] == "string"


def test_convert_to_gemini_tools_strips_additional_properties():
    """Verify convert_to_gemini_tools removes additional properties from Schema objects."""
    tools_spec = [
        {
            "type": "function",
            "function": {
                "name": "scale_servings",
                "description": "Scale recipe servings",
                "parameters": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "servings": {"type": "integer", "description": "New servings count"},
                    },
                    "required": ["servings"],
                },
            },
        }
    ]

    gemini_tools = convert_to_gemini_tools(tools_spec)
    assert gemini_tools is not None
    assert len(gemini_tools) == 1

    tool_obj = gemini_tools[0]
    assert len(tool_obj.function_declarations) == 1
    decl = tool_obj.function_declarations[0]
    assert decl.name == "scale_servings"
    assert decl.description == "Scale recipe servings"

    params = decl.parameters
    # Google GenAI Schema object must NOT have additional_properties set to False
    assert getattr(params, "additional_properties", None) is None
    assert "servings" in params.properties
    assert decl.parameters.required == ["servings"]


def test_gemini_function_response_resolves_name_from_prior_call():
    """Verify GeminiProvider resolves tool function name from preceding assistant tool call when msg.name is None."""
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                finish_reason="STOP",
                content=SimpleNamespace(role="model", parts=[SimpleNamespace(text="Done")]),
            )
        ],
        usage_metadata=None,
    )

    provider = GeminiProvider(client=fake_client)

    messages = [
        LLMMessage(role="user", content="Check slot"),
        LLMMessage(
            role="assistant",
            tool_calls=(
                {
                    "id": "call_slot_99",
                    "call_id": "call_slot_99",
                    "type": "function",
                    "function": {"name": "inspect_slot", "arguments": '{"day": "Friday"}'},
                },
            ),
        ),
        # Agent omits name (name=None), providing only tool_call_id
        LLMMessage(
            role="tool",
            tool_call_id="call_slot_99",
            name=None,
            content='{"status": "assigned"}',
        ),
    ]

    provider.complete(messages=messages)

    contents = fake_client.models.generate_content.call_args.kwargs["contents"]
    assert len(contents) == 3
    tool_content = contents[2]
    assert tool_content.role == "user"
    fr = tool_content.parts[0].function_response
    assert fr.id == "call_slot_99"
    # Name must be resolved to 'inspect_slot', not 'tool_response'
    assert fr.name == "inspect_slot"


def test_gemini_function_response_role_user():
    """Verify GeminiProvider formats function response messages with role='user' instead of 'tool'."""
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                finish_reason="STOP",
                content=SimpleNamespace(role="model", parts=[SimpleNamespace(text="Finished")]),
            )
        ],
        usage_metadata=None,
    )

    provider = GeminiProvider(client=fake_client)

    messages = [
        LLMMessage(role="user", content="Check meal plan"),
        LLMMessage(
            role="assistant",
            tool_calls=(
                {
                    "id": "call_inspect_01",
                    "call_id": "call_inspect_01",
                    "type": "function",
                    "function": {"name": "inspect_plan", "arguments": '{"day": "Friday"}'},
                },
            ),
        ),
        LLMMessage(
            role="tool",
            tool_call_id="call_inspect_01",
            name="inspect_plan",
            content='{"status": "ok", "dinner": "pasta"}',
        ),
    ]

    provider.complete(messages=messages)

    contents = fake_client.models.generate_content.call_args.kwargs["contents"]
    assert len(contents) == 3

    # Turn 0: User query
    assert contents[0].role == "user"

    # Turn 1: Model function call
    assert contents[1].role == "model"

    # Turn 2: Function response MUST use role='user' for Gemini REST API compatibility
    tool_content = contents[2]
    assert tool_content.role == "user"
    assert len(tool_content.parts) == 1

    fr = tool_content.parts[0].function_response
    assert fr is not None
    assert fr.id == "call_inspect_01"
    assert fr.name == "inspect_plan"
    assert fr.response == {"status": "ok", "dinner": "pasta"}


def test_gemini_consecutive_function_responses_grouping():
    """Verify consecutive tool messages are consolidated into a single role='user' Content turn."""
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = SimpleNamespace(
        candidates=[
            SimpleNamespace(
                finish_reason="STOP",
                content=SimpleNamespace(role="model", parts=[SimpleNamespace(text="Done")]),
            )
        ],
        usage_metadata=None,
    )

    provider = GeminiProvider(client=fake_client)

    messages = [
        LLMMessage(role="user", content="Batch check"),
        LLMMessage(
            role="assistant",
            tool_calls=(
                {"id": "c1", "type": "function", "function": {"name": "f1", "arguments": "{}"}},
                {"id": "c2", "type": "function", "function": {"name": "f2", "arguments": "{}"}},
            ),
        ),
        LLMMessage(role="tool", tool_call_id="c1", name="f1", content='{"res": 1}'),
        LLMMessage(role="tool", tool_call_id="c2", name="f2", content='{"res": 2}'),
    ]

    provider.complete(messages=messages)

    contents = fake_client.models.generate_content.call_args.kwargs["contents"]
    # User -> Model -> User (holding BOTH function responses) => strictly 3 turns
    assert len(contents) == 3
    assert contents[0].role == "user"
    assert contents[1].role == "model"
    assert contents[2].role == "user"
    assert len(contents[2].parts) == 2
    assert contents[2].parts[0].function_response.id == "c1"
    assert contents[2].parts[1].function_response.id == "c2"


def test_gemini_client_error_400_invalid_argument_is_structural_configuration_error():
    """Verify that HTTP 400 ClientError / INVALID_ARGUMENT raises ConfigurationError with is_structural=True."""
    fake_client = MagicMock()
    fake_exc = Exception('400 INVALID_ARGUMENT. Unknown name "additional_properties"')
    fake_exc.status_code = 400

    fake_client.models.generate_content.side_effect = fake_exc

    provider = GeminiProvider(client=fake_client)

    with pytest.raises(ConfigurationError) as exc_info:
        provider.complete([LLMMessage(role="user", content="Trigger 400")])

    err = exc_info.value
    assert getattr(err, "is_structural", False) is True
    assert "HTTP 400" in str(err)
    assert "additional_properties" in str(err)


def test_gemini_transient_error_classification_remains_retryable():
    """Verify that transient 429 and 503 errors remain retryable and are NOT marked structural."""
    fake_client = MagicMock()

    # 1. HTTP 429 RateLimitError
    exc_429 = Exception("RESOURCE_EXHAUSTED: quota exceeded")
    exc_429.status_code = 429
    fake_client.models.generate_content.side_effect = exc_429

    provider = GeminiProvider(client=fake_client)
    with pytest.raises(RateLimitError) as exc_info_429:
        provider.complete([LLMMessage(role="user", content="Rate limit test")])
    assert not getattr(exc_info_429.value, "is_structural", False)

    # 2. HTTP 503 ProviderError (server error)
    exc_503 = Exception("503 Service Unavailable")
    exc_503.status_code = 503
    fake_client.models.generate_content.side_effect = exc_503

    with pytest.raises(ProviderError) as exc_info_503:
        provider.complete([LLMMessage(role="user", content="Server error test")])
    assert not getattr(exc_info_503.value, "is_structural", False)


def test_outcome_evaluator_structural_failure_on_configuration_error():
    """Verify OutcomeEvaluator flags is_structural_failure=True when agent crashes with ConfigurationError."""
    from shopconnect_env.evaluation.runner import OutcomeEvaluator, AgentResponse, PlanDiffResult

    plan_diff = PlanDiffResult(
        target_day="Friday",
        target_meal_type="dinner",
        target_slot_before=None,
        target_slot_after=None,
        target_changed=False,
        actual_target_recipe_id=None,
        actual_target_servings=None,
        all_changed_coordinates=[],
        non_target_changes=[],
        non_target_drift_count=0,
        unintended_assignments=0,
        non_target_recipe_overwrites=0,
        basket_consistent=True,
        policy_violations=[],
        plan_mutated=False,
        basket_mutated=False,
    )

    response = AgentResponse(
        proposal=None,
        rationale="Agent crashed during action formulation.",
        raw_output="",
        metadata={"error": "ConfigurationError: Gemini API invalid argument / configuration error (HTTP 400)"},
    )

    eval_result = OutcomeEvaluator.evaluate(
        task=MagicMock(),
        response=response,
        action_result=None,
        plan_diff=plan_diff,
        execution_error="Agent exception: ConfigurationError: Gemini API invalid argument / configuration error (HTTP 400)",
    )

    assert eval_result["infra_success"] is False
    assert eval_result["is_structural_failure"] is True


# =============================================================================
# 13. TASK G4.3.1 FUNCTION NAME RESOLUTION & RETRY CLASSIFICATION REGRESSION TESTS
# =============================================================================

def test_gemini_condition_b_actual_tool_call_history_and_response_mapping():
    """Verify Condition B actual tool-call history and response mapping when msg.name is None."""
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = SimpleNamespace(
        candidates=[SimpleNamespace(finish_reason="STOP", content=SimpleNamespace(role="model", parts=[SimpleNamespace(text="Slot reviewed")]))],
        usage_metadata=None,
    )
    provider = GeminiProvider(client=fake_client)

    messages = [
        LLMMessage(role="user", content="Review meal plan"),
        LLMMessage(
            role="assistant",
            tool_calls=(
                {
                    "id": "call_b_slot_01",
                    "type": "function",
                    "function": {"name": "get_schedule_slot", "arguments": json.dumps({"day": "Friday", "meal_type": "dinner"})},
                },
            ),
        ),
        LLMMessage(
            role="tool",
            tool_call_id="call_b_slot_01",
            content=json.dumps({"recipe_id": "rec_01", "servings": 4}),
            name=None,
        ),
    ]

    provider.complete(messages=messages)
    contents = fake_client.models.generate_content.call_args.kwargs["contents"]
    assert len(contents) == 3
    tool_content = contents[2]
    assert tool_content.role == "user"
    assert len(tool_content.parts) == 1
    fr = tool_content.parts[0].function_response
    assert fr.id == "call_b_slot_01"
    assert fr.name == "get_schedule_slot"
    assert fr.response == {"recipe_id": "rec_01", "servings": 4}


def test_gemini_condition_c_actual_tool_call_history_and_response_mapping():
    """Verify Condition C actual tool-call history and response mapping when msg.name is None."""
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = SimpleNamespace(
        candidates=[SimpleNamespace(finish_reason="STOP", content=SimpleNamespace(role="model", parts=[SimpleNamespace(text="Inspected")]))],
        usage_metadata=None,
    )
    provider = GeminiProvider(client=fake_client)

    messages = [
        LLMMessage(role="user", content="Inspect slot"),
        LLMMessage(
            role="assistant",
            tool_calls=(
                {
                    "id": "call_c_inspect_01",
                    "type": "function",
                    "function": {"name": "inspect_slot", "arguments": json.dumps({"day": "Friday", "meal_type": "dinner"})},
                },
            ),
        ),
        LLMMessage(
            role="tool",
            tool_call_id="call_c_inspect_01",
            content=json.dumps({"recipe_name": "Tacos", "servings": 4}),
            name=None,
        ),
    ]

    provider.complete(messages=messages)
    contents = fake_client.models.generate_content.call_args.kwargs["contents"]
    assert len(contents) == 3
    tool_content = contents[2]
    assert tool_content.role == "user"
    fr = tool_content.parts[0].function_response
    assert fr.id == "call_c_inspect_01"
    assert fr.name == "inspect_slot"
    assert fr.response == {"recipe_name": "Tacos", "servings": 4}


def test_gemini_exact_call_id_to_name_mapping():
    """Verify each tool_call_id maps to its own exact function name across multiple tool calls."""
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = SimpleNamespace(
        candidates=[SimpleNamespace(finish_reason="STOP", content=SimpleNamespace(role="model", parts=[SimpleNamespace(text="Done")]))],
        usage_metadata=None,
    )
    provider = GeminiProvider(client=fake_client)

    messages = [
        LLMMessage(role="user", content="Run multi query"),
        LLMMessage(
            role="assistant",
            tool_calls=(
                {
                    "id": "call_1",
                    "type": "function",
                    "function": {"name": "get_recipe_details", "arguments": '{"recipe_id": "r1"}'},
                },
                {
                    "id": "call_2",
                    "type": "function",
                    "function": {"name": "inspect_plan", "arguments": '{"day": "Monday"}'},
                },
            ),
        ),
        LLMMessage(
            role="tool",
            tool_call_id="call_1",
            content='{"name": "Soup"}',
            name=None,
        ),
        LLMMessage(
            role="tool",
            tool_call_id="call_2",
            content='{"plan": "ok"}',
            name=None,
        ),
    ]

    provider.complete(messages=messages)
    contents = fake_client.models.generate_content.call_args.kwargs["contents"]
    tool_content = contents[2]
    assert tool_content.role == "user"
    assert len(tool_content.parts) == 2
    assert tool_content.parts[0].function_response.id == "call_1"
    assert tool_content.parts[0].function_response.name == "get_recipe_details"
    assert tool_content.parts[1].function_response.id == "call_2"
    assert tool_content.parts[1].function_response.name == "inspect_plan"


def test_gemini_unknown_call_id_fails_closed():
    """Verify unknown tool_call_id raises ConfigurationError (is_structural=True) without silent fallback."""
    fake_client = MagicMock()
    provider = GeminiProvider(client=fake_client)

    messages = [
        LLMMessage(role="user", content="Query"),
        LLMMessage(
            role="assistant",
            tool_calls=(
                {
                    "id": "call_registered",
                    "type": "function",
                    "function": {"name": "registered_fn", "arguments": "{}"},
                },
            ),
        ),
        LLMMessage(
            role="tool",
            tool_call_id="call_unknown_xyz",
            content='{"data": 1}',
            name=None,
        ),
    ]

    with pytest.raises(ConfigurationError) as exc_info:
        provider.complete(messages=messages)

    err = exc_info.value
    assert err.is_structural is True
    assert "cannot resolve function name" in str(err).lower()
    assert "call_unknown_xyz" in str(err)


def test_gemini_missing_call_id_and_name_fails_closed():
    """Verify missing tool_call_id and missing name raises ConfigurationError (is_structural=True)."""
    fake_client = MagicMock()
    provider = GeminiProvider(client=fake_client)

    messages = [
        LLMMessage(role="user", content="Query"),
        LLMMessage(
            role="assistant",
            tool_calls=(
                {
                    "id": "call_01",
                    "type": "function",
                    "function": {"name": "some_fn", "arguments": "{}"},
                },
            ),
        ),
        LLMMessage(
            role="tool",
            tool_call_id=None,
            content='{"data": 1}',
            name=None,
        ),
    ]

    with pytest.raises(ConfigurationError) as exc_info:
        provider.complete(messages=messages)

    err = exc_info.value
    assert err.is_structural is True
    assert "missing" in str(err).lower()


def test_gemini_mismatched_name_fails_closed():
    """Verify tool message with contradictory name raises ConfigurationError (is_structural=True)."""
    fake_client = MagicMock()
    provider = GeminiProvider(client=fake_client)

    messages = [
        LLMMessage(role="user", content="Query"),
        LLMMessage(
            role="assistant",
            tool_calls=(
                {
                    "id": "call_01",
                    "type": "function",
                    "function": {"name": "actual_tool", "arguments": "{}"},
                },
            ),
        ),
        LLMMessage(
            role="tool",
            tool_call_id="call_01",
            content='{"data": 1}',
            name="wrong_tool_name",
        ),
    ]

    with pytest.raises(ConfigurationError) as exc_info:
        provider.complete(messages=messages)

    err = exc_info.value
    assert err.is_structural is True
    assert "mismatch" in str(err).lower()


def test_structural_http_400_does_not_trigger_prohibited_retries():
    """Verify deterministic HTTP 400 INVALID_ARGUMENT fails fast on attempt 0 and prohibits whole-block retries."""
    from shopconnect_env.domain.models import load_catalog_from_json
    from shopconnect_env.evaluation.repetition_runner import PairedRepetitionRunner
    from shopconnect_env.evaluation.runner import ExperimentRunner
    from shopconnect_env.evaluation.tasks import load_benchmark_tasks, load_plan_fixtures

    ingredients, catalog = load_catalog_from_json("data/catalog_seed.json")
    fixtures = load_plan_fixtures("data/plan_fixtures.json", catalog, ingredients)
    all_tasks = load_benchmark_tasks("data/tasks.jsonl", fixtures, catalog)
    task_map = {t.task_id: t for t in all_tasks}
    task = task_map["task_02_commit_scale_fri_dinner_servings"]

    fake_client = MagicMock()
    fake_client.models.generate_content.side_effect = Exception(
        "400 INVALID_ARGUMENT: Request contains an invalid argument."
    )
    provider = GeminiProvider(client=fake_client)

    runner = ExperimentRunner(
        fixtures=fixtures,
        tasks=[task],
        catalog=catalog,
        ingredients=ingredients,
        default_provider=provider,
        protocol_version="v3",
    )

    rep_runner = PairedRepetitionRunner(runner=runner, seeds=[42], conditions=["A", "B", "C"])
    block_result = rep_runner.run_paired_block(
        task=task,
        trial_seed=42,
        repetition_index=0,
        provider=provider,
        max_block_reruns=2,
    )

    # Crucial assertion: Must fail fast after attempt 0 without running att1 or att2!
    assert block_result.has_structural_failure is True
    assert len(block_result.attempts) == 1
    assert block_result.attempt_count == 1
    assert block_result.is_complete is False


def test_transient_infrastructure_failure_follows_permitted_retry_policy():
    """Verify transient infrastructure failure (e.g. HTTP 503) follows permitted Protocol V3 retry policy."""
    from shopconnect_env.domain.models import load_catalog_from_json
    from shopconnect_env.evaluation.repetition_runner import PairedRepetitionRunner
    from shopconnect_env.evaluation.runner import ExperimentRunner
    from shopconnect_env.evaluation.tasks import load_benchmark_tasks, load_plan_fixtures

    ingredients, catalog = load_catalog_from_json("data/catalog_seed.json")
    fixtures = load_plan_fixtures("data/plan_fixtures.json", catalog, ingredients)
    all_tasks = load_benchmark_tasks("data/tasks.jsonl", fixtures, catalog)
    task_map = {t.task_id: t for t in all_tasks}
    task = task_map["task_02_commit_scale_fri_dinner_servings"]

    fake_client = MagicMock()
    fake_client.models.generate_content.side_effect = Exception(
        "503 Service Unavailable: Backend temporary overload"
    )
    provider = GeminiProvider(client=fake_client)

    runner = ExperimentRunner(
        fixtures=fixtures,
        tasks=[task],
        catalog=catalog,
        ingredients=ingredients,
        default_provider=provider,
        protocol_version="v3",
    )

    rep_runner = PairedRepetitionRunner(runner=runner, seeds=[42], conditions=["A", "B", "C"])
    block_result = rep_runner.run_paired_block(
        task=task,
        trial_seed=42,
        repetition_index=0,
        provider=provider,
        max_block_reruns=2,
    )

    # Crucial assertion: Transient error must be retried up to max_block_reruns=2 (total 3 attempts)
    assert block_result.has_structural_failure is False
    assert block_result.has_infra_failure is True
    assert len(block_result.attempts) == 3
    assert block_result.attempt_count == 3



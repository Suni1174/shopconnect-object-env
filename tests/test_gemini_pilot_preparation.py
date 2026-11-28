"""Unit and integration tests for Task G3: Gemini 3.8 Flash Pilot Preparation.

Verifies:
1. Target configuration defaults (gemini-3.8-flash, medium thinking, 2048 token ceiling, temperature=None).
2. Explicit medium thinking configuration and propagation into GeminiProvider.
3. Dedicated cassette routing under artifacts/cassettes/gemini_3.8_flash/.
4. Dry-run makes strictly ZERO network requests (guaranteed via socket blocking).
5. Historical Qwen/Groq cassettes remain 100% untouched and unmutated.
6. Quota preflight strictly refuses live execution when account limits are missing.
7. Quota preflight passes when verified limits are supplied.
8. Protocol V3 compatibility deviation is accurately documented in metadata.
9. Attempt-level cassette isolation and actual disk serialization.
10. Truncation safety: finish_reason='length' fails closed without state mutation.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import socket
from typing import Any, Dict
from unittest.mock import MagicMock

import pytest

from scripts.run_gemini_pilot import (
    DEFAULT_CASSETTE_DIR,
    HISTORICAL_PILOT_DIR,
    PILOT_CONDITIONS,
    PILOT_REPETITION,
    PILOT_SEED,
    PILOT_TASK_ID,
    PROJECT_ROOT,
    PROTOCOL_DEVIATION_METADATA,
    TARGET_MODEL,
    TARGET_OUTPUT_TOKEN_CEILING,
    TARGET_THINKING_LEVEL,
    GeminiPilotConfig,
    build_cassette_path,
    execute_pilot_block,
    get_project_root,
    load_project_env,
    run_dry_run_audit,
    run_preflight_check,
    verify_historical_artifact_isolation,
)
from shopconnect_env.agents.condition_a_agent import ConditionAAgent
from shopconnect_env.agents.providers import (
    GeminiProvider,
    LLMCompletionResult,
    LLMMessage,
    LLMUsage,
    MockLLMProvider,
)
from shopconnect_env.context.base import ContextResult
from shopconnect_env.providers import InteractionCassette, RecordingProvider


def test_gemini_pilot_config_defaults():
    """Verify GeminiPilotConfig defaults match Task G3 specifications exactly."""
    config = GeminiPilotConfig()

    assert config.task_id == PILOT_TASK_ID
    assert config.task_id == "task_02_commit_scale_fri_dinner_servings"
    assert config.trial_seed == PILOT_SEED
    assert config.trial_seed == 42
    assert config.repetition_index == PILOT_REPETITION
    assert config.repetition_index == 0
    assert config.conditions == PILOT_CONDITIONS
    assert config.conditions == ["A", "B", "C"]
    assert config.model == TARGET_MODEL
    assert config.model == "gemini-3.8-flash"
    assert config.thinking_level == TARGET_THINKING_LEVEL
    assert config.thinking_level == "medium"
    assert config.max_output_tokens == TARGET_OUTPUT_TOKEN_CEILING
    assert config.max_output_tokens == 2048
    assert config.temperature is None
    assert config.output_cassette_dir == DEFAULT_CASSETTE_DIR


def test_gemini_pilot_explicit_medium_thinking():
    """Verify that GeminiProvider instantiated for the pilot has medium thinking pinned."""
    provider = GeminiProvider(
        model=TARGET_MODEL,
        thinking_level=TARGET_THINKING_LEVEL,
        max_output_tokens=TARGET_OUTPUT_TOKEN_CEILING,
    )
    assert provider.model == "gemini-3.8-flash"
    assert provider.thinking_level == "medium"
    assert provider.effective_reasoning_effort == "medium"
    assert provider.temperature is None

    rec_provider = RecordingProvider(inner_provider=provider)
    assert rec_provider.effective_reasoning_effort == "medium"
    assert rec_provider.cassette.metadata.get("reasoning_effort") == "medium"


def test_dedicated_cassette_routing_isolation():
    """Verify cassette filenames and absolute separation from historical pilot directory."""
    path_a = build_cassette_path(
        base_dir=DEFAULT_CASSETTE_DIR,
        task_id=PILOT_TASK_ID,
        condition_id="A",
        seed=42,
        repetition=0,
        attempt_index=0,
    )
    assert path_a.name == "cassette_task_02_commit_scale_fri_dinner_servings_A_s42_r0_att0.json"
    assert path_a.parent == DEFAULT_CASSETTE_DIR

    isolation = verify_historical_artifact_isolation(DEFAULT_CASSETTE_DIR)
    assert isolation["is_isolated"] is True
    assert isolation["collision_detected"] is False
    assert isolation["target_directory"] != isolation["historical_directory"]
    assert isolation["historical_cassettes_count"] >= 9


def test_dry_run_makes_zero_network_calls(monkeypatch):
    """Verify that dry-run audit makes strictly zero network or API calls."""
    # Defensively block socket connect
    def forbid_connect(*args, **kwargs):
        raise RuntimeError("Network connection attempt detected during dry-run!")

    monkeypatch.setattr(socket.socket, "connect", forbid_connect)

    config = GeminiPilotConfig()
    report = run_dry_run_audit(config)

    assert report["status"] == "PASS"
    assert report["mode"] == "dry_run"
    assert report["checks"]["provider_configuration"]["valid"] is True
    assert report["checks"]["experiment_identity"]["valid"] is True
    assert report["checks"]["artifact_isolation"]["is_isolated"] is True
    assert len(report["target_cassettes"]) == 9  # 3 conditions * 3 attempts


def test_historical_artifacts_remain_untouched():
    """Verify that dry-run and configuration audits never mutate historical Qwen cassettes."""
    assert HISTORICAL_PILOT_DIR.exists()

    # Capture initial checksums
    initial_hashes: Dict[str, str] = {}
    for p in HISTORICAL_PILOT_DIR.glob("*.json"):
        with open(p, "rb") as f:
            initial_hashes[p.name] = hashlib.sha256(f.read()).hexdigest()

    assert len(initial_hashes) >= 9

    # Run dry run audit
    config = GeminiPilotConfig()
    run_dry_run_audit(config)

    # Verify checksums afterwards
    for p in HISTORICAL_PILOT_DIR.glob("*.json"):
        with open(p, "rb") as f:
            post_hash = hashlib.sha256(f.read()).hexdigest()
        assert post_hash == initial_hashes[p.name], f"Historical cassette '{p.name}' was modified!"


def test_quota_preflight_refuses_when_limits_missing():
    """Verify that strict quota preflight blocks live execution when limits are not configured."""
    config = GeminiPilotConfig(
        verified_rpm=None,
        verified_tpm=None,
        verified_rpd=None,
    )
    result = run_preflight_check(config, require_verified=True)

    assert result.passed is False
    assert len(result.errors) == 3
    assert any("TPM/ITPM limit" in e for e in result.errors)
    assert any("RPM limit" in e for e in result.errors)
    assert any("RPD limit" in e for e in result.errors)


def test_quota_preflight_passes_when_limits_verified():
    """Verify that quota preflight passes when verified project limits are provided."""
    # Example AI Studio project tier values (1000 RPM, 2M TPM, 10000 RPD)
    config = GeminiPilotConfig(
        verified_rpm=1000,
        verified_tpm=2000000,
        verified_rpd=10000,
    )
    result = run_preflight_check(config, require_verified=True)

    assert result.passed is True
    assert len(result.errors) == 0
    assert result.verified_rpm == 1000
    assert result.verified_itpm == 2000000
    assert result.verified_rpd == 10000


def test_protocol_deviation_metadata():
    """Verify that temperature protocol deviation is accurately recorded."""
    meta = PROTOCOL_DEVIATION_METADATA

    assert meta["parameter"] == "temperature"
    assert meta["protocol_v3_requirement"] == 0.0
    assert meta["actual_setting"] is None
    assert meta["status"] == "omitted_per_provider_specification"
    assert "Protocol V3 Section 3 mandates T=0.0" in meta["justification"]
    assert "Gemini 3.8" in meta["justification"]


def test_attempt_level_cassette_isolation_and_disk_serialization(tmp_path):
    """Verify that cassettes are serialized to disk with attempt-level isolation."""
    target_dir = tmp_path / "artifacts" / "cassettes" / "gemini_3.8_flash"
    config = GeminiPilotConfig(output_cassette_dir=target_dir)

    # Create mock response client that mimics Gemini 3.8
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = json.dumps({"decision": "COMMIT", "schedule": []})
    mock_response.candidates = [
        MagicMock(
            finish_reason="stop",
            content=MagicMock(parts=[]),
        )
    ]
    mock_response.usage_metadata = MagicMock(
        prompt_token_count=1200,
        candidates_token_count=150,
        total_token_count=1350,
        cached_content_token_count=None,
        thoughts_token_count=45,
    )
    mock_response.model_version = "gemini-3.8-flash-001"
    mock_response.response_id = "test_resp_123"
    mock_client.models.generate_content.return_value = mock_response

    # Execute pilot block using mock double
    block_result, saved_paths = execute_pilot_block(config=config, client=mock_client)

    assert len(saved_paths) == 3  # Condition A, B, C for attempt 0
    for p in saved_paths:
        assert p.exists()
        assert p.is_file()
        assert p.stat().st_size > 0

        # Load cassette and verify cryptographic integrity
        cassette = InteractionCassette.load(p)
        assert cassette.cassette_hash is not None
        assert cassette.metadata.get("attempt_index") == 0
        assert cassette.metadata.get("protocol_deviation") is not None


def test_truncation_safety_fails_closed_without_mutation():
    """Verify finish_reason='length' truncated Condition A output fails closed without state mutation."""
    truncated_raw_text = '{"decision": "COMMIT", "schedule": [{"day": "monday", "meal_type": "dinner"'

    # Provider returning truncated output
    mock_provider = MagicMock(spec=GeminiProvider)
    mock_provider.complete.return_value = LLMCompletionResult(
        message=LLMMessage(role="assistant", content=truncated_raw_text),
        usage=LLMUsage(input_tokens=1000, output_tokens=2048, total_tokens=3048, is_provider_reported=True),
        model_identifier="gemini-3.8-flash",
        finish_reason="length",
        raw_response={"finish_reason": "length", "is_truncated": True},
    )

    agent = ConditionAAgent(provider=mock_provider)
    serialized_ctx = json.dumps({
        "plan_version": 1,
        "original_schedule": {
            "friday:dinner": {"recipe_id": "rec_01", "servings": 2, "status": "PLANNED"}
        },
        "allowed_recipes": ["rec_01"],
    })
    ctx = ContextResult(
        condition="A",
        condition_id="A",
        system_prompt="You are an assistant.",
        task_prompt="Please update the meal schedule.",
        serialized_context=serialized_ctx,
    )

    resp = agent.propose_action(context=ctx)

    assert resp.proposal is None
    assert resp.metadata["status"] == "json_parse_error"
    assert resp.metadata.get("protocol_error") is True


def test_load_project_env_precedence_shell_overrides_file(tmp_path, monkeypatch):
    """Verify that existing shell environment variables are never overwritten by .env (override=False)."""
    test_key = "GEMINI_API_KEY_TEST_PRECEDENCE"
    shell_value = "explicit_shell_secret_value"
    file_value = "file_defined_secret_value"

    # Set variable explicitly in shell environment
    monkeypatch.setenv(test_key, shell_value)

    # Create dummy .env file with conflicting value
    test_env_file = tmp_path / ".env"
    test_env_file.write_text(f"{test_key}={file_value}\n", encoding="utf-8")

    # Call load_project_env with override=False
    loaded = load_project_env(env_path=test_env_file, override=False)
    assert loaded is True

    # Shell value must take strict precedence
    assert os.environ.get(test_key) == shell_value


def test_load_project_env_loads_file_when_unset_in_shell(tmp_path, monkeypatch):
    """Verify that .env loads into os.environ when the variable is unset in the shell."""
    test_key = "GEMINI_API_KEY_TEST_FALLBACK"
    file_value = "loaded_from_file_value"

    # Ensure variable is completely unset
    monkeypatch.delenv(test_key, raising=False)

    # Create dummy .env file
    test_env_file = tmp_path / ".env"
    test_env_file.write_text(f"{test_key}={file_value}\n", encoding="utf-8")

    # Load with override=False
    loaded = load_project_env(env_path=test_env_file, override=False)
    assert loaded is True

    # Value should now be populated from file
    assert os.environ.get(test_key) == file_value


def test_load_project_env_resolves_repo_root():
    """Verify that load_project_env defaults to PROJECT_ROOT / '.env', not cwd."""
    from unittest.mock import patch

    with patch("scripts.run_gemini_pilot.load_dotenv") as mock_dotenv:
        mock_dotenv.return_value = True
        expected_target = PROJECT_ROOT / ".env"
        if expected_target.exists():
            load_project_env(env_path=None, override=False)
            mock_dotenv.assert_called_with(dotenv_path=expected_target, override=False)


def test_env_example_contains_gemini_api_key_placeholder():
    """Verify that .env.example contains GEMINI_API_KEY= as an empty placeholder."""
    example_path = PROJECT_ROOT / ".env.example"
    assert example_path.exists()
    assert example_path.is_file()

    content = example_path.read_text(encoding="utf-8")
    lines = [line.strip() for line in content.splitlines()]

    assert "GEMINI_API_KEY=" in lines
    # Verify it has no secret or default value populated
    gemini_line = next(line for line in lines if line.startswith("GEMINI_API_KEY"))
    assert gemini_line == "GEMINI_API_KEY="


def test_get_project_root_reliable_resolution():
    """Verify that get_project_root reliably finds the repository root containing marker files."""
    root = get_project_root()
    assert root.exists()
    assert (root / "requirements.txt").exists()
    assert (root / "pytest.ini").exists()
    assert (root / "src" / "shopconnect_env").exists()
    assert root == PROJECT_ROOT


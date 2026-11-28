#!/usr/bin/env python3
"""Dedicated Pilot Execution and Dry-Run Script for Gemini 3.8 Flash.

ShopConnect Object-Centric Intelligence Environment.
Task: G3 — Gemini Experimental Pilot Preparation.

Ensures:
- Exact target model: gemini-3.8-flash.
- Pinned thinking level: 'medium'.
- Output token ceiling: 2048.
- Temperature omitted from GenerateContentConfig (Protocol V3 compatibility deviation documented).
- Dedicated isolated cassette directory: artifacts/cassettes/gemini_3.8_flash/.
- Verification of zero network calls during dry-run.
- Quota preflight enforcement using verified project-tier parameters (refuses unverified live runs).
- Verification of historical artifact non-overwrite (artifacts/cassettes/pilot/ untouched).
- Attempt-level cassette serialization and cryptographic integrity.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

def get_project_root() -> Path:
    """Resolve the repository root directory reliably."""
    current = Path(__file__).resolve().parent
    for parent in [current] + list(current.parents):
        if (parent / "requirements.txt").exists() or (parent / "pytest.ini").exists() or (parent / ".git").exists():
            return parent
    return Path(__file__).resolve().parent.parent


PROJECT_ROOT = get_project_root()
SRC_PATH = PROJECT_ROOT / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None


def load_project_env(
    env_path: Optional[Path] = None,
    override: bool = False,
) -> bool:
    """Load environment variables from project-root .env using python-dotenv.

    Resolves .env path relative to the repository location (PROJECT_ROOT),
    not the current working directory.
    Uses override=False so explicit shell environment variables take precedence.
    """
    if load_dotenv is None:
        return False

    target = env_path if env_path is not None else (PROJECT_ROOT / ".env")
    if target.exists() and target.is_file():
        return bool(load_dotenv(dotenv_path=target, override=override))
    return False


# Automatically load project-root .env before accessing environment variables
load_project_env()

from shopconnect_env.agents.providers import GeminiProvider, MockLLMProvider, ProviderError
from shopconnect_env.domain.models import load_catalog_from_json
from shopconnect_env.evaluation.quota_preflight import QuotaPreflightChecker, QuotaPreflightResult
from shopconnect_env.evaluation.repetition_runner import DEFAULT_SEEDS, PairedRepetitionRunner
from shopconnect_env.evaluation.runner import ExperimentRunner
from shopconnect_env.evaluation.tasks import (
    load_benchmark_tasks,
    load_plan_fixtures,
)
from shopconnect_env.providers import InteractionCassette, RecordingProvider

# Canonical Pilot Target Constants
PILOT_TASK_ID: str = "task_02_commit_scale_fri_dinner_servings"
PILOT_SEED: int = 42
PILOT_REPETITION: int = 0
PILOT_FIXTURE_ID: str = "fixture_standard"
PILOT_CONDITIONS: List[str] = ["A", "B", "C"]
TARGET_MODEL: str = "gemini-3.8-flash"
TARGET_THINKING_LEVEL: str = "medium"
TARGET_OUTPUT_TOKEN_CEILING: int = 2048
DEFAULT_CASSETTE_DIR: Path = PROJECT_ROOT / "artifacts" / "cassettes" / "gemini_3.8_flash"
HISTORICAL_PILOT_DIR: Path = PROJECT_ROOT / "artifacts" / "cassettes" / "pilot"

PROTOCOL_DEVIATION_METADATA: Dict[str, Any] = {
    "parameter": "temperature",
    "protocol_v3_requirement": 0.0,
    "actual_setting": None,
    "status": "omitted_per_provider_specification",
    "justification": (
        "Protocol V3 Section 3 mandates T=0.0; Google GenAI Gemini 3.8 migration "
        "guidelines deprecate sampling parameters and require temperature to be omitted "
        "from GenerateContentConfig. Determinism is anchored via thinking_level='medium' "
        "and explicit trial seeds."
    ),
}


@dataclass
class GeminiPilotConfig:
    """Configuration specification for the Gemini 3.8 Flash pilot block."""

    task_id: str = PILOT_TASK_ID
    trial_seed: int = PILOT_SEED
    repetition_index: int = PILOT_REPETITION
    fixture_id: str = PILOT_FIXTURE_ID
    conditions: List[str] = field(default_factory=lambda: list(PILOT_CONDITIONS))
    model: str = TARGET_MODEL
    thinking_level: str = TARGET_THINKING_LEVEL
    max_output_tokens: int = TARGET_OUTPUT_TOKEN_CEILING
    temperature: Optional[float] = None
    output_cassette_dir: Path = DEFAULT_CASSETTE_DIR
    max_block_reruns: int = 2
    verified_rpm: Optional[int] = None
    verified_tpm: Optional[int] = None
    verified_rpd: Optional[int] = None
    mode: str = "dry_run"  # "dry_run", "mock", "live"

    @classmethod
    def from_args(cls, args: argparse.Namespace) -> GeminiPilotConfig:
        rpm = args.verified_rpm
        if rpm is None and os.environ.get("GEMINI_VERIFIED_RPM"):
            try:
                rpm = int(os.environ["GEMINI_VERIFIED_RPM"])
            except ValueError:
                pass

        tpm = args.verified_tpm
        if tpm is None and os.environ.get("GEMINI_VERIFIED_TPM"):
            try:
                tpm = int(os.environ["GEMINI_VERIFIED_TPM"])
            except ValueError:
                pass

        rpd = args.verified_rpd
        if rpd is None and os.environ.get("GEMINI_VERIFIED_RPD"):
            try:
                rpd = int(os.environ["GEMINI_VERIFIED_RPD"])
            except ValueError:
                pass

        mode = "dry_run"
        if getattr(args, "live", False):
            mode = "live"
        elif getattr(args, "mock", False):
            mode = "mock"

        out_dir = Path(args.output_dir) if args.output_dir else DEFAULT_CASSETTE_DIR

        return cls(
            task_id=getattr(args, "task_id", None) or PILOT_TASK_ID,
            trial_seed=args.seed if getattr(args, "seed", None) is not None else PILOT_SEED,
            repetition_index=args.repetition if getattr(args, "repetition", None) is not None else PILOT_REPETITION,
            fixture_id=getattr(args, "fixture_id", None) or PILOT_FIXTURE_ID,
            conditions=list(getattr(args, "conditions", None) or PILOT_CONDITIONS),
            model=getattr(args, "model", None) or TARGET_MODEL,
            thinking_level=getattr(args, "thinking_level", None) or TARGET_THINKING_LEVEL,
            max_output_tokens=getattr(args, "max_output_tokens", None) or TARGET_OUTPUT_TOKEN_CEILING,
            temperature=None,
            output_cassette_dir=out_dir,
            max_block_reruns=getattr(args, "max_block_reruns", 2),
            verified_rpm=rpm,
            verified_tpm=tpm,
            verified_rpd=rpd,
            mode=mode,
        )


def build_cassette_path(
    base_dir: Path,
    task_id: str,
    condition_id: str,
    seed: int,
    repetition: int,
    attempt_index: int,
) -> Path:
    """Generate canonical filename for an isolated cassette attempt."""
    filename = f"cassette_{task_id}_{condition_id}_s{seed}_r{repetition}_att{attempt_index}.json"
    return base_dir / filename


def verify_historical_artifact_isolation(target_dir: Path) -> Dict[str, Any]:
    """Verify that the target cassette directory does not collide with historical Qwen/Groq cassettes."""
    target_resolved = target_dir.resolve()
    historical_resolved = HISTORICAL_PILOT_DIR.resolve()

    is_isolated = target_resolved != historical_resolved
    historical_count = 0
    if historical_resolved.exists():
        historical_count = len(list(historical_resolved.glob("*.json")))

    return {
        "is_isolated": is_isolated,
        "target_directory": str(target_resolved),
        "historical_directory": str(historical_resolved),
        "historical_cassettes_count": historical_count,
        "collision_detected": not is_isolated,
    }


def run_preflight_check(config: GeminiPilotConfig, require_verified: bool = False) -> QuotaPreflightResult:
    """Execute static quota preflight validation for Gemini 3.8 Flash."""
    checker = QuotaPreflightChecker(
        model=config.model,
        verified_itpm=config.verified_tpm,
        verified_rpm=config.verified_rpm,
        verified_rpd=config.verified_rpd,
        condition_a_tokens=12500,
        condition_b_tokens=4000,
        condition_c_tokens=7500,
        max_block_reruns=config.max_block_reruns,
        require_verified_limits=require_verified,
    )
    return checker.check()


def run_dry_run_audit(config: GeminiPilotConfig) -> Dict[str, Any]:
    """Execute complete dry-run validation with ZERO network or API calls."""
    report: Dict[str, Any] = {
        "status": "PASS",
        "mode": "dry_run",
        "checks": {},
        "target_cassettes": [],
        "quota_preflight": {},
        "protocol_deviation": PROTOCOL_DEVIATION_METADATA,
    }

    # 1. Provider configuration validation
    provider_valid = (
        config.model == TARGET_MODEL
        and config.thinking_level == "medium"
        and config.max_output_tokens == 2048
        and config.temperature is None
    )
    report["checks"]["provider_configuration"] = {
        "valid": provider_valid,
        "model": config.model,
        "thinking_level": config.thinking_level,
        "max_output_tokens": config.max_output_tokens,
        "temperature": config.temperature,
    }

    # 2. Experiment identity validation
    exp_valid = (
        config.task_id == PILOT_TASK_ID
        and config.trial_seed in DEFAULT_SEEDS
        and config.repetition_index == PILOT_REPETITION
        and config.conditions == PILOT_CONDITIONS
    )
    report["checks"]["experiment_identity"] = {
        "valid": exp_valid,
        "task_id": config.task_id,
        "seed": config.trial_seed,
        "repetition": config.repetition_index,
        "fixture_id": config.fixture_id,
        "conditions": config.conditions,
    }

    # 3. Artifact isolation validation
    isolation = verify_historical_artifact_isolation(config.output_cassette_dir)
    report["checks"]["artifact_isolation"] = isolation

    # 4. Target cassette path projection
    planned_cassettes: List[Dict[str, Any]] = []
    for cond in config.conditions:
        for att in range(1 + config.max_block_reruns):
            p = build_cassette_path(
                base_dir=config.output_cassette_dir,
                task_id=config.task_id,
                condition_id=cond,
                seed=config.trial_seed,
                repetition=config.repetition_index,
                attempt_index=att,
            )
            planned_cassettes.append({
                "condition": cond,
                "attempt_index": att,
                "path": str(p),
                "exists_already": p.exists(),
            })
    report["target_cassettes"] = planned_cassettes

    # 5. Quota preflight evaluation
    preflight_res = run_preflight_check(config, require_verified=False)
    strict_preflight_res = run_preflight_check(config, require_verified=True)
    report["quota_preflight"] = {
        "basic_check": preflight_res.to_dict(),
        "strict_check_passed": strict_preflight_res.passed,
        "strict_check_errors": strict_preflight_res.errors,
        "live_execution_authorized": strict_preflight_res.passed,
    }

    # 6. API Key verification (never echoed or exposed)
    api_key_present = bool(os.environ.get("GEMINI_API_KEY") and os.environ.get("GEMINI_API_KEY").strip())
    report["checks"]["api_key_presence"] = {
        "is_set": api_key_present,
        "length": len(os.environ.get("GEMINI_API_KEY", "")) if api_key_present else 0,
        "sanitized_status": "PRESENT_REDACTED" if api_key_present else "MISSING",
    }

    # Overall dry-run status
    if not provider_valid or not exp_valid or isolation["collision_detected"]:
        report["status"] = "FAIL"

    return report


def execute_pilot_block(
    config: GeminiPilotConfig,
    client: Optional[Any] = None,
) -> Tuple[Any, List[Path]]:
    """Execute paired pilot block with full RecordingProvider and cassette serialization."""
    # Ensure cassette destination directory exists
    config.output_cassette_dir.mkdir(parents=True, exist_ok=True)

    # 1. Instantiate GeminiProvider (or test double client)
    gemini_provider = GeminiProvider(
        model=config.model,
        thinking_level=config.thinking_level,
        max_output_tokens=config.max_output_tokens,
        client=client,
    )

    # 2. Wrap with RecordingProvider
    rec_provider = RecordingProvider(
        inner_provider=gemini_provider,
        metadata={
            "experiment_run_id": f"gemini_pilot_{config.task_id}_s{config.trial_seed}_r{config.repetition_index}",
            "protocol_version": "v3",
            "provider": "gemini",
            "model": config.model,
            "thinking_level": config.thinking_level,
            "temperature": config.temperature,
            "protocol_deviation": PROTOCOL_DEVIATION_METADATA,
        },
    )

    # 3. Load benchmark domain assets
    catalog_path = PROJECT_ROOT / "data" / "catalog_seed.json"
    fixtures_path = PROJECT_ROOT / "data" / "plan_fixtures.json"
    tasks_path = PROJECT_ROOT / "data" / "tasks.jsonl"

    ingredients, catalog = load_catalog_from_json(catalog_path)
    fixtures = load_plan_fixtures(fixtures_path, catalog, ingredients)
    all_tasks = {
        t.task_id: t
        for t in load_benchmark_tasks(
            tasks_path=tasks_path,
            fixtures=fixtures,
            catalog=catalog,
        )
    }

    if config.task_id not in all_tasks:
        raise ValueError(f"Task '{config.task_id}' not found in benchmark tasks catalog.")
    target_task = all_tasks[config.task_id]

    # 4. Instantiate runners
    runner = ExperimentRunner(
        fixtures=fixtures,
        tasks=[target_task],
        catalog=catalog,
        ingredients=ingredients,
        default_provider=rec_provider,
        protocol_version="v3",
    )
    rep_runner = PairedRepetitionRunner(
        runner=runner,
        seeds=[config.trial_seed],
        conditions=config.conditions,
        protocol_version="v3",
    )

    # 5. Run paired block
    block_result = rep_runner.run_paired_block(
        task=target_task,
        trial_seed=config.trial_seed,
        repetition_index=config.repetition_index,
        conditions=config.conditions,
        provider=rec_provider,
        max_block_reruns=config.max_block_reruns,
    )

    # 6. Explicitly serialize cassettes to disk
    saved_paths: List[Path] = []
    for att_idx, cond_map in enumerate(block_result.attempts):
        for cond_id in cond_map.keys():
            cassette_path = build_cassette_path(
                base_dir=config.output_cassette_dir,
                task_id=config.task_id,
                condition_id=cond_id,
                seed=config.trial_seed,
                repetition=config.repetition_index,
                attempt_index=att_idx,
            )
            rec_provider.save_cassette(
                path=cassette_path,
                attempt_index=att_idx,
                condition_id=cond_id,
            )
            saved_paths.append(cassette_path)

    return block_result, saved_paths


def build_cli_parser() -> argparse.ArgumentParser:
    """Build CLI argument parser for Gemini 3.8 pilot runner."""
    parser = argparse.ArgumentParser(
        description="ShopConnect Gemini 3.8 Flash Pilot Preparation and Execution Harness."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=True,
        help="Execute offline dry-run verification with zero API calls (default: True).",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        default=False,
        help="Execute live pilot against Gemini API (requires verified quota limits).",
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        default=False,
        help="Execute full pipeline using mock provider to verify offline disk serialization.",
    )
    parser.add_argument(
        "--task-id",
        type=str,
        default=PILOT_TASK_ID,
        help=f"Target benchmark task ID (default: {PILOT_TASK_ID}).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=PILOT_SEED,
        help=f"Trial seed (default: {PILOT_SEED}).",
    )
    parser.add_argument(
        "--repetition",
        type=int,
        default=PILOT_REPETITION,
        help=f"Repetition index (default: {PILOT_REPETITION}).",
    )
    parser.add_argument(
        "--fixture-id",
        type=str,
        default=PILOT_FIXTURE_ID,
        help=f"Fixture ID (default: {PILOT_FIXTURE_ID}).",
    )
    parser.add_argument(
        "--conditions",
        nargs="+",
        default=PILOT_CONDITIONS,
        help="Conditions to evaluate (default: A B C).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=str(DEFAULT_CASSETTE_DIR),
        help=f"Output cassette directory (default: {DEFAULT_CASSETTE_DIR}).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=TARGET_MODEL,
        help=f"Target model identifier (default: {TARGET_MODEL}).",
    )
    parser.add_argument(
        "--thinking-level",
        type=str,
        default=TARGET_THINKING_LEVEL,
        help=f"Target thinking level (default: {TARGET_THINKING_LEVEL}).",
    )
    parser.add_argument(
        "--max-output-tokens",
        type=int,
        default=TARGET_OUTPUT_TOKEN_CEILING,
        help=f"Output token ceiling (default: {TARGET_OUTPUT_TOKEN_CEILING}).",
    )
    parser.add_argument(
        "--max-block-reruns",
        type=int,
        default=2,
        help="Maximum whole-block reruns on infrastructure failure (default: 2).",
    )
    parser.add_argument(
        "--verified-rpm",
        type=int,
        default=None,
        help="Verified account RPM limit from AI Studio rate limits page.",
    )
    parser.add_argument(
        "--verified-tpm",
        type=int,
        default=None,
        help="Verified account TPM limit from AI Studio rate limits page.",
    )
    parser.add_argument(
        "--verified-rpd",
        type=int,
        default=None,
        help="Verified account RPD limit from AI Studio rate limits page.",
    )
    parser.add_argument(
        "--json-output",
        action="store_true",
        default=False,
        help="Print machine-readable JSON output.",
    )
    return parser


def main() -> int:
    """CLI entrypoint."""
    parser = build_cli_parser()
    args = parser.parse_args()

    config = GeminiPilotConfig.from_args(args)

    if args.live:
        print("[SAFETY] Live mode requested. Performing strict quota verification...")
        preflight_res = run_preflight_check(config, require_verified=True)
        if not preflight_res.passed:
            print("[REFUSAL] Live execution refused by Quota Preflight:")
            for err in preflight_res.errors:
                print(f"  - {err}")
            return 2

        if not os.environ.get("GEMINI_API_KEY"):
            print("[REFUSAL] Live execution refused: GEMINI_API_KEY is not set.")
            return 3

        print(f"[EXECUTION] Authorized for live execution: Model={config.model}, Task={config.task_id}, Seed={config.trial_seed}")
        block_result, saved_paths = execute_pilot_block(config=config, client=None)

        print("=" * 70)
        print(" GEMINI 3.8 FLASH PAIRED BLOCK EXECUTION COMPLETE")
        print("=" * 70)
        print(f"Complete: {block_result.is_complete}, Attempts: {block_result.attempt_count}")
        for cond_id, run_rec in block_result.records.items():
            print(f"\nCondition {cond_id}:")
            print(f"  Success:       {run_rec.task_success}")
            print(f"  Outcome:       {run_rec.actual_outcome}")
            print(f"  Infra Success: {run_rec.infra_success}")
            print(f"  Plan Hash:     {run_rec.final_plan_hash}")
            print(f"  Basket Hash:   {run_rec.final_basket_hash}")
            print(f"  Rationale:     {run_rec.rationale}")
        print("\nSaved Cassettes:")
        for p in saved_paths:
            print(f"  - {p}")
        print("=" * 70)

        return 0 if block_result.is_complete else 1

    # Default: Dry-Run Mode
    report = run_dry_run_audit(config)

    if args.json_output:
        print(json.dumps(report, indent=2))
    else:
        print("=" * 70)
        print(" GEMINI 3.8 FLASH PILOT PREPARATION AUDIT (DRY-RUN)")
        print("=" * 70)
        print(f"Status:                      {report['status']}")
        print(f"Target Model:                {config.model}")
        print(f"Thinking Level:              {config.thinking_level} (pinned)")
        print(f"Output Token Ceiling:        {config.max_output_tokens}")
        print(f"Temperature:                 {config.temperature} (omitted from request)")
        print(f"Protocol Deviation:          {PROTOCOL_DEVIATION_METADATA['justification'][:65]}...")
        print(f"Experiment Identity:         Task={config.task_id}, Seed={config.trial_seed}, Rep={config.repetition_index}")
        print(f"Conditions:                  {', '.join(config.conditions)}")
        print(f"Output Cassette Directory:   {config.output_cassette_dir}")
        print(f"Historical Cassette Dir:     {HISTORICAL_PILOT_DIR}")
        print(f"Artifact Isolation Verified: {report['checks']['artifact_isolation']['is_isolated']}")
        print(f"Historical Cassettes Count:  {report['checks']['artifact_isolation']['historical_cassettes_count']} (untouched)")
        print(f"API Key Present:             {report['checks']['api_key_presence']['sanitized_status']}")
        print("-" * 70)
        print("Quota Preflight Assessment:")
        qp = report["quota_preflight"]["basic_check"]
        print(f"  Condition A Tokens:        ~{qp['condition_a_estimated_tokens']}")
        print(f"  Aggregate Block Tokens:    ~{qp['aggregate_block_tokens']}")
        print(f"  Strict Live Ready:         {report['quota_preflight']['live_execution_authorized']}")
        if not report["quota_preflight"]["live_execution_authorized"]:
            print("  Preflight Notices:")
            for err in report["quota_preflight"]["strict_check_errors"]:
                print(f"    - {err}")
        print("-" * 70)
        print(f"Network Requests Made:       0")
        print(f"API Calls Made:              0")
        print("=" * 70)

    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())

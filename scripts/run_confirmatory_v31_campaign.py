#!/usr/bin/env python3
"""Protocol V3.1 Confirmatory Benchmark Campaign Runner for Tasks 03-25.

Executes the remaining 23 benchmark tasks under Protocol V3.1:
- Conditions: A (Holistic), B (Reactive Tool), C (Deliberative Progressive Disclosure).
- Canonical Seeds: [42, 123, 456, 789, 101112].
- Target Model: gemini-2.5-flash-001 (or mock provider in offline mode).
- Collision-safe destination: artifacts/confirmatory_v3_1/<task_id>/seed_<seed>/...
- Strict Protocol Version: ProtocolVersion.V3_1.
- Telemetry: scripts/telemetry_classification.py (authoritative runtime registry mapping).
- Paired Block Governance: Whole-block rerun strictly on transient infrastructure failures.
- Offline Replay: 100% zero-network replay verification for every completed block.
"""

from __future__ import annotations

import argparse
import datetime
import decimal
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import sys
import time
from typing import Any, Dict, List, Optional, Set, Tuple

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))
sys.path.insert(0, str(PROJECT_ROOT))

from shopconnect_env.protocol import ProtocolVersion
from shopconnect_env.domain.models import Recipe, Ingredient, load_catalog_from_json
from shopconnect_env.evaluation.tasks import PlanFixture, load_plan_fixtures, BenchmarkTask, load_benchmark_tasks
from shopconnect_env.evaluation.runner import ExperimentRunner, RunRecord
from shopconnect_env.evaluation.repetition_runner import PairedRepetitionRunner, PairedBlockResult
from shopconnect_env.providers import (
    CacheReplayProvider,
    InteractionCassette,
    RecordingProvider,
)
from shopconnect_env.agents.providers import GeminiProvider, MockLLMProvider
from shopconnect_env.agents.interaction_budget import (
    CONDITION_B_QUERY_TOOLS,
    CONDITION_B_TERMINAL_TOOLS,
    CONDITION_C_QUERY_TOOLS,
    CONDITION_C_TERMINAL_TOOLS,
)
from scripts.telemetry_classification import extract_canonical_telemetry, CanonicalTrialTelemetry

# Canonical configuration
TARGET_MODEL = "gemini-3.8-flash"
TARGET_THINKING_LEVEL = "medium"
TARGET_OUTPUT_TOKEN_CEILING = 2048
CANONICAL_SEEDS = [42, 123, 456, 789, 101112]
CONDITIONS = ["A", "B", "C"]
REPETITION = 0

EXPECTED_V31_ROOT_HASH = "b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65"
EXPECTED_V31_ENTRIES_COUNT = 92

CONFIRMATORY_ROOT_DIR = PROJECT_ROOT / "artifacts" / "confirmatory_v3_1"


def verify_source_freeze() -> Tuple[bool, List[str]]:
    """Verify that all 92 frozen implementation files match their registered SHA-256."""
    manifest_path = PROJECT_ROOT / "docs" / "g4_v31_experiment_manifest.json"
    if not manifest_path.exists():
        return False, [f"Manifest not found: {manifest_path}"]
    
    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    entries = data.get("entries", {})
    if len(entries) != EXPECTED_V31_ENTRIES_COUNT:
        return False, [f"Manifest entry count mismatch: expected {EXPECTED_V31_ENTRIES_COUNT}, got {len(entries)}"]
        
    mismatches = []
    hasher = hashlib.sha256()
    for rel_path in sorted(entries.keys()):
        p = PROJECT_ROOT / rel_path
        if not p.exists():
            mismatches.append(f"Missing file: {rel_path}")
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        expected = entries[rel_path]["sha256"]
        if h != expected:
            mismatches.append(f"Hash mismatch on {rel_path}: expected {expected}, got {h}")
        hasher.update(f"{rel_path}:{h}\n".encode("utf-8"))
    
    root_hash = hasher.hexdigest()
    if root_hash != EXPECTED_V31_ROOT_HASH:
        mismatches.append(f"Root hash mismatch: expected {EXPECTED_V31_ROOT_HASH}, got {root_hash}")
        
    return len(mismatches) == 0, mismatches


def verify_historical_registries() -> Tuple[bool, List[str]]:
    """Verify historical artifact registries."""
    g4_5_path = PROJECT_ROOT / "docs" / "g4_5_artifact_registry.json"
    g4_6_path = PROJECT_ROOT / "docs" / "g4_6_artifact_registry.json"
    g4_10_1_path = PROJECT_ROOT / "docs" / "g4_10_1_task01_artifact_registry.json"
    task01_v31_path = PROJECT_ROOT / "docs" / "g4_10_1_3_4_task01_v31_artifact_registry.json"
    
    mismatches = []
    for path, name in [
        (g4_5_path, "G4.5"),
        (g4_6_path, "G4.6"),
        (g4_10_1_path, "G4.10.1 V3"),
        (task01_v31_path, "Task 01 V3.1"),
    ]:
        if not path.exists():
            mismatches.append(f"Missing registry: {path}")
            continue
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        cassettes = data.get("cassettes", {})
        for cond, cinfo in cassettes.items():
            cp = PROJECT_ROOT / cinfo["relative_path"]
            if not cp.exists():
                mismatches.append(f"{name} cassette missing: {cp}")
                continue
            h = hashlib.sha256(cp.read_bytes()).hexdigest()
            if h != cinfo["file_sha256"]:
                mismatches.append(f"{name} cassette hash mismatch: {cp}")
    return len(mismatches) == 0, mismatches


def run_task_confirmatory_batch(
    task_id: str,
    mode: str = "mock",
    target_seeds: Optional[List[int]] = None,
    max_retries: int = 2,
    pacing_delay: float = 5.0,
) -> Dict[str, Any]:
    """Execute a single task confirmatory batch across target seeds under Protocol V3.1."""
    seeds = target_seeds or CANONICAL_SEEDS
    
    # 1. Preflight Gates
    freeze_ok, freeze_errs = verify_source_freeze()
    assert freeze_ok, f"Source freeze violation: {freeze_errs}"

    reg_ok, reg_errs = verify_historical_registries()
    assert reg_ok, f"Historical registry violation: {reg_errs}"

    v3_protocol_doc = PROJECT_ROOT / "docs" / "EXPERIMENTAL_PROTOCOL_V3.md"
    assert v3_protocol_doc.exists(), "Missing Protocol V3 document!"
    v3_doc_hash = hashlib.sha256(v3_protocol_doc.read_bytes()).hexdigest()
    assert v3_doc_hash == "21940bc2a2bd29343e7d6a9173692f2a9690eadec9072ec8b473a7947c1b3d06", "Protocol V3 document modified!"

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if mode == "live":
        assert bool(api_key), "GEMINI_API_KEY missing for live execution."

    # 2. Load benchmark assets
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
    
    # Find matching task
    target_task = None
    for tid, t in all_tasks.items():
        if tid == task_id or tid.startswith(f"{task_id}_") or task_id.startswith(f"{tid.split('_')[0]}_{tid.split('_')[1]}"):
            target_task = t
            break
            
    assert target_task is not None, f"Task '{task_id}' not found in task catalog!"
    full_tid = target_task.task_id
    short_tid = full_tid.split("_")[0] + "_" + full_tid.split("_")[1]
    
    assert short_tid not in ("task_01", "task_02"), f"Runner is scoped to Tasks 03-25. Received {short_tid}."

    task_base_dir = CONFIRMATORY_ROOT_DIR / short_tid
    task_base_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_file = task_base_dir / "checkpoint.json"

    print(f"\n=======================================================")
    print(f"PROTOCOL V3.1 CONFIRMATORY TASK: {full_tid} ({short_tid})")
    print(f"Fixture: {target_task.fixture_id} | Expected Outcome: {target_task.expected_outcome}")
    print(f"Mode: {mode.upper()} | Model: {TARGET_MODEL} | Seeds: {seeds}")
    print(f"Destination: {task_base_dir}")
    print(f"=======================================================\n")

    batch_results: Dict[str, Any] = {
        "task_id": full_tid,
        "short_task_id": short_tid,
        "mode": mode,
        "model": TARGET_MODEL,
        "protocol_version": ProtocolVersion.V3_1.value,
        "seeds": seeds,
        "blocks": {},
        "summary": {
            "total_blocks": len(seeds),
            "completed_blocks": 0,
            "failed_blocks": 0,
            "condition_successes": {"A": 0, "B": 0, "C": 0},
            "condition_failures": {"A": 0, "B": 0, "C": 0},
        },
    }

    # Load existing checkpoint if available
    if checkpoint_file.exists():
        try:
            with open(checkpoint_file, "r", encoding="utf-8") as cf:
                saved_chk = json.load(cf)
            if saved_chk.get("task_id") == full_tid and saved_chk.get("protocol_version") == ProtocolVersion.V3_1.value:
                print(f"[INFO] Resuming from existing checkpoint at {checkpoint_file}...")
                batch_results["blocks"] = saved_chk.get("blocks", {})
                batch_results["summary"] = saved_chk.get("summary", batch_results["summary"])
        except Exception as e:
            print(f"[WARNING] Could not parse checkpoint file ({e}), starting fresh.")

    # 3. Execute paired blocks seed by seed
    for s_idx, seed in enumerate(seeds):
        seed_str = str(seed)
        if seed_str in batch_results["blocks"] and batch_results["blocks"][seed_str].get("is_complete"):
            print(f"\n[SKIP] Paired Block Seed {seed} already completed in checkpoint.")
            continue

        print(f"\n>>> EXECUTING PAIRED BLOCK {s_idx+1}/{len(seeds)}: SEED {seed} <<<")
        seed_dir = task_base_dir / f"seed_{seed}"
        seed_dir.mkdir(parents=True, exist_ok=True)

        # Initialize provider
        if mode == "live":
            inner_provider = GeminiProvider(
                model=TARGET_MODEL,
                thinking_level=TARGET_THINKING_LEVEL,
                max_output_tokens=TARGET_OUTPUT_TOKEN_CEILING,
                max_retries=0,
            )
        else:
            inner_provider = MockLLMProvider()
            inner_provider.model = TARGET_MODEL

        rec_provider = RecordingProvider(
            inner_provider=inner_provider,
            metadata={
                "experiment_run_id": f"gemini_confirmatory_v3_1_{short_tid}_s{seed}_r{REPETITION}",
                "task_id": full_tid,
                "short_task_id": short_tid,
                "seed": seed,
                "repetition": REPETITION,
                "protocol_version": ProtocolVersion.V3_1.value,
                "provider": "gemini" if mode == "live" else "mock",
                "model": TARGET_MODEL,
                "thinking_level": TARGET_THINKING_LEVEL,
                "temperature": None,
                "source_freeze_root_hash": EXPECTED_V31_ROOT_HASH,
            },
        )

        runner = ExperimentRunner(
            fixtures=fixtures,
            tasks=[target_task],
            catalog=catalog,
            ingredients=ingredients,
            default_provider=rec_provider,
            protocol_version=ProtocolVersion.V3_1,
        )
        rep_runner = PairedRepetitionRunner(
            runner=runner,
            seeds=[seed],
            conditions=CONDITIONS,
            protocol_version=ProtocolVersion.V3_1.value,
        )

        block_start_t = time.perf_counter()
        block_result = rep_runner.run_paired_block(
            task=target_task,
            trial_seed=seed,
            repetition_index=REPETITION,
            conditions=CONDITIONS,
            provider=rec_provider,
            max_block_reruns=max_retries,
        )
        block_wall_time_s = time.perf_counter() - block_start_t

        block_data: Dict[str, Any] = {
            "seed": seed,
            "is_complete": block_result.is_complete,
            "has_infra_failure": block_result.has_infra_failure,
            "has_structural_failure": block_result.has_structural_failure,
            "attempt_count": block_result.attempt_count,
            "wall_time_seconds": block_wall_time_s,
            "attempts": [],
            "final_attempt_index": len(block_result.attempts) - 1,
            "cassettes": {},
            "replay_verification": {},
        }

        # 4. Save and inspect cassettes for each attempt
        for att_idx, cond_map in enumerate(block_result.attempts):
            att_data: Dict[str, Any] = {"attempt_index": att_idx, "conditions": {}}
            for cond_id, run_rec in cond_map.items():
                cassette_path = seed_dir / f"cassette_{short_tid}_{cond_id}_s{seed}_r{REPETITION}_att{att_idx}.json"
                rec_provider.save_cassette(
                    path=cassette_path,
                    attempt_index=att_idx,
                    condition_id=cond_id,
                )

                # Verify cassette file integrity
                cass_bytes = cassette_path.read_bytes()
                file_sha256 = hashlib.sha256(cass_bytes).hexdigest()
                loaded_cass = InteractionCassette.load(cassette_path, verify=True)
                assert loaded_cass.cassette_hash is not None, "Cassette hash missing!"

                telemetry = extract_canonical_telemetry(loaded_cass, run_rec)
                metrics = telemetry.to_dict()
                
                cass_info = {
                    "condition": cond_id,
                    "attempt_index": att_idx,
                    "relative_path": str(cassette_path.relative_to(PROJECT_ROOT)).replace("\\", "/"),
                    "file_sha256": file_sha256,
                    "file_size_bytes": len(cass_bytes),
                    "cassette_hash": loaded_cass.cassette_hash,
                    "metrics": metrics,
                }
                att_data["conditions"][cond_id] = cass_info

                if att_idx == block_data["final_attempt_index"]:
                    block_data["cassettes"][cond_id] = cass_info
                    if run_rec.task_success:
                        batch_results["summary"]["condition_successes"][cond_id] += 1
                    else:
                        batch_results["summary"]["condition_failures"][cond_id] += 1

            block_data["attempts"].append(att_data)

        # 5. Zero-network offline replay verification for final attempt
        print(f"--- Replaying seed {seed} cassettes offline ---")
        final_att_idx = block_data["final_attempt_index"]
        for cond_id in CONDITIONS:
            cass_info = block_data["cassettes"][cond_id]
            loaded_cass = InteractionCassette.load(PROJECT_ROOT / cass_info["relative_path"], verify=True)
            replay_prov = CacheReplayProvider(cassette=loaded_cass)
            replay_run = runner.run_task(
                task=target_task,
                condition_id=cond_id,
                provider=replay_prov,
                trial_seed=seed,
                repetition_index=REPETITION,
                attempt_index=final_att_idx,
            )

            orig_metrics = cass_info["metrics"]
            replay_parity = (
                replay_run.actual_outcome == orig_metrics["actual_outcome"]
                and replay_run.task_success == orig_metrics["task_success"]
                and replay_run.final_plan_hash == orig_metrics["final_plan_hash"]
                and replay_run.final_basket_hash == orig_metrics["final_basket_hash"]
                and replay_run.committed_policy_violations == orig_metrics["committed_policy_violations"]
                and replay_run.unintended_non_target_drift == orig_metrics["unintended_non_target_drift"]
            )
            assert replay_parity, f"Replay parity mismatch for seed {seed} condition {cond_id}!"
            print(f"  Condition {cond_id}: Replay parity 100% verified (outcome={replay_run.actual_outcome}, success={replay_run.task_success}).")
            block_data["replay_verification"][cond_id] = {
                "task_success": replay_run.task_success,
                "actual_outcome": replay_run.actual_outcome,
                "final_plan_hash": replay_run.final_plan_hash,
                "final_basket_hash": replay_run.final_basket_hash,
                "replay_parity_confirmed": True,
            }

        if block_result.is_complete:
            batch_results["summary"]["completed_blocks"] += 1
        else:
            batch_results["summary"]["failed_blocks"] += 1

        batch_results["blocks"][seed_str] = block_data

        # Update checkpoint atomically
        tmp_checkpoint = checkpoint_file.with_suffix(".tmp")
        with open(tmp_checkpoint, "w", encoding="utf-8") as cf:
            json.dump(batch_results, cf, indent=2)
        tmp_checkpoint.replace(checkpoint_file)
        print(f"[CHECKPOINT] Saved progress for seed {seed} -> {checkpoint_file}")

        # Pacing delay between live blocks
        if mode == "live" and s_idx < len(seeds) - 1:
            print(f"[PACING] Pausing {pacing_delay}s before next seed to protect rate limits...")
            time.sleep(pacing_delay)

    return batch_results


def main():
    parser = argparse.ArgumentParser(description="Protocol V3.1 Confirmatory Benchmark Campaign Runner")
    parser.add_argument("--task-id", type=str, default="task_03", help="Task ID (e.g. task_03)")
    parser.add_argument("--mode", type=str, choices=["live", "mock"], default="mock", help="Execution mode")
    parser.add_argument("--seeds", type=str, default="42,123,456,789,101112", help="Comma-separated seeds")
    parser.add_argument("--max-retries", type=int, default=2, help="Max block reruns for infra errors")
    parser.add_argument("--pacing-delay", type=float, default=5.0, help="Delay between paired blocks in seconds")
    
    args = parser.parse_args()
    seed_list = [int(s.strip()) for s in args.seeds.split(",") if s.strip()]
    
    res = run_task_confirmatory_batch(
        task_id=args.task_id,
        mode=args.mode,
        target_seeds=seed_list,
        max_retries=args.max_retries,
        pacing_delay=args.pacing_delay,
    )
    print("\nBatch execution finished successfully.")
    print("Summary:", res["summary"])


if __name__ == "__main__":
    main()

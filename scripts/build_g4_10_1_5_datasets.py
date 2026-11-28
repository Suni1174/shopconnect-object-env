"""Aggregate and build G4.10.1.5 datasets from raw cassettes and checkpoints.

Uses authoritative runtime tool classifications from scripts.telemetry_classification.
Does not alter pinned scripts or implementation files.
"""

import sys
sys.path.insert(0, "src")
sys.path.insert(0, ".")
import os
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List

from shopconnect_env.providers import InteractionCassette
from scripts.telemetry_classification import extract_canonical_telemetry

ROOT_DIR = Path(".")
ARTIFACTS_DIR = ROOT_DIR / "artifacts" / "confirmatory_v3_1"
DOCS_DIR = ROOT_DIR / "docs"

EXPECTED_SEEDS = [42, 123, 456, 789, 101112]
EXPECTED_CONDITIONS = ["A", "B", "C"]
TASK_NUMBERS = list(range(3, 26))  # 3 to 25 inclusive

def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=== G4.10.1.5 Campaign Telemetry & Dataset Aggregation ===")

    all_cassettes_registry = {}
    normalized_trials = []
    paired_blocks = []
    
    total_canonical_trials = 0
    total_cassettes_on_disk = 0

    condition_summary = {
        "A": {"trials": 0, "success": 0, "reads": 0, "batches": 0, "tokens": 0, "cost": 0.0, "latency_ms": 0.0},
        "B": {"trials": 0, "success": 0, "reads": 0, "batches": 0, "tokens": 0, "cost": 0.0, "latency_ms": 0.0},
        "C": {"trials": 0, "success": 0, "reads": 0, "batches": 0, "tokens": 0, "cost": 0.0, "latency_ms": 0.0},
    }

    paired_comparisons = {
        "B_vs_A": {"wins": 0, "losses": 0, "ties": 0},
        "C_vs_A": {"wins": 0, "losses": 0, "ties": 0},
        "C_vs_B": {"wins": 0, "losses": 0, "ties": 0},
    }

    for t_num in TASK_NUMBERS:
        short_tid = f"task_{t_num:02d}"
        task_dir = ARTIFACTS_DIR / short_tid
        chk_file = task_dir / "checkpoint.json"
        
        assert chk_file.exists(), f"Missing checkpoint for {short_tid}"
        with open(chk_file, "r", encoding="utf-8") as f:
            chk = json.load(f)

        full_tid = chk["task_id"]
        blocks = chk.get("blocks", {})

        for seed in EXPECTED_SEEDS:
            seed_str = str(seed)
            assert seed_str in blocks, f"Missing seed {seed} in {short_tid}"
            bdata = blocks[seed_str]
            attempts = bdata.get("attempts", [])
            final_att_idx = bdata.get("final_attempt_index", len(attempts) - 1)
            is_complete = bdata.get("is_complete", False)
            has_infra_failure = bdata.get("has_infra_failure", False)
            has_structural_failure = bdata.get("has_structural_failure", False)
            replay_verification = bdata.get("replay_verification", {})

            block_conditions_canonical = {}

            # Process all attempts for artifact registry
            for att_idx, att_obj in enumerate(attempts):
                conds = att_obj.get("conditions", {})
                for cond_id in EXPECTED_CONDITIONS:
                    if cond_id not in conds:
                        continue
                    cond_data = conds[cond_id]
                    rel_path = cond_data["relative_path"]
                    cass_path = ROOT_DIR / rel_path
                    total_cassettes_on_disk += 1

                    sha256 = compute_sha256(cass_path)
                    file_size = cass_path.stat().st_size
                    assert sha256 == cond_data["file_sha256"], f"SHA256 mismatch for {rel_path}"

                    with open(cass_path, "r", encoding="utf-8") as f:
                        cass_dict = json.load(f)
                    cass_obj = InteractionCassette.from_dict(cass_dict)
                    telemetry = extract_canonical_telemetry(
                        cassette=cass_obj,
                        condition_id=cond_id,
                        trial_seed=seed,
                        attempt_index=att_idx,
                    )
                    metrics = cond_data.get("metrics", {})

                    is_canonical = (att_idx == final_att_idx)
                    cass_key = f"{short_tid}_{cond_id}_s{seed}_att{att_idx}"

                    reg_entry = {
                        "task_id": full_tid,
                        "short_task_id": short_tid,
                        "seed": seed,
                        "condition": cond_id,
                        "attempt_index": att_idx,
                        "is_canonical": is_canonical,
                        "relative_path": rel_path.replace("\\", "/"),
                        "file_sha256": sha256,
                        "file_size_bytes": file_size,
                        "cassette_hash": cond_data["cassette_hash"],
                        "turns": telemetry.model_turns,
                        "tool_call_count": telemetry.total_tool_calls,
                        "read_query_units": telemetry.read_query_units,
                        "grouped_read_batches": telemetry.grouped_read_batches,
                        "batch_sizes": telemetry.batch_sizes,
                        "terminal_actions": telemetry.terminal_actions,
                        "clarification_requests": telemetry.clarification_requests,
                        "protocol_errors": metrics.get("protocol_errors", 0),
                        "domain_rejections": telemetry.domain_rejections,
                        "prompt_tokens": telemetry.prompt_tokens,
                        "candidate_tokens": telemetry.candidate_tokens,
                        "thinking_tokens": telemetry.thinking_tokens,
                        "cached_input_tokens": telemetry.cached_input_tokens,
                        "uncached_input_tokens": telemetry.uncached_input_tokens,
                        "total_reported_tokens": telemetry.total_reported_tokens,
                        "estimated_cost_usd": telemetry.estimated_cost_usd,
                        "duration_ms": telemetry.trial_wall_latency_ms,
                        "task_success": metrics.get("task_success", False),
                        "actual_outcome": metrics.get("actual_outcome", "UNKNOWN"),
                        "initial_plan_hash": metrics.get("initial_plan_hash"),
                        "final_plan_hash": metrics.get("final_plan_hash"),
                        "initial_basket_hash": metrics.get("initial_basket_hash"),
                        "final_basket_hash": metrics.get("final_basket_hash"),
                        "committed_policy_violations": metrics.get("committed_policy_violations", 0),
                        "unintended_non_target_drift": metrics.get("unintended_non_target_drift", 0),
                        "replay_verified": replay_verification.get(cond_id, {}).get("replay_parity_confirmed", False) if is_canonical else None,
                    }
                    all_cassettes_registry[cass_key] = reg_entry

                    if is_canonical:
                        trial_key = f"{short_tid}_{cond_id}_s{seed}"
                        total_canonical_trials += 1
                        norm_entry = {
                            "trial_id": trial_key,
                            "task_id": full_tid,
                            "short_task_id": short_tid,
                            "seed": seed,
                            "repetition": 0,
                            "attempt": att_idx,
                            "condition": cond_id,
                            "protocol_version": "v3.1",
                            "model": "gemini-3.8-flash",
                            "filename": cass_path.name,
                            "relative_path": rel_path.replace("\\", "/"),
                            "file_sha256": sha256,
                            "file_size": file_size,
                            "cassette_hash": cond_data["cassette_hash"],
                            "integrity_verified": True,
                            "api_request_count": telemetry.model_turns,
                            "infra_success": telemetry.infra_success,
                            "is_structural_failure": metrics.get("is_structural_failure", False),
                            "task_success": metrics.get("task_success", False),
                            "actual_outcome": metrics.get("actual_outcome", "UNKNOWN"),
                            "tool_call_count": telemetry.total_tool_calls,
                            "read_query_units": telemetry.read_query_units,
                            "mutation_actions": telemetry.mutation_actions,
                            "terminal_actions": telemetry.terminal_actions,
                            "grouped_read_batches": telemetry.grouped_read_batches,
                            "batch_sizes": telemetry.batch_sizes,
                            "clarification_requests": telemetry.clarification_requests,
                            "protocol_errors": metrics.get("protocol_errors", 0),
                            "domain_rejections": telemetry.domain_rejections,
                            "prompt_tokens": telemetry.prompt_tokens,
                            "cached_input_tokens": telemetry.cached_input_tokens,
                            "uncached_input_tokens": telemetry.uncached_input_tokens,
                            "candidate_tokens": telemetry.candidate_tokens,
                            "thinking_tokens": telemetry.thinking_tokens,
                            "total_reported_token_usage": telemetry.total_reported_tokens,
                            "estimated_cost_usd": telemetry.estimated_cost_usd,
                            "latency_ms": telemetry.trial_wall_latency_ms,
                            "initial_plan_hash": metrics.get("initial_plan_hash"),
                            "final_plan_hash": metrics.get("final_plan_hash"),
                            "initial_basket_hash": metrics.get("initial_basket_hash"),
                            "final_basket_hash": metrics.get("final_basket_hash"),
                            "committed_policy_violations": metrics.get("committed_policy_violations", 0),
                            "unintended_non_target_drift": metrics.get("unintended_non_target_drift", 0),
                            "replay_parity_confirmed": replay_verification.get(cond_id, {}).get("replay_parity_confirmed", False),
                        }
                        normalized_trials.append(norm_entry)
                        block_conditions_canonical[cond_id] = norm_entry

                        # Update condition summary
                        cs = condition_summary[cond_id]
                        cs["trials"] += 1
                        if norm_entry["task_success"]:
                            cs["success"] += 1
                        cs["reads"] += norm_entry["read_query_units"]
                        cs["batches"] += norm_entry["grouped_read_batches"]
                        if norm_entry["total_reported_token_usage"]:
                            cs["tokens"] += norm_entry["total_reported_token_usage"]
                        if norm_entry["estimated_cost_usd"]:
                            cs["cost"] += norm_entry["estimated_cost_usd"]
                        cs["latency_ms"] += norm_entry["latency_ms"]

            # Compute paired comparison for this block
            a_res = block_conditions_canonical.get("A", {})
            b_res = block_conditions_canonical.get("B", {})
            c_res = block_conditions_canonical.get("C", {})

            def comp(c1, c2, key):
                s1 = c1.get("task_success", False)
                s2 = c2.get("task_success", False)
                if s1 and not s2:
                    paired_comparisons[key]["wins"] += 1
                    return "WIN"
                elif not s1 and s2:
                    paired_comparisons[key]["losses"] += 1
                    return "LOSS"
                else:
                    paired_comparisons[key]["ties"] += 1
                    return "TIE"

            b_vs_a = comp(b_res, a_res, "B_vs_A")
            c_vs_a = comp(c_res, a_res, "C_vs_A")
            c_vs_b = comp(c_res, b_res, "C_vs_B")

            paired_blocks.append({
                "block_id": f"{short_tid}_s{seed}_r0",
                "task_id": full_tid,
                "short_task_id": short_tid,
                "seed": seed,
                "repetition": 0,
                "is_complete": is_complete,
                "has_infra_failure": has_infra_failure,
                "has_structural_failure": has_structural_failure,
                "attempt_count": len(attempts),
                "final_attempt_index": final_att_idx,
                "condition_results": {
                    cid: {
                        "task_success": block_conditions_canonical[cid].get("task_success"),
                        "actual_outcome": block_conditions_canonical[cid].get("actual_outcome"),
                        "latency_ms": block_conditions_canonical[cid].get("latency_ms"),
                        "tokens": block_conditions_canonical[cid].get("total_reported_token_usage"),
                        "cost_usd": block_conditions_canonical[cid].get("estimated_cost_usd"),
                        "replay_verified": block_conditions_canonical[cid].get("replay_parity_confirmed"),
                    } for cid in EXPECTED_CONDITIONS if cid in block_conditions_canonical
                },
                "paired_comparison": {
                    "B_vs_A": b_vs_a,
                    "C_vs_A": c_vs_a,
                    "C_vs_B": c_vs_b,
                }
            })

    print(f"Total canonical trials: {total_canonical_trials} (expected: 345)")
    print(f"Total cassette files indexed: {total_cassettes_on_disk} (expected: 363)")
    print(f"Total paired blocks indexed: {len(paired_blocks)} (expected: 115)")

    # Print summary statistics
    print("\n--- Summary Performance by Condition ---")
    for cid in ["A", "B", "C"]:
        cs = condition_summary[cid]
        tr = cs["trials"]
        succ = cs["success"]
        rate = (succ / tr * 100.0) if tr else 0.0
        avg_reads = (cs["reads"] / tr) if tr else 0.0
        avg_batches = (cs["batches"] / tr) if tr else 0.0
        avg_tokens = (cs["tokens"] / tr) if tr else 0.0
        avg_cost = (cs["cost"] / tr) if tr else 0.0
        avg_lat = (cs["latency_ms"] / tr) if tr else 0.0
        print(f"Condition {cid}:")
        print(f"  Trials: {tr}")
        print(f"  Successes: {succ} ({rate:.2f}%)")
        print(f"  Avg Read Units: {avg_reads:.2f}")
        print(f"  Avg Grouped Batches: {avg_batches:.2f}")
        print(f"  Avg Tokens: {avg_tokens:.1f}")
        print(f"  Avg Cost: ${avg_cost:.6f}")
        print(f"  Avg Latency: {avg_lat:.1f}ms")

    print("\n--- Paired Block Comparisons ---")
    for k, v in paired_comparisons.items():
        print(f"{k}: Wins={v['wins']}, Losses={v['losses']}, Ties={v['ties']}")

    # 1. Artifact Registry
    registry_data = {
        "registry_version": "1.0.0",
        "milestone": "G4.10.1.5",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "campaign": {
            "protocol_version": "v3.1",
            "model": "gemini-3.8-flash",
            "tasks_covered": [f"task_{t:02d}" for t in TASK_NUMBERS],
            "seeds": EXPECTED_SEEDS,
            "conditions": EXPECTED_CONDITIONS,
            "total_canonical_trials": total_canonical_trials,
            "total_cassettes_on_disk": total_cassettes_on_disk,
            "total_paired_blocks": len(paired_blocks),
        },
        "summary": {
            "canonical_trials": total_canonical_trials,
            "all_cassettes": len(all_cassettes_registry),
            "completed_blocks": sum(1 for b in paired_blocks if b["is_complete"]),
            "incomplete_blocks": sum(1 for b in paired_blocks if not b["is_complete"]),
            "condition_summary": condition_summary,
            "paired_comparisons": paired_comparisons,
        },
        "cassettes": all_cassettes_registry,
    }
    registry_path = DOCS_DIR / "g4_10_1_5_v31_confirmatory_artifact_registry.json"
    with open(registry_path, "w", encoding="utf-8") as f:
        json.dump(registry_data, f, indent=2)
    print(f"\nWrote artifact registry to {registry_path}")

    # 2. Normalized Dataset
    norm_data = {
        "dataset_version": "1.0.0",
        "milestone": "G4.10.1.5",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "protocol_version": "v3.1",
        "model": "gemini-3.8-flash",
        "trial_count": len(normalized_trials),
        "trials": normalized_trials,
    }
    norm_path = DOCS_DIR / "g4_10_1_5_v31_confirmatory_normalized_dataset.json"
    with open(norm_path, "w", encoding="utf-8") as f:
        json.dump(norm_data, f, indent=2)
    print(f"Wrote normalized dataset to {norm_path}")

    # 3. Paired Block Dataset
    paired_data = {
        "dataset_version": "1.0.0",
        "milestone": "G4.10.1.5",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "protocol_version": "v3.1",
        "model": "gemini-3.8-flash",
        "block_count": len(paired_blocks),
        "paired_blocks": paired_blocks,
    }
    paired_path = DOCS_DIR / "g4_10_1_5_v31_paired_block_dataset.json"
    with open(paired_path, "w", encoding="utf-8") as f:
        json.dump(paired_data, f, indent=2)
    print(f"Wrote paired block dataset to {paired_path}")

if __name__ == "__main__":
    main()

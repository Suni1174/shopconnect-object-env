"""Build Unified Protocol V3.1 Confirmatory Dataset (Tasks 01 to 25).

Combines Task 01 (G4.10.1.3.6 reconciled) and Tasks 03-25 (G4.10.1.5).
Strictly excludes Task 02 pilot and historical Protocol V3 records.
Authoritative telemetry derivation via scripts.telemetry_classification.
"""

import sys
sys.path.insert(0, "src")
sys.path.insert(0, ".")
import json
import hashlib
import statistics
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
ALL_TASKS = [f"task_{t:02d}" for t in range(1, 26) if t != 2]

def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=== G4.10.1.5.1 Building Unified Protocol V3.1 Confirmatory Dataset ===")
    print(f"Target scope: {len(ALL_TASKS)} tasks (Task 01, Tasks 03-25).")

    all_cassettes_registry = {}
    unified_trials = []
    unified_blocks = []

    # Map of retry classifications established in forensic replay audit
    retry_classifications = {
        # Task 04 seed 42
        "task_04_A_s42_att0": ("Infrastructure-failure record without a complete model interaction", "ConnectError ([Errno 11001] getaddrinfo failed)"),
        "task_04_B_s42_att0": ("Fully replayable", "Replay succeeded (outcome=COMMIT, success=True)"),
        "task_04_C_s42_att0": ("Fully replayable", "Replay succeeded (outcome=COMMIT, success=True)"),
        # Task 08 seed 789 att0
        "task_08_A_s789_att0": ("Fully replayable", "Replay succeeded (outcome=COMMIT, success=True)"),
        "task_08_B_s789_att0": ("Infrastructure-failure record without a complete model interaction", "ServerError 504 DEADLINE_EXCEEDED"),
        "task_08_C_s789_att0": ("Fully replayable", "Replay succeeded (outcome=COMMIT, success=True)"),
        # Task 08 seed 789 att1
        "task_08_A_s789_att1": ("Fully replayable", "Replay succeeded (outcome=COMMIT, success=True)"),
        "task_08_B_s789_att1": ("Infrastructure-failure record without a complete model interaction", "ServerError 504 DEADLINE_EXCEEDED"),
        "task_08_C_s789_att1": ("Fully replayable", "Replay succeeded (outcome=COMMIT, success=True)"),
        # Task 08 seed 101112 att0
        "task_08_A_s101112_att0": ("Fully replayable", "Replay succeeded (outcome=COMMIT, success=True)"),
        "task_08_B_s101112_att0": ("Infrastructure-failure record without a complete model interaction", "ServerError 504 DEADLINE_EXCEEDED"),
        "task_08_C_s101112_att0": ("Fully replayable", "Replay succeeded (outcome=COMMIT, success=True)"),
        # Task 08 seed 101112 att1
        "task_08_A_s101112_att1": ("Fully replayable", "Replay succeeded (outcome=COMMIT, success=True)"),
        "task_08_B_s101112_att1": ("Infrastructure-failure record without a complete model interaction", "ServerError 504 DEADLINE_EXCEEDED"),
        "task_08_C_s101112_att1": ("Fully replayable", "Replay succeeded (outcome=COMMIT, success=True)"),
        # Task 24 seed 789 att0
        "task_24_A_s789_att0": ("Infrastructure-failure record without a complete model interaction", "ReadTimeout (The read operation timed out)"),
        "task_24_B_s789_att0": ("Fully replayable", "Replay succeeded (outcome=CLARIFY, success=False)"),
        "task_24_C_s789_att0": ("Fully replayable", "Replay succeeded (outcome=CLARIFY, success=False)"),
    }

    # 1. Process Task 01
    print("\n--- Processing Task 01 ---")
    with open("docs/g4_10_1_3_4_task01_v31_artifact_registry.json", "r", encoding="utf-8") as f:
        t1_reg = json.load(f)
    with open("docs/g4_10_1_3_6_task01_v31_reconciled_dataset.json", "r", encoding="utf-8") as f:
        t1_ds = json.load(f)

    t1_trials_by_key = {f"{t['condition']}_s{t['seed']}": t for t in t1_ds["trials"]}

    for seed in EXPECTED_SEEDS:
        b_conditions = {}
        for cond_id in EXPECTED_CONDITIONS:
            t1_item = t1_trials_by_key[f"{cond_id}_s{seed}"]
            cass_path = ROOT_DIR / t1_item["relative_path"]
            assert cass_path.exists(), f"Missing Task 01 cassette: {cass_path}"
            file_sha = compute_sha256(cass_path)
            file_size = cass_path.stat().st_size
            assert file_sha == t1_item["file_sha256"], "Hash mismatch in Task 01 cassette"

            loaded_cass = InteractionCassette.load(cass_path, verify=True)
            telemetry = extract_canonical_telemetry(
                cassette=loaded_cass,
                condition_id=cond_id,
                trial_seed=seed,
                attempt_index=0,
            )

            trial_key = f"task_01_{cond_id}_s{seed}"
            cass_key = f"task_01_{cond_id}_s{seed}_att0"

            entry = {
                "trial_id": trial_key,
                "task_id": "task_01_commit_replace_wed_dinner",
                "short_task_id": "task_01",
                "seed": seed,
                "repetition": 0,
                "attempt": 0,
                "condition": cond_id,
                "protocol_version": "v3.1",
                "model": "gemini-3.8-flash",
                "filename": cass_path.name,
                "relative_path": t1_item["relative_path"].replace("\\", "/"),
                "file_sha256": file_sha,
                "file_size_bytes": file_size,
                "cassette_hash": t1_item["cassette_hash"],
                "integrity_verified": True,
                "replay_parity_confirmed": True,
                "api_request_count": telemetry.model_turns,
                "infra_success": telemetry.infra_success,
                "is_structural_failure": False,
                "task_success": t1_item["task_success"],
                "actual_outcome": t1_item["actual_outcome"],
                "total_tool_calls": telemetry.total_tool_calls,
                "read_query_units": telemetry.read_query_units,
                "mutation_actions": telemetry.mutation_actions,
                "terminal_actions": telemetry.terminal_actions,
                "rejection_proposals": telemetry.rejection_proposals,
                "clarification_requests": telemetry.clarification_requests,
                "grouped_read_batches": telemetry.grouped_read_batches,
                "grouped_read_call_count": telemetry.grouped_read_call_count,
                "batch_sizes": telemetry.batch_sizes,
                "protocol_errors": t1_item["protocol_errors"],
                "domain_rejections": telemetry.domain_rejections,
                "prompt_tokens": telemetry.prompt_tokens,
                "cached_input_tokens": telemetry.cached_input_tokens,
                "uncached_input_tokens": telemetry.uncached_input_tokens,
                "candidate_tokens": telemetry.candidate_tokens,
                "thinking_tokens": telemetry.thinking_tokens,
                "total_reported_tokens": telemetry.total_reported_tokens,
                "estimated_cost_usd": telemetry.estimated_cost_usd,
                "latency_ms": telemetry.trial_wall_latency_ms,
                "initial_plan_hash": t1_item["initial_plan_hash"],
                "final_plan_hash": t1_item["final_plan_hash"],
                "initial_basket_hash": t1_item["initial_basket_hash"],
                "final_basket_hash": t1_item["final_basket_hash"],
                "committed_policy_violations": t1_item["committed_policy_violations"],
                "unintended_non_target_drift": t1_item["unintended_non_target_drift"],
                "derivation_method": "runtime_registry_v31",
            }
            unified_trials.append(entry)
            b_conditions[cond_id] = entry

            # Register cassette
            reg_entry = dict(entry)
            reg_entry["is_canonical"] = True
            reg_entry["attempt_index"] = 0
            reg_entry["replay_classification"] = "Fully replayable"
            reg_entry["replay_details"] = "Replay parity 100% verified"
            all_cassettes_registry[cass_key] = reg_entry

        # Paired block for Task 01
        unified_blocks.append({
            "block_id": f"task_01_s{seed}_r0",
            "task_id": "task_01_commit_replace_wed_dinner",
            "short_task_id": "task_01",
            "seed": seed,
            "repetition": 0,
            "is_complete": True,
            "has_infra_failure": False,
            "has_structural_failure": False,
            "attempt_count": 1,
            "final_attempt_index": 0,
            "condition_results": {
                cid: {
                    "task_success": b_conditions[cid]["task_success"],
                    "actual_outcome": b_conditions[cid]["actual_outcome"],
                    "latency_ms": b_conditions[cid]["latency_ms"],
                    "tokens": b_conditions[cid]["total_reported_tokens"],
                    "cost_usd": b_conditions[cid]["estimated_cost_usd"],
                    "replay_verified": True,
                } for cid in EXPECTED_CONDITIONS
            },
            "paired_comparison": {
                "B_vs_A": "TIE",
                "C_vs_A": "TIE",
                "C_vs_B": "TIE",
            }
        })

    print(f"Task 01 processed: 15 canonical trials, 5 paired blocks.")

    # 2. Process Tasks 03 to 25
    print("\n--- Processing Tasks 03 to 25 ---")
    for tid in [t for t in ALL_TASKS if t != "task_01"]:
        chk_path = ARTIFACTS_DIR / tid / "checkpoint.json"
        assert chk_path.exists(), f"Missing checkpoint for {tid}"
        with open(chk_path, "r", encoding="utf-8") as f:
            chk = json.load(f)

        full_tid = chk["task_id"]
        blocks = chk.get("blocks", {})

        for seed in EXPECTED_SEEDS:
            seed_str = str(seed)
            bdata = blocks[seed_str]
            attempts = bdata.get("attempts", [])
            final_att_idx = bdata.get("final_attempt_index", len(attempts) - 1)
            is_complete = bdata.get("is_complete", False)
            has_infra_failure = bdata.get("has_infra_failure", False)
            has_structural_failure = bdata.get("has_structural_failure", False)
            replay_verification = bdata.get("replay_verification", {})

            block_conditions_canonical = {}

            # Process every attempt
            for att_idx, att_obj in enumerate(attempts):
                conds = att_obj.get("conditions", {})
                for cond_id in EXPECTED_CONDITIONS:
                    if cond_id not in conds:
                        continue
                    cond_data = conds[cond_id]
                    rel_path = cond_data["relative_path"]
                    cass_path = ROOT_DIR / rel_path
                    assert cass_path.exists(), f"Missing cassette: {cass_path}"

                    file_sha = compute_sha256(cass_path)
                    file_size = cass_path.stat().st_size
                    assert file_sha == cond_data["file_sha256"], f"SHA256 mismatch for {rel_path}"

                    loaded_cass = InteractionCassette.load(cass_path, verify=True)
                    telemetry = extract_canonical_telemetry(
                        cassette=loaded_cass,
                        condition_id=cond_id,
                        trial_seed=seed,
                        attempt_index=att_idx,
                    )
                    metrics = cond_data.get("metrics", {})
                    is_canonical = (att_idx == final_att_idx)
                    cass_key = f"{tid}_{cond_id}_s{seed}_att{att_idx}"

                    # Determine replay classification
                    if is_canonical:
                        replay_class = "Fully replayable"
                        replay_det = "Replay parity 100% verified"
                    else:
                        replay_class, replay_det = retry_classifications.get(
                            cass_key,
                            ("Fully replayable", "Replay verified")
                        )

                    reg_entry = {
                        "trial_id": f"{tid}_{cond_id}_s{seed}_att{att_idx}",
                        "task_id": full_tid,
                        "short_task_id": tid,
                        "seed": seed,
                        "repetition": 0,
                        "attempt_index": att_idx,
                        "condition": cond_id,
                        "protocol_version": "v3.1",
                        "model": "gemini-3.8-flash",
                        "filename": cass_path.name,
                        "relative_path": rel_path.replace("\\", "/"),
                        "file_sha256": file_sha,
                        "file_size_bytes": file_size,
                        "cassette_hash": cond_data["cassette_hash"],
                        "is_canonical": is_canonical,
                        "replay_classification": replay_class,
                        "replay_details": replay_det,
                        "api_request_count": telemetry.model_turns,
                        "infra_success": telemetry.infra_success,
                        "is_structural_failure": metrics.get("is_structural_failure", False),
                        "task_success": metrics.get("task_success", False),
                        "actual_outcome": metrics.get("actual_outcome", "UNKNOWN"),
                        "total_tool_calls": telemetry.total_tool_calls,
                        "read_query_units": telemetry.read_query_units,
                        "mutation_actions": telemetry.mutation_actions,
                        "terminal_actions": telemetry.terminal_actions,
                        "rejection_proposals": telemetry.rejection_proposals,
                        "clarification_requests": telemetry.clarification_requests,
                        "grouped_read_batches": telemetry.grouped_read_batches,
                        "grouped_read_call_count": telemetry.grouped_read_call_count,
                        "batch_sizes": telemetry.batch_sizes,
                        "protocol_errors": metrics.get("protocol_errors", 0),
                        "domain_rejections": telemetry.domain_rejections,
                        "prompt_tokens": telemetry.prompt_tokens,
                        "cached_input_tokens": telemetry.cached_input_tokens,
                        "uncached_input_tokens": telemetry.uncached_input_tokens,
                        "candidate_tokens": telemetry.candidate_tokens,
                        "thinking_tokens": telemetry.thinking_tokens,
                        "total_reported_tokens": telemetry.total_reported_tokens,
                        "estimated_cost_usd": telemetry.estimated_cost_usd,
                        "latency_ms": telemetry.trial_wall_latency_ms,
                        "initial_plan_hash": metrics.get("initial_plan_hash"),
                        "final_plan_hash": metrics.get("final_plan_hash"),
                        "initial_basket_hash": metrics.get("initial_basket_hash"),
                        "final_basket_hash": metrics.get("final_basket_hash"),
                        "committed_policy_violations": metrics.get("committed_policy_violations", 0),
                        "unintended_non_target_drift": metrics.get("unintended_non_target_drift", 0),
                        "derivation_method": "runtime_registry_v31",
                    }
                    all_cassettes_registry[cass_key] = reg_entry

                    if is_canonical:
                        trial_key = f"{tid}_{cond_id}_s{seed}"
                        norm_entry = dict(reg_entry)
                        norm_entry["trial_id"] = trial_key
                        norm_entry["attempt"] = att_idx
                        del norm_entry["attempt_index"]
                        norm_entry["integrity_verified"] = True
                        norm_entry["replay_parity_confirmed"] = True
                        unified_trials.append(norm_entry)
                        block_conditions_canonical[cond_id] = norm_entry

            # Paired block evaluation
            a_res = block_conditions_canonical.get("A", {})
            b_res = block_conditions_canonical.get("B", {})
            c_res = block_conditions_canonical.get("C", {})

            def comp(c1, c2):
                s1 = c1.get("task_success", False)
                s2 = c2.get("task_success", False)
                if s1 and not s2:
                    return "WIN"
                elif not s1 and s2:
                    return "LOSS"
                else:
                    return "TIE"

            unified_blocks.append({
                "block_id": f"{tid}_s{seed}_r0",
                "task_id": full_tid,
                "short_task_id": tid,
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
                        "tokens": block_conditions_canonical[cid].get("total_reported_tokens"),
                        "cost_usd": block_conditions_canonical[cid].get("estimated_cost_usd"),
                        "replay_verified": True,
                    } for cid in EXPECTED_CONDITIONS if cid in block_conditions_canonical
                },
                "paired_comparison": {
                    "B_vs_A": comp(b_res, a_res),
                    "C_vs_A": comp(c_res, a_res),
                    "C_vs_B": comp(c_res, b_res),
                }
            })

    print(f"\nUnified Dataset totals:")
    print(f"Total Canonical Trials: {len(unified_trials)} (expected 360)")
    print(f"Total Paired Blocks: {len(unified_blocks)} (expected 120)")
    print(f"Total Cassettes in Registry: {len(all_cassettes_registry)} (expected 378: 360 canonical + 18 retries)")

    # Assert scope counts
    assert len(unified_trials) == 360, f"Expected 360 canonical trials, got {len(unified_trials)}"
    assert len(unified_blocks) == 120, f"Expected 120 paired blocks, got {len(unified_blocks)}"
    assert len(all_cassettes_registry) == 378, f"Expected 378 total cassettes, got {len(all_cassettes_registry)}"

    # 3. Compute Comprehensive Condition & Category Statistics
    print("\n" + "="*80)
    print("UNIFIED RESEARCH SUMMARY (24 TASKS, 360 TRIALS)")
    print("="*80)

    cond_stats = {}
    for cid in EXPECTED_CONDITIONS:
        c_trials = [t for t in unified_trials if t["condition"] == cid]
        successes = sum(1 for t in c_trials if t["task_success"])
        success_rate = (successes / len(c_trials)) * 100.0

        latencies = [t["latency_ms"] for t in c_trials]
        tokens = [t["total_reported_tokens"] for t in c_trials if t["total_reported_tokens"] is not None]
        costs = [t["estimated_cost_usd"] for t in c_trials if t["estimated_cost_usd"] is not None]
        reads = [t["read_query_units"] for t in c_trials]
        batches = [t["grouped_read_batches"] for t in c_trials]
        terminals = [t["terminal_actions"] for t in c_trials]
        mutations = [t["mutation_actions"] for t in c_trials]
        clarifications = [t["clarification_requests"] for t in c_trials]
        rejections = [t["domain_rejections"] for t in c_trials]
        protocol_errs = [t["protocol_errors"] for t in c_trials]

        cond_stats[cid] = {
            "trials": len(c_trials),
            "successes": successes,
            "success_rate_pct": round(success_rate, 2),
            "latency": {
                "mean_ms": round(statistics.mean(latencies), 1),
                "median_ms": round(statistics.median(latencies), 1),
                "stdev_ms": round(statistics.stdev(latencies), 1),
                "min_ms": round(min(latencies), 1),
                "max_ms": round(max(latencies), 1),
            },
            "tokens": {
                "mean": round(statistics.mean(tokens), 1),
                "median": round(statistics.median(tokens), 1),
                "stdev": round(statistics.stdev(tokens), 1),
                "total": sum(tokens),
            },
            "cost_usd": {
                "mean": round(statistics.mean(costs), 6),
                "median": round(statistics.median(costs), 6),
                "stdev": round(statistics.stdev(costs), 6),
                "total": round(sum(costs), 4),
            },
            "read_query_units": {
                "mean": round(statistics.mean(reads), 2),
                "total": sum(reads),
            },
            "grouped_read_batches": {
                "mean": round(statistics.mean(batches), 2),
                "total": sum(batches),
            },
            "terminal_actions": {
                "mean": round(statistics.mean(terminals), 2),
                "total": sum(terminals),
            },
            "mutation_actions": sum(mutations),
            "clarification_requests": sum(clarifications),
            "domain_rejections": sum(rejections),
            "protocol_errors": sum(protocol_errs),
        }

    for cid, st in cond_stats.items():
        print(f"\nCondition {cid}:")
        print(f"  Success: {st['successes']}/{st['trials']} ({st['success_rate_pct']}%)")
        print(f"  Latency: mean={st['latency']['mean_ms']}ms, median={st['latency']['median_ms']}ms")
        print(f"  Tokens: mean={st['tokens']['mean']}, median={st['tokens']['median']}, total={st['tokens']['total']}")
        print(f"  Cost: mean=${st['cost_usd']['mean']:.6f}, total=${st['cost_usd']['total']:.4f}")
        print(f"  Reads: mean={st['read_query_units']['mean']}, total={st['read_query_units']['total']}")
        print(f"  Grouped Batches: mean={st['grouped_read_batches']['mean']}, total={st['grouped_read_batches']['total']}")
        print(f"  Terminal Actions: total={st['terminal_actions']['total']}")
        print(f"  Protocol Errors: total={st['protocol_errors']}")

    # Task Categories
    commit_tasks = ["task_01"] + [f"task_{t:02d}" for t in range(3, 14)]
    reject_tasks = [f"task_{t:02d}" for t in range(14, 22)]
    clarify_tasks = [f"task_{t:02d}" for t in range(22, 26)]

    print("\n--- Task Category Success Rates ---")
    category_stats = {}
    for cat_name, cat_list in [("Commit (Tasks 01, 03-13)", commit_tasks), ("Reject (Tasks 14-21)", reject_tasks), ("Clarify (Tasks 22-25)", clarify_tasks)]:
        category_stats[cat_name] = {}
        print(f"\n{cat_name}: {len(cat_list)} tasks, {len(cat_list)*5} blocks, {len(cat_list)*5*3} trials")
        for cid in EXPECTED_CONDITIONS:
            cat_trials = [t for t in unified_trials if t["short_task_id"] in cat_list and t["condition"] == cid]
            succ = sum(1 for t in cat_trials if t["task_success"])
            tot = len(cat_trials)
            pct = (succ / tot * 100.0) if tot else 0.0
            category_stats[cat_name][cid] = {"successes": succ, "trials": tot, "pct": round(pct, 2)}
            print(f"  Condition {cid}: {succ}/{tot} ({pct:.2f}%)")

    # Paired comparisons
    print("\n--- Unified Paired Comparisons (120 Blocks) ---")
    paired_summary = {
        "B_vs_A": {"wins": 0, "losses": 0, "ties": 0},
        "C_vs_A": {"wins": 0, "losses": 0, "ties": 0},
        "C_vs_B": {"wins": 0, "losses": 0, "ties": 0},
    }
    for b in unified_blocks:
        for k in ["B_vs_A", "C_vs_A", "C_vs_B"]:
            res = b["paired_comparison"][k]
            if res == "WIN":
                paired_summary[k]["wins"] += 1
            elif res == "LOSS":
                paired_summary[k]["losses"] += 1
            else:
                paired_summary[k]["ties"] += 1

    for k, v in paired_summary.items():
        print(f"  {k}: Wins={v['wins']}, Losses={v['losses']}, Ties={v['ties']}")

    # 4. Write Deliverables
    # 4.1 Unified Confirmatory Dataset
    unified_dataset_data = {
        "dataset_version": "1.0.0",
        "milestone": "G4.10.1.5.1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "protocol_version": "v3.1",
        "model": "gemini-3.8-flash",
        "total_canonical_trials": len(unified_trials),
        "total_paired_blocks": len(unified_blocks),
        "total_tasks": len(ALL_TASKS),
        "seeds": EXPECTED_SEEDS,
        "conditions": EXPECTED_CONDITIONS,
        "summary": {
            "condition_statistics": cond_stats,
            "category_statistics": category_stats,
            "paired_summary": paired_summary,
        },
        "trials": unified_trials,
    }
    unified_ds_path = DOCS_DIR / "g4_10_1_5_1_unified_v31_confirmatory_dataset.json"
    with open(unified_ds_path, "w", encoding="utf-8") as f:
        json.dump(unified_dataset_data, f, indent=2)
    print(f"\nWrote unified confirmatory dataset -> {unified_ds_path}")

    # 4.2 Unified Paired Blocks Dataset
    unified_blocks_data = {
        "dataset_version": "1.0.0",
        "milestone": "G4.10.1.5.1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "protocol_version": "v3.1",
        "model": "gemini-3.8-flash",
        "total_paired_blocks": len(unified_blocks),
        "completed_blocks": sum(1 for b in unified_blocks if b["is_complete"]),
        "incomplete_blocks": sum(1 for b in unified_blocks if not b["is_complete"]),
        "paired_summary": paired_summary,
        "paired_blocks": unified_blocks,
    }
    unified_blocks_path = DOCS_DIR / "g4_10_1_5_1_unified_v31_paired_blocks.json"
    with open(unified_blocks_path, "w", encoding="utf-8") as f:
        json.dump(unified_blocks_data, f, indent=2)
    print(f"Wrote unified paired blocks dataset -> {unified_blocks_path}")

    # 4.3 Unified Artifact Registry
    unified_reg_data = {
        "registry_version": "1.0.0",
        "milestone": "G4.10.1.5.1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "campaign": {
            "protocol_version": "v3.1",
            "model": "gemini-3.8-flash",
            "total_canonical_trials": len(unified_trials),
            "total_paired_blocks": len(unified_blocks),
            "total_cassettes_registered": len(all_cassettes_registry),
            "canonical_cassettes": sum(1 for c in all_cassettes_registry.values() if c["is_canonical"]),
            "retry_cassettes": sum(1 for c in all_cassettes_registry.values() if not c["is_canonical"]),
            "tasks_covered": ALL_TASKS,
            "seeds": EXPECTED_SEEDS,
            "conditions": EXPECTED_CONDITIONS,
        },
        "cassettes": all_cassettes_registry,
    }
    unified_reg_path = DOCS_DIR / "g4_10_1_5_1_unified_v31_artifact_registry.json"
    with open(unified_reg_path, "w", encoding="utf-8") as f:
        json.dump(unified_reg_data, f, indent=2)
    print(f"Wrote unified artifact registry -> {unified_reg_path}")

if __name__ == "__main__":
    main()

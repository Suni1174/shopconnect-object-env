import json
import statistics
from pathlib import Path

with open("docs/g4_10_1_5_1_unified_v31_confirmatory_dataset.json", "r", encoding="utf-8") as f:
    unif_data = json.load(f)

trials = unif_data["trials"]

# Helper for computing complete statistics
def get_stats(vals, digits=2):
    valid = [v for v in vals if v is not None]
    n_total = len(vals)
    n_valid = len(valid)
    n_null = n_total - n_valid
    if n_valid == 0:
        return {
            "total_count": n_total,
            "valid_count": 0,
            "null_count": n_null,
            "sum": None,
            "mean_valid": None,
            "mean_total": None,
            "median": None,
            "stdev": None,
            "min": None,
            "max": None,
        }
    val_sum = sum(valid)
    return {
        "total_count": n_total,
        "valid_count": n_valid,
        "null_count": n_null,
        "sum": round(val_sum, digits) if isinstance(val_sum, float) else val_sum,
        "mean_valid": round(val_sum / n_valid, digits),
        "mean_total": round(val_sum / n_total, digits),
        "median": round(statistics.median(valid), digits),
        "stdev": round(statistics.stdev(valid), digits) if n_valid > 1 else 0.0,
        "min": round(min(valid), digits),
        "max": round(max(valid), digits),
    }

# Build dataset for a specific slice of trials
def build_scope_stats(trial_slice):
    metric_keys = [
        ("latency_ms", 1),
        ("prompt_tokens", 1),
        ("cached_input_tokens", 1),
        ("uncached_input_tokens", 1),
        ("candidate_tokens", 1),
        ("thinking_tokens", 1),
        ("total_reported_tokens", 1),
        ("estimated_cost_usd", 6),
        ("read_query_units", 2),
        ("grouped_read_batches", 2),
        ("grouped_read_call_count", 2),
        ("total_tool_calls", 2),
        ("terminal_actions", 2),
        ("mutation_actions", 2),
        ("rejection_proposals", 2),
        ("clarification_requests", 2),
        ("domain_rejections", 2),
        ("protocol_errors", 2),
        ("committed_policy_violations", 2),
        ("unintended_non_target_drift", 2),
    ]
    res = {
        "trials_count": len(trial_slice),
        "task_success_count": sum(1 for t in trial_slice if t.get("task_success")),
        "task_success_rate": round(sum(1 for t in trial_slice if t.get("task_success")) / len(trial_slice) * 100, 2) if trial_slice else 0.0,
        "infra_success_count": sum(1 for t in trial_slice if t.get("infra_success") and t.get("actual_outcome") != "ERROR"),
        "metrics": {},
    }
    for k, d in metric_keys:
        vals = [t.get(k) for t in trial_slice]
        res["metrics"][k] = get_stats(vals, d)
    return res

report_data = {
    "task_01": {c: build_scope_stats([t for t in trials if t["short_task_id"] == "task_01" and t["condition"] == c]) for c in ["A", "B", "C"]},
    "tasks_03_25": {c: build_scope_stats([t for t in trials if t["short_task_id"] != "task_01" and t["condition"] == c]) for c in ["A", "B", "C"]},
    "unified_24_tasks": {c: build_scope_stats([t for t in trials if t["condition"] == c]) for c in ["A", "B", "C"]},
}

# Task Categories in Unified
commit_ids = ["task_01"] + [f"task_{t:02d}" for t in range(3, 14)]
reject_ids = [f"task_{t:02d}" for t in range(14, 22)]
clarify_ids = [f"task_{t:02d}" for t in range(22, 26)]

report_data["categories"] = {
    "commit": {c: build_scope_stats([t for t in trials if t["short_task_id"] in commit_ids and t["condition"] == c]) for c in ["A", "B", "C"]},
    "reject": {c: build_scope_stats([t for t in trials if t["short_task_id"] in reject_ids and t["condition"] == c]) for c in ["A", "B", "C"]},
    "clarify": {c: build_scope_stats([t for t in trials if t["short_task_id"] in clarify_ids and t["condition"] == c]) for c in ["A", "B", "C"]},
}

# Paired Block Comparisons
with open("docs/g4_10_1_5_1_unified_v31_paired_blocks.json", "r", encoding="utf-8") as f:
    pb_data = json.load(f)

blocks = pb_data["paired_blocks"]
def get_pairwise_counts(b_list):
    res = {
        "B_vs_A": {"wins": 0, "losses": 0, "ties": 0},
        "C_vs_A": {"wins": 0, "losses": 0, "ties": 0},
        "C_vs_B": {"wins": 0, "losses": 0, "ties": 0},
    }
    for b in b_list:
        for comp_k in ["B_vs_A", "C_vs_A", "C_vs_B"]:
            ans = b["paired_comparison"][comp_k]
            if ans == "WIN":
                res[comp_k]["wins"] += 1
            elif ans == "LOSS":
                res[comp_k]["losses"] += 1
            else:
                res[comp_k]["ties"] += 1
    return res

report_data["paired_comparisons"] = {
    "task_01": get_pairwise_counts([b for b in blocks if b["short_task_id"] == "task_01"]),
    "tasks_03_25": get_pairwise_counts([b for b in blocks if b["short_task_id"] != "task_01"]),
    "unified_24_tasks": get_pairwise_counts(blocks),
}

with open("scratch/comprehensive_stats.json", "w", encoding="utf-8") as f:
    json.dump(report_data, f, indent=2)

print("Generated scratch/comprehensive_stats.json successfully.")

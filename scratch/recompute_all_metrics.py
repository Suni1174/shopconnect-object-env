import json
import statistics
from pathlib import Path

# Load unified dataset
with open("docs/g4_10_1_5_1_unified_v31_confirmatory_dataset.json", "r", encoding="utf-8") as f:
    unif_ds = json.load(f)

trials = unif_ds["trials"]

def analyze_metric(values, name, digits=2):
    valid = [v for v in values if v is not None]
    null_count = len(values) - len(valid)
    if not valid:
        return {
            "name": name,
            "total_count": len(values),
            "valid_count": 0,
            "null_count": null_count,
            "sum": None,
            "mean_valid": None,
            "mean_total": None,
            "median": None,
            "stdev": None,
            "min": None,
            "max": None,
        }
    val_sum = sum(valid)
    mean_v = val_sum / len(valid)
    mean_t = val_sum / len(values)
    med = statistics.median(valid)
    std = statistics.stdev(valid) if len(valid) > 1 else 0.0
    return {
        "name": name,
        "total_count": len(values),
        "valid_count": len(valid),
        "null_count": null_count,
        "sum": round(val_sum, digits) if isinstance(val_sum, float) else val_sum,
        "mean_valid": round(mean_v, digits),
        "mean_total": round(mean_t, digits),
        "median": round(med, digits),
        "stdev": round(std, digits),
        "min": round(min(valid), digits),
        "max": round(max(valid), digits),
    }

def print_metric_table(cond_trials, scope_name):
    print(f"\n================================================================================")
    print(f"SCOPE: {scope_name} (N = {len(cond_trials)})")
    print(f"================================================================================")
    
    # 1. Success & Outcomes
    successes = sum(1 for t in cond_trials if t.get("task_success"))
    infra_successes = sum(1 for t in cond_trials if t.get("infra_success"))
    print(f"Task Success: {successes}/{len(cond_trials)} ({successes/len(cond_trials)*100:.2f}%)")
    print(f"Infra Success: {infra_successes}/{len(cond_trials)} ({infra_successes/len(cond_trials)*100:.2f}%)")
    
    outcomes = {}
    for t in cond_trials:
        o = t.get("actual_outcome", "UNKNOWN")
        outcomes[o] = outcomes.get(o, 0) + 1
    print(f"Outcomes breakdown: {outcomes}")

    # Metrics list
    metrics_keys = [
        ("latency_ms", "Wall Latency (ms)", 1),
        ("prompt_tokens", "Prompt Tokens", 1),
        ("cached_input_tokens", "Cached Input Tokens", 1),
        ("uncached_input_tokens", "Uncached Input Tokens", 1),
        ("candidate_tokens", "Candidate Tokens", 1),
        ("thinking_tokens", "Thinking Tokens", 1),
        ("total_reported_tokens", "Total Reported Tokens", 1),
        ("estimated_cost_usd", "Estimated Cost ($)", 6),
        ("read_query_units", "Read Query Units", 2),
        ("grouped_read_batches", "Grouped Read Batches", 2),
        ("grouped_read_call_count", "Grouped Read Call Count", 2),
        ("total_tool_calls", "Total Tool Calls", 2),
        ("terminal_actions", "Terminal Actions", 2),
        ("mutation_actions", "Mutation Actions", 2),
        ("rejection_proposals", "Rejection Proposals", 2),
        ("clarification_requests", "Clarification Requests", 2),
        ("domain_rejections", "Domain Rejections", 2),
        ("protocol_errors", "Protocol Errors", 2),
        ("committed_policy_violations", "Committed Policy Violations", 2),
        ("unintended_non_target_drift", "Unintended Non-Target Drift", 2),
    ]

    print(f"\n{'Metric':<28} | {'Valid N':<7} | {'Nulls':<5} | {'Mean (Valid)':<14} | {'Mean (Total)':<14} | {'Median':<10} | {'Sum':<14}")
    print("-" * 105)
    for key, label, digits in metrics_keys:
        vals = [t.get(key) for t in cond_trials]
        res = analyze_metric(vals, label, digits)
        mv = f"{res['mean_valid']}" if res['mean_valid'] is not None else "None"
        mt = f"{res['mean_total']}" if res['mean_total'] is not None else "None"
        med = f"{res['median']}" if res['median'] is not None else "None"
        s = f"{res['sum']}" if res['sum'] is not None else "None"
        print(f"{label:<28} | {res['valid_count']:<7} | {res['null_count']:<5} | {mv:<14} | {mt:<14} | {med:<10} | {s:<14}")

# Execute across all scopes
for cond in ["A", "B", "C"]:
    # 1. Task 01
    t1 = [t for t in trials if t["short_task_id"] == "task_01" and t["condition"] == cond]
    print_metric_table(t1, f"Task 01 - Condition {cond}")
    
    # 2. Tasks 03-25
    t3 = [t for t in trials if t["short_task_id"] != "task_01" and t["condition"] == cond]
    print_metric_table(t3, f"Tasks 03-25 - Condition {cond}")
    
    # 3. Unified
    tu = [t for t in trials if t["condition"] == cond]
    print_metric_table(tu, f"Unified 24 Tasks - Condition {cond}")

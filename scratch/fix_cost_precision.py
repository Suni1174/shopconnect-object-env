import json
from decimal import Decimal

with open("docs/g4_7_task02_pilot_dataset.json", "r", encoding="utf-8") as f:
    pilot = json.load(f)

# Recompute summary statistics with proper precision for estimated_cost_usd
paired_success = [t for t in pilot["trials"] if t["seed"] in [456, 789, 101112] and t["attempt"] == 0]

cond_stats = {}
for cond in ["A", "B", "C"]:
    ctrials = [t for t in paired_success if t["condition"] == cond]
    ctrials = sorted(ctrials, key=lambda x: x["seed"])
    
    def get_stats(field, decimals=1):
        vals = [t[field] for t in ctrials]
        mean_val = round(sum(vals) / len(vals), decimals)
        med_val = sorted(vals)[len(vals)//2]
        return {"values": vals, "mean": mean_val, "median": med_val}
    
    cond_stats[cond] = {
        "sample_size": len(ctrials),
        "task_success_rate": 1.0,
        "api_request_counts": [t["api_request_count"] for t in ctrials],
        "mean_api_requests": round(sum(t["api_request_count"] for t in ctrials)/len(ctrials), 2),
        "prompt_tokens": get_stats("prompt_tokens", 1),
        "cached_input_tokens": {
            "values": [t["cached_input_tokens"] or 0 for t in ctrials],
            "mean": round(sum(t["cached_input_tokens"] or 0 for t in ctrials)/len(ctrials), 1),
            "median": sorted([t["cached_input_tokens"] or 0 for t in ctrials])[len(ctrials)//2]
        },
        "uncached_input_tokens": get_stats("uncached_input_tokens", 1),
        "candidate_tokens": get_stats("candidate_tokens", 1),
        "thinking_tokens": get_stats("thinking_tokens", 1),
        "total_reported_token_usage": get_stats("total_reported_token_usage", 1),
        "estimated_cost_usd": get_stats("estimated_cost_usd", 6),
        "latency_ms": get_stats("latency_ms", 1)
    }

pilot["summary_statistics"]["conditions"] = cond_stats

with open("docs/g4_7_task02_pilot_dataset.json", "w", encoding="utf-8") as f:
    json.dump(pilot, f, indent=2)

print("Updated cost stats precision successfully.")

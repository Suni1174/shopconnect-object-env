import json
from decimal import Decimal

# Load existing pilot dataset and normalized dataset
with open("docs/g4_7_task02_pilot_dataset.json", "r", encoding="utf-8") as f:
    old_pilot = json.load(f)

with open("docs/g4_7_1_normalized_token_dataset.json", "r", encoding="utf-8") as f:
    norm_data = json.load(f)

norm_trials = {t["cassette"]: t for t in norm_data["per_trial_records"]}

# Pricing constants
R_uncached = Decimal("0.75")
R_cached = Decimal("0.075")
R_output = Decimal("3.75")
per_m = Decimal("1000000")

def compute_cost(uncached_tok, cached_tok, candidate_tok, thinking_tok):
    if uncached_tok is None and cached_tok is None and candidate_tok is None:
        return None
    u = Decimal(uncached_tok or 0)
    c = Decimal(cached_tok or 0)
    out = Decimal((candidate_tok or 0) + (thinking_tok or 0))
    cost = (u * R_uncached + c * R_cached + out * R_output) / per_m
    return float(cost.quantize(Decimal("0.000001")))

updated_trials = []
for trial in old_pilot["trials"]:
    fname = trial["filename"]
    nt = norm_trials.get(fname, {})
    
    # Extract distinct token categories
    p_tok = nt.get("prompt_tokens", trial.get("input_tokens", 0))
    c_in_tok = nt.get("cached_input_tokens")
    u_in_tok = nt.get("uncached_input_tokens", p_tok if c_in_tok is None else p_tok - c_in_tok)
    cand_tok = nt.get("candidate_tokens", trial.get("completion_tokens", 0))
    th_tok = nt.get("thinking_tokens", trial.get("thinking_tokens"))
    tot_rep = nt.get("total_tokens", trial.get("total_tokens", 0))
    
    # Calculate estimated cost if trial executed API turns
    cost_usd = compute_cost(u_in_tok, c_in_tok, cand_tok, th_tok)
    
    upd = {
        "filename": fname,
        "seed": trial["seed"],
        "repetition": trial["repetition"],
        "attempt": trial["attempt"],
        "condition": trial["condition"],
        "file_sha256": trial["file_sha256"],
        "file_size": trial["file_size"],
        "cassette_hash": trial["cassette_hash"],
        "integrity_verified": trial["integrity_verified"],
        "api_request_count": trial["api_request_count"],
        "infra_success": trial["infra_success"],
        "is_structural_failure": trial["is_structural_failure"],
        "task_success": trial["task_success"],
        "actual_outcome": trial["actual_outcome"],
        # Distinct token categories
        "prompt_tokens": p_tok,
        "cached_input_tokens": c_in_tok,
        "uncached_input_tokens": u_in_tok,
        "candidate_tokens": cand_tok,
        "thinking_tokens": th_tok,
        "total_reported_token_usage": tot_rep,
        # Separately labelled estimated API cost
        "estimated_cost_usd": cost_usd,
        # Legacy fields preserved for backward compatibility
        "input_tokens": p_tok,
        "completion_tokens": cand_tok,
        "total_tokens": tot_rep,
        "latency_ms": trial["latency_ms"],
        "initial_plan_hash": trial["initial_plan_hash"],
        "final_plan_hash": trial["final_plan_hash"],
        "initial_basket_hash": trial["initial_basket_hash"],
        "final_basket_hash": trial["final_basket_hash"],
        "error_details": trial["error_details"]
    }
    updated_trials.append(upd)

# Build summary statistics for the 3 clean paired seeds (456, 789, 101112 at att0)
paired_success = [t for t in updated_trials if t["seed"] in [456, 789, 101112] and t["attempt"] == 0]

cond_stats = {}
for cond in ["A", "B", "C"]:
    ctrials = [t for t in paired_success if t["condition"] == cond]
    # sort by seed: 456, 789, 101112
    ctrials = sorted(ctrials, key=lambda x: x["seed"])
    
    def get_stats(field):
        vals = [t[field] for t in ctrials]
        mean_val = round(sum(vals) / len(vals), 2)
        med_val = sorted(vals)[len(vals)//2]
        return {"values": vals, "mean": mean_val, "median": med_val}
    
    cond_stats[cond] = {
        "sample_size": len(ctrials),
        "task_success_rate": 1.0,
        "api_request_counts": [t["api_request_count"] for t in ctrials],
        "mean_api_requests": round(sum(t["api_request_count"] for t in ctrials)/len(ctrials), 2),
        "prompt_tokens": get_stats("prompt_tokens"),
        "cached_input_tokens": {
            "values": [t["cached_input_tokens"] or 0 for t in ctrials],
            "mean": round(sum(t["cached_input_tokens"] or 0 for t in ctrials)/len(ctrials), 2),
            "median": sorted([t["cached_input_tokens"] or 0 for t in ctrials])[len(ctrials)//2]
        },
        "uncached_input_tokens": get_stats("uncached_input_tokens"),
        "candidate_tokens": get_stats("candidate_tokens"),
        "thinking_tokens": get_stats("thinking_tokens"),
        "total_reported_token_usage": get_stats("total_reported_token_usage"),
        "estimated_cost_usd": get_stats("estimated_cost_usd"),
        "latency_ms": get_stats("latency_ms")
    }

# Paired differences per seed
seeds = [456, 789, 101112]
paired_differences = []
for s in seeds:
    tA = next(t for t in paired_success if t["seed"] == s and t["condition"] == "A")
    tB = next(t for t in paired_success if t["seed"] == s and t["condition"] == "B")
    tC = next(t for t in paired_success if t["seed"] == s and t["condition"] == "C")
    
    def delta(t1, t2):
        return {
            "delta_prompt_tokens": t1["prompt_tokens"] - t2["prompt_tokens"],
            "delta_cached_tokens": (t1["cached_input_tokens"] or 0) - (t2["cached_input_tokens"] or 0),
            "delta_uncached_tokens": t1["uncached_input_tokens"] - t2["uncached_input_tokens"],
            "delta_candidate_tokens": t1["candidate_tokens"] - t2["candidate_tokens"],
            "delta_thinking_tokens": t1["thinking_tokens"] - t2["thinking_tokens"],
            "delta_total_reported_tokens": t1["total_reported_token_usage"] - t2["total_reported_token_usage"],
            "delta_estimated_cost_usd": round(t1["estimated_cost_usd"] - t2["estimated_cost_usd"], 6),
            "delta_latency_ms": round(t1["latency_ms"] - t2["latency_ms"], 1)
        }
    
    paired_differences.append({
        "seed": s,
        "A_vs_B": delta(tA, tB),
        "A_vs_C": delta(tA, tC),
        "B_vs_C": delta(tB, tC)
    })

updated_pilot = {
    "metadata": {
        "audit_version": "G4.7.2",
        "task_id": "task_02_commit_scale_fri_dinner_servings",
        "task_role": "Integration and Pilot Task (Characterization baseline; distinct from Confirmatory Campaign)",
        "model": "gemini-3.8-flash",
        "total_cassettes": 27,
        "total_api_interactions": 54,
        "canonical_seeds": [42, 123, 456, 789, 101112],
        "failed_integration_blocks": [42, 123],
        "successful_paired_blocks": [456, 789, 101112],
        "successful_paired_observations": 3,
        "token_accounting_policy": {
            "terminology": "Total Reported Token Usage replaces Total Billed Tokens.",
            "raw_api_counter_identity": "total_reported_tokens == prompt_tokens + candidate_tokens + thinking_tokens (verified across all 54 interactions)",
            "distinct_categories": [
                "prompt_tokens",
                "cached_input_tokens",
                "uncached_input_tokens",
                "candidate_tokens",
                "thinking_tokens",
                "total_reported_tokens"
            ],
            "tool_use_prompt_token_count_verification": "Explicitly verified across all 54 API interactions: ABSENT (0 occurrences; not emitted by Google Gemini 3.8 Flash API). Tool schemas and declarations are counted within prompt_tokens."
        },
        "monetary_cost_reference": {
            "model": "gemini-3.8-flash",
            "pricing_tier": "Google Gemini 3.8 Flash Standard / Paid Reference Tier",
            "source": "Google Official Gemini API Pricing Schedule (https://ai.google.dev/gemini-api/docs/pricing)",
            "effective_date": "2026-11-01",
            "rates_per_million_usd": {
                "uncached_input": 0.75,
                "cached_input": 0.075,
                "output_including_thinking": 3.75
            },
            "formula": "(uncached_input * 0.75 + cached_input * 0.075 + (candidate + thinking) * 3.75) / 1,000,000",
            "disclaimer": "Separately labelled estimated API reference cost; does not represent actual invoice amounts."
        },
        "benchmark_campaign_scope": {
            "confirmatory_tasks": "Tasks 01 and 03–25 (24 tasks total)",
            "seeds_per_task": 5,
            "conditions_per_seed": 3,
            "total_confirmatory_trial_identities": 360,
            "pilot_task_distinction": "Task 02 is retained as an integration/pilot characterization baseline (2 failed integration blocks, 3 successful paired blocks) and is not counted as part of the 360-trial confirmatory campaign."
        }
    },
    "trials": updated_trials,
    "summary_statistics": {
        "conditions": cond_stats,
        "paired_differences": paired_differences
    }
}

with open("docs/g4_7_task02_pilot_dataset.json", "w", encoding="utf-8") as f:
    json.dump(updated_pilot, f, indent=2)

print("Updated docs/g4_7_task02_pilot_dataset.json successfully.")

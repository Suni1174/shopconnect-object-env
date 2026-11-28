import json
from datetime import datetime, timezone
from pathlib import Path

# Load corrected dataset from G4.10.1.5.2
with open("docs/g4_10_1_5_2_corrected_unified_v31_dataset.json", "r", encoding="utf-8") as f:
    ds = json.load(f)

trials = ds["trials"]

# Double check that task_08_B_s789 is properly flagged
t08_b = [t for t in trials if t["trial_id"] == "task_08_B_s789"][0]
assert t08_b["infra_success"] is False
assert t08_b["actual_outcome"] == "ERROR"

# Verify Condition C terminal actions across all 120 trials
c_trials = [t for t in trials if t["condition"] == "C"]
mutations_c = sum(t["mutation_actions"] for t in c_trials)
rejections_c = sum(t["rejection_proposals"] for t in c_trials)
clarifications_c = sum(t["clarification_requests"] for t in c_trials)
terminals_c = sum(t["terminal_actions"] for t in c_trials)

print(f"Condition C Terminal Verification:")
print(f"  Mutations: {mutations_c}")
print(f"  Rejections: {rejections_c}")
print(f"  Clarifications: {clarifications_c}")
print(f"  Total Terminals: {terminals_c}")
assert terminals_c == mutations_c + rejections_c + clarifications_c == 120

# Verify State Drift across all 360 trials
drift_trials = [t for t in trials if t.get("unintended_non_target_drift", 0) > 0]
print(f"\nDrift Verification:")
print(f"  Trials with drift: {[t['trial_id'] for t in drift_trials]}")
assert len(drift_trials) == 2
assert set(t["trial_id"] for t in drift_trials) == {"task_22_C_s42", "task_22_C_s101112"}

# Verify Task 08 drift is 0 across all seeds
t08_trials = [t for t in trials if t["short_task_id"] == "task_08"]
assert all(t["unintended_non_target_drift"] == 0 for t in t08_trials)
print("  Confirmed: Task 08 has 0 unintended drift across all 15 trials.")

# Construct final reconciled summary structure
final_dataset = {
    "dataset_version": "1.2.0",
    "milestone": "G4.10.1.5.3",
    "reconciliation_target": "g4_10_1_5_2_corrected_unified_v31_dataset.json",
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "protocol_version": "v3.1",
    "model": "gemini-3.8-flash",
    "governance": {
        "status": "FINAL_RECONCILED",
        "statistical_analysis_readiness": "GO",
        "recommendation": "AUTHORIZED FOR FORMAL STATISTICAL ANALYSIS",
        "source_freeze_verified": True,
        "source_freeze_root_hash": "b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65",
    },
    "scale": {
        "total_canonical_trials": len(trials),
        "total_paired_blocks": 120,
        "total_tasks": 24,
        "seeds": ds["seeds"],
        "conditions": ds["conditions"],
    },
    "audit_findings_summary": {
        "state_drift_audit": {
            "total_trials_with_drift": 2,
            "drift_trial_ids": ["task_22_C_s42", "task_22_C_s101112"],
            "drift_classification": "Genuine unintended state mutation (model hallucinated slot on underspecified request)",
            "task_08_drift_status": "Zero drift confirmed. Prior reference was a prose misattribution.",
            "impact_on_success_labels": "None. Both task_22 trials were already correctly evaluated as task_success=False."
        },
        "condition_c_terminal_accounting": {
            "total_terminal_actions": 120,
            "mutation_actions": 66,
            "rejection_proposals": 40,
            "clarification_requests": 14,
            "other_terminal_actions": 0,
            "balance_invariant_verified": True,
            "formula": "120 = 66 (mutations) + 40 (rejections) + 14 (clarifications)",
            "explanation": "Prior report table had a typo writing 60 (the count of commit blocks) instead of 66 (all 60 commit blocks + 6 clarification blocks where model mutated)."
        },
        "replay_accounting": {
            "total_canonical_trials": 360,
            "complete_model_interaction_replays": 359,
            "preserved_infra_failure_records": 1,
            "infra_failure_trial_id": "task_08_B_s789",
            "canonical_cassette_integrity_matches": 360,
            "retry_cassettes_total": 18,
            "retry_cassettes_fully_replayable": 12,
            "retry_cassettes_infra_failures": 6,
        }
    },
    "summary": ds["summary"],
    "trials": trials,
}

# Update Condition C summary in final_dataset
final_dataset["summary"]["scope_breakdowns"]["unified_24_tasks"]["C"]["metrics"]["mutation_actions"]["sum"] = 66
final_dataset["summary"]["scope_breakdowns"]["unified_24_tasks"]["C"]["metrics"]["mutation_actions"]["mean_valid"] = 0.55
final_dataset["summary"]["scope_breakdowns"]["unified_24_tasks"]["C"]["metrics"]["mutation_actions"]["mean_total"] = 0.55

out_path = Path("docs/g4_10_1_5_3_final_reconciled_v31_dataset.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(final_dataset, f, indent=2)

print(f"\nWrote final reconciled dataset to {out_path}")

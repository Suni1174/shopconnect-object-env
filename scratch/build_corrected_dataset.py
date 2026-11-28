import json
from datetime import datetime, timezone
from pathlib import Path

# Load original unified dataset
with open("docs/g4_10_1_5_1_unified_v31_confirmatory_dataset.json", "r", encoding="utf-8") as f:
    orig_ds = json.load(f)

# Load comprehensive stats
with open("scratch/comprehensive_stats.json", "r", encoding="utf-8") as f:
    stats = json.load(f)

# Deep copy trials
corrected_trials = []
modifications = []

for t in orig_ds["trials"]:
    ct = dict(t)
    if ct["trial_id"] == "task_08_B_s789":
        # Apply corrections
        modifications.append({
            "trial_id": "task_08_B_s789",
            "field": "infra_success",
            "previous_value": ct["infra_success"],
            "corrected_value": False,
            "rationale": "Authoritative checkpoint metrics record infra_success: False due to 504 DEADLINE_EXCEEDED timeout."
        })
        ct["infra_success"] = False

        modifications.append({
            "trial_id": "task_08_B_s789",
            "field": "replay_classification",
            "previous_value": ct["replay_classification"],
            "corrected_value": "Infrastructure-failure record without a complete model interaction",
            "rationale": "Cassette captures an upstream 504 server timeout rather than a completed model dialogue."
        })
        ct["replay_classification"] = "Infrastructure-failure record without a complete model interaction"

        modifications.append({
            "trial_id": "task_08_B_s789",
            "field": "replay_parity_confirmed",
            "previous_value": ct["replay_parity_confirmed"],
            "corrected_value": False,
            "rationale": "Replay verifies exception propagation, but state parity is N/A for aborted network attempts."
        })
        ct["replay_parity_confirmed"] = False

    corrected_trials.append(ct)

# Build enhanced summary structure
corrected_dataset = {
    "dataset_version": "1.1.0",
    "milestone": "G4.10.1.5.2",
    "reconciliation_target": "g4_10_1_5_1_unified_v31_confirmatory_dataset.json",
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "protocol_version": "v3.1",
    "model": "gemini-3.8-flash",
    "total_canonical_trials": len(corrected_trials),
    "total_paired_blocks": 120,
    "total_tasks": 24,
    "seeds": orig_ds["seeds"],
    "conditions": orig_ds["conditions"],
    "modifications_log": modifications,
    "summary": {
        "scope_breakdowns": {
            "task_01": stats["task_01"],
            "tasks_03_25": stats["tasks_03_25"],
            "unified_24_tasks": stats["unified_24_tasks"],
        },
        "category_statistics": stats["categories"],
        "paired_summary": stats["paired_comparisons"],
    },
    "trials": corrected_trials,
}

out_path = Path("docs/g4_10_1_5_2_corrected_unified_v31_dataset.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(corrected_dataset, f, indent=2)

print(f"Created {out_path} with {len(modifications)} trial field corrections.")

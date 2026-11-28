import json
from pathlib import Path

with open("docs/g4_10_1_5_1_unified_v31_confirmatory_dataset.json", "r", encoding="utf-8") as f:
    unif = json.load(f)

trials = unif["trials"]
print(f"Total trials in unified dataset: {len(trials)}")

# Check infra_success against raw checkpoints
discrepancies = []
for t in trials:
    tid = t["short_task_id"]
    cond = t["condition"]
    seed = t["seed"]
    att = t["attempt"]
    
    if tid == "task_01":
        # Task 01 was 100% infra_success = True
        continue
    
    chk_path = Path(f"artifacts/confirmatory_v3_1/{tid}/checkpoint.json")
    with open(chk_path, "r", encoding="utf-8") as f:
        chk = json.load(f)
    
    b = chk["blocks"][str(seed)]
    cond_metrics = b["attempts"][att]["conditions"][cond]["metrics"]
    expected_infra = cond_metrics.get("infra_success")
    actual_infra = t.get("infra_success")
    
    if expected_infra != actual_infra:
        discrepancies.append({
            "trial_id": t["trial_id"],
            "field": "infra_success",
            "dataset_val": actual_infra,
            "checkpoint_val": expected_infra,
        })
    
    expected_outcome = cond_metrics.get("actual_outcome")
    actual_outcome = t.get("actual_outcome")
    if expected_outcome != actual_outcome:
        discrepancies.append({
            "trial_id": t["trial_id"],
            "field": "actual_outcome",
            "dataset_val": actual_outcome,
            "checkpoint_val": expected_outcome,
        })

print(f"Total discrepancies against checkpoint metrics: {len(discrepancies)}")
for d in discrepancies:
    print(" ", d)

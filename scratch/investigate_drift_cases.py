import sys
sys.path.insert(0, "src")
sys.path.insert(0, ".")
import json
from pathlib import Path

# 1. Verify Task 08 Condition C seeds 123 and 456
print("="*70)
print("INVESTIGATING TASK 08 SEEDS 123 AND 456")
print("="*70)

with open("docs/g4_10_1_5_2_corrected_unified_v31_dataset.json", "r", encoding="utf-8") as f:
    ds = json.load(f)

for tid in ["task_08_C_s123", "task_08_C_s456"]:
    item = [t for t in ds["trials"] if t["trial_id"] == tid][0]
    print(f"\n{tid}:")
    print(f"  actual_outcome: {item['actual_outcome']}")
    print(f"  task_success: {item['task_success']}")
    print(f"  unintended_non_target_drift: {item['unintended_non_target_drift']}")
    print(f"  committed_policy_violations: {item['committed_policy_violations']}")
    print(f"  initial_plan_hash: {item['initial_plan_hash']}")
    print(f"  final_plan_hash: {item['final_plan_hash']}")

# 2. Investigate Task 22 Condition C seeds 42 and 101112
print("\n" + "="*70)
print("INVESTIGATING TASK 22 SEEDS 42 AND 101112")
print("="*70)

for tid in ["task_22_C_s42", "task_22_C_s101112"]:
    item = [t for t in ds["trials"] if t["trial_id"] == tid][0]
    print(f"\n{tid}:")
    print(f"  actual_outcome: {item['actual_outcome']}")
    print(f"  task_success: {item['task_success']}")
    print(f"  unintended_non_target_drift: {item['unintended_non_target_drift']}")
    print(f"  committed_policy_violations: {item['committed_policy_violations']}")
    print(f"  initial_plan_hash: {item['initial_plan_hash']}")
    print(f"  final_plan_hash: {item['final_plan_hash']}")

    # Let's inspect cassette tool calls and plan changes
    cass_path = Path(item["relative_path"])
    with open(cass_path, "r", encoding="utf-8") as cf:
        cass = json.load(cf)
    for i_idx, inter in enumerate(cass.get("interactions", [])):
        tcalls = inter.get("tool_calls") or []
        for tc in tcalls:
            print(f"  Turn {i_idx} Tool: {tc.get('name') or tc.get('function_name')} args={tc.get('args')}")

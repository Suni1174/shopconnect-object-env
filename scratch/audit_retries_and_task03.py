import json
from pathlib import Path

# 1. Inspect Task 03
p03 = Path("artifacts/confirmatory_v3_1/task_03")
files03 = [f for f in p03.rglob("*") if f.is_file()]
print(f"Task 03 has {len(files03)} files:")
for f in sorted(files03):
    print(" ", f.relative_to(p03))

with open(p03 / "checkpoint.json", "r", encoding="utf-8") as f:
    chk03 = json.load(f)

print("\nTask 03 Checkpoint Summary:")
for s, b in chk03.get("blocks", {}).items():
    print(f" Seed {s}: is_complete={b.get('is_complete')}, attempts={b.get('attempt_count')}, len(attempts)={len(b.get('attempts', []))}")
    for att_idx, att in enumerate(b.get("attempts", [])):
        print(f"   att {att_idx}: conditions={list(att.get('conditions', {}).keys())}")

# 2. Inspect the 4 retry blocks:
# Task 04 seed 42
# Task 08 seed 789
# Task 08 seed 101112
# Task 24 seed 789

retry_targets = [
    ("task_04", 42),
    ("task_08", 789),
    ("task_08", 101112),
    ("task_24", 789),
]

print("\n" + "="*60)
print("INSPECTING THE 4 RETRY BLOCKS")
print("="*60)

for tid, seed in retry_targets:
    chk_path = Path(f"artifacts/confirmatory_v3_1/{tid}/checkpoint.json")
    with open(chk_path, "r", encoding="utf-8") as f:
        chk = json.load(f)
    b = chk["blocks"][str(seed)]
    print(f"\nTarget: {tid} Seed {seed}")
    print(f" is_complete: {b.get('is_complete')}")
    print(f" has_infra_failure: {b.get('has_infra_failure')}")
    print(f" has_structural_failure: {b.get('has_structural_failure')}")
    print(f" attempt_count: {b.get('attempt_count')}")
    print(f" final_attempt_index: {b.get('final_attempt_index')}")
    print(f" Number of attempt objects: {len(b.get('attempts', []))}")
    
    for att_idx, att in enumerate(b.get("attempts", [])):
        print(f" --- Attempt {att_idx} ---")
        conds = att.get("conditions", {})
        for c_id, c_data in conds.items():
            metrics = c_data.get("metrics", {})
            cass_path = Path(c_data["relative_path"])
            file_exists = cass_path.exists()
            # Read cassette to check interaction error
            err_info = None
            if file_exists:
                with open(cass_path, "r", encoding="utf-8") as cf:
                    cass_content = json.load(cf)
                interactions = cass_content.get("interactions", [])
                for inter in interactions:
                    if inter.get("error"):
                        err_info = inter["error"]
                        break
            print(f"   Condition {c_id}:")
            print(f"     file: {cass_path.name} (exists={file_exists})")
            print(f"     outcome: {metrics.get('actual_outcome')} | task_success: {metrics.get('task_success')}")
            print(f"     infra_success: {metrics.get('infra_success')}")
            print(f"     error: {err_info}")

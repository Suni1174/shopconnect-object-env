import json

with open("scratch/confirmatory_tasks_detailed.json", "r", encoding="utf-8") as f:
    tasks = json.load(f)

print(f"Verified {len(tasks)} tasks.")
for i, t in enumerate(tasks, 1):
    tid = t["task_id"]
    cat = t["category"]
    outcome = t["expected_outcome"]
    print(f"{i:02d}. {tid} [{outcome}] ({cat})")

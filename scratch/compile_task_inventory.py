import json
from pathlib import Path

tasks = [json.loads(l) for l in Path("data/tasks.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

# Filter tasks 03 to 25
task_map = {t["task_id"]: t for t in tasks}

# Verify count
t_03_25 = [t for t in tasks if t["task_id"] not in ("task_01_commit_replace_wed_dinner", "task_02_commit_scale_fri_dinner_servings")]
print(f"Remaining tasks count: {len(t_03_25)}")
for t in t_03_25:
    print(f"- {t['task_id']} ({t['expected_outcome']})")

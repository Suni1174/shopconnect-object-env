import json

tasks = []
with open("data/tasks.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            tasks.append(json.loads(line))

print(f"Total tasks in data/tasks.jsonl: {len(tasks)}")
for t in tasks:
    print(f"{t['task_id']}: outcome={t.get('expected_outcome')}, op={t.get('expected_operation')}, category={t.get('category')}")

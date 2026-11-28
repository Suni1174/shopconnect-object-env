import json
from pathlib import Path

# Load data/tasks.jsonl
tasks = [json.loads(l) for l in Path("data/tasks.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

print(f"Loaded {len(tasks)} tasks.")
for t in tasks:
    tid = t["task_id"]
    print(f"--- {tid} ---")
    print(f"  Category: {t.get('category')}")
    print(f"  Fixture: {t.get('fixture_id')}")
    print(f"  Outcome: {t.get('expected_outcome')}")
    print(f"  Operation: {t.get('expected_operation')}")
    print(f"  Target: {t.get('expected_target')} / Day: {t.get('expected_day')} / Meal: {t.get('expected_meal_type')}")
    print(f"  Recipe: {t.get('expected_recipe_id')} / Servings: {t.get('expected_servings')}")
    print(f"  Rejection Category: {t.get('expected_rejection_category')}")
    print(f"  Clarification Detail: {t.get('clarification_detail')}")
    print(f"  User Request: {t.get('user_request')[:100]}...")

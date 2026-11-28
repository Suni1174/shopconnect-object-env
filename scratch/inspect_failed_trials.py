import json

with open("docs/g4_7_task02_pilot_dataset.json", "r", encoding="utf-8") as f:
    d = json.load(f)

for t in d["trials"]:
    if not t["task_success"]:
        print(f"Seed {t['seed']} Cond {t['condition']} Att {t['attempt']}:")
        print(f"  actual_outcome: {t.get('actual_outcome')}")
        print(f"  is_structural_failure: {t.get('is_structural_failure')}")
        err = t.get("error_details", {})
        print(f"  error_type: {err.get('error_type') if isinstance(err, dict) else err}")
        if isinstance(err, dict):
            print(f"  message: {err.get('message', '')[:100]}")

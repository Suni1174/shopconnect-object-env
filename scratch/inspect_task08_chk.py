import json

chk = json.load(open("artifacts/confirmatory_v3_1/task_08/checkpoint.json"))
b789 = chk["blocks"]["789"]
print("Attempt count:", b789["attempt_count"])
print("Is complete:", b789["is_complete"])
print("Has infra failure:", b789["has_infra_failure"])
for att in b789["attempts"]:
    print(f"Attempt {att['attempt_index']}:")
    for c, cinfo in att["conditions"].items():
        m = cinfo["metrics"]
        print(f"  Cond {c}: outcome={m['actual_outcome']}, success={m['task_success']}, error={m.get('error_detail')}")

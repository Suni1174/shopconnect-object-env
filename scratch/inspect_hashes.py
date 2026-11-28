import json

print("=== CHECKING HASHES ACROSS ARTIFACTS ===")

# 1. From docs/g4_7_task02_pilot_dataset.json
with open("docs/g4_7_task02_pilot_dataset.json", "r", encoding="utf-8") as f:
    pilot_ds = json.load(f)

print("\n--- From docs/g4_7_task02_pilot_dataset.json ---")
for t in pilot_ds.get("trials", []):
    if t["seed"] in [456, 789, 101112] and t["attempt"] == 0:
        print(f"Seed {t['seed']} Cond {t['condition']}:")
        print(f"  initial_plan_hash   = {t.get('initial_plan_hash')}")
        print(f"  final_plan_hash     = {t.get('final_plan_hash')}")
        print(f"  initial_basket_hash = {t.get('initial_basket_hash')}")
        print(f"  final_basket_hash   = {t.get('final_basket_hash')}")

# 2. From docs/g4_5_artifact_registry.json
with open("docs/g4_5_artifact_registry.json", "r", encoding="utf-8") as f:
    r5 = json.load(f)

print("\n--- From docs/g4_5_artifact_registry.json (Seed 789) ---")
for cond, entry in r5.get("cassettes", {}).items():
    print(f"Cond {cond}:")
    print(f"  initial_plan_hash   = {entry.get('initial_plan_hash')}")
    print(f"  final_plan_hash     = {entry.get('final_plan_hash')}")
    print(f"  initial_basket_hash = {entry.get('initial_basket_hash')}")
    print(f"  final_basket_hash   = {entry.get('final_basket_hash')}")

# 3. From docs/g4_6_artifact_registry.json
with open("docs/g4_6_artifact_registry.json", "r", encoding="utf-8") as f:
    r6 = json.load(f)

print("\n--- From docs/g4_6_artifact_registry.json (Seed 101112) ---")
for cond, entry in r6.get("cassettes", {}).items():
    print(f"Cond {cond}:")
    print(f"  initial_plan_hash   = {entry.get('initial_plan_hash')}")
    print(f"  final_plan_hash     = {entry.get('final_plan_hash')}")
    print(f"  initial_basket_hash = {entry.get('initial_basket_hash')}")
    print(f"  final_basket_hash   = {entry.get('final_basket_hash')}")

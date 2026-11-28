import json

with open("docs/g4_10_1_3_4_task01_v31_artifact_registry.json", encoding="utf-8") as f:
    reg = json.load(f)

print("Paired blocks sample:")
for pb_id, pb in list(reg["paired_blocks"].items())[:2]:
    print(f"  {pb_id}: {pb}")

print("\nCassettes sample:")
for c_id, c in list(reg["cassettes"].items())[:2]:
    print(f"  {c_id}: {c}")

import json

with open("docs/g4_7_1_normalized_token_dataset.json", "r", encoding="utf-8") as f:
    norm_ds = json.load(f)

print("per_trial_records[0] keys:", list(norm_ds["per_trial_records"][0].keys()))
print("per_trial_records[0]:", norm_ds["per_trial_records"][0])
print("\nrecomputed_statistics keys:", list(norm_ds.get("recomputed_statistics", {}).keys()))
print("recomputed_statistics:", json.dumps(norm_ds.get("recomputed_statistics", {}), indent=2))

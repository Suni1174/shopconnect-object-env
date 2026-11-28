import json

# Load normalized token dataset
with open("docs/g4_7_1_normalized_token_dataset.json", "r", encoding="utf-8") as f:
    norm_ds = json.load(f)

print("--- docs/g4_7_1_normalized_token_dataset.json ---")
per_trial = norm_ds.get("per_trial_records", [])
print(f"Total per_trial_records: {len(per_trial)}")

cond_tokens = {"A": [], "B": [], "C": []}
for t in per_trial:
    if t["seed"] in [456, 789, 101112] and t["attempt"] == 0:
        c = t["condition"]
        cond_tokens[c].append(t)
        print(f"Seed {t['seed']} Cond {c}: prompt={t['prompt_tokens']} cand={t['candidate_tokens']} think={t['thinking_tokens']} total={t['total_reported_token_usage']}")

print("\nCondition Means from g4_7_1_normalized_token_dataset.json:")
for c in ["A", "B", "C"]:
    recs = cond_tokens[c]
    mean_prompt = sum(r["prompt_tokens"] for r in recs) / len(recs)
    mean_cand = sum(r["candidate_tokens"] for r in recs) / len(recs)
    mean_think = sum(r["thinking_tokens"] for r in recs) / len(recs)
    mean_total = sum(r["total_reported_token_usage"] for r in recs) / len(recs)
    print(f"Cond {c}:")
    print(f"  mean prompt = {mean_prompt:.1f}")
    print(f"  mean candidate = {mean_cand:.1f}")
    print(f"  mean thinking = {mean_think:.1f}")
    print(f"  mean total_reported = {mean_total:.1f}")

recomputed = norm_ds.get("recomputed_statistics", {})
print("\nrecomputed_statistics from g4_7_1:")
for k, v in recomputed.items():
    print(f"  {k}: {v}")

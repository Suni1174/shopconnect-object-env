import json
import glob
import os
from decimal import Decimal

with open("docs/g4_7_1_normalized_token_dataset.json", "r", encoding="utf-8") as f:
    d = json.load(f)

# Find the 9 trials
trials = [t for t in d["per_trial_records"] if t["seed"] in [456, 789, 101112] and t["attempt"] == 0]

print("Trials from normalized dataset:")
for t in sorted(trials, key=lambda x: (x["condition"], x["seed"])):
    print(t["condition"], t["seed"], "prompt:", t["prompt_tokens"], "cached:", t["cached_input_tokens"], 
          "uncached:", t["uncached_input_tokens"], "cand:", t["candidate_tokens"], "th:", t["thinking_tokens"], "gen:", t["total_generated_tokens"])

# Also check cassettes directly
print("\nDirect from cassettes:")
for seed in [456, 789, 101112]:
    for cond in ["A", "B", "C"]:
        fname = f"artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_{cond}_s{seed}_r0_att0.json"
        with open(fname, "r", encoding="utf-8") as f:
            cdata = json.load(f)
        total_p = 0
        total_c = 0
        total_cand = 0
        total_th = 0
        for inter in cdata["interactions"]:
            usage = inter["response"]["usage"]
            total_p += usage.get("input_tokens") or 0
            total_c += usage.get("cached_input_tokens") or 0
            total_cand += usage.get("output_tokens") or 0
            total_th += usage.get("reasoning_tokens") or 0
        uncached = total_p - total_c
        print(f"{cond} s{seed}: prompt={total_p}, cached={total_c}, uncached={uncached}, cand={total_cand}, th={total_th}")

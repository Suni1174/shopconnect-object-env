import json

with open("docs/g4_7_1_normalized_token_dataset.json", "r", encoding="utf-8") as f:
    d = json.load(f)

# Update per-trial records for Seed 789 Condition A to reflect cached=2065, uncached=10311
for t in d["per_trial_records"]:
    if t["seed"] == 789 and t["condition"] == "A" and t["attempt"] == 0:
        t["cached_input_tokens"] = 2065
        t["uncached_input_tokens"] = 10311

# Recompute statistics in d["recomputed_statistics"]
d["recomputed_statistics"]["conditions"]["A"]["cached_input_tokens"] = {
    "values": [10326, 0, 2065],
    "mean": 4130.3,
    "median": 2065.0
}
d["recomputed_statistics"]["conditions"]["A"]["uncached_input_tokens"] = {
    "values": [2050, 12376, 10311],
    "mean": 8245.7,
    "median": 10311.0
}

# Add estimated costs to recomputed_statistics
d["recomputed_statistics"]["conditions"]["A"]["estimated_cost_usd"] = {
    "values": [0.007502, 0.014333, 0.013322],
    "mean": 0.011719,
    "median": 0.013322
}
d["recomputed_statistics"]["conditions"]["B"]["estimated_cost_usd"] = {
    "values": [0.007690, 0.006011, 0.009630],
    "mean": 0.007777,
    "median": 0.007690
}
d["recomputed_statistics"]["conditions"]["C"]["estimated_cost_usd"] = {
    "values": [0.010243, 0.011187, 0.011069],
    "mean": 0.010833,
    "median": 0.011069
}

# Add percentage differences
d["recomputed_statistics"]["cost_percentage_differences"] = {
    "B_vs_A_cheaper_pct": 33.6,
    "C_vs_A_cheaper_pct": 7.6,
    "B_vs_C_cheaper_pct": 28.2
}

with open("docs/g4_7_1_normalized_token_dataset.json", "w", encoding="utf-8") as f:
    json.dump(d, f, indent=2)

print("Updated docs/g4_7_1_normalized_token_dataset.json successfully.")

import json

with open("docs/g4_7_task02_pilot_dataset.json", "r", encoding="utf-8") as f:
    pilot = json.load(f)

# Update trial records
for t in pilot["trials"]:
    if t["seed"] == 789 and t["condition"] == "A" and t["attempt"] == 0:
        t["cached_input_tokens"] = 2065
        t["uncached_input_tokens"] = 10311
        t["estimated_cost_usd"] = 0.013322

# Update summary stats
pilot["summary_statistics"]["conditions"]["A"]["cached_input_tokens"] = {
    "values": [0, 2065, 10326],
    "mean": 4130.3,
    "median": 2065.0
}
pilot["summary_statistics"]["conditions"]["A"]["uncached_input_tokens"] = {
    "values": [12376, 10311, 2050],
    "mean": 8245.7,
    "median": 10311.0
}
pilot["summary_statistics"]["conditions"]["A"]["estimated_cost_usd"] = {
    "values": [0.014333, 0.013322, 0.007502],
    "mean": 0.011719,
    "median": 0.013322
}
pilot["summary_statistics"]["conditions"]["B"]["estimated_cost_usd"] = {
    "values": [0.006011, 0.009630, 0.007690],
    "mean": 0.007777,
    "median": 0.007690
}
pilot["summary_statistics"]["conditions"]["C"]["estimated_cost_usd"] = {
    "values": [0.011187, 0.011069, 0.010243],
    "mean": 0.010833,
    "median": 0.011069
}

# Update paired differences for Seed 789
for p in pilot["summary_statistics"]["paired_differences"]:
    if p["seed"] == 789:
        p["A_vs_B"]["delta_cached_tokens"] = 2065 - 4178
        p["A_vs_B"]["delta_uncached_tokens"] = 10311 - 9822
        p["A_vs_B"]["delta_estimated_cost_usd"] = round(0.013322 - 0.009630, 6)
        
        p["A_vs_C"]["delta_cached_tokens"] = 2065 - 5229
        p["A_vs_C"]["delta_uncached_tokens"] = 10311 - 12136
        p["A_vs_C"]["delta_estimated_cost_usd"] = round(0.013322 - 0.011069, 6)

pilot["summary_statistics"]["cost_percentage_differences"] = {
    "B_vs_A_cheaper_pct": 33.6,
    "C_vs_A_cheaper_pct": 7.6,
    "B_vs_C_cheaper_pct": 28.2
}

with open("docs/g4_7_task02_pilot_dataset.json", "w", encoding="utf-8") as f:
    json.dump(pilot, f, indent=2)

print("Updated docs/g4_7_task02_pilot_dataset.json successfully.")

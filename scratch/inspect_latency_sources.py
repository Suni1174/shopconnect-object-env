import json
from pathlib import Path

# 1. Read docs/g4_7_task02_pilot_dataset.json
with open("docs/g4_7_task02_pilot_dataset.json", "r", encoding="utf-8") as f:
    pilot_ds = json.load(f)

print("--- docs/g4_7_task02_pilot_dataset.json ---")
for t in pilot_ds.get("trials", []):
    if t["seed"] in [456, 789, 101112] and t["attempt"] == 0:
        print(f"Seed {t['seed']} Cond {t['condition']}: latency_ms = {t.get('latency_ms')}")

summary_stats = pilot_ds.get("summary_statistics", {})
print("Summary stats condition means latency:")
for c, stats in summary_stats.get("conditions", {}).items():
    print(f"  Cond {c}: mean latency_ms = {stats.get('latency_ms', {}).get('mean')}")

# 2. Read docs/G4_7_TASK02_PILOT_ANALYSIS.md
print("\n--- G4_7_TASK02_PILOT_ANALYSIS.md ---")
with open("docs/G4_7_TASK02_PILOT_ANALYSIS.md", "r", encoding="utf-8") as f:
    text = f.read()

for line in text.splitlines():
    if "latency" in line.lower() or "duration" in line.lower() or "12408" in line:
        print(" ", line[:120])

import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, "src")
from shopconnect_env.providers import InteractionCassette

pilot_dir = Path("artifacts/cassettes/pilot")

# Load existing cassette inventory
with open("artifacts/cassette_inventory.json", "r", encoding="utf-8") as f:
    inv = json.load(f)

# Collect all 9 pilot cassettes
pilot_cassettes = []
for att in range(3):
    for cond in ["A", "B", "C"]:
        p = pilot_dir / f"cassette_task_02_commit_scale_fri_dinner_servings_{cond}_s42_r0_att{att}.json"
        if p.exists():
            cass = InteractionCassette.load(p, verify=True)
            pilot_cassettes.append({
                "task_id": "task_02_commit_scale_fri_dinner_servings",
                "condition_id": cond,
                "seed": 42,
                "repetition_index": 0,
                "attempt_index": att,
                "cassette_id": cass.cassette_id,
                "cassette_hash": cass.cassette_hash,
                "cassette_path": str(p).replace("\\", "/"),
                "interactions_count": len(cass.interactions),
                "status": "valid",
            })

# Update inventory
inv["cassettes"] = pilot_cassettes
inv["inventory_summary"] = {
    "total_valid_cassettes": len(pilot_cassettes),
    "covered_initial_trials": 3,
    "missing_initial_trials": 372,
    "initial_coverage_percentage": round((3 / 375.0) * 100.0, 2),
    "corrupted_or_incomplete_cassettes": 0,
    "schema_versions_found": ["v3"],
}
inv["last_updated_utc"] = "2026-11-20T22:30:00Z"
inv["covered_initial_trials"] = 3
inv["coverage_percentage"] = round((3 / 375.0) * 100.0, 2)

with open("artifacts/cassette_inventory.json", "w", encoding="utf-8") as f:
    json.dump(inv, f, indent=2)

print(f"Updated artifacts/cassette_inventory.json with {len(pilot_cassettes)} pilot cassettes.")

# Update benchmark_coverage.csv
rows = []
fieldnames = None
with open("artifacts/benchmark_coverage.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    for r in reader:
        # Match task_02, seed 42, rep 0, att 0
        if (
            r["task_id"] == "task_02_commit_scale_fri_dinner_servings"
            and r["seed"] == "42"
            and r["repetition_index"] == "0"
            and r["attempt_index"] == "0"
        ):
            cond = r["condition_id"]
            p = pilot_dir / f"cassette_task_02_commit_scale_fri_dinner_servings_{cond}_s42_r0_att0.json"
            cass = InteractionCassette.load(p, verify=True)
            r["covered"] = "True"
            r["cassette_path"] = str(p).replace("\\", "/")
            r["cassette_hash"] = cass.cassette_hash
        rows.append(r)

with open("artifacts/benchmark_coverage.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

covered_count = sum(1 for r in rows if r["covered"] == "True")
print(f"Updated artifacts/benchmark_coverage.csv: {covered_count} / {len(rows)} trials covered.")

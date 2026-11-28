import json
import hashlib
import os
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

errors = []

# 1. Manifest file hash
manifest_p = PROJECT_ROOT / "docs" / "g4_v31_experiment_manifest.json"
assert manifest_p.exists(), "Manifest file missing"
actual_manifest_file_hash = hashlib.sha256(manifest_p.read_bytes()).hexdigest()
expected_manifest_file_hash = "d901aa3e5e5e71fea70d0cc514e85eae9a2750bdc73728346c5a1e5abcd1dd21"
print(f"Manifest file SHA-256: {actual_manifest_file_hash}")
if actual_manifest_file_hash != expected_manifest_file_hash:
    errors.append(f"Manifest file hash mismatch: expected {expected_manifest_file_hash}, got {actual_manifest_file_hash}")

# 2. All 92 entries and root hash
with open(manifest_p, "r", encoding="utf-8") as f:
    manifest_data = json.load(f)
entries = manifest_data.get("entries", {})
print(f"Total manifest entries: {len(entries)}")
if len(entries) != 92:
    errors.append(f"Expected 92 manifest entries, got {len(entries)}")

hasher = hashlib.sha256()
for k in sorted(entries.keys()):
    p = PROJECT_ROOT / k
    if not p.is_file():
        errors.append(f"Missing file in manifest: {k}")
        continue
    actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
    expected_sha = entries[k]["sha256"]
    if actual_sha != expected_sha:
        errors.append(f"File hash mismatch for {k}: expected {expected_sha}, got {actual_sha}")
    hasher.update(f"{k}:{actual_sha}\n".encode("utf-8"))

computed_root = hasher.hexdigest()
expected_root = "b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65"
print(f"Computed root hash: {computed_root}")
if computed_root != expected_root:
    errors.append(f"Root hash mismatch: expected {expected_root}, got {computed_root}")

# 3. Pinned script hashes
pinned_scripts = [
    ("scripts/telemetry_classification.py", "ee3a9ebcc11607d1c7ed6440c8f7058a554f70c6c5170d44e6dedacdf56df32f"),
    ("scripts/run_confirmatory_v31_campaign.py", "d1f112ca6417743c3f0921a257a6762a43f526c37ff0a778367447d0bc5d37be"),
    ("scripts/run_task01_v31_confirmatory.py", "56a7870fb40c7ba1a9fc91ef2c2d97056780d44952aaa9aebf94bacf523393c2"),
]
for script_rel, exp_hash in pinned_scripts:
    sp = PROJECT_ROOT / script_rel
    if not sp.is_file():
        errors.append(f"Script missing: {script_rel}")
        continue
    actual_hash = hashlib.sha256(sp.read_bytes()).hexdigest()
    print(f"{script_rel}: {actual_hash}")
    if actual_hash != exp_hash:
        errors.append(f"Script hash mismatch for {script_rel}: expected {exp_hash}, got {actual_hash}")

# 4. Campaign manifest verification
camp_manifest_p = PROJECT_ROOT / "docs" / "g4_10_1_4_confirmatory_campaign_manifest.json"
assert camp_manifest_p.exists(), "Campaign manifest missing"
with open(camp_manifest_p, "r", encoding="utf-8") as f:
    camp = json.load(f)

tasks = camp.get("tasks", {})
paired_blocks = camp.get("paired_blocks", {})
trials = camp.get("trials", {})
print(f"Campaign tasks: {len(tasks)}")
print(f"Campaign paired blocks: {len(paired_blocks)}")
print(f"Campaign canonical trials: {len(trials)}")

if len(tasks) != 23:
    errors.append(f"Expected 23 tasks in campaign manifest, got {len(tasks)}")
if len(paired_blocks) != 115:
    errors.append(f"Expected 115 paired blocks in campaign manifest, got {len(paired_blocks)}")
if len(trials) != 345:
    errors.append(f"Expected 345 trials in campaign manifest, got {len(trials)}")

# Check trial IDs uniqueness
trial_ids = list(trials.keys())
if len(set(trial_ids)) != 345:
    errors.append("Trial IDs are not strictly unique")

# 5. Check exclusion of task 01 and task 02
for tid in tasks.keys():
    if "task_01" in tid or "task_02" in tid:
        errors.append(f"Forbidden task {tid} found in campaign manifest!")

# 6. Check GEMINI_API_KEY
api_key = os.environ.get("GEMINI_API_KEY", "").strip()
print(f"GEMINI_API_KEY present: {bool(api_key)} (length: {len(api_key)})")
if not api_key:
    errors.append("GEMINI_API_KEY missing from environment/.env")

# 7. Check google genai sdk version
try:
    import google.genai as genai
    print(f"google-genai SDK version: {getattr(genai, '__version__', 'unknown')}")
except Exception as e:
    errors.append(f"Failed to import google.genai: {e}")

print(f"\nTotal verification errors: {len(errors)}")
if errors:
    for e in errors:
        print("  ERROR:", e)
    sys.exit(1)
else:
    print("ALL PREFLIGHT CHECKS PASSED 100%!")

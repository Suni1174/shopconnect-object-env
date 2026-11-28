import json
import hashlib
from pathlib import Path

with open("docs/g4_v31_experiment_manifest.json", "r", encoding="utf-8") as f:
    data = json.load(f)

expected_root = data.get("root_manifest_sha256")
entries = data["entries"]
print("Total entries in manifest:", len(entries))

mismatches = []
missing = []
h_disk = hashlib.sha256()

for k in sorted(entries.keys()):
    p = Path(k)
    if not p.is_file():
        missing.append(k)
        continue
    actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
    expected_sha = entries[k]["sha256"]
    if actual_sha != expected_sha:
        mismatches.append((k, expected_sha, actual_sha))
    h_disk.update(f"{k}:{actual_sha}\n".encode("utf-8"))

computed_root = h_disk.hexdigest()
print(f"On-disk computed root hash: {computed_root}")
print(f"Manifest expected root hash: {expected_root}")
print(f"Root hash matches: {computed_root == expected_root}")
print(f"Missing files: {len(missing)}")
print(f"Mismatched files: {len(mismatches)}")
if mismatches:
    for m in mismatches:
        print("  MISMATCH:", m)
if missing:
    for m in missing:
        print("  MISSING:", m)

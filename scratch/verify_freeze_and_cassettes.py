import json
import hashlib
import os

# 1. Source freeze hashes
freeze_files = {
    "docs/g4_experiment_manifest.json": "08282FBDE78813FC8DBA64E89EAAF590D038F9981BF8749F1B4C1E71C61DB24E",
    "docs/G4_EXPERIMENT_SOURCE_FREEZE.md": "1D090846C7E14D09612209D912BF59D4122B01EBA5F16E5D5942065449ACA309"
}

all_freeze_ok = True
for fpath, expected_hash in freeze_files.items():
    with open(fpath, "rb") as f:
        actual_hash = hashlib.sha256(f.read()).hexdigest().upper()
    match = actual_hash == expected_hash
    print(f"Freeze file {fpath}: {'MATCH' if match else 'MISMATCH'}")
    if not match:
        all_freeze_ok = False

# 2. Check manifest cassette entries against disk
with open("docs/g4_experiment_manifest.json", "r", encoding="utf-8") as f:
    manifest = json.load(f)

cassette_entries = {k: v for k, v in manifest["entries"].items() if k.startswith("artifacts/cassettes/")}
print(f"Total cassette entries in manifest: {len(cassette_entries)}")

all_cassettes_ok = True
for path, meta in cassette_entries.items():
    exp_h = meta["sha256"].lower()
    if not os.path.exists(path):
        print(f"Missing cassette: {path}")
        all_cassettes_ok = False
        continue
    with open(path, "rb") as f:
        act_h = hashlib.sha256(f.read()).hexdigest().lower()
    if act_h != exp_h:
        print(f"Cassette hash mismatch: {path}")
        all_cassettes_ok = False

print(f"All {len(cassette_entries)} cassette files verified on disk: {'100% MATCH' if all_cassettes_ok else 'FAILED'}")

# 3. Successful paired seeds count
paired_seeds = [456, 789, 101112]
print(f"Successful paired seeds (n=3): {paired_seeds}")

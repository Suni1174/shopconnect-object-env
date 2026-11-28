import json
import hashlib
from pathlib import Path

def main():
    manifest_path = Path("docs/g4_v31_experiment_manifest.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    expected_root = "b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65"
    files = manifest["files"]
    print(f"Total manifest files: {len(files)}")

    mismatches = []
    hasher = hashlib.sha256()
    for entry in sorted(files, key=lambda x: x["path"]):
        p = Path(entry["path"])
        if not p.is_file():
            mismatches.append((entry["path"], "MISSING"))
            continue
        content = p.read_bytes()
        actual_hash = hashlib.sha256(content).hexdigest()
        if actual_hash != entry["sha256"]:
            mismatches.append((entry["path"], f"MISMATCH: expected {entry['sha256']} got {actual_hash}"))
        hasher.update(f"{entry['path']}:{actual_hash}\n".encode("utf-8"))

    computed_root = hasher.hexdigest()
    print(f"Computed root hash: {computed_root}")
    print(f"Expected root hash: {expected_root}")
    print(f"Root matches: {computed_root == expected_root}")
    print(f"File mismatches count: {len(mismatches)}")
    if mismatches:
        for m in mismatches[:10]:
            print(" ", m)

if __name__ == "__main__":
    main()

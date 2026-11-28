import hashlib
import json
import os

print("=" * 80)
print("VERIFYING ARTIFACT CHECKSUMS AND SOURCE FREEZE INTEGRITY")
print("=" * 80)

# 1. Check G4.10.1.6.3 Deliverables
deliverables = [
    'docs/G4_10_1_6_3_INDEPENDENT_STATISTICAL_CONSISTENCY_AUDIT.md',
    'docs/g4_10_1_6_3_statistical_results.json',
    'docs/g4_10_1_6_3_paired_comparison_results.json',
    'docs/g4_10_1_6_3_task_level_results.json',
    'scripts/analysis/generate_g4_10_1_6_3_deliverables.py'
]

print("\nG4.10.1.6.3 Deliverables:")
for d in deliverables:
    assert os.path.exists(d), f"Missing deliverable: {d}"
    h = hashlib.sha256(open(d, 'rb').read()).hexdigest()
    print(f"  {d}: {h}")

# 2. Check Historical Baseline Artifacts
historical = {
    'docs/g4_10_1_5_3_final_reconciled_v31_dataset.json': '1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327',
    'docs/g4_10_1_5_1_unified_v31_paired_blocks.json': 'a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b',
    'docs/G4_10_1_6_STATISTICAL_ANALYSIS_REPORT.md': 'd209a5e54daeab775a8fcb880022b20b96ba3c833c5248b5c563fe64b7d5c031',
    'docs/G4_10_1_6_1_STATISTICAL_REVIEW_AND_CORRECTIONS.md': '76636e603a3449704c268f81742023fdacdd6532e8d5f70ee16440bec7d78ede',
    'docs/G4_10_1_6_2_FINAL_STATISTICAL_AND_RESEARCH_READINESS_REPORT.md': '2f4b58bd1da184ae0c1a463e9542526c9ed3c47b4a90dc77c7c64c9a6b353b8b'
}

print("\nHistorical Artifacts Preservation:")
for path, expected_hash in historical.items():
    assert os.path.exists(path), f"Missing historical file: {path}"
    actual_hash = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    assert actual_hash == expected_hash, f"Hash mismatch for {path}: expected {expected_hash}, got {actual_hash}"
    print(f"  {path}: {actual_hash} (VERIFIED INVARIANT)")

# 3. Source Freeze Manifest Verification
manifest_path = 'docs/g4_v31_experiment_manifest.json'
manifest = json.load(open(manifest_path, 'r', encoding='utf-8'))
entries = manifest['entries']
expected_root = manifest['root_manifest_sha256']

mismatches = []
for rel_path, info in entries.items():
    if not os.path.exists(rel_path):
        mismatches.append((rel_path, 'MISSING', info['sha256']))
    else:
        h = hashlib.sha256(open(rel_path, 'rb').read()).hexdigest()
        if h != info['sha256']:
            mismatches.append((rel_path, h, info['sha256']))

print(f"\nSource Freeze Manifest Check:")
print(f"  Total entries checked: {len(entries)}")
print(f"  Mismatches: {len(mismatches)}")
print(f"  Root Manifest SHA-256: {expected_root}")
assert len(mismatches) == 0, f"Detected manifest mismatches: {mismatches}"
assert len(entries) == 92, f"Expected 92 manifest entries, got {len(entries)}"

print("\nALL VERIFICATIONS PASSED WITH ZERO ERRORS OR MISMATCHES.")
print("=" * 80)

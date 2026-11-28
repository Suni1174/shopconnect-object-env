import hashlib
import json
import os

print("=" * 80)
print("FINAL INDEPENDENT VERIFICATION OF MILESTONE G4.10.1.7 DELIVERABLE")
print("=" * 80)

deliverable = 'docs/G4_10_1_7_FINAL_RESEARCH_RESULTS_AND_EVIDENCE_CLOSEOUT.md'
assert os.path.exists(deliverable), f"Missing deliverable: {deliverable}"
h_deliv = hashlib.sha256(open(deliverable, 'rb').read()).hexdigest()
print(f"\nFinal Closeout Deliverable SHA-256:")
print(f"  {deliverable}: {h_deliv}")

# Verify all historical baseline artifacts
historical_artifacts = {
    'docs/g4_10_1_5_3_final_reconciled_v31_dataset.json': '1374dd7d6a2cda507d2473c581964c328084ae967f4feb7eb2cc716aecd02327',
    'docs/g4_10_1_5_1_unified_v31_paired_blocks.json': 'a4bbfe9f27d572976e7edfa20d2623fb3b4a658ccd71c1b4753c2b7e2829315b',
    'docs/G4_10_1_6_STATISTICAL_ANALYSIS_REPORT.md': 'd209a5e54daeab775a8fcb880022b20b96ba3c833c5248b5c563fe64b7d5c031',
    'docs/G4_10_1_6_1_STATISTICAL_REVIEW_AND_CORRECTIONS.md': '76636e603a3449704c268f81742023fdacdd6532e8d5f70ee16440bec7d78ede',
    'docs/G4_10_1_6_2_FINAL_STATISTICAL_AND_RESEARCH_READINESS_REPORT.md': '2f4b58bd1da184ae0c1a463e9542526c9ed3c47b4a90dc77c7c64c9a6b353b8b',
    'docs/G4_10_1_6_3_INDEPENDENT_STATISTICAL_CONSISTENCY_AUDIT.md': '4143160e9f6b91a02e82099ff26257fee855979fff338c522705de7b9d4a456e',
    'docs/g4_10_1_6_3_statistical_results.json': '1570bc6c47b019ca2a9c344b76d0c3a8dd7e865a774218dfd45f1c3eeba04919',
    'docs/g4_10_1_6_3_paired_comparison_results.json': '1b36a8b65c60ae255befd041ad471c65f79d54378e872a28e76300da9b10a432',
    'docs/g4_10_1_6_3_task_level_results.json': '78ebb17e99f9568e877b8e2d4a2137345c90b5d931950ca7b626ea8dfc2fe876',
    'docs/G4_10_1_6_4_CLUSTER_DEPENDENCE_AND_INFERENTIAL_VALIDITY_AUDIT.md': '1b594047a87ecf0158b1253ee067f553f05907374b98dcdf4af8949c27f22265',
    'docs/G4_10_1_6_4_1_FINAL_INFERENTIAL_REPORTING_ERRATA.md': '95b08240ea24a75d1d1236ec724e588290dc3158e0c17c5660eaaf965ca507ee'
}

print(f"\nHistorical Baseline Files Check (11 files):")
for path, expected_hash in historical_artifacts.items():
    assert os.path.exists(path), f"Missing file: {path}"
    actual = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    assert actual == expected_hash, f"Hash mismatch for {path}: expected {expected_hash}, got {actual}"
    print(f"  {path}: {actual} [OK]")

# Verify 92 frozen source manifest files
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
print(f"  Total manifest entries: {len(entries)}")
print(f"  Mismatches: {len(mismatches)}")
print(f"  Root hash: {expected_root}")
assert len(mismatches) == 0, f"Detected manifest mismatches: {mismatches}"
assert len(entries) == 92, f"Expected 92 manifest entries, got {len(entries)}"

print("\nALL VERIFICATIONS PASSED WITH ZERO ERRORS.")
print("=" * 80)

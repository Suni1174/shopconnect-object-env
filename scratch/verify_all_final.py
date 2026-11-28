import json
import hashlib

# 1. Verify 92 source freeze manifest entries
with open('docs/g4_v31_experiment_manifest.json', 'r', encoding='utf-8') as f:
    manifest = json.load(f)
entries = manifest['entries']
assert len(entries) == 92, f"Expected 92 manifest entries, got {len(entries)}"
mismatches = [p for p, info in entries.items() if hashlib.sha256(open(p, 'rb').read()).hexdigest() != info['sha256']]
assert len(mismatches) == 0, f"Source freeze violations: {mismatches}"
print("Source Freeze Manifest (92 files): 100% INTACT AND BIT-FOR-BIT INVARIANT")
print(f"Root Manifest Hash: {manifest['root_manifest_sha256']}")

# 2. Check pinned scripts
pinned = {
    'scripts/telemetry_classification.py': 'ee3a9ebcc11607d1c7ed6440c8f7058a554f70c6c5170d44e6dedacdf56df32f',
    'scripts/run_confirmatory_v31_campaign.py': 'd1f112ca6417743c3f0921a257a6762a43f526c37ff0a778367447d0bc5d37be',
    'scripts/run_task01_v31_confirmatory.py': '56a7870fb40c7ba1a9fc91ef2c2d97056780d44952aaa9aebf94bacf523393c2'
}
for p, exp_h in pinned.items():
    act_h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    assert act_h == exp_h, f"Mismatch in {p}: expected {exp_h}, got {act_h}"
print("Pinned Scripts: 100% INTACT AND BIT-FOR-BIT INVARIANT")

# 3. Deliverables G4.10.1.6 and G4.10.1.6.1
delivs = [
    'docs/G4_10_1_6_STATISTICAL_ANALYSIS_REPORT.md',
    'docs/g4_10_1_6_statistical_results.json',
    'docs/g4_10_1_6_paired_comparison_results.json',
    'docs/g4_10_1_6_task_level_results.json',
    'docs/G4_10_1_6_1_STATISTICAL_REVIEW_AND_CORRECTIONS.md',
    'docs/g4_10_1_6_1_statistical_results.json',
    'docs/g4_10_1_6_1_paired_comparison_results.json',
    'docs/g4_10_1_6_1_task_level_results.json',
    'scripts/analysis/statistical_engine.py',
    'scripts/analysis/run_confirmatory_statistical_analysis.py',
    'scripts/analysis/run_statistical_audit_and_reconciliation.py'
]
print("\nDeliverables and SHA-256 digests:")
for d in delivs:
    h = hashlib.sha256(open(d, 'rb').read()).hexdigest()
    print(f"  {d}: {h}")

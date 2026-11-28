import json
import hashlib
from pathlib import Path

DATASET_PATH = Path("docs/g4_10_1_5_3_final_reconciled_v31_dataset.json")
PAIRED_BLOCKS_PATH = Path("docs/g4_10_1_5_1_unified_v31_paired_blocks.json")
ARTIFACT_REGISTRY_PATH = Path("docs/g4_10_1_5_1_unified_v31_artifact_registry.json")

print("=== G4.10.1.6 Preflight Input Verification ===")

# 1. Dataset existence & hashes
assert DATASET_PATH.exists(), f"Missing {DATASET_PATH}"
assert PAIRED_BLOCKS_PATH.exists(), f"Missing {PAIRED_BLOCKS_PATH}"
assert ARTIFACT_REGISTRY_PATH.exists(), f"Missing {ARTIFACT_REGISTRY_PATH}"

dataset_sha = hashlib.sha256(DATASET_PATH.read_bytes()).hexdigest()
paired_blocks_sha = hashlib.sha256(PAIRED_BLOCKS_PATH.read_bytes()).hexdigest()
registry_sha = hashlib.sha256(ARTIFACT_REGISTRY_PATH.read_bytes()).hexdigest()

print(f"Dataset SHA-256:         {dataset_sha}")
print(f"Paired Blocks SHA-256:   {paired_blocks_sha}")
print(f"Artifact Registry SHA:   {registry_sha}")

with open(DATASET_PATH, "r", encoding="utf-8") as f:
    ds = json.load(f)

trials = ds["trials"]
print(f"\nTotal canonical trials in dataset: {len(trials)}")
assert len(trials) == 360, f"Expected 360 canonical trials, got {len(trials)}"

# 2. Check 24 tasks, 5 seeds, 3 conditions
tasks = sorted(list(set(t["short_task_id"] for t in trials)))
seeds = sorted(list(set(t["seed"] for t in trials)))
conditions = sorted(list(set(t["condition"] for t in trials)))

print(f"Tasks ({len(tasks)}): {tasks}")
assert len(tasks) == 24, f"Expected 24 tasks, got {len(tasks)}"
assert "task_02" not in tasks, "Task 02 pilot found in confirmatory dataset!"
assert tasks == [f"task_{t:02d}" for t in range(1, 26) if t != 2]

print(f"Seeds ({len(seeds)}): {seeds}")
assert seeds == [42, 123, 456, 789, 101112]

print(f"Conditions ({len(conditions)}): {conditions}")
assert conditions == ["A", "B", "C"]

# 3. Check Paired Blocks
with open(PAIRED_BLOCKS_PATH, "r", encoding="utf-8") as f:
    pb = json.load(f)

blocks = pb["paired_blocks"]
print(f"Total paired blocks: {len(blocks)}")
assert len(blocks) == 120, f"Expected 120 blocks, got {len(blocks)}"

# Check exact block alignment
for b in blocks:
    short_tid = b["short_task_id"]
    s = b["seed"]
    b_trials = [t for t in trials if t["short_task_id"] == short_tid and t["seed"] == s]
    assert len(b_trials) == 3, f"Block {b['block_id']} has {len(b_trials)} trials, expected 3"
    cond_set = set(t["condition"] for t in b_trials)
    assert cond_set == {"A", "B", "C"}

# 4. Check Artifact Registry (378 cassettes total: 360 canonical + 18 retries)
with open(ARTIFACT_REGISTRY_PATH, "r", encoding="utf-8") as f:
    reg = json.load(f)

cassettes = reg["cassettes"]
print(f"Total registered cassettes: {len(cassettes)}")
assert len(cassettes) == 378, f"Expected 378 cassettes, got {len(cassettes)}"
canonical_cassettes = [c for c in cassettes.values() if c.get("is_canonical")]
retry_cassettes = [c for c in cassettes.values() if not c.get("is_canonical")]
print(f"Canonical cassettes: {len(canonical_cassettes)} | Retry cassettes: {len(retry_cassettes)}")
assert len(canonical_cassettes) == 360
assert len(retry_cassettes) == 18

# Verify all cassette files on disk
missing_files = []
for cid, cinfo in cassettes.items():
    p = Path(cinfo["relative_path"])
    if not p.exists():
        missing_files.append(str(p))
assert not missing_files, f"Missing cassette files on disk: {missing_files}"
print("All 378 cassette files verified present on disk.")

# 5. Check specific trial invariants
# Task 08 Condition B seed 789 is recorded as infrastructure failure
t08_b_789 = [t for t in trials if t["trial_id"] == "task_08_B_s789"][0]
print(f"\ntask_08_B_s789: actual_outcome={t08_b_789['actual_outcome']}, task_success={t08_b_789['task_success']}, infra_success={t08_b_789['infra_success']}")
assert t08_b_789["actual_outcome"] == "ERROR"
assert t08_b_789["task_success"] is False
assert t08_b_789["infra_success"] is False

# Task 08 Condition C seeds 123 and 456 have zero unintended drift
t08_c_123 = [t for t in trials if t["trial_id"] == "task_08_C_s123"][0]
t08_c_456 = [t for t in trials if t["trial_id"] == "task_08_C_s456"][0]
print(f"task_08_C_s123: drift={t08_c_123['unintended_non_target_drift']}, success={t08_c_123['task_success']}")
print(f"task_08_C_s456: drift={t08_c_456['unintended_non_target_drift']}, success={t08_c_456['task_success']}")
assert t08_c_123["unintended_non_target_drift"] == 0 and t08_c_123["task_success"] is True
assert t08_c_456["unintended_non_target_drift"] == 0 and t08_c_456["task_success"] is True

# All six Condition C semantic mutation failures correctly classified:
# Task 22 seeds 42 and 101112; Task 25 seeds 123, 456, 789, 101112
six_mut_failures = [
    "task_22_C_s42", "task_22_C_s101112",
    "task_25_C_s123", "task_25_C_s456", "task_25_C_s789", "task_25_C_s101112"
]
print("\nVerifying 6 Condition C unauthorized semantic mutations:")
for mid in six_mut_failures:
    mt = [t for t in trials if t["trial_id"] == mid][0]
    print(f"  {mid}: outcome={mt['actual_outcome']}, success={mt['task_success']}, mutation_actions={mt['mutation_actions']}")
    assert mt["actual_outcome"] == "COMMIT"
    assert mt["task_success"] is False
    assert mt["mutation_actions"] == 1

print("\nALL PREFLIGHT INPUT CHECKS PASSED PERFECTLY!")

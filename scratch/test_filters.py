import sys
sys.path.insert(0, ".")
from observatory.data_loader import ObservatoryDataLoader

dl = ObservatoryDataLoader()
trials = dl.trials
assert len(trials) == 27

# Test Seed Filter
for s in [42, 123, 456, 789, 101112]:
    subset = [t for t in trials if t["seed"] == s]
    exp_len = 9 if s in (42, 123) else 3
    assert len(subset) == exp_len, f"Seed {s} expected {exp_len} rows, got {len(subset)}"
print("Seed filter test: PASS")

# Test Condition Filter
for c in ["A", "B", "C"]:
    subset = [t for t in trials if t["condition"] == c]
    assert len(subset) == 9, f"Condition {c} expected 9 rows, got {len(subset)}"
print("Condition filter test: PASS")

# Test Paired Block Filter
complete = [t for t in trials if t["paired_block_outcome"] == "COMPLETE"]
failed = [t for t in trials if t["paired_block_outcome"] == "FAILED"]
assert len(complete) == 9
assert len(failed) == 18
print("Block filter test: PASS")

# Test Condition Outcome Filter
successes = [t for t in trials if t["condition_outcome"] == "SUCCESS"]
failures = [t for t in trials if t["condition_outcome"] == "FAIL"]
assert len(successes) == 15
assert len(failures) == 12
print("Condition outcome filter test: PASS")

# Test Actual Outcome counts
commit_matches = [t for t in trials if t["actual_outcome"] == "COMMIT"]
error_matches = [t for t in trials if t["actual_outcome"] == "ERROR"]
protocol_matches = [t for t in trials if t["actual_outcome"] == "PROTOCOL_ERROR"]
assert len(commit_matches) == 15
assert len(error_matches) == 11
assert len(protocol_matches) == 1
print("Actual outcome counts test: PASS")
print("ALL 27 RECORDS AND FILTERS VERIFIED SUCCESSFULLY!")

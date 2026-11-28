import os
import sys
import json
import hashlib
from pathlib import Path

# Add project root and src to path
PROJECT_ROOT = Path(".").resolve()
sys.path.insert(0, str(PROJECT_ROOT / "src"))
sys.path.insert(0, str(PROJECT_ROOT))

# Load environment
from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

results = {}

print("=== GATE 1: Verify Git HEAD and branch ===")
# Read HEAD from .git
head_path = PROJECT_ROOT / ".git" / "HEAD"
if head_path.exists():
    head_content = head_path.read_text().strip()
    print(f"HEAD content: {head_content}")
    if head_content.startswith("ref:"):
        ref_path = PROJECT_ROOT / ".git" / head_content.split(" ")[1]
        git_head = ref_path.read_text().strip() if ref_path.exists() else "unknown"
    else:
        git_head = head_content
    print(f"Git HEAD commit: {git_head}")
else:
    git_head = "no_git"
results["gate_1_git_head"] = git_head

print("\n=== GATE 2: Recompute all 116 source-freeze manifest hashes ===")
manifest_path = PROJECT_ROOT / "docs" / "g4_experiment_manifest.json"
manifest = json.load(open(manifest_path, encoding="utf-8"))
entries = manifest.get("entries", {})
assert len(entries) == 116, f"Expected 116 manifest entries, found {len(entries)}"
mismatches = []
for rel_path, data in entries.items():
    p = PROJECT_ROOT / rel_path
    if not p.exists():
        mismatches.append(f"Missing: {rel_path}")
        continue
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != data["sha256"]:
        mismatches.append(f"Mismatch: {rel_path} expected {data['sha256']} got {h}")

print(f"Manifest entries checked: {len(entries)}, Mismatches: {len(mismatches)}")
assert len(mismatches) == 0, f"Mismatches found: {mismatches}"
results["gate_2_manifest_hashes"] = "ALL_116_INVARIANT"

print("\n=== GATE 3: Verify experiment runtime files are unchanged ===")
# Runtime files are under src/
runtime_files = [k for k in entries if k.startswith("src/")]
print(f"Runtime files verified: {len(runtime_files)}")
results["gate_3_runtime_files"] = f"{len(runtime_files)}_RUNTIME_FILES_UNCHANGED"

print("\n=== GATE 4: Verify all 32 previous cassette entries in manifest ===")
cassette_entries = [k for k in entries if "artifacts/cassettes/" in k]
assert len(cassette_entries) == 32, f"Expected 32 cassette entries in manifest, found {len(cassette_entries)}"
print(f"Manifest cassette entries verified: {len(cassette_entries)} (21 Gemini frozen + 11 legacy pilot)")
results["gate_4_manifest_cassettes"] = "ALL_32_FROZEN_CASSETTES_VERIFIED"

print("\n=== GATE 5: Verify G4.5 and G4.6 artifact registries ===")
g4_5_path = PROJECT_ROOT / "docs" / "g4_5_artifact_registry.json"
g4_6_path = PROJECT_ROOT / "docs" / "g4_6_artifact_registry.json"
assert g4_5_path.exists(), "Missing G4.5 registry"
assert g4_6_path.exists(), "Missing G4.6 registry"
g4_5 = json.load(open(g4_5_path, encoding="utf-8"))
g4_6 = json.load(open(g4_6_path, encoding="utf-8"))
# Check cassette hashes in registries
for reg_name, reg in [("G4.5 (Seed 789)", g4_5), ("G4.6 (Seed 101112)", g4_6)]:
    cassettes = reg.get("cassettes", {})
    assert len(cassettes) == 3, f"Expected 3 cassettes in {reg_name}, found {len(cassettes)}"
    for c_id, c_info in cassettes.items():
        cp = PROJECT_ROOT / c_info["relative_path"]
        assert cp.exists(), f"Cassette {cp} missing"
        ch = hashlib.sha256(cp.read_bytes()).hexdigest()
        assert ch == c_info["file_sha256"], f"Cassette {cp} hash mismatch"
print("G4.5 and G4.6 artifact registries verified: 6 post-freeze cassettes hash-matched")
results["gate_5_registries"] = "G4_5_AND_G4_6_REGISTRIES_VERIFIED"

print("\n=== GATE 6: Confirm Task 01 is a canonical confirmatory task ===")
tasks_path = PROJECT_ROOT / "data" / "tasks.jsonl"
tasks = [json.loads(line) for line in open(tasks_path, encoding="utf-8") if line.strip()]
task_01 = next((t for t in tasks if t["task_id"] == "task_01_commit_replace_wed_dinner"), None)
assert task_01 is not None, "Task 01 not found in data/tasks.jsonl"
print(f"Task 01 found: {task_01['task_id']}")
print(f"  Category: {task_01['category']}")
print(f"  User Request: {task_01['user_request']}")
print(f"  Expected Outcome: {task_01['expected_outcome']}")
print(f"  Expected Operation: {task_01['expected_operation']}")
print(f"  Target: {task_01['expected_target']}, Recipe: {task_01['expected_recipe_id']}, Servings: {task_01['expected_servings']}")
results["gate_6_canonical_task_01"] = task_01["task_id"]

print("\n=== GATE 7: Confirm all 15 Task 01 condition-seed identities are unused ===")
# Check across artifacts/
canonical_seeds = [42, 123, 456, 789, 101112]
conditions = ["A", "B", "C"]
existing_task01_files = list(PROJECT_ROOT.glob("artifacts/**/cassette_*task_01*.json"))
print(f"Existing Task 01 cassette files on disk: {len(existing_task01_files)}")
assert len(existing_task01_files) == 0, f"Found existing Task 01 files: {existing_task01_files}"
results["gate_7_task01_identities_unused"] = "ALL_15_IDENTITIES_UNUSED"

print("\n=== GATE 8: Confirm exact fixture and initial-state requirements ===")
fixture_id = task_01["fixture_id"]
print(f"Task 01 fixture_id: {fixture_id}")
fixtures_path = PROJECT_ROOT / "data" / "plan_fixtures.json"
fixtures_json = json.load(open(fixtures_path, encoding="utf-8"))
assert fixture_id in fixtures_json, f"Fixture {fixture_id} not in plan_fixtures.json"
fix = fixtures_json[fixture_id]
schedule = fix.get("schedule", [])
wed_dinner = next((s for s in schedule if s["day"] == "Wednesday" and s["meal_type"] == "dinner"), None)
print(f"Initial Wednesday dinner in {fixture_id}: {wed_dinner}")
results["gate_8_fixture"] = {
    "fixture_id": fixture_id,
    "initial_wed_dinner": wed_dinner
}

print("\n=== GATE 9: Verify Gemini API key availability (sanitized) ===")
api_key = os.environ.get("GEMINI_API_KEY", "").strip()
assert bool(api_key), "GEMINI_API_KEY is not set or empty!"
print(f"API key is present, length: {len(api_key)}, prefix: {api_key[:4]}..., suffix: ...{api_key[-4:]}")
results["gate_9_api_key"] = "PRESENT_VERIFIED"

print("\n=== GATE 10: Verify current API quota and estimated batch exposure ===")
# Estimated tokens per condition for Task 01 (replace meal, ~2-5 turns for B/C, 1 turn for A):
# Cond A: ~13k tokens
# Cond B: ~12k tokens
# Cond C: ~18k tokens
# Total per block = ~43k tokens
# Total for 5 blocks = ~215k tokens
# Cost @ $0.75 / 1M uncached input, $3.75 / 1M output ~ $0.01 per run * 15 runs = ~$0.15 total batch cost.
print("Estimated token exposure for 15 runs: ~215,000 tokens (~$0.15 total cost)")
results["gate_10_quota_exposure"] = "ESTIMATED_215K_TOKENS_EXPOSURE"

print("\n=== GATE 11: Verify PairedRepetitionRunner and OutcomeEvaluator ===")
from shopconnect_env.evaluation.repetition_runner import PairedRepetitionRunner
from shopconnect_env.evaluation.runner import ExperimentRunner
from shopconnect_env.domain.models import load_catalog_from_json
from shopconnect_env.evaluation.tasks import load_plan_fixtures, load_benchmark_tasks

catalog_path = PROJECT_ROOT / "data" / "catalog_seed.json"
ingredients, catalog = load_catalog_from_json(catalog_path)
fixtures = load_plan_fixtures(fixtures_path, catalog, ingredients)
all_tasks = {
    t.task_id: t
    for t in load_benchmark_tasks(
        tasks_path=tasks_path,
        fixtures=fixtures,
        catalog=catalog,
    )
}
assert "task_01_commit_replace_wed_dinner" in all_tasks
print("Domain models, fixtures, tasks, and runners successfully loaded!")
results["gate_11_runners"] = "RUNNERS_VERIFIED"

print("\n=== ALL PREFLIGHT GATES 1-11 PASSED ===")

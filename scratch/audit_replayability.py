import sys
sys.path.insert(0, "src")
sys.path.insert(0, ".")
import json
from pathlib import Path

from shopconnect_env.providers import InteractionCassette
from shopconnect_env.providers.cache_replay_provider import CacheReplayProvider
from shopconnect_env.evaluation.runner import ExperimentRunner
from shopconnect_env.domain.models import load_catalog_from_json
from shopconnect_env.evaluation.tasks import load_plan_fixtures, load_benchmark_tasks
from shopconnect_env.protocol import ProtocolVersion

ROOT_DIR = Path(".")
ARTIFACTS_DIR = ROOT_DIR / "artifacts" / "confirmatory_v3_1"

catalog_path = ROOT_DIR / "data" / "catalog_seed.json"
fixtures_path = ROOT_DIR / "data" / "plan_fixtures.json"
tasks_path = ROOT_DIR / "data" / "tasks.jsonl"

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

tasks_by_short = {}
for tid, t in all_tasks.items():
    parts = tid.split("_")
    short = f"{parts[0]}_{parts[1]}"
    tasks_by_short[short] = t

print(f"Loaded {len(tasks_by_short)} tasks for replay verification.")

retry_cassettes = [
    # Task 04 seed 42 (att0)
    ("task_04", 42, 0, "A"), ("task_04", 42, 0, "B"), ("task_04", 42, 0, "C"),
    # Task 08 seed 789 (att0, att1)
    ("task_08", 789, 0, "A"), ("task_08", 789, 0, "B"), ("task_08", 789, 0, "C"),
    ("task_08", 789, 1, "A"), ("task_08", 789, 1, "B"), ("task_08", 789, 1, "C"),
    # Task 08 seed 101112 (att0, att1)
    ("task_08", 101112, 0, "A"), ("task_08", 101112, 0, "B"), ("task_08", 101112, 0, "C"),
    ("task_08", 101112, 1, "A"), ("task_08", 101112, 1, "B"), ("task_08", 101112, 1, "C"),
    # Task 24 seed 789 (att0)
    ("task_24", 789, 0, "A"), ("task_24", 789, 0, "B"), ("task_24", 789, 0, "C"),
]

print(f"Identified {len(retry_cassettes)} retry cassette specifications.")

retry_results = []
for tid, seed, att, cond in retry_cassettes:
    cass_path = ARTIFACTS_DIR / tid / f"seed_{seed}" / f"cassette_{tid}_{cond}_s{seed}_r0_att{att}.json"
    assert cass_path.exists(), f"Missing {cass_path}"
    
    with open(cass_path, "r", encoding="utf-8") as f:
        cass_dict = json.load(f)
    
    # Check interactions
    interactions = cass_dict.get("interactions", [])
    has_error = any(bool(i.get("error")) for i in interactions)
    err_msg = ""
    for i in interactions:
        if i.get("error"):
            err_msg = str(i["error"].get("message", ""))[:80]
            break
            
    loaded_cass = InteractionCassette.load(cass_path, verify=True)
    replay_prov = CacheReplayProvider(cassette=loaded_cass)
    target_task = tasks_by_short[tid]
    
    runner = ExperimentRunner(
        fixtures=fixtures,
        tasks=[target_task],
        catalog=catalog,
        ingredients=ingredients,
        default_provider=replay_prov,
        protocol_version=ProtocolVersion.V3_1,
    )
    
    classification = "UNKNOWN"
    details = ""
    
    try:
        rr = runner.run_task(
            task=target_task,
            condition_id=cond,
            provider=replay_prov,
            trial_seed=seed,
            repetition_index=0,
            attempt_index=att,
        )
        if has_error:
            classification = "Infrastructure-failure record without a complete model interaction"
            details = f"Recorded network error handled by runner: {err_msg}"
        else:
            classification = "Fully replayable"
            details = f"Replay succeeded (outcome={rr.actual_outcome}, success={rr.task_success})"
    except Exception as e:
        if has_error:
            classification = "Infrastructure-failure record without a complete model interaction"
            details = f"Replay re-raised recorded network error ({err_msg}): {type(e).__name__}"
        else:
            classification = "Not replayable"
            details = f"Replay threw unexpected exception: {type(e).__name__}: {str(e)[:60]}"
            
    retry_results.append({
        "task": tid,
        "seed": seed,
        "attempt": att,
        "condition": cond,
        "file": cass_path.name,
        "has_error": has_error,
        "classification": classification,
        "details": details,
    })

print("\n" + "="*80)
print("CLASSIFICATION OF 18 RETRY CASSETTES")
print("="*80)
for r in retry_results:
    print(f"| {r['task']} | {r['seed']} | att{r['attempt']} | Cond {r['condition']} | {r['classification']} | {r['details']} |")

# Also verify 100% replayability across all 345 canonical trials
print("\n" + "="*80)
print("INDEPENDENT REPLAY VERIFICATION OF ALL 345 CANONICAL TRIALS")
print("="*80)

with open("docs/g4_10_1_5_v31_confirmatory_normalized_dataset.json", "r", encoding="utf-8") as f:
    norm_ds = json.load(f)

canonical_trials = norm_ds["trials"]
print(f"Loaded {len(canonical_trials)} canonical trials from normalized dataset.")

canonical_mismatches = []
for idx, ct in enumerate(canonical_trials):
    tid = ct["short_task_id"]
    cond = ct["condition"]
    seed = ct["seed"]
    att = ct["attempt"]
    cass_path = ROOT_DIR / ct["relative_path"]
    
    loaded_cass = InteractionCassette.load(cass_path, verify=True)
    replay_prov = CacheReplayProvider(cassette=loaded_cass)
    target_task = tasks_by_short[tid]
    
    runner = ExperimentRunner(
        fixtures=fixtures,
        tasks=[target_task],
        catalog=catalog,
        ingredients=ingredients,
        default_provider=replay_prov,
        protocol_version=ProtocolVersion.V3_1,
    )
    
    rr = runner.run_task(
        task=target_task,
        condition_id=cond,
        provider=replay_prov,
        trial_seed=seed,
        repetition_index=0,
        attempt_index=att,
    )
    
    parity = (
        rr.actual_outcome == ct["actual_outcome"]
        and rr.task_success == ct["task_success"]
        and rr.final_plan_hash == ct["final_plan_hash"]
        and rr.final_basket_hash == ct["final_basket_hash"]
        and rr.committed_policy_violations == ct["committed_policy_violations"]
        and rr.unintended_non_target_drift == ct["unintended_non_target_drift"]
    )
    if not parity:
        canonical_mismatches.append(f"{tid} {cond} s{seed} att{att}: replay mismatch!")

print(f"Canonical trial replay check: {len(canonical_trials) - len(canonical_mismatches)}/{len(canonical_trials)} verified.")
if canonical_mismatches:
    print("Mismatches:", canonical_mismatches)
else:
    print("ALL 345 CANONICAL TRIALS ACHIEVED 100% BIT-FOR-BIT REPLAY PARITY!")

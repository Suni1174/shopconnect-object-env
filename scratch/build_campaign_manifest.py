import json
from pathlib import Path

# Paths
tasks_path = Path("data/tasks.jsonl")
tasks = [json.loads(line) for line in tasks_path.read_text(encoding="utf-8").splitlines() if line.strip()]

# Filter to tasks 03-25
canonical_tasks = [t for t in tasks if t["task_id"] not in ("task_01_commit_replace_wed_dinner", "task_02_commit_scale_fri_dinner_servings")]
assert len(canonical_tasks) == 23, f"Expected 23 tasks, got {len(canonical_tasks)}"

CANONICAL_SEEDS = [42, 123, 456, 789, 101112]
CONDITIONS = ["A", "B", "C"]
ROOT_HASH = "b0966da8d3478cc13ba23301281502fd0ce9424854a0939abcc39d66dff51d65"
PROTOCOL_VERSION = "v3.1"

# Construct manifest
manifest = {
    "manifest_version": "1.0.0",
    "milestone": "G4.10.1.4",
    "protocol_version": PROTOCOL_VERSION,
    "source_freeze_root_hash": ROOT_HASH,
    "source_freeze_manifest": "docs/g4_v31_experiment_manifest.json",
    "campaign_scripts": {
        "telemetry_classification": {
            "path": "scripts/telemetry_classification.py",
            "sha256": "ee3a9ebcc11607d1c7ed6440c8f7058a554f70c6c5170d44e6dedacdf56df32f",
            "size_bytes": 15157
        },
        "campaign_runner": {
            "path": "scripts/run_confirmatory_v31_campaign.py",
            "sha256": "d1f112ca6417743c3f0921a257a6762a43f526c37ff0a778367447d0bc5d37be",
            "size_bytes": 18192
        },
        "task01_harness": {
            "path": "scripts/run_task01_v31_confirmatory.py",
            "sha256": "56a7870fb40c7ba1a9fc91ef2c2d97056780d44952aaa9aebf94bacf523393c2",
            "size_bytes": 48414
        }
    },
    "summary": {
        "total_tasks": len(canonical_tasks),
        "seeds": CANONICAL_SEEDS,
        "total_seeds": len(CANONICAL_SEEDS),
        "conditions": CONDITIONS,
        "total_conditions": len(CONDITIONS),
        "total_paired_blocks": len(canonical_tasks) * len(CANONICAL_SEEDS),
        "total_canonical_trials": len(canonical_tasks) * len(CANONICAL_SEEDS) * len(CONDITIONS),
        "artifact_root": "artifacts/confirmatory_v3_1/"
    },
    "tasks": {},
    "paired_blocks": {},
    "trials": {}
}

for t in canonical_tasks:
    full_tid = t["task_id"]
    # short tid e.g. task_03
    short_tid = full_tid.split("_")[0] + "_" + full_tid.split("_")[1]
    
    manifest["tasks"][full_tid] = {
        "task_id": full_tid,
        "short_task_id": short_tid,
        "category": t.get("category"),
        "fixture_id": t.get("fixture_id"),
        "expected_outcome": t.get("expected_outcome"),
        "expected_operation": t.get("expected_operation"),
        "expected_target": t.get("expected_target"),
        "expected_recipe_id": t.get("expected_recipe_id"),
        "expected_servings": t.get("expected_servings"),
        "expected_rejection_category": t.get("expected_rejection_category"),
        "clarification_detail": t.get("clarification_detail"),
        "user_request": t.get("user_request")
    }
    
    for seed in CANONICAL_SEEDS:
        pb_id = f"{short_tid}_s{seed}"
        manifest["paired_blocks"][pb_id] = {
            "paired_block_id": pb_id,
            "task_id": full_tid,
            "short_task_id": short_tid,
            "seed": seed,
            "conditions": CONDITIONS,
            "expected_fixture": t.get("fixture_id"),
            "target_task_dir": f"artifacts/confirmatory_v3_1/{short_tid}/seed_{seed}/"
        }
        
        for cond in CONDITIONS:
            trial_id = f"{short_tid}_{cond}_s{seed}"
            rel_cassette = f"artifacts/confirmatory_v3_1/{short_tid}/seed_{seed}/cassette_{short_tid}_{cond}_s{seed}_r0_att0.json"
            
            manifest["trials"][trial_id] = {
                "trial_id": trial_id,
                "canonical_identity": f"{full_tid}_{cond}_s{seed}",
                "task_id": full_tid,
                "short_task_id": short_tid,
                "seed": seed,
                "condition": cond,
                "repetition": 0,
                "canonical_attempt": 0,
                "paired_block_id": pb_id,
                "expected_fixture": t.get("fixture_id"),
                "protocol_version": PROTOCOL_VERSION,
                "source_freeze_root_hash": ROOT_HASH,
                "output_cassette_path": rel_cassette
            }

out_file = Path("docs/g4_10_1_4_confirmatory_campaign_manifest.json")
out_file.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(f"Saved manifest to {out_file} ({out_file.stat().st_size} bytes)")

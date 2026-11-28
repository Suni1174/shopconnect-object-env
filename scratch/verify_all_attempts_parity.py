import json
from pathlib import Path
import sys

sys.path.insert(0, "src")

from shopconnect_env.evaluation.runner import ExperimentRunner
from shopconnect_env.domain.models import load_catalog_from_json
from shopconnect_env.evaluation.tasks import load_benchmark_tasks, load_plan_fixtures
from shopconnect_env.providers import CacheReplayProvider, InteractionCassette

ingredients, catalog = load_catalog_from_json("data/catalog_seed.json")
fixtures = load_plan_fixtures("data/plan_fixtures.json", catalog, ingredients)
all_tasks = load_benchmark_tasks("data/tasks.jsonl", fixtures, catalog)
task_map = {t.task_id: t for t in all_tasks}
task = task_map["task_02_commit_scale_fri_dinner_servings"]

pilot_dir = Path("artifacts/cassettes/pilot")
replay_provider = CacheReplayProvider(cassettes_dir=pilot_dir, verify_integrity_on_load=True)

runner = ExperimentRunner(
    fixtures=fixtures,
    tasks=[task],
    catalog=catalog,
    ingredients=ingredients,
    default_provider=replay_provider,
    protocol_version="v3",
)

results = {}

for att in range(3):
    results[f"attempt_{att}"] = {}
    for cond in ["A", "B", "C"]:
        # Run replay
        rec = runner.run_task(
            task=task,
            condition_id=cond,
            provider=replay_provider,
            repetition_index=0,
            trial_seed=42,
            attempt_index=att,
        )
        
        cass_file = pilot_dir / f"cassette_{task.task_id}_{cond}_s42_r0_att{att}.json"
        cass = InteractionCassette.load(cass_file, verify=True)
        
        # Verify cursor exhausted
        key = (task.task_id, cond, 42, 0, att)
        cursor_pos = replay_provider._cursors_by_key.get(key, replay_provider.current_cursor)
        cursor_exhausted = (cursor_pos == len(cass.interactions))
        
        results[f"attempt_{att}"][cond] = {
            "cassette_id": cass.cassette_id,
            "cassette_hash": cass.cassette_hash,
            "hash_matches_record": (rec.cassette_hash == cass.cassette_hash),
            "interactions_count": len(cass.interactions),
            "cursor_exhausted": cursor_exhausted,
            "actual_outcome": rec.actual_outcome,
            "task_success": rec.task_success,
            "infra_success": rec.infra_success,
            "final_plan_hash": rec.final_plan_hash,
            "final_basket_hash": rec.final_basket_hash,
            "tokens": rec.aggregated_token_usage,
            "rationale": rec.rationale,
            "replay_mode": rec.replay_mode,
        }

summary_path = pilot_dir / "pilot_parity_results.json"
with open(summary_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"Parity results saved to {summary_path}")
for att_key, att_data in results.items():
    print(f"\n{att_key}:")
    for cond, d in att_data.items():
        print(f"  {cond}: Outcome={d['actual_outcome']}, Success={d['task_success']}, Infra={d['infra_success']}, HashMatch={d['hash_matches_record']}, CursorExhausted={d['cursor_exhausted']}")

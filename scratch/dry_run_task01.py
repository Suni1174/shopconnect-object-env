import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(".").resolve()
sys.path.insert(0, str(PROJECT_ROOT / "src"))
sys.path.insert(0, str(PROJECT_ROOT))

from shopconnect_env.agents.providers import MockLLMProvider
from shopconnect_env.domain.models import load_catalog_from_json
from shopconnect_env.evaluation.runner import ExperimentRunner
from shopconnect_env.evaluation.repetition_runner import PairedRepetitionRunner
from shopconnect_env.evaluation.tasks import load_plan_fixtures, load_benchmark_tasks
from shopconnect_env.providers import RecordingProvider

catalog_path = PROJECT_ROOT / "data" / "catalog_seed.json"
fixtures_path = PROJECT_ROOT / "data" / "plan_fixtures.json"
tasks_path = PROJECT_ROOT / "data" / "tasks.jsonl"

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
task_01 = all_tasks["task_01_commit_replace_wed_dinner"]

seeds = [42, 123, 456, 789, 101112]
conditions = ["A", "B", "C"]

print("=== GATE 12: DRY-RUN PREFLIGHT FOR TASK 01 ACROSS ALL 5 SEEDS ===")
for s in seeds:
    mock_prov = MockLLMProvider()
    rec_prov = RecordingProvider(
        inner_provider=mock_prov,
        metadata={
            "dry_run": True,
            "seed": s,
            "task_id": task_01.task_id,
        }
    )
    runner = ExperimentRunner(
        fixtures=fixtures,
        tasks=[task_01],
        catalog=catalog,
        ingredients=ingredients,
        default_provider=rec_prov,
        protocol_version="v3",
    )
    rep_runner = PairedRepetitionRunner(
        runner=runner,
        seeds=[s],
        conditions=conditions,
        protocol_version="v3",
    )
    
    # Verify state initialization
    plan = fixtures["fixture_standard"].plan
    meal = plan.get_meal("Wednesday", "dinner")
    assert meal.recipe_id == "rec_hearty_veggie_soup"
    assert meal.servings == 4
    
    print(f"Seed {s}: Initial fixture state verified for Task 01 (Wednesday_dinner: {meal.recipe_id}, servings: {meal.servings}).")

    # Run mock execution of condition A, B, C
    for cond in conditions:
        res = runner.run_task(
            task=task_01,
            condition_id=cond,
            trial_seed=s,
            repetition_index=0,
            attempt_index=0,
        )
        print(f"  Seed {s} Cond {cond} mock execution completed. Outcome: {res.actual_outcome}")

print("All 5 seeds dry-run preflight passed!")

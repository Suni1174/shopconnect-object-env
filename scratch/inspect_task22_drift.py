import sys
sys.path.insert(0, "src")
sys.path.insert(0, ".")
import json
from pathlib import Path

from shopconnect_env.domain.models import load_catalog_from_json
from shopconnect_env.evaluation.tasks import load_plan_fixtures, load_benchmark_tasks
from shopconnect_env.evaluation.runner import PlanDiffer

catalog_path = Path("data/catalog_seed.json")
fixtures_path = Path("data/plan_fixtures.json")
tasks_path = Path("data/tasks.jsonl")

ingredients, catalog = load_catalog_from_json(catalog_path)
fixtures = load_plan_fixtures(fixtures_path, catalog, ingredients)
all_tasks = {t.task_id: t for t in load_benchmark_tasks(tasks_path=tasks_path, fixtures=fixtures, catalog=catalog)}
task_22 = [t for tid, t in all_tasks.items() if tid.startswith("task_22")][0]
fixture = fixtures[task_22.fixture_id]

print("Task 22 user request:", task_22.user_request)
print("Expected outcome:", task_22.expected_outcome)
print("Expected target:", task_22.expected_target)

for seed in [42, 101112]:
    cass_path = Path(f"artifacts/confirmatory_v3_1/task_22/seed_{seed}/cassette_task_22_C_s{seed}_r0_att0.json")
    with open(cass_path, "r", encoding="utf-8") as f:
        cass = json.load(f)
    print(f"\n--- Task 22 Seed {seed} Condition C ---")
    for turn_idx, inter in enumerate(cass.get("interactions", [])):
        print(f"Turn {turn_idx}:")
        resp = inter.get("response") or {}
        msg = resp.get("message") or {}
        tcalls = msg.get("tool_calls") or []
        for tc in tcalls:
            fname = tc.get("function", {}).get("name")
            fargs = tc.get("function", {}).get("arguments")
            print(f"  Tool: {fname} args: {fargs}")

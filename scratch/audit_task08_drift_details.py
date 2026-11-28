import sys
sys.path.insert(0, "src")
sys.path.insert(0, ".")
import json
from pathlib import Path

from shopconnect_env.domain.models import load_catalog_from_json
from shopconnect_env.evaluation.tasks import load_plan_fixtures, load_benchmark_tasks
from shopconnect_env.evaluation.runner import PlanDiffer, OutcomeEvaluator
from shopconnect_env.protocol import ProtocolVersion

catalog_path = Path("data/catalog_seed.json")
fixtures_path = Path("data/plan_fixtures.json")
tasks_path = Path("data/tasks.jsonl")

ingredients, catalog = load_catalog_from_json(catalog_path)
fixtures = load_plan_fixtures(fixtures_path, catalog, ingredients)
all_tasks = {t.task_id: t for t in load_benchmark_tasks(tasks_path=tasks_path, fixtures=fixtures, catalog=catalog)}
task_08 = [t for tid, t in all_tasks.items() if tid.startswith("task_08")][0]
fixture = fixtures[task_08.fixture_id]

print("Initial Thursday dinner in fixture_vegetarian_profile:")
m_init = fixture.plan.get_meal("Thursday", "dinner")
print(" ", m_init)

# Check all 5 seeds of Task 08 Condition C
for seed in [42, 123, 456, 789, 101112]:
    chk_path = Path(f"artifacts/confirmatory_v3_1/task_08/checkpoint.json")
    with open(chk_path, "r", encoding="utf-8") as f:
        chk = json.load(f)
    
    b = chk["blocks"][str(seed)]
    c_data = b["attempts"][-1]["conditions"]["C"]
    cass_path = Path(c_data["relative_path"])
    
    print(f"\n==================================================")
    print(f"Task 08 Condition C Seed {seed}")
    print(f"==================================================")
    print(f"metrics: actual_outcome={c_data['metrics']['actual_outcome']}, task_success={c_data['metrics']['task_success']}")
    print(f"unintended_non_target_drift={c_data['metrics'].get('unintended_non_target_drift')}")
    print(f"committed_policy_violations={c_data['metrics'].get('committed_policy_violations')}")
    print(f"initial_plan_hash: {c_data['metrics'].get('initial_plan_hash')}")
    print(f"final_plan_hash:   {c_data['metrics'].get('final_plan_hash')}")

    # Inspect cassette interactions
    with open(cass_path, "r", encoding="utf-8") as cf:
        cass = json.load(cf)
    
    print(f"Interactions count: {len(cass['interactions'])}")
    for i_idx, inter in enumerate(cass["interactions"]):
        tcalls = inter.get("tool_calls") or []
        print(f" Turn {i_idx}: {len(tcalls)} tool calls")
        for tc in tcalls:
            print(f"   Tool: {tc.get('name') or tc.get('function_name')} args={tc.get('args')}")

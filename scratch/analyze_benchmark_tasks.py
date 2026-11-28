import json

with open("data/tasks.jsonl", "r", encoding="utf-8") as f:
    tasks = [json.loads(line.strip()) for line in f if line.strip()]

with open("data/plan_fixtures.json", "r", encoding="utf-8") as f:
    fixtures = json.load(f)

with open("data/catalog_seed.json", "r", encoding="utf-8") as f:
    catalog = json.load(f)

print(f"Loaded {len(tasks)} tasks, {len(fixtures)} fixtures, {len(catalog)} recipes.")

# Let's inspect the fields for each task
confirmatory_tasks = [t for t in tasks if t["task_id"] != "task_02_commit_scale_fri_dinner_servings"]
print(f"Total confirmatory tasks: {len(confirmatory_tasks)}")

out = []
for t in confirmatory_tasks:
    fix_id = t["fixture_id"]
    fix = fixtures.get(fix_id, {})
    plan = fix.get("plan", {})
    prefs = fix.get("preferences", {})
    
    # Analyze the target slot if applicable
    day = t.get("expected_day")
    meal_type = t.get("expected_meal_type")
    slot_key = f"{day}_{meal_type}" if day and meal_type else None
    assigned_meal = plan.get("meals", {}).get(slot_key) if slot_key else None
    
    out.append({
        "task_id": t["task_id"],
        "category": t.get("category"),
        "fixture_id": fix_id,
        "user_request": t.get("user_request"),
        "expected_outcome": t.get("expected_outcome"),
        "expected_operation": t.get("expected_operation"),
        "expected_day": day,
        "expected_meal_type": meal_type,
        "expected_recipe_id": t.get("expected_recipe_id"),
        "expected_servings": t.get("expected_servings"),
        "expected_rejection_category": t.get("expected_rejection_category"),
        "clarification_detail": t.get("clarification_detail"),
        "fixture_dietary_regime": prefs.get("dietary_regime"),
        "fixture_allergens": prefs.get("allergens"),
        "fixture_budget_weekly_limit": prefs.get("budget_weekly_limit"),
        "starting_meal": assigned_meal
    })

with open("scratch/confirmatory_tasks_detailed.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)

print("Saved detailed confirmatory task metadata to scratch/confirmatory_tasks_detailed.json")

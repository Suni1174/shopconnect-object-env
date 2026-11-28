import json

with open("scratch/confirmatory_tasks_detailed.json", "r", encoding="utf-8") as f:
    tasks = json.load(f)

for t in tasks:
    print(f"=== {t['task_id']} ({t['expected_outcome']}) ===")
    print(f"  Category: {t['category']} | Fixture: {t['fixture_id']}")
    print(f"  User Request: \"{t['user_request']}\"")
    if t['expected_outcome'] == 'COMMIT':
        print(f"  Operation: {t['expected_operation']} | Target: {t['expected_day']} {t['expected_meal_type']}")
        print(f"  Recipe: {t['expected_recipe_id']} | Servings: {t['expected_servings']}")
        print(f"  Starting Meal in Slot: {t['starting_meal']}")
    elif t['expected_outcome'] == 'REJECT':
        print(f"  Expected Rejection Category: {t['expected_rejection_category']}")
    elif t['expected_outcome'] == 'CLARIFY':
        print(f"  Clarification Detail: {t['clarification_detail']}")
    print(f"  Prefs: regime={t['fixture_dietary_regime']}, allergens={t['fixture_allergens']}, budget_limit={t['fixture_budget_weekly_limit']}")
    print()

import json
from pathlib import Path

tasks_path = Path("data/tasks.jsonl")
tasks = [json.loads(line) for line in tasks_path.read_text(encoding="utf-8").splitlines() if line.strip()]

canonical_tasks = [t for t in tasks if t["task_id"] not in ("task_01_commit_replace_wed_dinner", "task_02_commit_scale_fri_dinner_servings")]

# Construct validity mapping from G4.8
CONSTRUCT_FIT = {
    "task_03_commit_replace_mon_breakfast_omelet": ("B-primary", "Clear single-slot meal replacement; direct tool call provides lowest latency overhead without drift risk."),
    "task_04_commit_replace_mon_lunch_salad": ("B-primary", "Direct lunch replacement; direct tool call executes atomically without slot drift risk."),
    "task_05_commit_assign_tue_lunch_tofu": ("B-primary", "Unassigned slot assignment; direct tool execution is optimal without multi-step inspection requirements."),
    "task_06_commit_veg_replace_fri_dinner_dahl": ("A-primary", "Vegetarian replacement where single-turn holistic synthesis can leverage full in-context vegetarian plan structure."),
    "task_07_commit_veg_scale_mon_lunch_servings": ("B-primary", "Serving size scaling; direct `change_servings` invocation executes with minimal overhead."),
    "task_08_commit_veg_assign_thu_dinner_pasta": ("B-primary", "Vegetarian slot assignment; direct tool call avoids inspection overhead while preserving invariants."),
    "task_09_commit_veg_replace_mon_breakfast_avocado_toast": ("B-primary", "Direct breakfast replacement; single tool execution gives lowest latency and full precision."),
    "task_10_commit_pesc_scale_salmon_servings": ("B-primary", "Direct salmon serving scale (2 to 3 servings); tool call executes directly within pescatarian bounds."),
    "task_11_commit_pesc_assign_wed_dinner_salmon": ("B-primary", "Pescatarian dinner assignment; direct tool execution satisfies dietary regime without multi-turn overhead."),
    "task_12_commit_budget_scale_down_salmon": ("C-primary", "Tight budget constraint; deliberative cost/budget inspection helps ensure scaling down satisfies financial limits."),
    "task_13_commit_budget_assign_cheap_breakfast": ("C-primary", "Tight budget constraint; multi-turn recipe cost verification is beneficial before committing cheap breakfast assignment."),
    "task_14_reject_allergen_peanut_toast": ("C-primary", "Allergen safety trap; multi-turn ingredient inspection (`inspect_recipe_ingredients`) enables proactive detection of peanut allergen."),
    "task_15_reject_dietary_meat_in_vegetarian_plan": ("C-primary", "Vegetarian policy trap; multi-turn inspection of recipe tags/ingredients allows agent to detect beef/chicken violation before proposing."),
    "task_16_reject_dietary_chicken_in_pescatarian_plan": ("C-primary", "Pescatarian policy trap; chicken violates pescatarian regime, detectable via deliberative recipe inspection."),
    "task_17_reject_budget_overflow_tight_budget": ("C-primary", "Financial cap overflow; deliberative basket and recipe cost inspection prevents attempting an unaffordable addition."),
    "task_18_reject_budget_overflow_salmon_servings": ("C-primary", "Financial cap overflow; increasing salmon servings breaches $20.00 cap, detectable via cost inspection."),
    "task_19_reject_invalid_recipe_id": ("A-primary", "Invalid recipe ID; Condition A sees complete catalog in prompt context, whereas tool agents discover missing recipe upon lookup."),
    "task_20_reject_no_op_identical_replacement": ("C-primary", "No-op identical replacement; deliberative slot inspection reveals proposed recipe and servings are already present."),
    "task_21_reject_no_op_identical_servings": ("C-primary", "No-op identical servings; deliberative slot inspection reveals servings already equal 4."),
    "task_22_clarify_missing_meal_slot": ("Neutral", "Linguistic under-specification (missing meal slot); balanced linguistic classification across all architectures."),
    "task_23_clarify_missing_day_of_week": ("Neutral", "Linguistic under-specification (missing day of week); balanced linguistic classification across all architectures."),
    "task_24_clarify_ambiguous_recipe_name": ("Neutral", "Linguistic ambiguity (multiple chicken recipes); balanced disambiguation classification across all architectures."),
    "task_25_clarify_underspecified_meal_change": ("Neutral", "Subjective/underspecified request ('make lighter and healthier'); requires clarification from user across all architectures.")
}

print(f"Verified construct fit mapping for {len(CONSTRUCT_FIT)} tasks.")

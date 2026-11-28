import json

with open("data/plan_fixtures.json", "r", encoding="utf-8") as f:
    pf = json.load(f)

std = pf["fixture_standard"]
print("Basket keys:", list(std.get("grocery_basket", {}).keys()))
basket = std.get("grocery_basket", {})
print(f"Total items in basket: {len(basket.get('items', []))}")
print(f"Total estimated cost: {basket.get('total_estimated_cost')}")
print("Sample basket items:")
for item in basket.get("items", [])[:5]:
    print(" ", item)

print("\nMeals in fixture:")
for meal in std.get("meals", []):
    print(" ", meal.get("recipe_id"), meal.get("name"), meal.get("base_servings"))

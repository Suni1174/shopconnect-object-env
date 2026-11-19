"""Deterministic GroceryBasket calculation engine.

Calculates an aggregated grocery shopping basket from an active MealPlan
and canonical recipe/ingredient catalogs.
"""

from __future__ import annotations

from typing import Dict

from shopconnect_env.domain.models import (
    GroceryBasket,
    Ingredient,
    MealPlan,
    Recipe,
)


def calculate_grocery_basket(
    plan: MealPlan,
    catalog: Dict[str, Recipe],
    ingredients: Dict[str, Ingredient],
) -> GroceryBasket:
    """Deterministically aggregate required groceries for all scheduled meals.

    Delegates to the canonical GroceryBasket.from_meal_plan implementation
    to ensure a single source of truth for grocery basket aggregation.

    Args:
        plan: The active MealPlan holding scheduled meals.
        catalog: Dictionary mapping recipe_id to Recipe.
        ingredients: Dictionary mapping ingredient_id to Ingredient.

    Returns:
        An immutable GroceryBasket whose basket_version matches plan.plan_version.

    Raises:
        KeyError: If a scheduled recipe_id is missing from catalog, or if
                  an ingredient_id is missing from ingredients.
        ValueError: If the same ingredient is required in conflicting units.
    """
    return GroceryBasket.from_meal_plan(
        plan=plan,
        catalog=catalog,
        ingredients=ingredients,
    )

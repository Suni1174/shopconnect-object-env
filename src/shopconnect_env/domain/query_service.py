"""Neutral, read-only domain query service over authoritative domain state.

Supplies the six flat resource queries specified in Protocol v3 Section 5.1:
- get_schedule_slot
- get_recipe_details
- get_recipe_ingredients
- get_ingredient_details
- get_full_plan
- get_user_preferences

Exposes zero mutable domain object references and prevents state drift.
"""

from __future__ import annotations

import copy
from decimal import Decimal
from typing import Any, Dict, List, Optional, Protocol, Union, runtime_checkable

from shopconnect_env.domain.models import (
    DAYS_OF_WEEK,
    MEAL_TYPES,
    Ingredient,
    IngredientRequirement,
    MealPlan,
    Recipe,
    UserPreferences,
    make_slot_key,
)


def _serialize_decimal(val: Union[Decimal, int, float, str]) -> str:
    """Format a monetary or numeric value as a deterministic string."""
    if isinstance(val, Decimal):
        return str(val)
    if isinstance(val, (int, str)):
        return str(val)
    return f"{val:.2f}"


def _serialize_ingredient(ingredient: Ingredient) -> Dict[str, Any]:
    """Serialize an Ingredient to a deterministic dictionary."""
    return {
        "ingredient_id": ingredient.ingredient_id,
        "name": ingredient.name,
        "category": ingredient.category,
        "standard_unit": ingredient.standard_unit,
        "allergens": sorted(list(ingredient.allergens)) if ingredient.allergens is not None else None,
    }


def _serialize_ingredient_requirement(
    req: IngredientRequirement,
    ingredient: Optional[Ingredient] = None,
) -> Dict[str, Any]:
    """Serialize an IngredientRequirement to a deterministic dictionary."""
    return {
        "ingredient_id": req.ingredient_id,
        "name": ingredient.name if ingredient else req.ingredient_id,
        "amount": _serialize_decimal(req.quantity),
        "quantity": _serialize_decimal(req.quantity),
        "unit": req.unit,
    }


def _serialize_user_preferences(prefs: UserPreferences) -> Dict[str, Any]:
    """Serialize user preferences to a deterministic dictionary."""
    return {
        "diet_tags": sorted(list(prefs.diet_tags)),
        "allergies": sorted(list(prefs.allergies)),
        "weekly_budget": _serialize_decimal(prefs.weekly_budget),
        "household_size": prefs.household_size,
    }


@runtime_checkable
class FlatQueryAccessor(Protocol):
    """Protocol for flat resource-oriented domain queries."""

    def get_schedule_slot(self, day: str, meal_type: str) -> Dict[str, Any]:
        """Retrieve meal schedule details for a specific day and slot."""
        ...

    def get_recipe_details(self, recipe_id: str) -> Dict[str, Any]:
        """Retrieve metadata, tags, portion defaults, and estimated costs for a recipe."""
        ...

    def get_recipe_ingredients(self, recipe_id: str) -> Dict[str, Any]:
        """Retrieve ingredient requirements and scaled quantities for a recipe."""
        ...

    def get_ingredient_details(self, ingredient_id: str) -> Dict[str, Any]:
        """Retrieve canonical ingredient classification, units, and allergen tags."""
        ...

    def get_full_plan(self) -> Dict[str, Any]:
        """Retrieve complete plan overview, plan_version, and slot assignment counts."""
        ...

    def get_user_preferences(self) -> Dict[str, Any]:
        """Retrieve household dietary constraints and weekly budget limits."""
        ...


class DomainQueryService:
    """Neutral read-only domain query service operating over authoritative domain state."""

    def __init__(
        self,
        plan: Optional[MealPlan] = None,
        catalog: Optional[Dict[str, Recipe]] = None,
        ingredients: Optional[Dict[str, Ingredient]] = None,
    ) -> None:
        """Initialize domain query service with optional starting state."""
        self._plan = copy.deepcopy(plan) if plan is not None else None
        self._catalog = copy.deepcopy(catalog) if catalog is not None else None
        self._ingredients = copy.deepcopy(ingredients) if ingredients is not None else None

    def bind(
        self,
        plan: MealPlan,
        catalog: Dict[str, Recipe],
        ingredients: Dict[str, Ingredient],
    ) -> None:
        """Bind or rebind domain state to query service."""
        self._plan = copy.deepcopy(plan)
        self._catalog = copy.deepcopy(catalog)
        self._ingredients = copy.deepcopy(ingredients)

    def get_schedule_slot(self, day: str, meal_type: str) -> Dict[str, Any]:
        """Retrieve meal details for a specific day and meal slot."""
        if not isinstance(day, str) or not isinstance(meal_type, str):
            return {
                "status": "error",
                "error": "invalid_arguments",
                "message": "Arguments 'day' and 'meal_type' must be strings.",
            }

        norm_day = day.strip().capitalize()
        norm_type = meal_type.strip().lower()

        if norm_day not in DAYS_OF_WEEK:
            return {
                "status": "error",
                "error": "invalid_day",
                "message": f"Invalid day: '{day}'. Must be one of {DAYS_OF_WEEK}.",
            }

        if norm_type not in MEAL_TYPES:
            return {
                "status": "error",
                "error": "invalid_meal_type",
                "message": f"Invalid meal_type: '{meal_type}'. Must be one of {MEAL_TYPES}.",
            }

        if self._plan is None:
            return {
                "status": "error",
                "error": "uninitialized",
                "message": "Domain query service has no bound meal plan.",
            }

        slot_key = make_slot_key(norm_day, norm_type)
        if slot_key in self._plan.meals:
            meal = self._plan.meals[slot_key]
            recipe = self._catalog.get(meal.recipe_id) if self._catalog else None
            cost = meal.calculate_cost(recipe) if recipe else Decimal("0.00")
            result = {
                "status": "assigned",
                "slot_key": slot_key,
                "day": norm_day,
                "meal_type": norm_type,
                "recipe_id": meal.recipe_id,
                "recipe_name": recipe.name if recipe else meal.recipe_id,
                "servings": meal.servings,
                "estimated_cost": _serialize_decimal(cost),
            }
        else:
            result = {
                "status": "unfilled",
                "slot_key": slot_key,
                "day": norm_day,
                "meal_type": norm_type,
                "recipe_id": None,
                "recipe_name": None,
                "servings": 0,
                "estimated_cost": "0.00",
            }
        return copy.deepcopy(result)

    def get_recipe_details(self, recipe_id: str) -> Dict[str, Any]:
        """Retrieve metadata, tags, portion defaults, and estimated cost for a recipe."""
        if not isinstance(recipe_id, str):
            return {
                "status": "error",
                "error": "invalid_arguments",
                "message": "Argument 'recipe_id' must be a string.",
            }

        clean_id = recipe_id.strip()
        if not clean_id:
            return {
                "status": "error",
                "error": "invalid_arguments",
                "message": "Argument 'recipe_id' cannot be empty.",
            }

        if self._catalog is None:
            return {
                "status": "error",
                "error": "uninitialized",
                "message": "Domain query service has no bound recipe catalog.",
            }

        if clean_id not in self._catalog:
            return {
                "status": "error",
                "error": "not_found",
                "message": f"Recipe '{clean_id}' not found in catalog.",
            }

        recipe = self._catalog[clean_id]
        result = {
            "status": "found",
            "recipe_id": recipe.recipe_id,
            "name": recipe.name,
            "tags": sorted(list(recipe.tags)),
            "default_servings": recipe.default_servings,
            "estimated_cost": _serialize_decimal(recipe.estimated_cost),
            "cost_per_serving": _serialize_decimal(recipe.cost_per_serving),
            "ingredient_count": len(recipe.requirements),
        }
        return copy.deepcopy(result)

    def get_recipe_ingredients(self, recipe_id: str) -> Dict[str, Any]:
        """Retrieve ingredient requirements and quantities for a recipe."""
        if not isinstance(recipe_id, str):
            return {
                "status": "error",
                "error": "invalid_arguments",
                "message": "Argument 'recipe_id' must be a string.",
            }

        clean_id = recipe_id.strip()
        if not clean_id:
            return {
                "status": "error",
                "error": "invalid_arguments",
                "message": "Argument 'recipe_id' cannot be empty.",
            }

        if self._catalog is None or self._ingredients is None:
            return {
                "status": "error",
                "error": "uninitialized",
                "message": "Domain query service has no bound catalog/ingredients.",
            }

        if clean_id not in self._catalog:
            return {
                "status": "error",
                "error": "not_found",
                "message": f"Recipe '{clean_id}' not found in catalog.",
            }

        recipe = self._catalog[clean_id]
        sorted_reqs = sorted(recipe.requirements, key=lambda r: r.ingredient_id)
        reqs = [
            _serialize_ingredient_requirement(
                req,
                self._ingredients.get(req.ingredient_id),
            )
            for req in sorted_reqs
        ]
        result = {
            "status": "found",
            "recipe_id": recipe.recipe_id,
            "recipe_name": recipe.name,
            "requirements": reqs,
            "ingredient_requirements": reqs,
        }
        return copy.deepcopy(result)

    def get_ingredient_details(self, ingredient_id: str) -> Dict[str, Any]:
        """Retrieve canonical ingredient classification, units, and allergen tags."""
        if not isinstance(ingredient_id, str):
            return {
                "status": "error",
                "error": "invalid_arguments",
                "message": "Argument 'ingredient_id' must be a string.",
            }

        clean_id = ingredient_id.strip()
        if not clean_id:
            return {
                "status": "error",
                "error": "invalid_arguments",
                "message": "Argument 'ingredient_id' cannot be empty.",
            }

        if self._ingredients is None:
            return {
                "status": "error",
                "error": "uninitialized",
                "message": "Domain query service has no bound ingredients.",
            }

        if clean_id not in self._ingredients:
            return {
                "status": "error",
                "error": "not_found",
                "message": f"Ingredient '{clean_id}' not found in catalog.",
            }

        ing = self._ingredients[clean_id]
        result = {
            "status": "found",
            **_serialize_ingredient(ing),
        }
        return copy.deepcopy(result)

    def get_full_plan(self) -> Dict[str, Any]:
        """Retrieve complete plan overview, plan_version, and slot counts."""
        if self._plan is None:
            return {
                "status": "error",
                "error": "uninitialized",
                "message": "Domain query service has no bound meal plan.",
            }

        assigned = len(self._plan.meals)
        result = {
            "status": "found",
            "plan_id": self._plan.plan_id,
            "plan_version": self._plan.plan_version,
            "total_slots": 21,
            "assigned_slots": assigned,
            "unfilled_slots": 21 - assigned,
            "total_assigned_meals": assigned,
        }
        return copy.deepcopy(result)

    def get_user_preferences(self) -> Dict[str, Any]:
        """Retrieve household dietary constraints, allergies, and budget."""
        if self._plan is None:
            return {
                "status": "error",
                "error": "uninitialized",
                "message": "Domain query service has no bound preferences.",
            }

        result = {
            "status": "found",
            **_serialize_user_preferences(self._plan.preferences),
        }
        return copy.deepcopy(result)

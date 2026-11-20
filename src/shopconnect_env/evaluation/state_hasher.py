"""Canonical state hashing utility for deterministic reproducibility.

Supports deterministic SHA-256 hashing of:
- Authoritative MealPlan domain objects (including plan_version as authoritative state).
- Purely derived GroceryBasket projection objects (strictly content-based, excluding basket_version metadata).
- Arbitrary JSON-serializable experiment state snapshots.

Invariants:
- Deterministic key ordering at all hierarchy levels.
- Exact Decimal representation (no float drift or scientific notation).
- Compact JSON separators (',', ':') with UTF-8 encoding.
- Excludes transient memory addresses, runtime timestamps, and non-deterministic objects.
- Semantic separation:
  * MealPlan hash changes whenever authoritative plan state or version changes.
  * GroceryBasket hash changes only when actual projected ingredient contents change.
"""

from __future__ import annotations

import hashlib
import json
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union

from shopconnect_env.domain.models import GroceryBasket, GroceryItem, Meal, MealPlan


def canonicalize_meal_plan(plan: MealPlan) -> Dict[str, Any]:
    """Extract a canonical dictionary snapshot of an authoritative MealPlan.

    All schedule slot keys, preference tags, and allergies are deterministically sorted.
    Decimal values (such as weekly budget) are formatted as exact strings.
    """
    sorted_meals: Dict[str, Dict[str, Any]] = {}
    for slot_key in sorted(plan.meals.keys()):
        meal = plan.meals[slot_key]
        sorted_meals[slot_key] = {
            "day": str(meal.day),
            "meal_type": str(meal.meal_type),
            "recipe_id": str(meal.recipe_id),
            "servings": int(meal.servings),
            "slot_key": str(meal.slot_key),
        }

    return {
        "plan_id": str(plan.plan_id),
        "plan_version": int(plan.plan_version),
        "preferences": {
            "allergies": sorted(str(a) for a in plan.preferences.allergies),
            "diet_tags": sorted(str(t) for t in plan.preferences.diet_tags),
            "household_size": int(plan.preferences.household_size),
            "weekly_budget": str(plan.preferences.weekly_budget),
        },
        "meals": sorted_meals,
    }


def canonicalize_grocery_basket(basket: GroceryBasket) -> Dict[str, Any]:
    """Extract a canonical dictionary snapshot of derived GroceryBasket contents.

    Represents the actual projected ingredient requirements rather than the
    plan-version metadata attached to the basket.

    All item keys are deterministically sorted by ingredient_id.
    Decimal quantities are converted to exact string representations.

    `basket_version` is intentionally excluded from the content hash so that
    the hash reflects pure grocery contents (i.e. changing a meal schedule
    or incrementing plan_version without altering aggregated ingredient totals
    leaves the basket content hash unchanged). In contrast, MealPlan hashing
    strictly includes `plan_version` as part of the authoritative state hash.
    """
    sorted_items: Dict[str, Dict[str, Any]] = {}
    for ing_id in sorted(basket.items.keys()):
        item = basket.items[ing_id]
        sorted_items[ing_id] = {
            "ingredient_id": str(item.ingredient_id),
            "name": str(item.name),
            "category": str(item.category),
            "quantity": str(item.quantity),
            "unit": str(item.unit),
        }

    return {
        "items": sorted_items,
    }


def _canonicalize_value(val: Any) -> Any:
    """Recursively normalize data into deterministic JSON-serializable primitives."""
    if isinstance(val, Decimal):
        return str(val)
    if isinstance(val, MealPlan):
        return canonicalize_meal_plan(val)
    if isinstance(val, GroceryBasket):
        return canonicalize_grocery_basket(val)
    if isinstance(val, dict):
        return {
            str(k): _canonicalize_value(v)
            for k, v in sorted(val.items(), key=lambda item: str(item[0]))
        }
    if isinstance(val, (set, frozenset)):
        return sorted([_canonicalize_value(x) for x in val], key=lambda x: str(x))
    if isinstance(val, (list, tuple)):
        return [_canonicalize_value(x) for x in val]
    return val


def canonical_json_bytes(data: Any) -> bytes:
    """Serialize data into canonical UTF-8 bytes with sorted keys and compact separators."""
    canonical_data = _canonicalize_value(data)
    return json.dumps(
        canonical_data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def hash_canonical_json(data: Any) -> str:
    """Compute a deterministic SHA-256 hex digest for arbitrary JSON-serializable state."""
    return hashlib.sha256(canonical_json_bytes(data)).hexdigest()


def hash_meal_plan(plan: Optional[MealPlan]) -> Optional[str]:
    """Compute a deterministic SHA-256 hash of an authoritative MealPlan.

    Returns None if plan is None.
    """
    if plan is None:
        return None
    return hash_canonical_json(canonicalize_meal_plan(plan))


def hash_grocery_basket(basket: Optional[GroceryBasket]) -> Optional[str]:
    """Compute a deterministic SHA-256 hash of derived GroceryBasket contents.

    Hashes the canonical ingredient requirements and quantities. Excludes
    `basket_version` metadata so identical ingredient requirements across
    different plan versions produce identical basket content hashes.

    Returns None if basket is None.
    """
    if basket is None:
        return None
    return hash_canonical_json(canonicalize_grocery_basket(basket))

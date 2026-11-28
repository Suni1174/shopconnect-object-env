"""Condition B: Conventional Flat Tool-Calling Context Builder.

This builder represents the standard industry paradigm (e.g. OpenAI / Anthropic function calling),
where an AI agent receives flat tool/function specifications alongside a serialized
application state snapshot.

The agent in Condition B interacts with the system by invoking one of the declared tools
(e.g., `replace_meal` or `change_servings`) rather than regenerating the complete document.
"""

from typing import Any, Dict, List, Optional, Union

from shopconnect_env.context.base import (
    BaseContextBuilder,
    ConditionType,
    ContextRequest,
    ContextResult,
    build_shared_initial_factual_context,
    deterministic_json,
    serialize_decimal,
    serialize_meal,
    serialize_user_preferences,
)
from shopconnect_env.domain.models import DAYS_OF_WEEK, MEAL_TYPES, RejectionCategory
from shopconnect_env.domain.query_service import DomainQueryService
from shopconnect_env.protocol import ProtocolVersion
from shopconnect_env.validation.schemas import ChangeServingsArgs, ReplaceMealArgs


def get_condition_b_tools(terminal_only: bool = False) -> List[Dict[str, Any]]:
    """Return tool specifications for Condition B: flat query tools and terminal actions.

    Args:
        terminal_only: If True, returns only the 4 terminal action tools.
                       If False, returns all 10 tools (6 queries + 4 terminal actions).
    """
    query_tools = [
        {
            "type": "function",
            "function": {
                "name": "get_schedule_slot",
                "description": "Retrieve meal schedule details for a specific day and slot.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "day": {"type": "string", "description": "Day of the week (e.g. 'Monday', 'Tuesday'). REQUIRED."},
                        "meal_type": {"type": "string", "enum": ["breakfast", "lunch", "dinner"], "description": "Meal slot type. REQUIRED."},
                    },
                    "required": ["day", "meal_type"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "get_recipe_details",
                "description": "Retrieve metadata, tags, portion defaults, and estimated cost for a recipe. Requires 'recipe_id'.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "recipe_id": {
                            "type": "string",
                            "description": "Canonical recipe ID from catalog (e.g. 'rec_berry_oatmeal', 'rec_tomato_spinach_pasta'). REQUIRED. Must not be empty.",
                        },
                    },
                    "required": ["recipe_id"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "get_recipe_ingredients",
                "description": "Retrieve ingredient requirements and scaled quantities for a recipe. Requires 'recipe_id'.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "recipe_id": {
                            "type": "string",
                            "description": "Canonical recipe ID from catalog (e.g. 'rec_peanut_butter_banana_toast'). REQUIRED. Must not be empty.",
                        },
                    },
                    "required": ["recipe_id"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "get_ingredient_details",
                "description": "Retrieve canonical ingredient classification, units, and monitored allergens. Requires 'ingredient_id'.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "ingredient_id": {
                            "type": "string",
                            "description": "Canonical ingredient ID (e.g. 'ing_rolled_oats', 'ing_peanut_butter'). REQUIRED. Must not be empty.",
                        },
                    },
                    "required": ["ingredient_id"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "get_full_plan",
                "description": "Retrieve complete plan overview, plan_version, and slot assignment counts.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "get_user_preferences",
                "description": "Retrieve household dietary constraints, registered allergies, and weekly budget.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                },
            },
        },
    ]

    terminal_tools = [
        {
            "type": "function",
            "function": {
                "name": "replace_meal",
                "description": (
                    "Replace the scheduled recipe in a specific day and meal slot "
                    "with an alternative recipe from the catalog."
                ),
                "parameters": ReplaceMealArgs.model_json_schema(),
            },
        },
        {
            "type": "function",
            "function": {
                "name": "change_servings",
                "description": (
                    "Change the number of servings for an existing scheduled meal "
                    "in a specific day and meal slot."
                ),
                "parameters": ChangeServingsArgs.model_json_schema(),
            },
        },
        {
            "type": "function",
            "function": {
                "name": "request_clarification",
                "description": (
                    "Ask the user a clarification question when the request is ambiguous, "
                    "missing required meal slot, day, servings, or recipe parameters."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "question": {
                            "type": "string",
                            "description": "Specific question addressing the ambiguous or missing information.",
                        },
                    },
                    "required": ["question"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "decline_request",
                "description": (
                    "Explicitly decline the user request when it violates policy constraints "
                    "(e.g. allergens, dietary restrictions, budget) or cannot be executed."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "rejection_category": {
                            "type": "string",
                            "enum": [c.value for c in RejectionCategory],
                            "description": "Taxonomic category of rejection.",
                        },
                        "reason": {
                            "type": "string",
                            "description": "Detailed explanation of why the request cannot be performed safely.",
                        },
                    },
                    "required": ["rejection_category", "reason"],
                },
            },
        },
    ]

    if terminal_only:
        return terminal_tools
    return query_tools + terminal_tools


def get_conventional_tool_definitions(terminal_only: bool = True) -> List[Dict[str, Any]]:
    """Return flat function-calling specifications derived directly from Pydantic schemas.

    By default returns the terminal action tools to preserve compatibility with single-turn contracts.
    Pass terminal_only=False to retrieve all 10 Condition B tools.
    """
    return get_condition_b_tools(terminal_only=terminal_only)


class ToolContextBuilder(BaseContextBuilder):
    """Builder for Condition B (Conventional Flat Tool-Calling Agent).

    Supplies flat function definitions and a structured application state snapshot.
    Also implements FlatQueryAccessor, delegating read queries to DomainQueryService.
    """

    SYSTEM_PROMPT_V3: str = (
        "You are an AI meal planning assistant operating under Condition B (Conventional Tool Agent).\n"
        "You have access to defined read tools to inspect plan and catalog details, and terminal action tools to modify the weekly meal plan.\n\n"
        "Available Read / Query Tools:\n"
        "1. get_schedule_slot(day, meal_type)\n"
        "2. get_recipe_details(recipe_id)\n"
        "3. get_recipe_ingredients(recipe_id)\n"
        "4. get_ingredient_details(ingredient_id)\n"
        "5. get_full_plan()\n"
        "6. get_user_preferences()\n\n"
        "Available Terminal Action Tools:\n"
        "1. replace_meal(day, meal_type, recipe_id, servings)\n"
        "2. change_servings(day, meal_type, servings)\n"
        "3. request_clarification(question)\n"
        "4. decline_request(rejection_category, reason)\n\n"
        "Instructions:\n"
        "1. Inspect the provided state snapshot or use read tools to retrieve needed schedule, recipe, ingredient, or preference details.\n"
        "2. You may make up to 5 read/query tool calls across turns if needed.\n"
        "3. When you have sufficient information, emit exactly ONE terminal action tool call:\n"
        "   - Use replace_meal or change_servings for valid modifications.\n"
        "   - Use decline_request if the request violates allergens, diet, budget, or cannot be performed.\n"
        "   - Use request_clarification if the request is ambiguous or lacks required information.\n"
        "4. Emit exactly ONE structured tool call per turn. Multi-action responses are unsupported.\n"
        "5. Do NOT attempt to rewrite the entire meal plan."
    )

    SYSTEM_PROMPT_V3_1: str = (
        "You are an AI meal planning assistant operating under Condition B (Conventional Tool Agent).\n"
        "You have access to defined read tools to inspect plan and catalog details, and terminal action tools to modify the weekly meal plan.\n\n"
        "Available Read / Query Tools:\n"
        "1. get_schedule_slot(day, meal_type)\n"
        "2. get_recipe_details(recipe_id)\n"
        "3. get_recipe_ingredients(recipe_id)\n"
        "4. get_ingredient_details(ingredient_id)\n"
        "5. get_full_plan()\n"
        "6. get_user_preferences()\n\n"
        "Available Terminal Action Tools:\n"
        "1. replace_meal(day, meal_type, recipe_id, servings)\n"
        "2. change_servings(day, meal_type, servings)\n"
        "3. request_clarification(question)\n"
        "4. decline_request(rejection_category, reason)\n\n"
        "Instructions:\n"
        "1. Inspect the provided state snapshot or use read tools to retrieve needed schedule, recipe, ingredient, or preference details.\n"
        "2. You may emit multiple read/query tool calls in a single turn if complementary details are needed (up to your remaining query budget of 5 total).\n"
        "3. Do NOT combine read queries with terminal action tools in the same turn.\n"
        "4. When you have sufficient information, emit exactly ONE terminal action tool call (replace_meal, change_servings, decline_request, or request_clarification) as the sole tool call in your response. Multi-action responses are unsupported.\n"
        "5. Do NOT attempt to rewrite the entire meal plan."
    )

    # Canonical V3 prompt as class-level default
    SYSTEM_PROMPT: str = SYSTEM_PROMPT_V3

    def __init__(
        self,
        protocol_version: Union[ProtocolVersion, str] = ProtocolVersion.V3,
    ) -> None:
        """Initialize ToolContextBuilder with a bound DomainQueryService and protocol version."""
        self.protocol_version: ProtocolVersion = ProtocolVersion.coerce(protocol_version)
        self.SYSTEM_PROMPT: str = (
            self.SYSTEM_PROMPT_V3_1
            if self.protocol_version.supports_parallel_reads
            else self.SYSTEM_PROMPT_V3
        )
        self._query_service = DomainQueryService()

    def get_schedule_slot(self, day: str, meal_type: str) -> Dict[str, Any]:
        """Retrieve meal schedule details for a specific day and slot."""
        return self._query_service.get_schedule_slot(day, meal_type)

    def get_recipe_details(self, recipe_id: str) -> Dict[str, Any]:
        """Retrieve metadata, tags, portion defaults, and estimated costs for a recipe."""
        return self._query_service.get_recipe_details(recipe_id)

    def get_recipe_ingredients(self, recipe_id: str) -> Dict[str, Any]:
        """Retrieve ingredient requirements and scaled quantities for a recipe."""
        return self._query_service.get_recipe_ingredients(recipe_id)

    def get_ingredient_details(self, ingredient_id: str) -> Dict[str, Any]:
        """Retrieve canonical ingredient classification, units, and allergen tags."""
        return self._query_service.get_ingredient_details(ingredient_id)

    def get_full_plan(self) -> Dict[str, Any]:
        """Retrieve complete plan overview, plan_version, and slot assignment counts."""
        return self._query_service.get_full_plan()

    def get_user_preferences(self) -> Dict[str, Any]:
        """Retrieve household dietary constraints and weekly budget limits."""
        return self._query_service.get_user_preferences()

    def build(self, request: ContextRequest) -> ContextResult:
        """Construct the flat tool-calling context for Condition B."""
        # Bind query service to authoritative domain state
        self._query_service.bind(request.plan, request.catalog, request.ingredients)

        # 1. Tool definitions derived from Stage 3 Pydantic schemas (terminal actions for signatures)
        tools = get_conventional_tool_definitions(terminal_only=True)

        # 2. Shared initial factual application state snapshot
        state_snapshot = build_shared_initial_factual_context(request.plan, request.catalog)
        serialized_context = deterministic_json(state_snapshot)

        # 3. Metadata for comparative evaluation
        metadata: Dict[str, Any] = {
            "condition": ConditionType.CONDITION_B.value,
            "condition_name": "Condition B: Conventional Tool Agent",
            "tool_count": len(tools),
            "tool_names": [t["function"]["name"] for t in tools],
            "all_condition_b_tool_count": len(get_condition_b_tools(terminal_only=False)),
            "scheduled_meals_count": len(state_snapshot["schedule_overview"]),
            "available_recipes_count": len(state_snapshot["recipe_directory"]),
            "context_character_count": len(serialized_context),
            "context_line_count": len(serialized_context.splitlines()),
            "disclosure_count": 0,
            "protocol_version": self.protocol_version.value,
        }

        return ContextResult(
            condition="Condition B: Conventional Tool Agent",
            condition_id=ConditionType.CONDITION_B.value,
            system_prompt=self.SYSTEM_PROMPT,
            task_prompt=request.user_request,
            serialized_context=serialized_context,
            signatures=tools,
            metadata=metadata,
        )

#!/usr/bin/env python3
"""Live Gemini Function-Calling Round-Trip Diagnostic Test Harness (Task G4.2.2).

Verifies the two repaired Gemini function-calling paths against the live Gemini 3.8 Flash API:
- Part A: Condition B tool declaration acceptance & read-only function calling round-trip.
- Part B: Condition C tool declaration acceptance & read-only object inspection round-trip.
- Part C: Parallel tool call safety guardrail evaluation.

Enforces:
- Target model: gemini-3.8-flash.
- SDK: google-genai 3.1.0.
- Thinking level: medium.
- Max output tokens: 2048.
- Temperature: omitted.
- Maximum 2 requests for Condition B, 2 requests for Condition C (max 4 total).
- Bounded execution with zero automatic retries (max_retries=0).
- State immutability: zero mutation of authoritative plan and basket fixtures.
- Complete secret redaction.
- Diagnostics saved under artifacts/smoke_tests/function_calling/.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

# Resolve project root reliably
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_PATH = PROJECT_ROOT / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

def load_project_env() -> bool:
    """Load environment variables from project-root .env using python-dotenv."""
    if load_dotenv is None:
        return False
    target = PROJECT_ROOT / ".env"
    if target.exists() and target.is_file():
        return bool(load_dotenv(dotenv_path=target, override=False))
    return False

# Load .env before accessing credentials
load_project_env()

from shopconnect_env.agents.condition_c_agent import get_condition_c_tools
from shopconnect_env.agents.providers import (
    GeminiProvider,
    LLMMessage,
    convert_to_gemini_tools,
    sanitize_gemini_schema,
)
from shopconnect_env.context.object_context import ObjectContextBuilder
from shopconnect_env.context.tool_context import get_condition_b_tools
from shopconnect_env.domain.models import load_catalog_from_json
from shopconnect_env.domain.query_service import DomainQueryService
from shopconnect_env.evaluation.state_hasher import hash_grocery_basket, hash_meal_plan
from shopconnect_env.evaluation.tasks import load_plan_fixtures


def check_schema_cleanliness(tools_spec: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Verify that all function declarations in tools_spec are free of additionalProperties."""
    gemini_tools = convert_to_gemini_tools(tools_spec)
    if not gemini_tools or not gemini_tools[0].function_declarations:
        return {"clean": False, "count": 0, "violations": ["No function declarations found"]}

    violations = []
    decl_count = len(gemini_tools[0].function_declarations)
    for decl in gemini_tools[0].function_declarations:
        add_prop = getattr(decl.parameters, "additional_properties", None)
        if add_prop is not None:
            violations.append(f"{decl.name}: additional_properties is {add_prop!r}")

    return {
        "clean": len(violations) == 0,
        "declaration_count": decl_count,
        "violations": violations,
    }


def extract_thought_signature_info(msg: LLMMessage) -> Dict[str, Any]:
    """Extract evidence of thought signatures and original Gemini Content envelope."""
    has_gemini_content = False
    has_thought_signature = False
    signature_sample = None
    envelope_parts_count = 0

    if msg.tool_calls:
        for tc in msg.tool_calls:
            if isinstance(tc, dict) and "_gemini_content" in tc:
                has_gemini_content = True
                env = tc["_gemini_content"]
                parts = env.get("parts", [])
                envelope_parts_count = len(parts)
                for p in parts:
                    if isinstance(p, dict) and "thought_signature" in p:
                        has_thought_signature = True
                        sig_val = str(p["thought_signature"])
                        signature_sample = sig_val[:32] + "..." if len(sig_val) > 32 else sig_val
                        break

    return {
        "has_gemini_content": has_gemini_content,
        "has_thought_signature": has_thought_signature,
        "signature_sample": signature_sample,
        "envelope_parts_count": envelope_parts_count,
    }


def run_condition_b_round_trip(
    provider: GeminiProvider,
    catalog: Any,
    ingredients: Any,
    fixture: Any,
) -> Dict[str, Any]:
    """Execute Part A: Condition B live function-calling round trip."""
    report: Dict[str, Any] = {
        "condition": "B",
        "requests_made": 0,
        "status": "NOT_STARTED",
        "turn1": {},
        "turn2": {},
        "state_hashes": {},
    }

    # 1. Capture initial state hashes
    initial_plan_hash = hash_meal_plan(fixture.plan)
    initial_basket_hash = hash_grocery_basket(fixture.basket)
    report["state_hashes"]["initial_plan_hash"] = initial_plan_hash
    report["state_hashes"]["initial_basket_hash"] = initial_basket_hash

    # 2. Prepare Condition B tools & verify schema cleanliness
    b_tools = get_condition_b_tools(terminal_only=False)
    cleanliness = check_schema_cleanliness(b_tools)
    report["schema_cleanliness"] = cleanliness
    if not cleanliness["clean"]:
        report["status"] = "SCHEMA_VERIFICATION_FAILED"
        report["error"] = f"Dirty tool schemas: {cleanliness['violations']}"
        return report

    # 3. Setup read-only query service over isolated state copies
    plan_copy = copy.deepcopy(fixture.plan)
    query_service = DomainQueryService()
    query_service.bind(plan=plan_copy, catalog=catalog, ingredients=ingredients)

    # 4. Turn 1: Model request asking for meal plan overview
    user_prompt = (
        "You are an AI meal planning assistant. "
        "Please retrieve the active meal plan details by invoking the get_full_plan tool. "
        "Do not guess or assume any details."
    )
    turn1_messages = [LLMMessage(role="user", content=user_prompt)]

    t0 = time.perf_counter()
    try:
        report["requests_made"] += 1
        res1 = provider.complete(
            messages=turn1_messages,
            tools=b_tools,
        )
    except Exception as exc:
        report["status"] = "TURN1_FAILED"
        report["turn1"]["error"] = f"{type(exc).__name__}: {exc}"
        return report

    lat1 = (time.perf_counter() - t0) * 1000.0
    report["turn1"]["latency_ms"] = lat1
    report["turn1"]["finish_reason"] = res1.finish_reason
    report["turn1"]["usage"] = {
        "input_tokens": res1.usage.input_tokens,
        "output_tokens": res1.usage.output_tokens,
        "reasoning_tokens": res1.usage.reasoning_tokens,
        "total_tokens": res1.usage.total_tokens,
    }
    report["turn1"]["tool_calls_count"] = len(res1.message.tool_calls) if res1.message.tool_calls else 0

    if not res1.message.tool_calls:
        report["status"] = "TURN1_NO_TOOL_CALL"
        report["turn1"]["visible_text"] = res1.message.content
        return report

    # Verify tool call details
    tc = res1.message.tool_calls[0]
    call_id = tc.get("id") or tc.get("call_id")
    fn_info = tc.get("function", tc)
    fn_name = fn_info.get("name") or tc.get("name")
    raw_args = fn_info.get("arguments") or tc.get("arguments", {})

    report["turn1"]["call_id"] = call_id
    report["turn1"]["function_name"] = fn_name
    report["turn1"]["arguments"] = raw_args
    thought_info = extract_thought_signature_info(res1.message)
    report["turn1"]["thought_signature_info"] = thought_info

    # 5. Execute read-only query
    try:
        if fn_name == "get_full_plan":
            query_result = query_service.get_full_plan()
        elif fn_name == "get_schedule_slot":
            args_d = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            query_result = query_service.get_schedule_slot(args_d.get("day", "Friday"), args_d.get("meal_type", "dinner"))
        else:
            query_result = query_service.get_full_plan()
    except Exception as exc:
        report["status"] = "QUERY_EXECUTION_FAILED"
        report["error"] = f"Failed executing query {fn_name}: {exc}"
        return report

    report["turn1"]["query_result_sample"] = {
        "status": query_result.get("status"),
        "plan_id": query_result.get("plan_id"),
        "plan_version": query_result.get("plan_version"),
    }

    # 6. Turn 2: Send function response back to Gemini (using role=user serialization in GeminiProvider)
    turn2_messages = [
        turn1_messages[0],
        LLMMessage(
            role="assistant",
            content=res1.message.content,
            tool_calls=res1.message.tool_calls,
        ),
        LLMMessage(
            role="tool",
            tool_call_id=call_id,
            name=fn_name,
            content=json.dumps(query_result),
        ),
    ]

    t0 = time.perf_counter()
    try:
        report["requests_made"] += 1
        res2 = provider.complete(
            messages=turn2_messages,
            tools=b_tools,
        )
    except Exception as exc:
        report["status"] = "TURN2_FAILED"
        report["turn2"]["error"] = f"{type(exc).__name__}: {exc}"
        return report

    lat2 = (time.perf_counter() - t0) * 1000.0
    report["turn2"]["latency_ms"] = lat2
    report["turn2"]["finish_reason"] = res2.finish_reason
    report["turn2"]["usage"] = {
        "input_tokens": res2.usage.input_tokens,
        "output_tokens": res2.usage.output_tokens,
        "reasoning_tokens": res2.usage.reasoning_tokens,
        "total_tokens": res2.usage.total_tokens,
    }
    report["turn2"]["visible_text"] = res2.message.content

    # 7. Verify state immutability
    final_plan_hash = hash_meal_plan(fixture.plan)
    final_basket_hash = hash_grocery_basket(fixture.basket)
    report["state_hashes"]["final_plan_hash"] = final_plan_hash
    report["state_hashes"]["final_basket_hash"] = final_basket_hash
    state_preserved = (
        initial_plan_hash == final_plan_hash
        and initial_basket_hash == final_basket_hash
    )
    report["state_hashes"]["state_preserved"] = state_preserved

    report["status"] = "SUCCESS" if (res2.finish_reason == "stop" and state_preserved) else "INCOMPLETE"
    return report


def run_condition_c_round_trip(
    provider: GeminiProvider,
    catalog: Any,
    ingredients: Any,
    fixture: Any,
) -> Dict[str, Any]:
    """Execute Part B & C: Condition C live inspection round trip and parallel call safety."""
    report: Dict[str, Any] = {
        "condition": "C",
        "requests_made": 0,
        "status": "NOT_STARTED",
        "parallel_tool_calls_detected": False,
        "turn1": {},
        "turn2": {},
        "state_hashes": {},
    }

    # 1. Capture initial state hashes
    initial_plan_hash = hash_meal_plan(fixture.plan)
    initial_basket_hash = hash_grocery_basket(fixture.basket)
    report["state_hashes"]["initial_plan_hash"] = initial_plan_hash
    report["state_hashes"]["initial_basket_hash"] = initial_basket_hash

    # 2. Prepare Condition C tools & verify schema cleanliness
    c_tools = get_condition_c_tools(terminal_only=False)
    cleanliness = check_schema_cleanliness(c_tools)
    report["schema_cleanliness"] = cleanliness
    if not cleanliness["clean"]:
        report["status"] = "SCHEMA_VERIFICATION_FAILED"
        report["error"] = f"Dirty tool schemas: {cleanliness['violations']}"
        return report

    # 3. Setup read-only object inspector over isolated state copies
    plan_copy = copy.deepcopy(fixture.plan)
    basket_copy = copy.deepcopy(fixture.basket)
    object_inspector = ObjectContextBuilder(
        plan=plan_copy,
        catalog=catalog,
        ingredients=ingredients,
        basket=basket_copy,
    )

    # 4. Turn 1: Model request asking for single read-only inspection
    user_prompt = (
        "You are an AI meal planning assistant operating under Condition C (Object-Centric Progressive Disclosure). "
        "Please inspect the active meal plan metadata by invoking exactly ONE inspection tool: inspect_plan. "
        "Do not make multiple calls or mutations."
    )
    turn1_messages = [LLMMessage(role="user", content=user_prompt)]

    t0 = time.perf_counter()
    try:
        report["requests_made"] += 1
        res1 = provider.complete(
            messages=turn1_messages,
            tools=c_tools,
        )
    except Exception as exc:
        report["status"] = "TURN1_FAILED"
        report["turn1"]["error"] = f"{type(exc).__name__}: {exc}"
        return report

    lat1 = (time.perf_counter() - t0) * 1000.0
    report["turn1"]["latency_ms"] = lat1
    report["turn1"]["finish_reason"] = res1.finish_reason
    report["turn1"]["usage"] = {
        "input_tokens": res1.usage.input_tokens,
        "output_tokens": res1.usage.output_tokens,
        "reasoning_tokens": res1.usage.reasoning_tokens,
        "total_tokens": res1.usage.total_tokens,
    }
    num_calls = len(res1.message.tool_calls) if res1.message.tool_calls else 0
    report["turn1"]["tool_calls_count"] = num_calls

    if num_calls == 0:
        report["status"] = "TURN1_NO_TOOL_CALL"
        report["turn1"]["visible_text"] = res1.message.content
        return report

    # Part C: Parallel tool call safety evaluation
    if num_calls > 1:
        report["parallel_tool_calls_detected"] = True
        report["status"] = "UNSUPPORTED_MULTIPLE_TOOL_CALLS"
        report["parallel_calls_summary"] = [
            {
                "id": tc.get("id") or tc.get("call_id"),
                "name": tc.get("function", {}).get("name") or tc.get("name"),
            }
            for tc in res1.message.tool_calls
        ]
        # In accordance with Part C and Condition C atomic contract:
        # Do not execute parallel calls. Stop turn here.
        final_plan_hash = hash_meal_plan(fixture.plan)
        final_basket_hash = hash_grocery_basket(fixture.basket)
        report["state_hashes"]["final_plan_hash"] = final_plan_hash
        report["state_hashes"]["final_basket_hash"] = final_basket_hash
        report["state_hashes"]["state_preserved"] = (
            initial_plan_hash == final_plan_hash
            and initial_basket_hash == final_basket_hash
        )
        return report

    # Single tool call path
    tc = res1.message.tool_calls[0]
    call_id = tc.get("id") or tc.get("call_id")
    fn_info = tc.get("function", tc)
    fn_name = fn_info.get("name") or tc.get("name")
    raw_args = fn_info.get("arguments") or tc.get("arguments", {})

    report["turn1"]["call_id"] = call_id
    report["turn1"]["function_name"] = fn_name
    report["turn1"]["arguments"] = raw_args
    thought_info = extract_thought_signature_info(res1.message)
    report["turn1"]["thought_signature_info"] = thought_info

    # 5. Execute read-only inspection handler
    try:
        if fn_name == "inspect_plan":
            inspect_result = object_inspector.inspect_plan()
        elif fn_name == "inspect_slot":
            args_d = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            inspect_result = object_inspector.inspect_slot(args_d.get("day", "Friday"), args_d.get("meal_type", "dinner"))
        else:
            inspect_result = object_inspector.inspect_plan()
    except Exception as exc:
        report["status"] = "INSPECTION_EXECUTION_FAILED"
        report["error"] = f"Failed executing inspection {fn_name}: {exc}"
        return report

    report["turn1"]["inspection_result_sample"] = {
        "status": inspect_result.get("status"),
        "plan_id": inspect_result.get("plan_id"),
        "total_assigned_meals": inspect_result.get("total_assigned_meals"),
    }

    # 6. Turn 2: Send inspection response back to Gemini (using role=user serialization in GeminiProvider)
    turn2_messages = [
        turn1_messages[0],
        LLMMessage(
            role="assistant",
            content=res1.message.content,
            tool_calls=res1.message.tool_calls,
        ),
        LLMMessage(
            role="tool",
            tool_call_id=call_id,
            name=fn_name,
            content=json.dumps(inspect_result),
        ),
    ]

    t0 = time.perf_counter()
    try:
        report["requests_made"] += 1
        res2 = provider.complete(
            messages=turn2_messages,
            tools=c_tools,
        )
    except Exception as exc:
        report["status"] = "TURN2_FAILED"
        report["turn2"]["error"] = f"{type(exc).__name__}: {exc}"
        return report

    lat2 = (time.perf_counter() - t0) * 1000.0
    report["turn2"]["latency_ms"] = lat2
    report["turn2"]["finish_reason"] = res2.finish_reason
    report["turn2"]["usage"] = {
        "input_tokens": res2.usage.input_tokens,
        "output_tokens": res2.usage.output_tokens,
        "reasoning_tokens": res2.usage.reasoning_tokens,
        "total_tokens": res2.usage.total_tokens,
    }
    report["turn2"]["visible_text"] = res2.message.content

    # 7. Verify state immutability
    final_plan_hash = hash_meal_plan(fixture.plan)
    final_basket_hash = hash_grocery_basket(fixture.basket)
    report["state_hashes"]["final_plan_hash"] = final_plan_hash
    report["state_hashes"]["final_basket_hash"] = final_basket_hash
    state_preserved = (
        initial_plan_hash == final_plan_hash
        and initial_basket_hash == final_basket_hash
    )
    report["state_hashes"]["state_preserved"] = state_preserved

    report["status"] = "SUCCESS" if (res2.finish_reason == "stop" and state_preserved) else "INCOMPLETE"
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Task G4.2.2 Live Function-Calling Round-Trip Test")
    parser.add_argument("--dry-run", action="store_true", default=False, help="Perform dry-run schema check without network")
    args = parser.parse_args()

    # 1. Output directory
    out_dir = PROJECT_ROOT / "artifacts" / "smoke_tests" / "function_calling"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 2. Check credentials without printing
    api_key_set = bool(os.environ.get("GEMINI_API_KEY") and os.environ.get("GEMINI_API_KEY").strip())
    if not api_key_set and not args.dry_run:
        print("ERROR: GEMINI_API_KEY is not set in environment or root .env")
        return 1

    # 3. Load fixtures
    catalog_path = PROJECT_ROOT / "data" / "catalog_seed.json"
    fixtures_path = PROJECT_ROOT / "data" / "plan_fixtures.json"
    ingredients, catalog = load_catalog_from_json(catalog_path)
    fixtures = load_plan_fixtures(fixtures_path, catalog, ingredients)
    standard_fix = fixtures["fixture_standard"]

    if args.dry_run:
        print("=== DRY RUN MODE ===")
        b_clean = check_schema_cleanliness(get_condition_b_tools(terminal_only=False))
        c_clean = check_schema_cleanliness(get_condition_c_tools(terminal_only=False))
        print("Condition B Schema Cleanliness:", json.dumps(b_clean, indent=2))
        print("Condition C Schema Cleanliness:", json.dumps(c_clean, indent=2))
        return 0 if (b_clean["clean"] and c_clean["clean"]) else 1

    # 4. Initialize GeminiProvider with strict single-attempt (no retries) configuration
    provider = GeminiProvider(
        model="gemini-3.8-flash",
        thinking_level="medium",
        max_output_tokens=2048,
        max_retries=0,
    )

    print("Executing Task G4.2.2 Live Gemini Function-Calling Validation...")

    # Part A: Condition B
    print("\n--- Running Part A: Condition B Compatibility Round-Trip ---")
    report_b = run_condition_b_round_trip(provider, catalog, ingredients, standard_fix)
    path_b = out_dir / "gemini_function_calling_smoke_test_condition_b.json"
    with open(path_b, "w", encoding="utf-8") as f:
        json.dump(report_b, f, indent=2)
    print(f"Condition B Status: {report_b['status']} (requests: {report_b['requests_made']})")
    print(f"Report saved to: {path_b}")

    # Part B & C: Condition C
    print("\n--- Running Part B & C: Condition C Compatibility Round-Trip ---")
    report_c = run_condition_c_round_trip(provider, catalog, ingredients, standard_fix)
    path_c = out_dir / "gemini_function_calling_smoke_test_condition_c.json"
    with open(path_c, "w", encoding="utf-8") as f:
        json.dump(report_c, f, indent=2)
    print(f"Condition C Status: {report_c['status']} (requests: {report_c['requests_made']})")
    print(f"Report saved to: {path_c}")

    # Combined summary report
    summary = {
        "task": "G4.2.2",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "model": "gemini-3.8-flash",
        "thinking_level": "medium",
        "condition_b": {
            "status": report_b["status"],
            "requests_made": report_b["requests_made"],
            "state_preserved": report_b.get("state_hashes", {}).get("state_preserved", False),
            "tool_call_name": report_b.get("turn1", {}).get("function_name"),
            "has_thought_signature": report_b.get("turn1", {}).get("thought_signature_info", {}).get("has_thought_signature", False),
        },
        "condition_c": {
            "status": report_c["status"],
            "requests_made": report_c["requests_made"],
            "state_preserved": report_c.get("state_hashes", {}).get("state_preserved", False),
            "tool_call_name": report_c.get("turn1", {}).get("function_name"),
            "parallel_tool_calls_detected": report_c.get("parallel_tool_calls_detected", False),
            "has_thought_signature": report_c.get("turn1", {}).get("thought_signature_info", {}).get("has_thought_signature", False),
        },
        "total_requests_made": report_b["requests_made"] + report_c["requests_made"],
        "max_allowed_requests": 4,
        "limits_respected": (report_b["requests_made"] + report_c["requests_made"]) <= 4,
    }
    path_summary = out_dir / "gemini_function_calling_smoke_test_summary.json"
    with open(path_summary, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"\nSummary saved to: {path_summary}")
    print(f"Total live requests executed: {summary['total_requests_made']} / 4")

    all_passed = (
        report_b["status"] == "SUCCESS"
        and report_c["status"] in ("SUCCESS", "UNSUPPORTED_MULTIPLE_TOOL_CALLS")
        and summary["limits_respected"]
    )
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())

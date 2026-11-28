import sys
sys.path.insert(0, "src")
import json
from shopconnect_env.agents.condition_b_agent import get_condition_b_tools
from shopconnect_env.agents.condition_c_agent import get_condition_c_tools

b_tools = get_condition_b_tools(terminal_only=False)
c_tools = get_condition_c_tools(terminal_only=False)

def summarize_tools(tools):
    out = []
    for t in tools:
        fn = t.get("function", {})
        name = fn.get("name")
        desc = fn.get("description", "")
        params = list(fn.get("parameters", {}).get("properties", {}).keys())
        out.append({"name": name, "description": desc[:80], "params": params})
    return out

print("=== CONDITION B TOOLS ===")
print(json.dumps(summarize_tools(b_tools), indent=2))

print("\n=== CONDITION C TOOLS ===")
print(json.dumps(summarize_tools(c_tools), indent=2))

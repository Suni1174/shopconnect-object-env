import sys
sys.path.insert(0, "src")
sys.path.insert(0, ".")
import json
from pathlib import Path

from scripts.telemetry_classification import (
    CONDITION_C_TERMINAL_TOOLS,
    CONDITION_C_QUERY_TOOLS,
    CONDITION_C_MUTATION_TOOLS,
    CONDITION_C_REJECTION_TOOLS,
    CONDITION_C_CLARIFICATION_TOOLS,
    classify_tool,
)

with open("docs/g4_10_1_5_2_corrected_unified_v31_dataset.json", "r", encoding="utf-8") as f:
    ds = json.load(f)

c_trials = [t for t in ds["trials"] if t["condition"] == "C"]

terminal_tool_counts = {}
all_tool_counts = {}
trial_terminal_map = []

for t in c_trials:
    cass_path = Path(t["relative_path"])
    with open(cass_path, "r", encoding="utf-8") as cf:
        cass = json.load(cf)
    
    t_terminals = []
    for turn_idx, inter in enumerate(cass.get("interactions", [])):
        resp = inter.get("response") or {}
        msg = resp.get("message") or {}
        tcalls = msg.get("tool_calls") or []
        for tc in tcalls:
            fname = tc.get("function", {}).get("name")
            all_tool_counts[fname] = all_tool_counts.get(fname, 0) + 1
            cl = classify_tool(fname, "C")
            if cl.is_terminal:
                t_terminals.append(fname)
                terminal_tool_counts[fname] = terminal_tool_counts.get(fname, 0) + 1
    
    trial_terminal_map.append({
        "trial_id": t["trial_id"],
        "short_task_id": t["short_task_id"],
        "actual_outcome": t["actual_outcome"],
        "task_success": t["task_success"],
        "terminal_tools": t_terminals,
    })

print("\n--- All Tool Calls in Condition C (120 Trials) ---")
for fname, count in sorted(all_tool_counts.items(), key=lambda x: -x[1]):
    cl = classify_tool(fname, "C")
    print(f"  {fname:<30}: {count:>3} calls | is_query={cl.is_query} is_terminal={cl.is_terminal}")

print("\n--- Terminal Tool Calls in Condition C (120 Trials) ---")
for fname, count in sorted(terminal_tool_counts.items(), key=lambda x: -x[1]):
    cl = classify_tool(fname, "C")
    print(f"  {fname:<30}: {count:>3} calls | is_mut={cl.is_mutation} is_rej={cl.is_rejection} is_clar={cl.is_clarification}")

# Check trial-level terminal counts
trials_with_n_terminals = {}
for tm in trial_terminal_map:
    n = len(tm["terminal_tools"])
    trials_with_n_terminals[n] = trials_with_n_terminals.get(n, 0) + 1

print("\n--- Distribution of terminal actions per trial ---")
for n, c in sorted(trials_with_n_terminals.items()):
    print(f"  {n} terminal actions: {c} trials")

# Check trials by actual_outcome
print("\n--- Terminal Tools by actual_outcome ---")
by_outcome = {}
for tm in trial_terminal_map:
    outc = tm["actual_outcome"]
    if outc not in by_outcome:
        by_outcome[outc] = []
    by_outcome[outc].append(tm)

for outc, tms in by_outcome.items():
    tools = {}
    for tm in tms:
        for fn in tm["terminal_tools"]:
            tools[fn] = tools.get(fn, 0) + 1
    print(f"  Outcome {outc:<10} ({len(tms)} trials): terminal tools = {tools}")

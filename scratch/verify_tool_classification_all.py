import sys
from pathlib import Path
sys.path.insert(0, str(Path("src")))
sys.path.insert(0, str(Path(".")))

import scripts.telemetry_classification as tc

for t in sorted(tc.CONDITION_B_QUERY_TOOLS):
    res = tc.classify_tool(t, "B")
    assert res.is_query, f"Expected query for B tool {t}, got {res}"
    assert not res.is_terminal, f"Unexpected terminal for B tool {t}"

for t in sorted(tc.CONDITION_B_TERMINAL_TOOLS):
    res = tc.classify_tool(t, "B")
    assert res.is_terminal, f"Expected terminal for B tool {t}, got {res}"
    assert not res.is_query, f"Unexpected query for B tool {t}"

for t in sorted(tc.CONDITION_C_QUERY_TOOLS):
    res = tc.classify_tool(t, "C")
    assert res.is_query, f"Expected query for C tool {t}, got {res}"
    assert not res.is_terminal, f"Unexpected terminal for C tool {t}"

for t in sorted(tc.CONDITION_C_TERMINAL_TOOLS):
    res = tc.classify_tool(t, "C")
    assert res.is_terminal, f"Expected terminal for C tool {t}, got {res}"
    assert not res.is_query, f"Unexpected query for C tool {t}"

print("All Condition B and C capability tools verified 100% against classify_tool!")

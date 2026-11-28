import sys
sys.path.insert(0, "src")
import inspect
from shopconnect_env.agents.condition_b_agent import ConditionBAgent
from shopconnect_env.agents.condition_c_agent import ConditionCAgent

b_src = inspect.getsource(ConditionBAgent)
c_src = inspect.getsource(ConditionCAgent)

# Let's search for tools definition in both
print("--- Condition B tools definition ---")
for line in b_src.splitlines():
    if "tool" in line.lower() or "schema" in line.lower() or "reject" in line.lower() or "inspect" in line.lower():
        print(line[:100])

print("\n--- Condition C tools definition ---")
for line in c_src.splitlines():
    if "tool" in line.lower() or "schema" in line.lower() or "reject" in line.lower() or "inspect" in line.lower():
        print(line[:100])

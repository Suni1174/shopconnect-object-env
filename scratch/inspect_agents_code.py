import sys
sys.path.insert(0, "src")
import inspect
from shopconnect_env.agents.condition_b_agent import ConditionBAgent
from shopconnect_env.agents.condition_c_agent import ConditionCAgent

print("=== CONDITION B AGENT ===")
print("Init signature:", inspect.signature(ConditionBAgent.__init__))
# Let's inspect methods in ConditionBAgent
b_methods = [m for m in dir(ConditionBAgent) if not m.startswith("_")]
print("Condition B methods:", b_methods)

print("\n=== CONDITION C AGENT ===")
print("Init signature:", inspect.signature(ConditionCAgent.__init__))
c_methods = [m for m in dir(ConditionCAgent) if not m.startswith("_")]
print("Condition C methods:", c_methods)

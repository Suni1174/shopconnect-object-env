import inspect
from pathlib import Path

# Check condition B agent tools and implementation
with open("src/shopconnect_env/agents/condition_b_agent.py", "r", encoding="utf-8") as f:
    b_code = f.read()

print("--- Condition B Agent ---")
for line in b_code.splitlines()[:40]:
    print(" ", line)

# Check condition C agent tools and implementation
with open("src/shopconnect_env/agents/condition_c_agent.py", "r", encoding="utf-8") as f:
    c_code = f.read()

print("\n--- Condition C Agent ---")
for line in c_code.splitlines()[:40]:
    print(" ", line)

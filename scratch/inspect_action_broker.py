from pathlib import Path

# Search for ActionBroker definition
for p in Path("src/shopconnect_env").glob("**/*.py"):
    with open(p, "r", encoding="utf-8") as f:
        c = f.read()
    if "class ActionBroker" in c:
        print(f"ActionBroker found in {p}")
        lines = c.splitlines()
        for idx, l in enumerate(lines):
            if "class ActionBroker" in l:
                for j in range(idx, min(len(lines), idx + 50)):
                    print(lines[j])
                break

import json
from pathlib import Path

pilot_dir = Path("artifacts/cassettes/pilot")
for cond in ["A", "B", "C"]:
    f = pilot_dir / f"cassette_task_02_commit_scale_fri_dinner_servings_{cond}_s42_r0_att0.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    inter0 = d["interactions"][0]
    msgs = inter0["canonical_request"]["messages"]
    print(f"Condition {cond}:")
    print(f"  Message count: {len(msgs)}")
    for i, m in enumerate(msgs):
        print(f"    Msg {i} ({m['role']}): {len(m['content'])} chars")
    tools = inter0["canonical_request"].get("tools")
    print(f"  Tools: {len(tools) if tools else 0}")
    if inter0.get("response"):
        print(f"  Reported tokens: {inter0['response'].get('usage')}")
    if inter0.get("error"):
        print(f"  Reported error: {inter0['error'].get('message')[:150]}...")

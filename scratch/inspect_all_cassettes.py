import json
from pathlib import Path

cassette_dir = Path("artifacts/cassettes/gemini_3.8_flash")
cassettes = sorted(cassette_dir.glob("*.json"))

print(f"Found {len(cassettes)} cassettes in {cassette_dir}")
for cpath in cassettes:
    with open(cpath, "r", encoding="utf-8") as f:
        c = json.load(f)
    meta = c.get("metadata", {})
    cond = meta.get("condition_id")
    seed = meta.get("seed")
    att = meta.get("attempt_index")
    interactions = c.get("interactions", [])
    print(f"Seed {seed} | Cond {cond} | Att {att} | Interactions: {len(interactions)}")
    for idx, inter in enumerate(interactions):
        req = inter.get("canonical_request", {})
        res = inter.get("response", {})
        err = inter.get("error")
        msg = res.get("message", {}) if res else {}
        tc = msg.get("tool_calls", []) if msg else []
        tc_names = [call.get("function", {}).get("name") for call in tc] if tc else []
        print(f"   turn {idx}: tc={tc_names} err={'yes' if err else 'none'}")

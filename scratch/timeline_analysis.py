import json
from pathlib import Path
from datetime import datetime

pilot_dir = Path("artifacts/cassettes/pilot")
interactions = []
for f in sorted(pilot_dir.glob("cassette_*.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    cond = d["metadata"]["condition_id"]
    att = d["metadata"]["attempt_index"]
    for idx, inter in enumerate(d["interactions"]):
        interactions.append({
            "file": f.name,
            "cond": cond,
            "att": att,
            "inter_idx": idx,
            "timestamp": inter["timestamp_utc"],
            "latency_ms": inter["latency_ms"],
            "req": inter["canonical_request"],
            "resp": inter.get("response"),
            "err": inter.get("error"),
        })

interactions.sort(key=lambda x: x["timestamp"])

print(f"Total interactions: {len(interactions)}")
print("=" * 125)
print(f"{'#':2s} | {'Att':4s} | {'Cond':4s} | {'Timestamp UTC':32s} | {'Latency':8s} | {'InTok':5s} | {'OutTok':6s} | {'Status':6s} | {'Category':26s} | Summary")
print("=" * 125)

t0 = None
for i, item in enumerate(interactions):
    dt = datetime.fromisoformat(item["timestamp"])
    if t0 is None:
        t0 = dt
    rel_sec = (dt - t0).total_seconds()
    
    resp = item["resp"]
    err = item["err"]
    
    in_tok = "-"
    out_tok = "-"
    status = "-"
    category = "-"
    summary = ""
    
    if resp:
        u = resp.get("usage", {})
        in_tok = str(u.get("input_tokens", "-"))
        out_tok = str(u.get("output_tokens", "-"))
        status = "200"
        category = "Success"
        tc = resp.get("message", {}).get("tool_calls") or []
        tc_name = tc[0].get("name") if tc else "none"
        summary = f"Tool: {tc_name}"
    elif err:
        msg = err.get("message", "")
        if "413" in msg:
            status = "413"
            in_tok = "12169"
            category = "Payload / ITPM Cap"
            summary = "12,169 tokens > 7,000 ITPM Limit"
        elif "400" in msg:
            status = "400"
            category = "Tool Validation (Bad Req)"
            summary = "get_recipe_details missing recipe_id"
        elif "RateLimit" in err.get("error_type", ""):
            status = "429"
            category = "Rate Limit / Quota Exceeded"
            summary = msg
            
    print(f"{i+1:2d} | att{item['att']} |  {item['cond']}   | {item['timestamp']} (+{rel_sec:5.1f}s) | {item['latency_ms']:6.1f}ms | {in_tok:5s} | {out_tok:6s} | {status:6s} | {category:26s} | {summary}")

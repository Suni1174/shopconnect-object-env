import json

with open("docs/g4_7_1_normalized_token_dataset.json", "r", encoding="utf-8") as f:
    norm_ds = json.load(f)

per_inter = norm_ds.get("per_interaction_records", [])

print("=== PER-INTERACTION RECORDS FOR SEED 456 ===")
for cond in ["A", "B", "C"]:
    print(f"\n--- Condition {cond} ---")
    cum_cost = 0.0
    cum_lat = 0.0
    for rec in per_inter:
        if rec["seed"] == 456 and rec["condition"] == cond and rec["attempt"] == 0:
            turn = rec["turn_index"]
            lat = rec["latency_ms"]
            cum_lat += lat
            prompt = rec.get("prompt_tokens") or 0
            cached = rec.get("cached_input_tokens") or 0
            uncached = rec.get("uncached_input_tokens") or (prompt - cached)
            cand = rec.get("candidate_tokens") or 0
            think = rec.get("thinking_tokens") or 0
            turn_cost = (uncached * 0.75 + cached * 0.075 + (cand + think) * 3.75) / 1_000_000
            cum_cost += turn_cost
            print(f"Turn {turn}: lat={lat:.1f}ms (cum={cum_lat:.1f}ms) | prompt={prompt} (uncached={uncached}, cached={cached}) | cand={cand} think={think} | cost=${turn_cost:.6f} (cum=${cum_cost:.6f})")

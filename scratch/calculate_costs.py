import json
from decimal import Decimal

# Load the normalized dataset
with open("docs/g4_7_1_normalized_token_dataset.json", "r", encoding="utf-8") as f:
    norm_data = json.load(f)

# Rates per 1M tokens
R_uncached = Decimal("0.75")
R_cached = Decimal("0.075")
R_output = Decimal("3.75")
per_m = Decimal("1000000")

def compute_cost(uncached_tok, cached_tok, candidate_tok, thinking_tok):
    u = Decimal(uncached_tok or 0)
    c = Decimal(cached_tok or 0)
    out = Decimal((candidate_tok or 0) + (thinking_tok or 0))
    cost = (u * R_uncached + c * R_cached + out * R_output) / per_m
    return cost

trials = norm_data["per_trial_records"]
# Focus on the successful paired seeds: 456, 789, 101112
paired_trials = [t for t in trials if t["seed"] in [456, 789, 101112] and t["attempt"] == 0]

cond_costs = {"A": [], "B": [], "C": []}

for t in paired_trials:
    cost = compute_cost(t["uncached_input_tokens"], t["cached_input_tokens"], t["candidate_tokens"], t["thinking_tokens"])
    cond_costs[t["condition"]].append({
        "seed": t["seed"],
        "cost_usd": float(cost),
        "uncached": t["uncached_input_tokens"],
        "cached": t["cached_input_tokens"],
        "candidate": t["candidate_tokens"],
        "thinking": t["thinking_tokens"],
        "total_gen": t["total_generated_tokens"]
    })

print("COSTS PER CONDITION:")
for cond, recs in cond_costs.items():
    costs = [r["cost_usd"] for r in recs]
    avg = sum(costs) / len(costs)
    med = sorted(costs)[len(costs)//2]
    print(f"Condition {cond}: values={[f'${x:.6f}' for x in costs]}, mean=${avg:.6f}, median=${med:.6f}")

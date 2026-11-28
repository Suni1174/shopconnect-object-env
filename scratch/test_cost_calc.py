from decimal import Decimal

# Let's test different interpretations or calculations for A, B, C
data = {
    "A": [
        {"seed": 456, "u": 12376, "c": 0, "cand": 1123, "th": 224},
        {"seed": 789, "u": 12376, "c": 0, "cand": 1123, "th": 326},
        {"seed": 101112, "u": 2050, "c": 10326, "cand": 1123, "th": 261},
    ],
    "B": [
        {"seed": 456, "u": 7419, "c": 2553, "cand": 68, "th": 0},
        {"seed": 789, "u": 9822, "c": 4178, "cand": 94, "th": 426},
        {"seed": 101112, "u": 7407, "c": 2963, "cand": 68, "th": 442},
    ],
    "C": [
        {"seed": 456, "u": 12293, "c": 5231, "cand": 101, "th": 319},
        {"seed": 789, "u": 12136, "c": 5229, "cand": 101, "th": 319},
        {"seed": 101112, "u": 11023, "c": 6443, "cand": 101, "th": 297},
    ]
}

def cost(u, c, cand, th):
    return (Decimal(u) * Decimal("0.75") + Decimal(c) * Decimal("0.075") + Decimal(cand + th) * Decimal("3.75")) / Decimal("1000000")

for cond, items in data.items():
    costs = [cost(it["u"], it["c"], it["cand"], it["th"]) for it in items]
    mean_cost = sum(costs) / len(costs)
    print(f"Condition {cond}:")
    for it, c in zip(items, costs):
        print(f"  Seed {it['seed']}: ${c:.6f}")
    print(f"  Mean: ${mean_cost:.6f}")

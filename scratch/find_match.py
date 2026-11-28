from decimal import Decimal

target = Decimal("0.011719")

# Let's check different combinations of A
# Maybe thinking tokens were excluded? Or included differently? Or cached tokens in 456 or 789?
# What if cached tokens was used for all 3 or 2?
# Let's check:
# 1) If thinking tokens not included in A:
# (1123) * 3.75 = 4211.25
c_no_th = [
    (Decimal(12376)*Decimal("0.75") + Decimal(1123)*Decimal("3.75")) / Decimal(1000000),
    (Decimal(12376)*Decimal("0.75") + Decimal(1123)*Decimal("3.75")) / Decimal(1000000),
    (Decimal(2050)*Decimal("0.75") + Decimal(10326)*Decimal("0.075") + Decimal(1123)*Decimal("3.75")) / Decimal(1000000),
]
print("No thinking tokens in A:", sum(c_no_th)/3)

# 2) What if mean of A is calculated using aggregate means?
# Mean uncached = 8934 (or 8245.7?)
# Wait! In G4.7.1 table:
# Uncached input tokens: Mean 8,245.7, Cached: 4,130.3
# Wait! Why was cached mean 4,130.3 in G4.7.1?
# Let's check: 10326 / 3 = 3442. Where did 4130.3 come from in G4.7.1 table?!
print("10326 / 3 =", 10326 / 3)

# What if (mean_uncached * 0.75 + mean_cached * 0.075 + (mean_cand + mean_th) * 3.75) / 1000000?
# Let's check what gives 0.011719!
# Let target * 3 = 0.035157
# If seed 101112 is 0.007502, then sum of 456 and 789 would be 0.035157 - 0.007502 = 0.027655
# If 456 and 789 are equal, each is 0.0138275
# What is 12376 * 0.75 + (1123 + th) * 3.75?
# 12376 * 0.75 = 9282
# 13827.5 - 9282 = 4545.5 / 3.75 = 1212.13 (1123 + 89?)

# What if cached tokens was in seed 456 or 789 or 101112?
# Let's check all combinations!
for seed_456_c in [0, 2050, 2553, 2963, 10326]:
    for seed_789_c in [0, 2050, 2553, 2963, 10326]:
        for seed_101112_c in [0, 10326]:
            u1, c1 = 12376 - seed_456_c, seed_456_c
            u2, c2 = 12376 - seed_789_c, seed_789_c
            u3, c3 = 12376 - seed_101112_c, seed_101112_c
            cost1 = (u1*0.75 + c1*0.075 + (1123 + 224)*3.75)/1000000
            cost2 = (u2*0.75 + c2*0.075 + (1123 + 326)*3.75)/1000000
            cost3 = (u3*0.75 + c3*0.075 + (1123 + 261)*3.75)/1000000
            m = (cost1 + cost2 + cost3)/3
            if abs(m - 0.011719) < 0.0001:
                print(f"MATCH: c1={c1}, c2={c2}, c3={c3} => mean={m:.6f}")

# What if thinking tokens in A is 0 for one of them?
for th1 in [0, 224]:
    for th2 in [0, 326]:
        for th3 in [0, 261]:
            cost1 = (12376*0.75 + (1123 + th1)*3.75)/1000000
            cost2 = (12376*0.75 + (1123 + th2)*3.75)/1000000
            cost3 = (2050*0.75 + 10326*0.075 + (1123 + th3)*3.75)/1000000
            m = (cost1 + cost2 + cost3)/3
            if abs(m - 0.011719) < 0.0001:
                print(f"MATCH with th: th1={th1}, th2={th2}, th3={th3} => mean={m:.6f}")

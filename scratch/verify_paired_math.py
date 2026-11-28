import json
import math
# pure python math verification

# 1. Exact binomial test for McNemar
def exact_mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    # two-tailed exact binomial under p=0.5
    # P(X <= k) * 2 (or 1.0 if k == n/2)
    p_val = 0.0
    for i in range(k + 1):
        # n choose i * 0.5^n
        comb = math.comb(n, i)
        p_val += comb * (0.5 ** n)
    two_tailed = min(1.0, 2.0 * p_val)
    return two_tailed

# 2. Wilson score interval for proportions
def wilson_ci(x, n, conf=0.95):
    z = 1.959963984540054 # for 0.95
    p = x / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    margin = (z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))) / denom
    return max(0.0, center - margin), min(1.0, center + margin)

# 3. Newcombe paired method 10 for paired proportions
def newcombe_paired_ci(a, b, c, d, conf=0.95):
    n = a + b + c + d
    p1 = (a + b) / n
    p2 = (a + c) / n
    diff = p1 - p2 # (b - c) / n
    
    # Wilson intervals for individual marginals
    l1, u1 = wilson_ci(a + b, n, conf)
    l2, u2 = wilson_ci(a + c, n, conf)
    
    # Phi correlation
    denom = math.sqrt((a + b) * (c + d) * (a + c) * (b + d))
    if denom == 0:
        phi = 0.0
    else:
        phi = (a * d - b * c) / denom
        
    lower = diff - math.sqrt((p1 - l1)**2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2)**2)
    upper = diff + math.sqrt((u1 - p1)**2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2)**2)
    return lower, upper

print("--- RECOMPUTING OPERATIONAL PAIRED TESTS (N=120) ---")
# Operational blocks:
# B vs A: a=107, b=9, c=1, d=3
# C vs B: a=108, b=1, c=8, d=3
# C vs A: a=106, b=3, c=2, d=9
op_pairs = {
    'B_vs_A': {'a': 107, 'b': 9, 'c': 1, 'd': 3},
    'C_vs_B': {'a': 108, 'b': 1, 'c': 8, 'd': 3},
    'C_vs_A': {'a': 106, 'b': 3, 'c': 2, 'd': 9}
}

p_vals = {}
for name, tbl in op_pairs.items():
    p = exact_mcnemar(tbl['b'], tbl['c'])
    rd = (tbl['b'] - tbl['c']) / 120
    low, up = newcombe_paired_ci(tbl['a'], tbl['b'], tbl['c'], tbl['d'])
    p_vals[name] = p
    print(f"{name}: RD={rd*100:+.2f}%, b={tbl['b']}, c={tbl['c']}, p_raw={p:.6f}, Newcombe 95% CI=[{low*100:+.2f}%, {up*100:+.2f}%]")

# Holm-Bonferroni adjustment across 3 tests
# Order p-values ascending
sorted_pairs = sorted(p_vals.items(), key=lambda x: x[1])
print("\nHolm-Bonferroni Operational Adjustment:")
m = len(sorted_pairs)
adj_p = {}
prev = 0.0
for i, (name, p) in enumerate(sorted_pairs):
    mult = m - i
    adj = min(1.0, max(prev, p * mult))
    prev = adj
    adj_p[name] = adj
    print(f"Rank {i+1} ({name}): p_raw={p:.6f} * {mult} = {p*mult:.6f} -> p_adj={adj:.6f}")


print("\n--- RECOMPUTING CLEAN-BLOCK PAIRED TESTS (N=119) ---")
clean_pairs = {
    'B_vs_A': {'a': 107, 'b': 9, 'c': 0, 'd': 3},
    'C_vs_B': {'a': 108, 'b': 0, 'c': 8, 'd': 3},
    'C_vs_A': {'a': 105, 'b': 3, 'c': 2, 'd': 9}
}

p_vals_clean = {}
for name, tbl in clean_pairs.items():
    p = exact_mcnemar(tbl['b'], tbl['c'])
    rd = (tbl['b'] - tbl['c']) / 119
    low, up = newcombe_paired_ci(tbl['a'], tbl['b'], tbl['c'], tbl['d'])
    p_vals_clean[name] = p
    print(f"{name}: RD={rd*100:+.2f}%, b={tbl['b']}, c={tbl['c']}, p_raw={p:.6f}, Newcombe 95% CI=[{low*100:+.2f}%, {up*100:+.2f}%]")

sorted_clean = sorted(p_vals_clean.items(), key=lambda x: x[1])
print("\nHolm-Bonferroni Clean-Block Adjustment:")
m = len(sorted_clean)
adj_p_clean = {}
prev = 0.0
for i, (name, p) in enumerate(sorted_clean):
    mult = m - i
    adj = min(1.0, max(prev, p * mult))
    prev = adj
    adj_p_clean[name] = adj
    print(f"Rank {i+1} ({name}): p_raw={p:.6f} * {mult} = {p*mult:.6f} -> p_adj={adj:.6f}")

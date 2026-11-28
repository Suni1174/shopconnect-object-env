import json
import math
# pure python cluster test functions

# Load paired blocks
paired_data = json.load(open('docs/g4_10_1_5_1_unified_v31_paired_blocks.json', 'r', encoding='utf-8'))
paired_blocks = paired_data['paired_blocks']

tasks = sorted(list(set(pb['short_task_id'] for pb in paired_blocks)))
clean_blocks = [pb for pb in paired_blocks if not pb['has_infra_failure']]

# Compute task-level mean success rates
# For both operational (K=24) and clean (K=24)
task_rates_op = {'A': [], 'B': [], 'C': []}
task_rates_cl = {'A': [], 'B': [], 'C': []}

for tid in tasks:
    t_all = [pb for pb in paired_blocks if pb['short_task_id'] == tid]
    t_clean = [pb for pb in t_all if not pb['has_infra_failure']]
    
    # Op
    task_rates_op['A'].append(sum(1 for pb in t_all if pb['condition_results']['A']['task_success']) / len(t_all))
    task_rates_op['B'].append(sum(1 for pb in t_all if pb['condition_results']['B']['task_success']) / len(t_all))
    task_rates_op['C'].append(sum(1 for pb in t_all if pb['condition_results']['C']['task_success']) / len(t_all))
    
    # Clean
    task_rates_cl['A'].append(sum(1 for pb in t_clean if pb['condition_results']['A']['task_success']) / len(t_clean))
    task_rates_cl['B'].append(sum(1 for pb in t_clean if pb['condition_results']['B']['task_success']) / len(t_clean))
    task_rates_cl['C'].append(sum(1 for pb in t_clean if pb['condition_results']['C']['task_success']) / len(t_clean))

def paired_t_stat(x, y):
    diffs = [a - b for a, b in zip(x, y)]
    n = len(diffs)
    m = sum(diffs) / n
    v = sum((d - m)**2 for d in diffs) / (n - 1)
    se = math.sqrt(v / n)
    t = m / se if se > 0 else 0.0
    return m, se, t

def exact_cluster_permutation_test(x, y):
    # Cluster permutation test across K=24 tasks
    # Under H0, within each task cluster i, condition assignment (x_i, y_i) can be swapped with probability 0.5.
    # The difference d_i = x_i - y_i has its sign flipped with prob 0.5.
    # Non-zero differences:
    diffs = [a - b for a, b in zip(x, y)]
    non_zero = [d for d in diffs if d != 0]
    n_nz = len(non_zero)
    observed_sum = sum(diffs)
    
    if n_nz == 0:
        return 1.0, 0, 1
    
    # Number of possible sign permutations is 2^n_nz
    total_perms = 2 ** n_nz
    extreme_count = 0
    
    for i in range(total_perms):
        perm_sum = 0
        for j in range(n_nz):
            sign = 1 if (i >> j) & 1 else -1
            perm_sum += sign * non_zero[j]
        # Two-tailed: |perm_sum| >= |observed_sum| - 1e-9
        if abs(perm_sum) >= abs(observed_sum) - 1e-9:
            extreme_count += 1
            
    p_perm = extreme_count / total_perms
    return p_perm, n_nz, total_perms

def task_sign_test(x, y):
    diffs = [a - b for a, b in zip(x, y)]
    pos = sum(1 for d in diffs if d > 0)
    neg = sum(1 for d in diffs if d < 0)
    n = pos + neg
    if n == 0:
        return 1.0, 0, 0
    k = min(pos, neg)
    p_val = sum(math.comb(n, i) * (0.5 ** n) for i in range(k + 1))
    two_tailed = min(1.0, 2.0 * p_val)
    return two_tailed, pos, neg

def wilcoxon_signed_rank(x, y):
    diffs = [a - b for a, b in zip(x, y)]
    abs_diffs = [(abs(d), i, d > 0) for i, d in enumerate(diffs) if d != 0]
    n = len(abs_diffs)
    if n == 0:
        return 1.0, 0.0
    # Sort by absolute difference
    abs_diffs.sort(key=lambda item: item[0])
    
    # Assign ranks with average ties
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j < n and abs_diffs[j][0] == abs_diffs[i][0]:
            j += 1
        avg_rank = (i + 1 + j) / 2.0
        for k in range(i, j):
            ranks[k] = avg_rank
        i = j
        
    w_pos = sum(ranks[k] for k in range(n) if abs_diffs[k][2])
    w_neg = sum(ranks[k] for k in range(n) if not abs_diffs[k][2])
    w = min(w_pos, w_neg)
    
    # Exact permutation for small n
    # For n <= 15, we can do exact distribution of W
    total_perms = 2 ** n
    extreme = 0
    for mask in range(total_perms):
        perm_w_pos = sum(ranks[k] for k in range(n) if (mask >> k) & 1)
        perm_w_neg = sum(ranks) - perm_w_pos
        perm_w = min(perm_w_pos, perm_w_neg)
        if perm_w <= w + 1e-9:
            extreme += 1
    p_exact = extreme / total_perms
    return p_exact, w

print("=" * 80)
print("TASK-CLUSTER LEVEL SENSITIVITY TESTS (K=24 TASKS)")
print("=" * 80)

for name, x_key, y_key in [('B vs A', 'B', 'A'), ('C vs B', 'C', 'B'), ('C vs A', 'C', 'A')]:
    print(f"\n--- {name} ---")
    
    # Operational
    x_op = task_rates_op[x_key]
    y_op = task_rates_op[y_key]
    m_op, se_op, t_op = paired_t_stat(x_op, y_op)
    p_perm_op, n_nz_op, perms_op = exact_cluster_permutation_test(x_op, y_op)
    p_sign_op, pos_op, neg_op = task_sign_test(x_op, y_op)
    p_wilc_op, w_op = wilcoxon_signed_rank(x_op, y_op)
    
    print(f"OPERATIONAL (K=24 tasks):")
    print(f"  Mean diff: {m_op*100:+.2f} pp, SE: {se_op*100:.2f} pp, t(23) = {t_op:.3f}")
    print(f"  Exact Task-Cluster Permutation Test: p = {p_perm_op:.6f} (n_nonzero={n_nz_op}, perms={perms_op})")
    print(f"  Exact Task-Level Sign Test: p = {p_sign_op:.6f} (wins={pos_op}, losses={neg_op})")
    print(f"  Exact Task-Level Wilcoxon Signed-Rank Test: p = {p_wilc_op:.6f} (W={w_op})")

    # Clean
    x_cl = task_rates_cl[x_key]
    y_cl = task_rates_cl[y_key]
    m_cl, se_cl, t_cl = paired_t_stat(x_cl, y_cl)
    p_perm_cl, n_nz_cl, perms_cl = exact_cluster_permutation_test(x_cl, y_cl)
    p_sign_cl, pos_cl, neg_cl = task_sign_test(x_cl, y_cl)
    p_wilc_cl, w_cl = wilcoxon_signed_rank(x_cl, y_cl)
    
    print(f"CLEAN-BLOCK SENSITIVITY (K=24 tasks):")
    print(f"  Mean diff: {m_cl*100:+.2f} pp, SE: {se_cl*100:.2f} pp, t(23) = {t_cl:.3f}")
    print(f"  Exact Task-Cluster Permutation Test: p = {p_perm_cl:.6f} (n_nonzero={n_nz_cl}, perms={perms_cl})")
    print(f"  Exact Task-Level Sign Test: p = {p_sign_cl:.6f} (wins={pos_cl}, losses={neg_cl})")
    print(f"  Exact Task-Level Wilcoxon Signed-Rank Test: p = {p_wilc_cl:.6f} (W={w_cl})")

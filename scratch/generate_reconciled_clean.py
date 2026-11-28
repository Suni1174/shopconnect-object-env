import json
import hashlib
import math
import random
import os

print("=" * 80)
print("AUDITING G4.10.1.6.2 DATASETS AND RECOMPUTING G4.10.1.6.3 DELIVERABLES")
print("=" * 80)

# 1. Load source datasets
raw_dataset = json.load(open('docs/g4_10_1_5_3_final_reconciled_v31_dataset.json', 'r', encoding='utf-8'))
trials = raw_dataset['trials']

paired_blocks_data = json.load(open('docs/g4_10_1_5_1_unified_v31_paired_blocks.json', 'r', encoding='utf-8'))
paired_blocks = paired_blocks_data['paired_blocks']

# Verification counts
assert len(trials) == 360, f"Expected 360 trials, got {len(trials)}"
assert len(paired_blocks) == 120, f"Expected 120 blocks, got {len(paired_blocks)}"

# Exclude infra failure
clean_blocks = [pb for pb in paired_blocks if not pb['has_infra_failure']]
assert len(clean_blocks) == 119, f"Expected 119 clean blocks, got {len(clean_blocks)}"

# 2. Wilson interval
def wilson_ci(x, n, conf=0.95):
    z = 1.959963984540054
    p = x / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    margin = (z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))) / denom
    return [max(0.0, center - margin), min(1.0, center + margin)]

# 3. Exact McNemar
def exact_mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p_val = sum(math.comb(n, i) * (0.5 ** n) for i in range(k + 1))
    return min(1.0, 2.0 * p_val)

# 4. Newcombe paired CI
def newcombe_paired_ci(a, b, c, d, conf=0.95):
    n = a + b + c + d
    p1 = (a + b) / n
    p2 = (a + c) / n
    diff = p1 - p2
    l1, u1 = wilson_ci(a + b, n, conf)
    l2, u2 = wilson_ci(a + c, n, conf)
    denom = math.sqrt((a + b) * (c + d) * (a + c) * (b + d))
    phi = 0.0 if denom == 0 else (a * d - b * c) / denom
    lower = diff - math.sqrt((p1 - l1)**2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2)**2)
    upper = diff + math.sqrt((u1 - p1)**2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2)**2)
    return [lower, upper]

# 5. Continuous metric calculations
def get_continuous_stats(vals):
    n = len(vals)
    mean = sum(vals) / n
    variance = sum((x - mean) ** 2 for x in vals) / (n - 1) if n > 1 else 0.0
    std = math.sqrt(variance)
    sorted_vals = sorted(vals)
    median = sorted_vals[n // 2] if n % 2 == 1 else (sorted_vals[n // 2 - 1] + sorted_vals[n // 2]) / 2
    q25 = sorted_vals[int(n * 0.25)]
    q75 = sorted_vals[int(n * 0.75)]
    return {
        'n': n,
        'mean': mean,
        'std': std,
        'median': median,
        'q25': q25,
        'q75': q75,
        'iqr': q75 - q25,
        'min': min(vals),
        'max': max(vals)
    }

def paired_t(v1, v2):
    assert len(v1) == len(v2)
    n = len(v1)
    diffs = [x - y for x, y in zip(v1, v2)]
    mean_diff = sum(diffs) / n
    var_diff = sum((d - mean_diff) ** 2 for d in diffs) / (n - 1) if n > 1 else 0.0
    std_diff = math.sqrt(var_diff)
    se_diff = std_diff / math.sqrt(n) if n > 0 else 0.0
    t_stat = mean_diff / se_diff if se_diff > 0 else 0.0
    # Two-tailed p-value approximation via normal for n ~ 119
    # or exact t distribution approximation
    # For n=119, df=118, t is very close to normal
    def normal_cdf(x):
        return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))
    p_val_two = 2.0 * (1.0 - normal_cdf(abs(t_stat)))
    p_val_one = 1.0 - normal_cdf(t_stat) # for C < B (mean_diff < 0)
    return {
        'mean_diff': mean_diff,
        'std_diff': std_diff,
        'se_diff': se_diff,
        't_stat': t_stat,
        'p_value_two_tailed': min(1.0, max(0.0, p_val_two)),
        'p_value_one_tailed': min(1.0, max(0.0, p_val_one))
    }

# Compute operational success metrics
op_success = {}
for c in ['A', 'B', 'C']:
    s = sum(1 for t in trials if t['condition'] == c and t['task_success'])
    ci = wilson_ci(s, 120)
    op_success[c] = {
        'successes': s,
        'total': 120,
        'rate': s / 120,
        'wilson_95_ci': ci
    }

# Compute clean block success metrics
clean_success = {}
for c in ['A', 'B', 'C']:
    s = sum(1 for pb in clean_blocks if pb['condition_results'][c]['task_success'])
    ci = wilson_ci(s, 119)
    clean_success[c] = {
        'successes': s,
        'total': 119,
        'rate': s / 119,
        'wilson_95_ci': ci
    }

# Paired tables
def build_contingency(blocks, c1, c2):
    tbl = {'a': 0, 'b': 0, 'c': 0, 'd': 0}
    for pb in blocks:
        s1 = 1 if pb['condition_results'][c1]['task_success'] else 0
        s2 = 1 if pb['condition_results'][c2]['task_success'] else 0
        if s1 == 1 and s2 == 1:
            tbl['a'] += 1
        elif s1 == 1 and s2 == 0:
            tbl['b'] += 1
        elif s1 == 0 and s2 == 1:
            tbl['c'] += 1
        else:
            tbl['d'] += 1
    return tbl

op_comparisons = {}
clean_comparisons = {}

for c1, c2 in [('B', 'A'), ('C', 'B'), ('C', 'A')]:
    # Operational
    tbl_op = build_contingency(paired_blocks, c1, c2)
    p_op = exact_mcnemar(tbl_op['b'], tbl_op['c'])
    ci_op = newcombe_paired_ci(tbl_op['a'], tbl_op['b'], tbl_op['c'], tbl_op['d'])
    rd_op = (tbl_op['b'] - tbl_op['c']) / 120
    op_comparisons[f"{c1}_vs_{c2}"] = {
        'contingency_table': tbl_op,
        'risk_difference': rd_op,
        'p_raw': p_op,
        'newcombe_95_ci': ci_op
    }

    # Clean
    tbl_cl = build_contingency(clean_blocks, c1, c2)
    p_cl = exact_mcnemar(tbl_cl['b'], tbl_cl['c'])
    ci_cl = newcombe_paired_ci(tbl_cl['a'], tbl_cl['b'], tbl_cl['c'], tbl_cl['d'])
    rd_cl = (tbl_cl['b'] - tbl_cl['c']) / 119
    clean_comparisons[f"{c1}_vs_{c2}"] = {
        'contingency_table': tbl_cl,
        'risk_difference': rd_cl,
        'p_raw': p_cl,
        'newcombe_95_ci': ci_cl
    }

# Holm adjustments
# Op:
sorted_op = sorted(op_comparisons.items(), key=lambda x: x[1]['p_raw'])
prev = 0.0
for i, (k, item) in enumerate(sorted_op):
    mult = 3 - i
    adj = min(1.0, max(prev, item['p_raw'] * mult))
    prev = adj
    item['p_holm'] = adj

# Clean:
sorted_cl = sorted(clean_comparisons.items(), key=lambda x: x[1]['p_raw'])
prev = 0.0
for i, (k, item) in enumerate(sorted_cl):
    mult = 3 - i
    adj = min(1.0, max(prev, item['p_raw'] * mult))
    prev = adj
    item['p_holm'] = adj

print("Operational Comparisons Summary:")
for k, v in op_comparisons.items():
    print(f"  {k}: RD={v['risk_difference']*100:+.2f}%, b={v['contingency_table']['b']}, c={v['contingency_table']['c']}, p_raw={v['p_raw']:.4f}, p_holm={v['p_holm']:.4f}")

print("\nClean Comparisons Summary:")
for k, v in clean_comparisons.items():
    print(f"  {k}: RD={v['risk_difference']*100:+.2f}%, b={v['contingency_table']['b']}, c={v['contingency_table']['c']}, p_raw={v['p_raw']:.4f}, p_holm={v['p_holm']:.4f}")

# Continuous metrics on clean blocks (N=119)
clean_trial_map = {(t['short_task_id'], t['condition'], t['seed']): t for t in trials}

clean_block_trials = []
for pb in clean_blocks:
    tid = pb['short_task_id']
    seed = pb['seed']
    clean_block_trials.append({
        'block_id': pb['block_id'],
        'short_task_id': tid,
        'seed': seed,
        'A': clean_trial_map[(tid, 'A', seed)],
        'B': clean_trial_map[(tid, 'B', seed)],
        'C': clean_trial_map[(tid, 'C', seed)]
    })

continuous_clean_summary = {}
for metric in ['latency_ms', 'prompt_tokens', 'cached_input_tokens', 'uncached_input_tokens', 'candidate_tokens', 'thinking_tokens', 'total_reported_tokens', 'estimated_cost_usd']:
    stats_by_cond = {}
    for c in ['A', 'B', 'C']:
        vals = [bt[c][metric] for bt in clean_block_trials]
        stats_by_cond[c] = get_continuous_stats(vals)
    
    # Paired comparisons
    v_A = [bt['A'][metric] for bt in clean_block_trials]
    v_B = [bt['B'][metric] for bt in clean_block_trials]
    v_C = [bt['C'][metric] for bt in clean_block_trials]
    
    paired_comp = {
        'B_vs_A': paired_t(v_B, v_A),
        'C_vs_B': paired_t(v_C, v_B),
        'C_vs_A': paired_t(v_C, v_A)
    }
    
    continuous_clean_summary[metric] = {
        'condition_stats': stats_by_cond,
        'paired_comparisons': paired_comp
    }

print("\nClean-block Continuous Summary (N=119):")
for m in ['latency_ms', 'prompt_tokens', 'total_reported_tokens', 'estimated_cost_usd']:
    mean_A = continuous_clean_summary[m]['condition_stats']['A']['mean']
    mean_B = continuous_clean_summary[m]['condition_stats']['B']['mean']
    mean_C = continuous_clean_summary[m]['condition_stats']['C']['mean']
    diff_CB = continuous_clean_summary[m]['paired_comparisons']['C_vs_B']['mean_diff']
    p_CB = continuous_clean_summary[m]['paired_comparisons']['C_vs_B']['p_value_two_tailed']
    print(f"  {m}: A={mean_A:.2f}, B={mean_B:.2f}, C={mean_C:.2f} | C - B = {diff_CB:+.2f} (p={p_CB:.4f})")

# Operational latency on all 120 blocks
op_lat_A = [t['latency_ms'] for t in trials if t['condition'] == 'A']
op_lat_B = [t['latency_ms'] for t in trials if t['condition'] == 'B']
op_lat_C = [t['latency_ms'] for t in trials if t['condition'] == 'C']
print(f"\nOperational Latency (N=120): A={sum(op_lat_A)/120:.2f} ms, B={sum(op_lat_B)/120:.2f} ms, C={sum(op_lat_C)/120:.2f} ms")

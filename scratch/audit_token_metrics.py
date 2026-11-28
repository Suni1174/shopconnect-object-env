import json
import statistics
import math
import sys
sys.path.insert(0, 'scripts/analysis')
from statistical_engine import normal_cdf

with open('docs/g4_10_1_5_3_final_reconciled_v31_dataset.json', 'r', encoding='utf-8') as f:
    d = json.load(f)
trials = {t['trial_id']: t for t in d['trials']}

with open('docs/g4_10_1_5_1_unified_v31_paired_blocks.json', 'r', encoding='utf-8') as f:
    blocks = json.load(f)['paired_blocks']

clean_blocks = [b for b in blocks if b['block_id'] != 'task_08_s789_r0']
print(f"Clean blocks count: {len(clean_blocks)}")

metrics = [
    'prompt_tokens',
    'cached_input_tokens',
    'uncached_input_tokens',
    'candidate_tokens',
    'thinking_tokens',
    'total_reported_tokens',
    'estimated_cost_usd'
]

for m in metrics:
    vals_B = [trials[f"{b['short_task_id']}_B_s{b['seed']}"][m] for b in clean_blocks]
    vals_C = [trials[f"{b['short_task_id']}_C_s{b['seed']}"][m] for b in clean_blocks]
    diffs = [c - b for c, b in zip(vals_C, vals_B)]
    mean_b = statistics.mean(vals_B)
    mean_c = statistics.mean(vals_C)
    mean_diff = statistics.mean(diffs)
    std_diff = statistics.stdev(diffs)
    se_diff = std_diff / (len(diffs) ** 0.5)
    t_stat = mean_diff / se_diff if se_diff > 0 else 0
    p_two = 2.0 * (1.0 - normal_cdf(abs(t_stat)))
    p_one_C_less_B = normal_cdf(t_stat)
    print(f"\n=== {m} ===")
    print(f"  Condition B Mean: {mean_b:.4f}")
    print(f"  Condition C Mean: {mean_c:.4f}")
    print(f"  Mean Paired Diff (C - B): {mean_diff:.4f} (std={std_diff:.4f}, se={se_diff:.4f})")
    print(f"  95% CI for paired diff: [{mean_diff - 1.95996*se_diff:.4f}, {mean_diff + 1.95996*se_diff:.4f}]")
    print(f"  t-stat: {t_stat:.4f} | Two-tailed p: {p_two:.4e} | One-tailed p (H1: C < B): {p_one_C_less_B:.4e}")

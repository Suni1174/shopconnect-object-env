import json

dataset = json.load(open('docs/g4_10_1_5_3_final_reconciled_v31_dataset.json', 'r', encoding='utf-8'))
trials = dataset['trials']

# Find task_08_s789_r0 trials
t08_trials = [t for t in trials if t['short_task_id'] == 'task_08' and t['seed'] == 789]
print("--- Trials for task_08 seed 789 ---")
for t in t08_trials:
    print(f"Condition {t['condition']}: infra_success={t['infra_success']}, task_success={t['task_success']}, latency={t['latency_ms']}, prompt_tokens={t['prompt_tokens']}, total_tokens={t['total_reported_tokens']}, cost={t['estimated_cost_usd']}")

# Check paired blocks for task_08_s789_r0
pb_data = json.load(open('docs/g4_10_1_5_1_unified_v31_paired_blocks.json', 'r', encoding='utf-8'))['paired_blocks']
t08_pb = [pb for pb in pb_data if pb['short_task_id'] == 'task_08' and pb['seed'] == 789][0]
print("\n--- Paired block for task_08 seed 789 ---")
print(f"block_id: {t08_pb['block_id']}, has_infra_failure: {t08_pb['has_infra_failure']}")
for c in ['A', 'B', 'C']:
    res = t08_pb['condition_results'][c]
    print(f"Cond {c}: success={res['task_success']}, latency={res['latency_ms']}, tokens={res['tokens']}, cost={res['cost_usd']}")

# Check continuous metrics across the 119 clean blocks
clean_pbs = [pb for pb in pb_data if not pb['has_infra_failure']]
print(f"\nTotal clean paired blocks: {len(clean_pbs)}")

for metric, key in [('latency_ms', 'latency_ms'), ('total_tokens', 'tokens'), ('cost_usd', 'cost_usd')]:
    for c in ['A', 'B', 'C']:
        vals = [pb['condition_results'][c][key] for pb in clean_pbs]
        mean_val = sum(vals) / len(vals)
        print(f"Clean N=119 Cond {c} {metric}: mean = {mean_val:.4f}, min = {min(vals):.4f}, max = {max(vals):.4f}")

# Check prompt tokens and candidate tokens from trials on clean blocks
print("\n--- Clean Trials (N=119 per condition) continuous metrics ---")
clean_trial_ids = set()
for pb in clean_pbs:
    clean_trial_ids.add(f"{pb['short_task_id']}_A_s{pb['seed']}")
    clean_trial_ids.add(f"{pb['short_task_id']}_B_s{pb['seed']}")
    clean_trial_ids.add(f"{pb['short_task_id']}_C_s{pb['seed']}")

for c in ['A', 'B', 'C']:
    c_trials = [t for t in trials if t['condition'] == c and t['trial_id'] in clean_trial_ids]
    p_tokens = [t['prompt_tokens'] for t in c_trials]
    tot_tokens = [t['total_reported_tokens'] for t in c_trials]
    costs = [t['estimated_cost_usd'] for t in c_trials]
    lats = [t['latency_ms'] for t in c_trials]
    print(f"Cond {c} (N={len(c_trials)}):")
    print(f"  Prompt tokens: mean = {sum(p_tokens)/len(p_tokens):.2f}")
    print(f"  Total tokens:  mean = {sum(tot_tokens)/len(tot_tokens):.2f}")
    print(f"  Latency ms:    mean = {sum(lats)/len(lats):.2f}")
    print(f"  Cost USD:      mean = ${sum(costs)/len(costs):.6f}")

import json
import random
import statistics

with open('docs/g4_10_1_5_3_final_reconciled_v31_dataset.json', 'r', encoding='utf-8') as f:
    d = json.load(f)
trials = {t['trial_id']: t for t in d['trials']}

with open('docs/g4_10_1_5_1_unified_v31_paired_blocks.json', 'r', encoding='utf-8') as f:
    blocks = json.load(f)['paired_blocks']

tasks = sorted(list(set(b['short_task_id'] for b in blocks)))
blocks_by_task = {t: [b for b in blocks if b['short_task_id'] == t] for t in tasks}

# Construct categories
b_primary_tasks = ['task_01', 'task_03', 'task_04', 'task_05', 'task_07', 'task_08', 'task_09', 'task_10', 'task_11']
c_primary_tasks = ['task_12', 'task_13', 'task_14', 'task_15', 'task_16', 'task_17', 'task_18', 'task_20', 'task_21']
a_primary_tasks = ['task_06', 'task_19']
neutral_tasks = ['task_22', 'task_23', 'task_24', 'task_25']

def run_cluster_bootstrap(stratified=False, n_reps=10000, seed=42):
    rng = random.Random(seed)
    diff_ba = []
    diff_ca = []
    diff_cb = []
    diff_cb_mc = []

    for _ in range(n_reps):
        if not stratified:
            sampled_tasks = rng.choices(tasks, k=len(tasks))
        else:
            sampled_tasks = (
                rng.choices(b_primary_tasks, k=len(b_primary_tasks)) +
                rng.choices(c_primary_tasks, k=len(c_primary_tasks)) +
                rng.choices(a_primary_tasks, k=len(a_primary_tasks)) +
                rng.choices(neutral_tasks, k=len(neutral_tasks))
            )
        
        rep_blocks = []
        for t in sampled_tasks:
            rep_blocks.extend(blocks_by_task[t])
        
        n = len(rep_blocks)
        s_A = sum(1 for b in rep_blocks if trials[f"{b['short_task_id']}_A_s{b['seed']}"]['task_success'])
        s_B = sum(1 for b in rep_blocks if trials[f"{b['short_task_id']}_B_s{b['seed']}"]['task_success'])
        s_C = sum(1 for b in rep_blocks if trials[f"{b['short_task_id']}_C_s{b['seed']}"]['task_success'])

        r_A = s_A / n
        r_B = s_B / n
        r_C = s_C / n

        diff_ba.append(r_B - r_A)
        diff_ca.append(r_C - r_A)
        diff_cb.append(r_C - r_B)

        # Model conditional
        clean_rep = [b for b in rep_blocks if b['block_id'] != 'task_08_s789_r0']
        n_clean = len(clean_rep)
        s_B_mc = sum(1 for b in clean_rep if trials[f"{b['short_task_id']}_B_s{b['seed']}"]['task_success'])
        s_C_mc = sum(1 for b in clean_rep if trials[f"{b['short_task_id']}_C_s{b['seed']}"]['task_success'])
        diff_cb_mc.append((s_C_mc / n_clean) - (s_B_mc / n_clean))

    def ci(arr):
        s = sorted(arr)
        return s[int(0.025 * len(s))], s[int(0.975 * len(s))]

    return {
        'B_minus_A': (statistics.mean(diff_ba), ci(diff_ba)),
        'C_minus_A': (statistics.mean(diff_ca), ci(diff_ca)),
        'C_minus_B': (statistics.mean(diff_cb), ci(diff_cb)),
        'C_minus_B_mc': (statistics.mean(diff_cb_mc), ci(diff_cb_mc)),
    }

print("Running Unstratified Cluster Bootstrap (10,000 reps, seed=42):")
unstrat = run_cluster_bootstrap(stratified=False)
for k, v in unstrat.items():
    print(f"  {k}: mean={v[0]:.4f}, 95% CI=[{v[1][0]:.4f}, {v[1][1]:.4f}]")

print("\nRunning Stratified Cluster Bootstrap (10,000 reps, seed=42):")
strat = run_cluster_bootstrap(stratified=True)
for k, v in strat.items():
    print(f"  {k}: mean={v[0]:.4f}, 95% CI=[{v[1][0]:.4f}, {v[1][1]:.4f}]")

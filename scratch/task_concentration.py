import json
import math

# Load datasets
raw_dataset = json.load(open('docs/g4_10_1_5_3_final_reconciled_v31_dataset.json', 'r', encoding='utf-8'))
trials = raw_dataset['trials']

paired_blocks_data = json.load(open('docs/g4_10_1_5_1_unified_v31_paired_blocks.json', 'r', encoding='utf-8'))
paired_blocks = paired_blocks_data['paired_blocks']

# Group by task
tasks = sorted(list(set(pb['short_task_id'] for pb in paired_blocks)))
print(f"Total tasks: {len(tasks)}")

task_summary = {}
for tid in tasks:
    t_blocks = [pb for pb in paired_blocks if pb['short_task_id'] == tid]
    clean_t_blocks = [pb for pb in t_blocks if not pb['has_infra_failure']]
    
    # Task success counts
    sA = sum(1 for pb in t_blocks if pb['condition_results']['A']['task_success'])
    sB = sum(1 for pb in t_blocks if pb['condition_results']['B']['task_success'])
    sC = sum(1 for pb in t_blocks if pb['condition_results']['C']['task_success'])
    
    # Clean counts
    sA_cl = sum(1 for pb in clean_t_blocks if pb['condition_results']['A']['task_success'])
    sB_cl = sum(1 for pb in clean_t_blocks if pb['condition_results']['B']['task_success'])
    sC_cl = sum(1 for pb in clean_t_blocks if pb['condition_results']['C']['task_success'])
    
    # Discordant pairs within task for B vs A, C vs B, C vs A
    # B vs A
    b_ba = sum(1 for pb in t_blocks if pb['condition_results']['B']['task_success'] and not pb['condition_results']['A']['task_success'])
    c_ba = sum(1 for pb in t_blocks if not pb['condition_results']['B']['task_success'] and pb['condition_results']['A']['task_success'])
    
    # C vs B
    b_cb = sum(1 for pb in t_blocks if pb['condition_results']['C']['task_success'] and not pb['condition_results']['B']['task_success'])
    c_cb = sum(1 for pb in t_blocks if not pb['condition_results']['C']['task_success'] and pb['condition_results']['B']['task_success'])
    
    # C vs A
    b_ca = sum(1 for pb in t_blocks if pb['condition_results']['C']['task_success'] and not pb['condition_results']['A']['task_success'])
    c_ca = sum(1 for pb in t_blocks if not pb['condition_results']['C']['task_success'] and pb['condition_results']['A']['task_success'])
    
    task_summary[tid] = {
        'n_blocks': len(t_blocks),
        'clean_blocks': len(clean_t_blocks),
        'sA': sA, 'sB': sB, 'sC': sC,
        'sA_cl': sA_cl, 'sB_cl': sB_cl, 'sC_cl': sC_cl,
        'diff_B_A': sB - sA,
        'diff_C_B': sC - sB,
        'diff_C_A': sC - sA,
        'discordant_BA': (b_ba, c_ba),
        'discordant_CB': (b_cb, c_cb),
        'discordant_CA': (b_ca, c_ca)
    }

print("\n--- TASK LEVEL DIFFERENCE DISTRIBUTION ---")
print(f"{'Task':<10} | {'sA':<5} {'sB':<5} {'sC':<5} | {'B-A':<6} {'C-B':<6} {'C-A':<6} | {'Disc BA':<8} {'Disc CB':<8} {'Disc CA':<8}")
print("-" * 80)
for tid, info in task_summary.items():
    print(f"{tid:<10} | {info['sA']}/5  {info['sB']}/5  {info['sC']}/5  | {info['diff_B_A']:+d}     {info['diff_C_B']:+d}     {info['diff_C_A']:+d}     | {str(info['discordant_BA']):<8} {str(info['discordant_CB']):<8} {str(info['discordant_CA']):<8}")

# Check concentration
nonzero_BA = [tid for tid, info in task_summary.items() if info['diff_B_A'] != 0]
nonzero_CB = [tid for tid, info in task_summary.items() if info['diff_C_B'] != 0]
nonzero_CA = [tid for tid, info in task_summary.items() if info['diff_C_A'] != 0]

print("\n--- TASK CLUSTER CONCENTRATION ---")
print(f"Tasks with non-zero difference in B vs A (total {len(nonzero_BA)}/24): {nonzero_BA}")
for tid in nonzero_BA:
    print(f"  {tid}: B-A = {task_summary[tid]['diff_B_A']:+d}, discordant={task_summary[tid]['discordant_BA']}")

print(f"\nTasks with non-zero difference in C vs B (total {len(nonzero_CB)}/24): {nonzero_CB}")
for tid in nonzero_CB:
    print(f"  {tid}: C-B = {task_summary[tid]['diff_C_B']:+d}, discordant={task_summary[tid]['discordant_CB']}")

print(f"\nTasks with non-zero difference in C vs A (total {len(nonzero_CA)}/24): {nonzero_CA}")
for tid in nonzero_CA:
    print(f"  {tid}: C-A = {task_summary[tid]['diff_C_A']:+d}, discordant={task_summary[tid]['discordant_CA']}")

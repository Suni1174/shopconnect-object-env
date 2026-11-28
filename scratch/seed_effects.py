import json

paired_data = json.load(open('docs/g4_10_1_5_1_unified_v31_paired_blocks.json', 'r', encoding='utf-8'))
paired_blocks = paired_data['paired_blocks']

seeds = [42, 123, 456, 789, 101112]

print("--- SEED-LEVEL PERFORMANCE ACROSS ALL 24 TASKS ---")
for s in seeds:
    s_blocks = [pb for pb in paired_blocks if pb['seed'] == s]
    succ_A = sum(1 for pb in s_blocks if pb['condition_results']['A']['task_success'])
    succ_B = sum(1 for pb in s_blocks if pb['condition_results']['B']['task_success'])
    succ_C = sum(1 for pb in s_blocks if pb['condition_results']['C']['task_success'])
    clean_s = [pb for pb in s_blocks if not pb['has_infra_failure']]
    succ_B_cl = sum(1 for pb in clean_s if pb['condition_results']['B']['task_success'])
    print(f"Seed {s:<6}: A={succ_A}/24 ({succ_A/24*100:.1f}%), B_op={succ_B}/24 ({succ_B/24*100:.1f}%), B_cl={succ_B_cl}/{len(clean_s)} ({succ_B_cl/len(clean_s)*100:.1f}%), C={succ_C}/24 ({succ_C/24*100:.1f}%)")

# Check if seed differences in Tasks 22-25 are systematic
print("\n--- SEED PERFORMANCE IN CLARIFICATION TASKS (TASKS 22-25) ---")
for s in seeds:
    s_clar = [pb for pb in paired_blocks if pb['seed'] == s and pb['short_task_id'] in ['task_22', 'task_23', 'task_24', 'task_25']]
    sA = sum(1 for pb in s_clar if pb['condition_results']['A']['task_success'])
    sB = sum(1 for pb in s_clar if pb['condition_results']['B']['task_success'])
    sC = sum(1 for pb in s_clar if pb['condition_results']['C']['task_success'])
    print(f"Seed {s:<6}: A={sA}/4, B={sB}/4, C={sC}/4")

import json

trials = json.load(open('docs/g4_10_1_5_3_final_reconciled_v31_dataset.json', 'r', encoding='utf-8'))['trials']

tasks = sorted(list(set(t['short_task_id'] for t in trials)))
print(f"{'Task ID':<10} | {'Cond A':<10} | {'Cond B':<10} | {'Cond C':<10}")
print("-" * 46)

for tid in tasks:
    t_trials = [t for t in trials if t['short_task_id'] == tid]
    s_A = sum(1 for t in t_trials if t['condition'] == 'A' and t['task_success'])
    s_B = sum(1 for t in t_trials if t['condition'] == 'B' and t['task_success'])
    s_C = sum(1 for t in t_trials if t['condition'] == 'C' and t['task_success'])
    print(f"{tid:<10} | {s_A}/5        | {s_B}/5        | {s_C}/5")

print("-" * 46)
tot_A = sum(1 for t in trials if t['condition'] == 'A' and t['task_success'])
tot_B = sum(1 for t in trials if t['condition'] == 'B' and t['task_success'])
tot_C = sum(1 for t in trials if t['condition'] == 'C' and t['task_success'])
print(f"{'TOTAL':<10} | {tot_A}/120    | {tot_B}/120    | {tot_C}/120")

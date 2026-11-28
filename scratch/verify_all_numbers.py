import json

with open('docs/g4_10_1_5_3_final_reconciled_v31_dataset.json', 'r', encoding='utf-8') as f:
    trials_data = json.load(f)
trials = trials_data['trials']

with open('docs/g4_10_1_5_1_unified_v31_paired_blocks.json', 'r', encoding='utf-8') as f:
    blocks_data = json.load(f)
blocks = blocks_data['paired_blocks']

print(f"Total trials: {len(trials)}")
print(f"Total blocks: {len(blocks)}")

# Check conditions
cond_counts = {'A': {'total': 0, 'success': 0}, 'B': {'total': 0, 'success': 0}, 'C': {'total': 0, 'success': 0}}
for t in trials:
    c = t['condition']
    cond_counts[c]['total'] += 1
    if t['task_success']:
        cond_counts[c]['success'] += 1

print("Operational trial success:")
for c, cnt in cond_counts.items():
    print(f"  Condition {c}: {cnt['success']}/{cnt['total']} ({cnt['success']/cnt['total']*100:.2f}%)")

# Non-clarification vs Clarification
# Clarification tasks are tasks 22, 23, 24, 25
clarif_tasks = {'task_22', 'task_23', 'task_24', 'task_25'}
non_clarif = {'A': {'total': 0, 'success': 0}, 'B': {'total': 0, 'success': 0}, 'C': {'total': 0, 'success': 0}}
clarif = {'A': {'total': 0, 'success': 0}, 'B': {'total': 0, 'success': 0}, 'C': {'total': 0, 'success': 0}}

for t in trials:
    c = t['condition']
    task_prefix = t['task_id'][:7]
    if task_prefix in clarif_tasks:
        clarif[c]['total'] += 1
        if t['task_success']:
            clarif[c]['success'] += 1
    else:
        non_clarif[c]['total'] += 1
        if t['task_success']:
            non_clarif[c]['success'] += 1

print("\nOperational Non-Clarification (Tasks 01, 03-21):")
for c, cnt in non_clarif.items():
    print(f"  Condition {c}: {cnt['success']}/{cnt['total']}")

print("\nOperational Clarification (Tasks 22-25):")
for c, cnt in clarif.items():
    print(f"  Condition {c}: {cnt['success']}/{cnt['total']}")

# Clean blocks (excluding task_08 seed 789)
clean_trials = [t for t in trials if not (t['task_id'].startswith('task_08') and t['seed'] == 789)]
clean_non_clarif = {'A': {'total': 0, 'success': 0}, 'B': {'total': 0, 'success': 0}, 'C': {'total': 0, 'success': 0}}
for t in clean_trials:
    c = t['condition']
    task_prefix = t['task_id'][:7]
    if task_prefix not in clarif_tasks:
        clean_non_clarif[c]['total'] += 1
        if t['task_success']:
            clean_non_clarif[c]['success'] += 1

print("\nClean-Block Non-Clarification (N=99):")
for c, cnt in clean_non_clarif.items():
    print(f"  Condition {c}: {cnt['success']}/{cnt['total']}")

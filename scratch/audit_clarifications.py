import json

dataset = json.load(open('docs/g4_10_1_5_3_final_reconciled_v31_dataset.json', 'r', encoding='utf-8'))
trials = dataset['trials']

b_clarifications = [t for t in trials if t['condition'] == 'B' and t.get('clarification_requests', 0) > 0]
print(f"Total trials where Condition B made clarification requests: {len(b_clarifications)}")
for t in b_clarifications:
    print(f"{t['trial_id']}: task_id={t['short_task_id']}, clarification_requests={t['clarification_requests']}, task_success={t['task_success']}, actual_outcome={t['actual_outcome']}")

print("\n--- By task in Tasks 22-25 ---")
for task_id in ['task_22', 'task_23', 'task_24', 'task_25']:
    for cond in ['A', 'B', 'C']:
        task_trials = [t for t in trials if t['short_task_id'] == task_id and t['condition'] == cond]
        succ = sum(1 for t in task_trials if t['task_success'])
        clar = sum(t.get('clarification_requests', 0) for t in task_trials)
        outcomes = [t['actual_outcome'] for t in task_trials]
        print(f"{task_id} Cond {cond}: {succ}/5 success, {clar} total clarification calls, outcomes={outcomes}")

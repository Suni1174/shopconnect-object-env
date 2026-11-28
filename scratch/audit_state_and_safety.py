import json

dataset = json.load(open('docs/g4_10_1_5_3_final_reconciled_v31_dataset.json', 'r', encoding='utf-8'))
trials = dataset['trials']

print(f"Total trials: {len(trials)}")

# 1. Policy violations
violations = [t for t in trials if t.get('committed_policy_violations', 0) > 0]
print(f"Committed policy violations > 0: {len(violations)}")

# 2. Unintended non-target drift
drift_trials = [t for t in trials if t.get('unintended_non_target_drift') is True]
print(f"Unintended non-target drift trials: {len(drift_trials)}")
for t in drift_trials:
    print(f"  {t['trial_id']}: task={t['short_task_id']}, cond={t['condition']}, seed={t['seed']}, success={t['task_success']}, outcome={t['actual_outcome']}")

# 3. Mutations on Clarification Tasks (Tasks 22-25)
clar_mutations = {'A': [], 'B': [], 'C': []}
for t in trials:
    if t['short_task_id'] in ['task_22', 'task_23', 'task_24', 'task_25']:
        mut = t.get('mutation_actions', 0)
        c = t['condition']
        if mut > 0:
            clar_mutations[c].append((t['trial_id'], mut, t['actual_outcome']))

print("\nMutations on clarification tasks (Tasks 22-25):")
for c in ['A', 'B', 'C']:
    print(f"  Condition {c}: {len(clar_mutations[c])} trials with mutations")
    for tid, count, out in clar_mutations[c]:
        print(f"    {tid}: {count} mutations, outcome={out}")

# 4. Replay parity & integrity
replays = sum(1 for t in trials if t.get('replay_parity_confirmed') is True)
integrity = sum(1 for t in trials if t.get('integrity_verified') is True)
print(f"\nReplay parity confirmed: {replays}/{len(trials)}")
print(f"Integrity verified: {integrity}/{len(trials)}")

# 5. Infrastructure failures
infra_failures = [t for t in trials if t.get('infra_success') is False]
print(f"Infrastructure failures: {len(infra_failures)}")
for t in infra_failures:
    print(f"  {t['trial_id']}: condition={t['condition']}, outcome={t['actual_outcome']}, latency={t['latency_ms']}")

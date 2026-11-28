import json
import math

# Load paired blocks
paired_data = json.load(open('docs/g4_10_1_5_1_unified_v31_paired_blocks.json', 'r', encoding='utf-8'))
paired_blocks = paired_data['paired_blocks']

seeds = [42, 123, 456, 789, 101112]
tasks = sorted(list(set(pb['short_task_id'] for pb in paired_blocks)))

# For each condition, build a 24 x 5 matrix of outcomes (1 or 0)
matrices = {'A': {}, 'B': {}, 'C': {}}
for c in ['A', 'B', 'C']:
    for tid in tasks:
        matrices[c][tid] = {}
        for s in seeds:
            # find block
            b = [pb for pb in paired_blocks if pb['short_task_id'] == tid and pb['seed'] == s][0]
            matrices[c][tid][s] = 1 if b['condition_results'][c]['task_success'] else 0

# Check two-way ANOVA or Cochran's Q test across seeds for each condition
# In Cochran's Q test: tests if k matched treatments (here 5 seeds) have identical success rates across N subjects (here 24 tasks)
def cochrans_q(matrix):
    k = len(seeds)
    t_keys = list(matrix.keys())
    n = len(t_keys)
    
    # row sums R_i: total successes for task i across all 5 seeds
    R = [sum(matrix[tid][s] for s in seeds) for tid in t_keys]
    
    # col sums C_j: total successes for seed j across all tasks in matrix
    C = [sum(matrix[tid][s] for tid in t_keys) for s in seeds]
    
    T = sum(C)
    
    denom = k * sum(R) - sum(r**2 for r in R)
    numer = k * (k - 1) * sum((c - T/k)**2 for c in C)
    
    if denom == 0:
        return 0.0, 1.0, k - 1
    
    Q = numer / denom
    # Chi-square with k-1 = 4 df
    # approximation using normal/chi2
    def chi2_sf(q, df):
        # for df=4: chi2_sf(x, 4) = (1 + x/2) * exp(-x/2)
        if q <= 0:
            return 1.0
        return (1.0 + q / 2.0) * math.exp(-q / 2.0)
    
    p_val = chi2_sf(Q, k - 1)
    return Q, p_val, k - 1

print("--- COCHRAN'S Q TEST ACROSS SEEDS (Matched by Task, df=4) ---")
for c in ['A', 'B', 'C']:
    Q, p, df = cochrans_q(matrices[c])
    col_sums = [sum(matrices[c][tid][s] for tid in tasks) for s in seeds]
    print(f"Condition {c}: Q = {Q:.4f}, df = {df}, p-value = {p:.4f} | Seed column sums: {col_sums}")

# For clean blocks (N=119), task_08 has seed 789 missing for B.
# In Task 22-25 (where variance exists):
print("\n--- COCHRAN'S Q IN CLARIFICATION TASKS (Tasks 22-25, df=4) ---")
clar_tasks = ['task_22', 'task_23', 'task_24', 'task_25']
for c in ['A', 'B', 'C']:
    sub_mat = {tid: matrices[c][tid] for tid in clar_tasks}
    Q, p, df = cochrans_q(sub_mat)
    col_sums = [sum(sub_mat[tid][s] for tid in clar_tasks) for s in seeds]
    print(f"Condition {c}: Q = {Q:.4f}, df = {df}, p-value = {p:.4f} | Clarification seed sums: {col_sums}")

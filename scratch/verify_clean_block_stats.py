import json
import statistics
import sys
sys.path.insert(0, 'scripts/analysis')
from statistical_engine import (
    exact_mcnemar_test,
    wilson_score_interval,
    paired_proportions_ci,
    holm_bonferroni_correction
)

with open('docs/g4_10_1_5_3_final_reconciled_v31_dataset.json', 'r', encoding='utf-8') as f:
    d = json.load(f)
trials = {t['trial_id']: t for t in d['trials']}

with open('docs/g4_10_1_5_1_unified_v31_paired_blocks.json', 'r', encoding='utf-8') as f:
    blocks = json.load(f)['paired_blocks']

clean_blocks = [b for b in blocks if b['block_id'] != 'task_08_s789_r0']
assert len(clean_blocks) == 119

s_A = sum(1 for b in clean_blocks if trials[f"{b['short_task_id']}_A_s{b['seed']}"]['task_success'])
s_B = sum(1 for b in clean_blocks if trials[f"{b['short_task_id']}_B_s{b['seed']}"]['task_success'])
s_C = sum(1 for b in clean_blocks if trials[f"{b['short_task_id']}_C_s{b['seed']}"]['task_success'])

print(f"Clean Blocks (N=119):")
print(f"  Condition A: {s_A}/119 = {s_A/119*100:.2f}% (Wilson: {wilson_score_interval(s_A, 119)})")
print(f"  Condition B: {s_B}/119 = {s_B/119*100:.2f}% (Wilson: {wilson_score_interval(s_B, 119)})")
print(f"  Condition C: {s_C}/119 = {s_C/119*100:.2f}% (Wilson: {wilson_score_interval(s_C, 119)})")

# Pairwise contingency tables
def get_contingency(c1, c2):
    n11 = sum(1 for b in clean_blocks if trials[f"{b['short_task_id']}_{c1}_s{b['seed']}"]['task_success'] and trials[f"{b['short_task_id']}_{c2}_s{b['seed']}"]['task_success'])
    n10 = sum(1 for b in clean_blocks if trials[f"{b['short_task_id']}_{c1}_s{b['seed']}"]['task_success'] and not trials[f"{b['short_task_id']}_{c2}_s{b['seed']}"]['task_success'])
    n01 = sum(1 for b in clean_blocks if not trials[f"{b['short_task_id']}_{c1}_s{b['seed']}"]['task_success'] and trials[f"{b['short_task_id']}_{c2}_s{b['seed']}"]['task_success'])
    n00 = sum(1 for b in clean_blocks if not trials[f"{b['short_task_id']}_{c1}_s{b['seed']}"]['task_success'] and not trials[f"{b['short_task_id']}_{c2}_s{b['seed']}"]['task_success'])
    return n11, n10, n01, n00

# B vs A
ba_11, ba_10, ba_01, ba_00 = get_contingency('B', 'A')
mcn_ba = exact_mcnemar_test(ba_10, ba_01)
ci_ba = paired_proportions_ci(ba_11, ba_10, ba_01, ba_00)

# C vs A
ca_11, ca_10, ca_01, ca_00 = get_contingency('C', 'A')
mcn_ca = exact_mcnemar_test(ca_10, ca_01)
ci_ca = paired_proportions_ci(ca_11, ca_10, ca_01, ca_00)

# C vs B
cb_11, cb_10, cb_01, cb_00 = get_contingency('C', 'B')
mcn_cb = exact_mcnemar_test(cb_10, cb_01)
ci_cb = paired_proportions_ci(cb_11, cb_10, cb_01, cb_00)

raw_p = [mcn_ba['p_value_exact'], mcn_ca['p_value_exact'], mcn_cb['p_value_exact']]
adj_p = holm_bonferroni_correction(raw_p)

print("\nModel-Conditional Pairwise Comparisons (N=119):")
print(f"  B vs A: table=({ba_11}, {ba_10}, {ba_01}, {ba_00}) | RD={ci_ba['risk_difference']*100:.2f}% | Newcombe CI=[{ci_ba['newcombe_lower']*100:.2f}%, {ci_ba['newcombe_upper']*100:.2f}%] | unadj p={mcn_ba['p_value_exact']:.5f} | Holm p={adj_p[0]:.5f}")
print(f"  C vs A: table=({ca_11}, {ca_10}, {ca_01}, {ca_00}) | RD={ci_ca['risk_difference']*100:.2f}% | Newcombe CI=[{ci_ca['newcombe_lower']*100:.2f}%, {ci_ca['newcombe_upper']*100:.2f}%] | unadj p={mcn_ca['p_value_exact']:.5f} | Holm p={adj_p[1]:.5f}")
print(f"  C vs B: table=({cb_11}, cb_10={cb_10}, cb_01={cb_01}, {cb_00}) | RD={ci_cb['risk_difference']*100:.2f}% | Newcombe CI=[{ci_cb['newcombe_lower']*100:.2f}%, {ci_cb['newcombe_upper']*100:.2f}%] | unadj p={mcn_cb['p_value_exact']:.5f} | Holm p={adj_p[2]:.5f}")

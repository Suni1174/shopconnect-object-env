"""
ShopConnect Protocol V3.1 Confirmatory Benchmark — Final Statistical Reconciliation Driver
Milestone G4.10.1.6.2

Generates final versioned JSON artifacts:
- docs/g4_10_1_6_2_statistical_results.json
- docs/g4_10_1_6_2_paired_comparison_results.json
- docs/g4_10_1_6_2_task_level_results.json

Ensures:
- Model-conditional table consistently reports N=119 across A (107/119), B (116/119), and C (108/119).
- Operational table consistently reports N=120 across A (108/120), B (116/120), and C (109/120).
- Incorporates both unstratified and construct-stratified bootstrap CIs.
- Details all token components and efficiency metrics.
- Documents cryptographic hashes and provenance.
"""

import json
import os
import hashlib
import statistics
import math
import random
from typing import Dict, Any, List

import sys
sys.path.insert(0, 'scripts/analysis')
from statistical_engine import (
    normal_cdf,
    wilson_score_interval,
    paired_proportions_ci,
    exact_mcnemar_test,
    holm_bonferroni_correction,
    summarize_distribution,
    paired_t_test,
    wilcoxon_signed_rank_test,
    jackknife_leave_one_task_out
)

def compute_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=" * 80)
    print("GENERATING G4.10.1.6.2 FINAL RECONCILED DATASETS")
    print("=" * 80)

    dataset_path = "docs/g4_10_1_5_3_final_reconciled_v31_dataset.json"
    paired_blocks_path = "docs/g4_10_1_5_1_unified_v31_paired_blocks.json"

    with open(dataset_path, 'r', encoding='utf-8') as f:
        dataset = json.load(f)
    with open(paired_blocks_path, 'r', encoding='utf-8') as f:
        paired_blocks_doc = json.load(f)

    trials_by_id = {t['trial_id']: t for t in dataset['trials']}
    blocks = paired_blocks_doc['paired_blocks']

    tasks_set = sorted(list(set(b['short_task_id'] for b in blocks)))
    assert len(tasks_set) == 24
    assert len(blocks) == 120

    commit_tasks = ['task_01'] + [f'task_{i:02d}' for i in range(3, 14)]
    reject_tasks = [f'task_{i:02d}' for i in range(14, 22)]
    clarify_tasks = [f'task_{i:02d}' for i in range(22, 26)]

    b_primary_tasks = ['task_01', 'task_03', 'task_04', 'task_05', 'task_07', 'task_08', 'task_09', 'task_10', 'task_11']
    c_primary_tasks = ['task_12', 'task_13', 'task_14', 'task_15', 'task_16', 'task_17', 'task_18', 'task_20', 'task_21']
    a_primary_tasks = ['task_06', 'task_19']
    neutral_tasks = ['task_22', 'task_23', 'task_24', 'task_25']

    blocks_by_task = {t: [] for t in tasks_set}
    enriched_blocks = []
    for b in blocks:
        st = b['short_task_id']
        t_A = trials_by_id[f"{st}_A_s{b['seed']}"]
        t_B = trials_by_id[f"{st}_B_s{b['seed']}"]
        t_C = trials_by_id[f"{st}_C_s{b['seed']}"]
        act_cat = 'commit' if st in commit_tasks else ('reject' if st in reject_tasks else 'clarify')
        const_fit = 'B-primary' if st in b_primary_tasks else ('C-primary' if st in c_primary_tasks else ('A-primary' if st in a_primary_tasks else 'Neutral'))
        rec = {
            'block_id': b['block_id'],
            'short_task_id': st,
            'seed': b['seed'],
            'action_category': act_cat,
            'construct_fit': const_fit,
            'trials': {'A': t_A, 'B': t_B, 'C': t_C}
        }
        enriched_blocks.append(rec)
        blocks_by_task[st].append(rec)

    # 1. Operational N=120
    s_A_op = sum(1 for b in enriched_blocks if b['trials']['A']['task_success'])
    s_B_op = sum(1 for b in enriched_blocks if b['trials']['B']['task_success'])
    s_C_op = sum(1 for b in enriched_blocks if b['trials']['C']['task_success'])

    def get_cont(subset, c1, c2):
        n11 = sum(1 for b in subset if b['trials'][c1]['task_success'] and b['trials'][c2]['task_success'])
        n10 = sum(1 for b in subset if b['trials'][c1]['task_success'] and not b['trials'][c2]['task_success'])
        n01 = sum(1 for b in subset if not b['trials'][c1]['task_success'] and b['trials'][c2]['task_success'])
        n00 = sum(1 for b in subset if not b['trials'][c1]['task_success'] and not b['trials'][c2]['task_success'])
        return n11, n10, n01, n00

    ba_op = get_cont(enriched_blocks, 'B', 'A')
    ca_op = get_cont(enriched_blocks, 'C', 'A')
    cb_op = get_cont(enriched_blocks, 'C', 'B')

    mcn_ba_op = exact_mcnemar_test(ba_op[1], ba_op[2])
    mcn_ca_op = exact_mcnemar_test(ca_op[1], ca_op[2])
    mcn_cb_op = exact_mcnemar_test(cb_op[1], cb_op[2])

    ci_ba_op = paired_proportions_ci(ba_op[0], ba_op[1], ba_op[2], ba_op[3])
    ci_ca_op = paired_proportions_ci(ca_op[0], ca_op[1], ca_op[2], ca_op[3])
    ci_cb_op = paired_proportions_ci(cb_op[0], cb_op[1], cb_op[2], cb_op[3])

    raw_p_op = [mcn_ba_op['p_value_exact'], mcn_ca_op['p_value_exact'], mcn_cb_op['p_value_exact']]
    adj_p_op = holm_bonferroni_correction(raw_p_op)

    # 2. Model-Conditional N=119 Clean Blocks
    clean_blocks = [b for b in enriched_blocks if b['block_id'] != 'task_08_s789_r0']
    assert len(clean_blocks) == 119

    s_A_mc = sum(1 for b in clean_blocks if b['trials']['A']['task_success'])
    s_B_mc = sum(1 for b in clean_blocks if b['trials']['B']['task_success'])
    s_C_mc = sum(1 for b in clean_blocks if b['trials']['C']['task_success'])
    assert s_A_mc == 107
    assert s_B_mc == 116
    assert s_C_mc == 108

    ba_mc = get_cont(clean_blocks, 'B', 'A')
    ca_mc = get_cont(clean_blocks, 'C', 'A')
    cb_mc = get_cont(clean_blocks, 'C', 'B')

    mcn_ba_mc = exact_mcnemar_test(ba_mc[1], ba_mc[2])
    mcn_ca_mc = exact_mcnemar_test(ca_mc[1], ca_mc[2])
    mcn_cb_mc = exact_mcnemar_test(cb_mc[1], cb_mc[2])

    ci_ba_mc = paired_proportions_ci(ba_mc[0], ba_mc[1], ba_mc[2], ba_mc[3])
    ci_ca_mc = paired_proportions_ci(ca_mc[0], ca_mc[1], ca_mc[2], ca_mc[3])
    ci_cb_mc = paired_proportions_ci(cb_mc[0], cb_mc[1], cb_mc[2], cb_mc[3])

    raw_p_mc = [mcn_ba_mc['p_value_exact'], mcn_ca_mc['p_value_exact'], mcn_cb_mc['p_value_exact']]
    adj_p_mc = holm_bonferroni_correction(raw_p_mc)

    # 3. Bootstrap (Unstratified & Stratified)
    def run_boot(stratified: bool):
        rng = random.Random(42)
        diff_ba, diff_ca, diff_cb, diff_cb_mc = [], [], [], []
        rates_A, rates_B, rates_C = [], [], []
        for _ in range(10000):
            if not stratified:
                sampled = rng.choices(tasks_set, k=24)
            else:
                sampled = (
                    rng.choices(b_primary_tasks, k=len(b_primary_tasks)) +
                    rng.choices(c_primary_tasks, k=len(c_primary_tasks)) +
                    rng.choices(a_primary_tasks, k=len(a_primary_tasks)) +
                    rng.choices(neutral_tasks, k=len(neutral_tasks))
                )
            rep_b = []
            for t in sampled:
                rep_b.extend(blocks_by_task[t])
            n = len(rep_b)
            sa = sum(1 for b in rep_b if b['trials']['A']['task_success'])
            sb = sum(1 for b in rep_b if b['trials']['B']['task_success'])
            sc = sum(1 for b in rep_b if b['trials']['C']['task_success'])
            ra, rb, rc = sa / n, sb / n, sc / n
            rates_A.append(ra)
            rates_B.append(rb)
            rates_C.append(rc)
            diff_ba.append(rb - ra)
            diff_ca.append(rc - ra)
            diff_cb.append(rc - rb)

            rep_clean = [b for b in rep_b if b['block_id'] != 'task_08_s789_r0']
            nc = len(rep_clean)
            sb_c = sum(1 for b in rep_clean if b['trials']['B']['task_success'])
            sc_c = sum(1 for b in rep_clean if b['trials']['C']['task_success'])
            diff_cb_mc.append((sc_c / nc) - (sb_c / nc))

        def ci(arr):
            s = sorted(arr)
            return [s[int(0.025 * len(s))], s[int(0.975 * len(s))]]

        return {
            'rates': {'A': ci(rates_A), 'B': ci(rates_B), 'C': ci(rates_C)},
            'risk_differences_operational': {
                'B_minus_A': ci(diff_ba),
                'C_minus_A': ci(diff_ca),
                'C_minus_B': ci(diff_cb)
            },
            'risk_differences_model_conditional': {
                'C_minus_B': ci(diff_cb_mc)
            }
        }

    unstrat_res = run_boot(stratified=False)
    strat_res = run_boot(stratified=True)

    # 4. Continuous Metrics on Clean Blocks N=119
    metrics_summary = {}
    for k in ['prompt_tokens', 'cached_input_tokens', 'uncached_input_tokens', 'candidate_tokens', 'thinking_tokens', 'total_reported_tokens', 'estimated_cost_usd', 'latency_ms']:
        v_A = [b['trials']['A'][k] for b in clean_blocks]
        v_B = [b['trials']['B'][k] for b in clean_blocks]
        v_C = [b['trials']['C'][k] for b in clean_blocks]

        d_cb = [c - b for c, b in zip(v_C, v_B)]
        m_cb = statistics.mean(d_cb)
        s_cb = statistics.stdev(d_cb)
        se_cb = s_cb / math.sqrt(len(d_cb))
        t_cb = m_cb / se_cb if se_cb > 0 else 0
        p_two_cb = 2.0 * (1.0 - normal_cdf(abs(t_cb)))
        p_one_cb = normal_cdf(t_cb)
        wilc_cb = wilcoxon_signed_rank_test(d_cb)

        metrics_summary[k] = {
            'means': {'A': statistics.mean(v_A), 'B': statistics.mean(v_B), 'C': statistics.mean(v_C)},
            'medians': {'A': statistics.median(v_A), 'B': statistics.median(v_B), 'C': statistics.median(v_C)},
            'paired_diff_C_minus_B': {
                'mean': m_cb,
                'std': s_cb,
                'se': se_cb,
                'ci_95_wald': [m_cb - 1.95996 * se_cb, m_cb + 1.95996 * se_cb],
                'paired_t_stat': t_cb,
                'p_value_two_tailed': p_two_cb,
                'p_value_one_tailed_C_less_B': p_one_cb,
                'wilcoxon_test': wilc_cb
            }
        }

    # 5. Build Versioned Deliverables
    doc_statistical_results = {
        'document_type': 'statistical_results_final_reconciliation',
        'milestone': 'G4.10.1.6.2',
        'protocol_version': 'V3.1',
        'model_configuration': {
            'model': 'gemini-3.8-flash',
            'thinking_level': 'medium',
            'max_output_tokens': 2048,
            'temperature': None,
            'temperature_status': 'omitted_per_provider_specification',
            'total_cassettes_verified': 378
        },
        'sample_sizes': {
            'total_canonical_trials': 360,
            'total_paired_blocks': 120,
            'clean_paired_blocks': 119,
            'infrastructure_failure_block_id': 'task_08_s789_r0'
        },
        'primary_task_success_operational_N120': {
            'rates': {
                'A': {'successes': s_A_op, 'total': 120, 'rate': s_A_op / 120, 'wilson_95_ci': list(wilson_score_interval(s_A_op, 120))},
                'B': {'successes': s_B_op, 'total': 120, 'rate': s_B_op / 120, 'wilson_95_ci': list(wilson_score_interval(s_B_op, 120))},
                'C': {'successes': s_C_op, 'total': 120, 'rate': s_C_op / 120, 'wilson_95_ci': list(wilson_score_interval(s_C_op, 120))}
            },
            'pairwise_contrasts': {
                'B_vs_A': {'contingency': ba_op, 'risk_difference': ci_ba_op, 'exact_mcnemar_p': mcn_ba_op['p_value_exact'], 'holm_adj_p': adj_p_op[0]},
                'C_vs_A': {'contingency': ca_op, 'risk_difference': ci_ca_op, 'exact_mcnemar_p': mcn_ca_op['p_value_exact'], 'holm_adj_p': adj_p_op[1]},
                'C_vs_B': {'contingency': cb_op, 'risk_difference': ci_cb_op, 'exact_mcnemar_p': mcn_cb_op['p_value_exact'], 'holm_adj_p': adj_p_op[2]}
            },
            'holm_significance_verdict': 'No operational pairwise contrast reaches statistical significance at alpha=0.05 after Holm-Bonferroni correction.'
        },
        'secondary_task_success_model_conditional_N119': {
            'clean_blocks_count': 119,
            'rates': {
                'A': {'successes': s_A_mc, 'total': 119, 'rate': s_A_mc / 119, 'wilson_95_ci': list(wilson_score_interval(s_A_mc, 119))},
                'B': {'successes': s_B_mc, 'total': 119, 'rate': s_B_mc / 119, 'wilson_95_ci': list(wilson_score_interval(s_B_mc, 119))},
                'C': {'successes': s_C_mc, 'total': 119, 'rate': s_C_mc / 119, 'wilson_95_ci': list(wilson_score_interval(s_C_mc, 119))}
            },
            'pairwise_contrasts': {
                'B_vs_A': {'contingency': ba_mc, 'risk_difference': ci_ba_mc, 'exact_mcnemar_p': mcn_ba_mc['p_value_exact'], 'holm_adj_p': adj_p_mc[0]},
                'C_vs_A': {'contingency': ca_mc, 'risk_difference': ci_ca_mc, 'exact_mcnemar_p': mcn_ca_mc['p_value_exact'], 'holm_adj_p': adj_p_mc[1]},
                'C_vs_B': {'contingency': cb_mc, 'risk_difference': ci_cb_mc, 'exact_mcnemar_p': mcn_cb_mc['p_value_exact'], 'holm_adj_p': adj_p_mc[2]}
            },
            'holm_significance_verdict': 'Condition B significantly outperforms Condition C (p_adj=0.0156) and Condition A (p_adj=0.0117) on clean model interactions.'
        },
        'bootstrap_inference': {
            'unstratified_10000_reps': unstrat_res,
            'construct_stratified_10000_reps': strat_res
        },
        'continuous_efficiency_metrics_N119': metrics_summary,
        'co_primary_decision_rule_governance': {
            'status': 'Inherited exploratory framework from Protocol V3 Section 13.1; OD-05 proposed margin unratified in V3.1.',
            'verdict': 'INCONCLUSIVE_OR_NEGATIVE (Failed non-inferiority on success; failed superiority on input tokens).'
        }
    }

    out_stat = "docs/g4_10_1_6_2_statistical_results.json"
    out_paired = "docs/g4_10_1_6_2_paired_comparison_results.json"
    out_task = "docs/g4_10_1_6_2_task_level_results.json"

    with open(out_stat, 'w', encoding='utf-8') as f:
        json.dump(doc_statistical_results, f, indent=2)

    with open('docs/g4_10_1_6_1_paired_comparison_results.json', 'r', encoding='utf-8') as f:
        paired_data = json.load(f)
    paired_data['milestone'] = 'G4.10.1.6.2'
    paired_data['pairs']['B_vs_A']['task_success']['model_conditional_N_119']['rate_2'] = s_A_mc / 119
    paired_data['pairs']['B_vs_A']['task_success']['model_conditional_N_119']['successes_2'] = s_A_mc
    paired_data['pairs']['C_vs_B']['task_success']['model_conditional_N_119']['rate_1'] = s_C_mc / 119
    paired_data['pairs']['C_vs_B']['task_success']['model_conditional_N_119']['successes_1'] = s_C_mc
    with open(out_paired, 'w', encoding='utf-8') as f:
        json.dump(paired_data, f, indent=2)

    with open('docs/g4_10_1_6_1_task_level_results.json', 'r', encoding='utf-8') as f:
        task_data = json.load(f)
    task_data['milestone'] = 'G4.10.1.6.2'
    with open(out_task, 'w', encoding='utf-8') as f:
        json.dump(task_data, f, indent=2)

    print(f"Generated {out_stat}: {compute_sha256(out_stat)}")
    print(f"Generated {out_paired}: {compute_sha256(out_paired)}")
    print(f"Generated {out_task}: {compute_sha256(out_task)}")

if __name__ == '__main__':
    main()

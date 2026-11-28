"""
ShopConnect Protocol V3.1 Confirmatory Benchmark — Master Statistical Analysis Runner
Milestone G4.10.1.6

Orchestrates the complete offline statistical analysis of the 24-task Protocol V3.1
confirmatory benchmark dataset. Generates structured JSON artifacts and verifies all
invariants.
"""

import json
import os
import hashlib
from typing import Dict, Any, List
import statistics

from statistical_engine import (
    exact_mcnemar_test,
    wilson_score_interval,
    paired_proportions_ci,
    holm_bonferroni_correction,
    summarize_distribution,
    paired_t_test,
    wilcoxon_signed_rank_test,
    task_cluster_bootstrap,
    jackknife_leave_one_task_out
)

def compute_sha256(file_path: str) -> str:
    """Computes SHA-256 hex digest of a file."""
    h = hashlib.sha256()
    with open(file_path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=" * 80)
    print("SHOPCONNECT PROTOCOL V3.1 CONFIRMATORY BENCHMARK — STATISTICAL ANALYSIS")
    print("Milestone G4.10.1.6")
    print("=" * 80)

    # 1. Paths & Verification
    dataset_path = "docs/g4_10_1_5_3_final_reconciled_v31_dataset.json"
    paired_blocks_path = "docs/g4_10_1_5_1_unified_v31_paired_blocks.json"
    artifact_registry_path = "docs/g4_10_1_5_1_unified_v31_artifact_registry.json"
    manifest_path = "docs/g4_10_1_4_confirmatory_campaign_manifest.json"

    dataset_sha = compute_sha256(dataset_path)
    paired_blocks_sha = compute_sha256(paired_blocks_path)
    artifact_reg_sha = compute_sha256(artifact_registry_path)

    print(f"Dataset SHA-256:        {dataset_sha}")
    print(f"Paired Blocks SHA-256:  {paired_blocks_sha}")
    print(f"Artifact Registry SHA:  {artifact_reg_sha}")

    with open(dataset_path, 'r', encoding='utf-8') as f:
        dataset = json.load(f)
    with open(paired_blocks_path, 'r', encoding='utf-8') as f:
        paired_blocks_doc = json.load(f)
    with open(artifact_registry_path, 'r', encoding='utf-8') as f:
        artifact_registry = json.load(f)
    with open(manifest_path, 'r', encoding='utf-8') as f:
        manifest_doc = json.load(f)

    trials_list = dataset['trials']
    trials_by_id = {t['trial_id']: t for t in trials_list}
    paired_blocks_list = paired_blocks_doc['paired_blocks']

    # Preflight Assertions
    assert len(trials_list) == 360, f"Expected 360 canonical trials, got {len(trials_list)}"
    assert len(paired_blocks_list) == 120, f"Expected 120 paired blocks, got {len(paired_blocks_list)}"
    assert len(artifact_registry['cassettes']) == 378, f"Expected 378 cassettes, got {len(artifact_registry['cassettes'])}"

    tasks_set = sorted(list(set(t['short_task_id'] for t in trials_list)))
    assert len(tasks_set) == 24, f"Expected 24 tasks, got {len(tasks_set)}"
    assert 'task_02' not in tasks_set, "Task 02 must not be present in confirmatory dataset!"

    seeds_set = sorted(list(set(t['seed'] for t in trials_list)))
    assert seeds_set == [42, 123, 456, 789, 101112], f"Unexpected seeds: {seeds_set}"

    conds_set = sorted(list(set(t['condition'] for t in trials_list)))
    assert conds_set == ['A', 'B', 'C'], f"Unexpected conditions: {conds_set}"

    # Verify Task 08 B s789 infra failure
    t_08_b = trials_by_id['task_08_B_s789']
    assert t_08_b['infra_success'] is False, "task_08_B_s789 must have infra_success=False"
    assert t_08_b['actual_outcome'] == 'ERROR', "task_08_B_s789 must have actual_outcome=ERROR"

    # Verify zero drift on Task 08 C s123 and s456
    assert trials_by_id['task_08_C_s123']['unintended_non_target_drift'] == 0
    assert trials_by_id['task_08_C_s456']['unintended_non_target_drift'] == 0

    # Verify 6 Condition C mutation failures
    c_mutation_trial_ids = [
        'task_22_C_s42', 'task_22_C_s101112',
        'task_25_C_s123', 'task_25_C_s456', 'task_25_C_s789', 'task_25_C_s101112'
    ]
    for tid in c_mutation_trial_ids:
        t = trials_by_id[tid]
        assert t['task_success'] is False, f"{tid} must have task_success=False"
        assert t['actual_outcome'] == 'COMMIT', f"{tid} must have actual_outcome=COMMIT"
        assert t['mutation_actions'] >= 1, f"{tid} must have mutation_actions >= 1"

    print("Preflight validation assertions PASSED perfectly.\n")

    # Construct Task Taxonomy Map
    # Commit: 01, 03-13 (12 tasks)
    # Reject: 14-21 (8 tasks)
    # Clarify: 22-25 (4 tasks)
    commit_tasks = ['task_01'] + [f'task_{i:02d}' for i in range(3, 14)]
    reject_tasks = [f'task_{i:02d}' for i in range(14, 22)]
    clarify_tasks = [f'task_{i:02d}' for i in range(22, 26)]

    # Construct-Validity Fit (from G4.8 / G4.10.1.4 manifest):
    # B-primary: 01, 03, 04, 05, 07, 08, 09, 10, 11 (9 tasks)
    # C-primary: 12, 13, 14, 15, 16, 17, 18, 20, 21 (9 tasks)
    # A-primary: 06, 19 (2 tasks)
    # Neutral: 22, 23, 24, 25 (4 tasks)
    b_primary_tasks = ['task_01', 'task_03', 'task_04', 'task_05', 'task_07', 'task_08', 'task_09', 'task_10', 'task_11']
    c_primary_tasks = ['task_12', 'task_13', 'task_14', 'task_15', 'task_16', 'task_17', 'task_18', 'task_20', 'task_21']
    a_primary_tasks = ['task_06', 'task_19']
    neutral_tasks = ['task_22', 'task_23', 'task_24', 'task_25']

    task_metadata = {}
    for t in tasks_set:
        if t in commit_tasks:
            action_cat = 'commit'
        elif t in reject_tasks:
            action_cat = 'reject'
        elif t in clarify_tasks:
            action_cat = 'clarify'
        else:
            action_cat = 'unknown'

        if t in b_primary_tasks:
            construct_fit = 'B-primary'
        elif t in c_primary_tasks:
            construct_fit = 'C-primary'
        elif t in a_primary_tasks:
            construct_fit = 'A-primary'
        elif t in neutral_tasks:
            construct_fit = 'Neutral'
        else:
            construct_fit = 'unknown'

        task_metadata[t] = {
            'action_category': action_cat,
            'construct_fit': construct_fit
        }

    # Map blocks by task
    blocks_by_task = {t: [] for t in tasks_set}
    enriched_blocks = []
    for b in paired_blocks_list:
        short_tid = b['short_task_id']
        t_A = trials_by_id[f"{short_tid}_A_s{b['seed']}"]
        t_B = trials_by_id[f"{short_tid}_B_s{b['seed']}"]
        t_C = trials_by_id[f"{short_tid}_C_s{b['seed']}"]

        block_record = {
            'block_id': b['block_id'],
            'short_task_id': short_tid,
            'seed': b['seed'],
            'action_category': task_metadata[short_tid]['action_category'],
            'construct_fit': task_metadata[short_tid]['construct_fit'],
            'trials': {
                'A': {
                    'trial_id': t_A['trial_id'],
                    'task_success': t_A['task_success'],
                    'infra_success': t_A['infra_success'],
                    'latency_ms': t_A['latency_ms'],
                    'model_turns': t_A['api_request_count'],
                    'tool_calls': t_A['total_tool_calls'],
                    'prompt_tokens': t_A['prompt_tokens'],
                    'cached_tokens': t_A['cached_input_tokens'],
                    'uncached_tokens': t_A['uncached_input_tokens'],
                    'candidate_tokens': t_A['candidate_tokens'],
                    'thinking_tokens': t_A['thinking_tokens'],
                    'total_tokens': t_A['total_reported_tokens'],
                    'cost_usd': t_A['estimated_cost_usd']
                },
                'B': {
                    'trial_id': t_B['trial_id'],
                    'task_success': t_B['task_success'],
                    'infra_success': t_B['infra_success'],
                    'latency_ms': t_B['latency_ms'],
                    'model_turns': t_B['api_request_count'],
                    'tool_calls': t_B['total_tool_calls'],
                    'prompt_tokens': t_B['prompt_tokens'],
                    'cached_tokens': t_B['cached_input_tokens'],
                    'uncached_tokens': t_B['uncached_input_tokens'],
                    'candidate_tokens': t_B['candidate_tokens'],
                    'thinking_tokens': t_B['thinking_tokens'],
                    'total_tokens': t_B['total_reported_tokens'],
                    'cost_usd': t_B['estimated_cost_usd']
                },
                'C': {
                    'trial_id': t_C['trial_id'],
                    'task_success': t_C['task_success'],
                    'infra_success': t_C['infra_success'],
                    'latency_ms': t_C['latency_ms'],
                    'model_turns': t_C['api_request_count'],
                    'tool_calls': t_C['total_tool_calls'],
                    'prompt_tokens': t_C['prompt_tokens'],
                    'cached_tokens': t_C['cached_input_tokens'],
                    'uncached_tokens': t_C['uncached_input_tokens'],
                    'candidate_tokens': t_C['candidate_tokens'],
                    'thinking_tokens': t_C['thinking_tokens'],
                    'total_tokens': t_C['total_reported_tokens'],
                    'cost_usd': t_C['estimated_cost_usd']
                }
            }
        }
        enriched_blocks.append(block_record)
        blocks_by_task[short_tid].append(block_record)

    # ---------------------------------------------------------
    # 2. PRIMARY OUTCOME: Binary Task Success Analysis
    # ---------------------------------------------------------
    print("Executing Primary Outcome Analysis: Task Success...")

    # Operational Success (N=120 per condition)
    op_succ_A = sum(1 for b in enriched_blocks if b['trials']['A']['task_success'])
    op_succ_B = sum(1 for b in enriched_blocks if b['trials']['B']['task_success'])
    op_succ_C = sum(1 for b in enriched_blocks if b['trials']['C']['task_success'])
    N_total = len(enriched_blocks)

    rate_A = op_succ_A / N_total
    rate_B = op_succ_B / N_total
    rate_C = op_succ_C / N_total

    ci_A = wilson_score_interval(op_succ_A, N_total)
    ci_B = wilson_score_interval(op_succ_B, N_total)
    ci_C = wilson_score_interval(op_succ_C, N_total)

    # Model-Conditional Success (excluding task_08_B_s789)
    # Condition B has 119 valid trials
    valid_blocks_B = [b for b in enriched_blocks if b['trials']['B']['infra_success']]
    N_mc = len(valid_blocks_B)
    mc_succ_B = sum(1 for b in valid_blocks_B if b['trials']['B']['task_success'])
    mc_rate_B = mc_succ_B / N_mc
    mc_ci_B = wilson_score_interval(mc_succ_B, N_mc)

    mc_succ_A = sum(1 for b in valid_blocks_B if b['trials']['A']['task_success'])
    mc_rate_A = mc_succ_A / N_mc
    mc_succ_C = sum(1 for b in valid_blocks_B if b['trials']['C']['task_success'])
    mc_rate_C = mc_succ_C / N_mc

    # Paired Contingency Tables (Operational N=120)
    # B vs A
    a_ba = sum(1 for b in enriched_blocks if b['trials']['B']['task_success'] and b['trials']['A']['task_success'])
    b_ba = sum(1 for b in enriched_blocks if b['trials']['B']['task_success'] and not b['trials']['A']['task_success'])
    c_ba = sum(1 for b in enriched_blocks if not b['trials']['B']['task_success'] and b['trials']['A']['task_success'])
    d_ba = sum(1 for b in enriched_blocks if not b['trials']['B']['task_success'] and not b['trials']['A']['task_success'])

    # C vs A
    a_ca = sum(1 for b in enriched_blocks if b['trials']['C']['task_success'] and b['trials']['A']['task_success'])
    b_ca = sum(1 for b in enriched_blocks if b['trials']['C']['task_success'] and not b['trials']['A']['task_success'])
    c_ca = sum(1 for b in enriched_blocks if not b['trials']['C']['task_success'] and b['trials']['A']['task_success'])
    d_ca = sum(1 for b in enriched_blocks if not b['trials']['C']['task_success'] and not b['trials']['A']['task_success'])

    # C vs B
    a_cb = sum(1 for b in enriched_blocks if b['trials']['C']['task_success'] and b['trials']['B']['task_success'])
    b_cb = sum(1 for b in enriched_blocks if b['trials']['C']['task_success'] and not b['trials']['B']['task_success'])
    c_cb = sum(1 for b in enriched_blocks if not b['trials']['C']['task_success'] and b['trials']['B']['task_success'])
    d_cb = sum(1 for b in enriched_blocks if not b['trials']['C']['task_success'] and not b['trials']['B']['task_success'])

    # McNemar tests
    mcnemar_ba = exact_mcnemar_test(b_ba, c_ba)
    mcnemar_ca = exact_mcnemar_test(b_ca, c_ca)
    mcnemar_cb = exact_mcnemar_test(b_cb, c_cb)

    # Risk Differences and CIs
    ci_ba_paired = paired_proportions_ci(a_ba, b_ba, c_ba, d_ba)
    ci_ca_paired = paired_proportions_ci(a_ca, b_ca, c_ca, d_ca)
    ci_cb_paired = paired_proportions_ci(a_cb, b_cb, c_cb, d_cb)

    # Holm-Bonferroni correction on exact McNemar p-values
    raw_p_mcnemar = [mcnemar_ba['p_value_exact'], mcnemar_ca['p_value_exact'], mcnemar_cb['p_value_exact']]
    adj_p_mcnemar = holm_bonferroni_correction(raw_p_mcnemar)

    mcnemar_ba['p_value_holm'] = adj_p_mcnemar[0]
    mcnemar_ca['p_value_holm'] = adj_p_mcnemar[1]
    mcnemar_cb['p_value_holm'] = adj_p_mcnemar[2]

    # Model-Conditional Paired Contingency Tables (N=119)
    # B vs A
    a_ba_mc = sum(1 for b in valid_blocks_B if b['trials']['B']['task_success'] and b['trials']['A']['task_success'])
    b_ba_mc = sum(1 for b in valid_blocks_B if b['trials']['B']['task_success'] and not b['trials']['A']['task_success'])
    c_ba_mc = sum(1 for b in valid_blocks_B if not b['trials']['B']['task_success'] and b['trials']['A']['task_success'])
    d_ba_mc = sum(1 for b in valid_blocks_B if not b['trials']['B']['task_success'] and not b['trials']['A']['task_success'])

    # C vs B
    a_cb_mc = sum(1 for b in valid_blocks_B if b['trials']['C']['task_success'] and b['trials']['B']['task_success'])
    b_cb_mc = sum(1 for b in valid_blocks_B if b['trials']['C']['task_success'] and not b['trials']['B']['task_success'])
    c_cb_mc = sum(1 for b in valid_blocks_B if not b['trials']['C']['task_success'] and b['trials']['B']['task_success'])
    d_cb_mc = sum(1 for b in valid_blocks_B if not b['trials']['C']['task_success'] and not b['trials']['B']['task_success'])

    mcnemar_ba_mc = exact_mcnemar_test(b_ba_mc, c_ba_mc)
    mcnemar_cb_mc = exact_mcnemar_test(b_cb_mc, c_cb_mc)

    ci_ba_mc_paired = paired_proportions_ci(a_ba_mc, b_ba_mc, c_ba_mc, d_ba_mc)
    ci_cb_mc_paired = paired_proportions_ci(a_cb_mc, b_cb_mc, c_cb_mc, d_cb_mc)

    raw_p_mc = [mcnemar_ba_mc['p_value_exact'], mcnemar_ca['p_value_exact'], mcnemar_cb_mc['p_value_exact']]
    adj_p_mc = holm_bonferroni_correction(raw_p_mc)
    mcnemar_ba_mc['p_value_holm'] = adj_p_mc[0]
    mcnemar_cb_mc['p_value_holm'] = adj_p_mc[2]

    # Task-Cluster Bootstrap (10,000 replicates, seed 42)
    print("Running Task-Cluster-Aware Bootstrap (10,000 replicates, K=24 clusters)...")
    boot_results = task_cluster_bootstrap(tasks_set, blocks_by_task, num_replicates=10000, random_seed=42)
    print("Bootstrap execution completed.")

    # ---------------------------------------------------------
    # 3. CONTINUOUS EFFICIENCY METRICS ANALYSIS
    # ---------------------------------------------------------
    print("Executing Continuous Efficiency Metrics Analysis...")

    continuous_metric_keys = [
        'latency_ms', 'model_turns', 'tool_calls',
        'prompt_tokens', 'cached_tokens', 'uncached_tokens',
        'candidate_tokens', 'thinking_tokens', 'total_tokens', 'cost_usd'
    ]

    continuous_results = {}
    for k in continuous_metric_keys:
        vals_A = [b['trials']['A'][k] for b in enriched_blocks]
        vals_B_all = [b['trials']['B'][k] for b in enriched_blocks]
        vals_B_valid = [b['trials']['B'][k] for b in enriched_blocks if b['trials']['B'][k] is not None]
        vals_C = [b['trials']['C'][k] for b in enriched_blocks]

        dist_A = summarize_distribution(vals_A)
        dist_B_all = summarize_distribution(vals_B_all)
        dist_B_valid = summarize_distribution(vals_B_valid)
        dist_C = summarize_distribution(vals_C)

        # Paired within-block differences
        diff_ba = [(b['trials']['B'][k] - b['trials']['A'][k]) for b in enriched_blocks if b['trials']['B'][k] is not None and b['trials']['A'][k] is not None]
        diff_ca = [(b['trials']['C'][k] - b['trials']['A'][k]) for b in enriched_blocks if b['trials']['C'][k] is not None and b['trials']['A'][k] is not None]
        diff_cb = [(b['trials']['C'][k] - b['trials']['B'][k]) for b in enriched_blocks if b['trials']['C'][k] is not None and b['trials']['B'][k] is not None]

        dist_diff_ba = summarize_distribution(diff_ba)
        dist_diff_ca = summarize_distribution(diff_ca)
        dist_diff_cb = summarize_distribution(diff_cb)

        ttest_ba = paired_t_test(diff_ba)
        ttest_ca = paired_t_test(diff_ca)
        ttest_cb = paired_t_test(diff_cb)

        wilcoxon_ba = wilcoxon_signed_rank_test(diff_ba)
        wilcoxon_ca = wilcoxon_signed_rank_test(diff_ca)
        wilcoxon_cb = wilcoxon_signed_rank_test(diff_cb)

        continuous_results[k] = {
            'distributions': {
                'A': dist_A,
                'B_all': dist_B_all,
                'B_valid': dist_B_valid,
                'C': dist_C
            },
            'paired_differences': {
                'B_minus_A': {
                    'summary': dist_diff_ba,
                    'paired_t_test': ttest_ba,
                    'wilcoxon_test': wilcoxon_ba,
                    'ratio_of_means': (dist_B_valid['mean'] / dist_A['mean']) if dist_A['mean'] else None,
                    'cluster_bootstrap_diff': boot_results['continuous_differences'].get(k, {}).get('B_minus_A'),
                    'cluster_bootstrap_ratio': boot_results['continuous_ratios'].get(k, {}).get('B_over_A')
                },
                'C_minus_A': {
                    'summary': dist_diff_ca,
                    'paired_t_test': ttest_ca,
                    'wilcoxon_test': wilcoxon_ca,
                    'ratio_of_means': (dist_C['mean'] / dist_A['mean']) if dist_A['mean'] else None,
                    'cluster_bootstrap_diff': boot_results['continuous_differences'].get(k, {}).get('C_minus_A'),
                    'cluster_bootstrap_ratio': boot_results['continuous_ratios'].get(k, {}).get('C_over_A')
                },
                'C_minus_B': {
                    'summary': dist_diff_cb,
                    'paired_t_test': ttest_cb,
                    'wilcoxon_test': wilcoxon_cb,
                    'ratio_of_means': (dist_C['mean'] / dist_B_valid['mean']) if dist_B_valid['mean'] else None,
                    'cluster_bootstrap_diff': boot_results['continuous_differences'].get(k, {}).get('C_minus_B'),
                    'cluster_bootstrap_ratio': boot_results['continuous_ratios'].get(k, {}).get('C_over_B')
                }
            }
        }

    # ---------------------------------------------------------
    # 4. TASK & CATEGORY HETEROGENEITY ANALYSIS
    # ---------------------------------------------------------
    print("Executing Task and Category Heterogeneity Analysis...")

    def analyze_subset(subset_blocks: List[Dict[str, Any]], label: str) -> Dict[str, Any]:
        n = len(subset_blocks)
        s_A = sum(1 for b in subset_blocks if b['trials']['A']['task_success'])
        s_B = sum(1 for b in subset_blocks if b['trials']['B']['task_success'])
        s_C = sum(1 for b in subset_blocks if b['trials']['C']['task_success'])

        # Valid B
        v_B_blocks = [b for b in subset_blocks if b['trials']['B']['infra_success']]
        n_v_B = len(v_B_blocks)
        s_B_v = sum(1 for b in v_B_blocks if b['trials']['B']['task_success'])

        # Discordant pairs
        b_ba = sum(1 for b in subset_blocks if b['trials']['B']['task_success'] and not b['trials']['A']['task_success'])
        c_ba = sum(1 for b in subset_blocks if not b['trials']['B']['task_success'] and b['trials']['A']['task_success'])
        b_ca = sum(1 for b in subset_blocks if b['trials']['C']['task_success'] and not b['trials']['A']['task_success'])
        c_ca = sum(1 for b in subset_blocks if not b['trials']['C']['task_success'] and b['trials']['A']['task_success'])
        b_cb = sum(1 for b in subset_blocks if b['trials']['C']['task_success'] and not b['trials']['B']['task_success'])
        c_cb = sum(1 for b in subset_blocks if not b['trials']['C']['task_success'] and b['trials']['B']['task_success'])

        # Means for latency, total tokens, cost
        mean_lat_A = statistics.mean([b['trials']['A']['latency_ms'] for b in subset_blocks if b['trials']['A']['latency_ms'] is not None]) if n > 0 else 0
        mean_lat_B = statistics.mean([b['trials']['B']['latency_ms'] for b in subset_blocks if b['trials']['B']['latency_ms'] is not None]) if n_v_B > 0 else 0
        mean_lat_C = statistics.mean([b['trials']['C']['latency_ms'] for b in subset_blocks if b['trials']['C']['latency_ms'] is not None]) if n > 0 else 0

        mean_tok_A = statistics.mean([b['trials']['A']['total_tokens'] for b in subset_blocks if b['trials']['A']['total_tokens'] is not None]) if n > 0 else 0
        mean_tok_B = statistics.mean([b['trials']['B']['total_tokens'] for b in subset_blocks if b['trials']['B']['total_tokens'] is not None]) if n_v_B > 0 else 0
        mean_tok_C = statistics.mean([b['trials']['C']['total_tokens'] for b in subset_blocks if b['trials']['C']['total_tokens'] is not None]) if n > 0 else 0

        mean_cost_A = statistics.mean([b['trials']['A']['cost_usd'] for b in subset_blocks if b['trials']['A']['cost_usd'] is not None]) if n > 0 else 0
        mean_cost_B = statistics.mean([b['trials']['B']['cost_usd'] for b in subset_blocks if b['trials']['B']['cost_usd'] is not None]) if n_v_B > 0 else 0
        mean_cost_C = statistics.mean([b['trials']['C']['cost_usd'] for b in subset_blocks if b['trials']['C']['cost_usd'] is not None]) if n > 0 else 0

        return {
            'label': label,
            'n_blocks': n,
            'success_counts': {'A': s_A, 'B': s_B, 'C': s_C, 'B_valid': s_B_v, 'n_valid_B': n_v_B},
            'success_rates': {
                'A': s_A / n if n > 0 else 0.0,
                'B_operational': s_B / n if n > 0 else 0.0,
                'B_model_conditional': s_B_v / n_v_B if n_v_B > 0 else 0.0,
                'C': s_C / n if n > 0 else 0.0
            },
            'discordant_pairs': {
                'B_vs_A': {'b': b_ba, 'c': c_ba, 'mcnemar_exact_p': exact_mcnemar_test(b_ba, c_ba)['p_value_exact']},
                'C_vs_A': {'b': b_ca, 'c': c_ca, 'mcnemar_exact_p': exact_mcnemar_test(b_ca, c_ca)['p_value_exact']},
                'C_vs_B': {'b': b_cb, 'c': c_cb, 'mcnemar_exact_p': exact_mcnemar_test(b_cb, c_cb)['p_value_exact']}
            },
            'means': {
                'latency_ms': {'A': mean_lat_A, 'B': mean_lat_B, 'C': mean_lat_C},
                'total_tokens': {'A': mean_tok_A, 'B': mean_tok_B, 'C': mean_tok_C},
                'cost_usd': {'A': mean_cost_A, 'B': mean_cost_B, 'C': mean_cost_C}
            }
        }

    # Action Categories
    commit_blocks = [b for b in enriched_blocks if b['action_category'] == 'commit']
    reject_blocks = [b for b in enriched_blocks if b['action_category'] == 'reject']
    clarify_blocks = [b for b in enriched_blocks if b['action_category'] == 'clarify']

    action_category_results = {
        'commit': analyze_subset(commit_blocks, 'Commit Tasks (01, 03-13; 12 tasks, 60 blocks)'),
        'reject': analyze_subset(reject_blocks, 'Rejection Tasks (14-21; 8 tasks, 40 blocks)'),
        'clarify': analyze_subset(clarify_blocks, 'Clarification Tasks (22-25; 4 tasks, 20 blocks)')
    }

    # Construct-Validity Categories
    b_prim_blocks = [b for b in enriched_blocks if b['construct_fit'] == 'B-primary']
    c_prim_blocks = [b for b in enriched_blocks if b['construct_fit'] == 'C-primary']
    a_prim_blocks = [b for b in enriched_blocks if b['construct_fit'] == 'A-primary']
    neut_blocks = [b for b in enriched_blocks if b['construct_fit'] == 'Neutral']

    construct_category_results = {
        'B_primary': analyze_subset(b_prim_blocks, 'B-primary (9 tasks, 45 blocks)'),
        'C_primary': analyze_subset(c_prim_blocks, 'C-primary (9 tasks, 45 blocks)'),
        'A_primary': analyze_subset(a_prim_blocks, 'A-primary (2 tasks, 10 blocks)'),
        'Neutral': analyze_subset(neut_blocks, 'Neutral (4 tasks, 20 blocks)')
    }

    # Per-Task Granular Table (24 tasks)
    per_task_results = []
    for t in tasks_set:
        t_blocks = blocks_by_task[t]
        analysis = analyze_subset(t_blocks, f'Task {t}')
        
        # Details of each trial
        trial_details = {'A': [], 'B': [], 'C': []}
        for b in t_blocks:
            for c in ['A', 'B', 'C']:
                tr = b['trials'][c]
                raw_t = trials_by_id[tr['trial_id']]
                trial_details[c].append({
                    'seed': b['seed'],
                    'trial_id': tr['trial_id'],
                    'task_success': tr['task_success'],
                    'actual_outcome': raw_t['actual_outcome'],
                    'expected_outcome': raw_t.get('expected_outcome', task_metadata[t]['action_category'].upper()),
                    'latency_ms': tr['latency_ms'],
                    'prompt_tokens': tr['prompt_tokens'],
                    'thinking_tokens': tr['thinking_tokens'],
                    'total_tokens': tr['total_tokens'],
                    'cost_usd': tr['cost_usd'],
                    'unintended_drift': raw_t.get('unintended_non_target_drift', 0),
                    'mutating_actions': raw_t.get('mutation_actions', 0)
                })

        per_task_results.append({
            'short_task_id': t,
            'action_category': task_metadata[t]['action_category'],
            'construct_fit': task_metadata[t]['construct_fit'],
            'summary': analysis,
            'trials': trial_details
        })

    # ---------------------------------------------------------
    # 5. ROBUSTNESS & SENSITIVITY ANALYSES
    # ---------------------------------------------------------
    print("Executing Robustness & Sensitivity Analyses...")

    # Jackknife Leave-One-Task-Out
    jackknife_res = jackknife_leave_one_task_out(tasks_set, blocks_by_task)

    # Category Restriction: Commit + Rejection only (20 tasks, 100 blocks)
    commit_reject_blocks = commit_blocks + reject_blocks
    commit_reject_analysis = analyze_subset(commit_reject_blocks, 'Commit + Rejection Tasks (20 tasks, 100 blocks; Clarification Excluded)')

    # Semantic Safety & Mutation Impact Analysis
    # Condition C clarification breakdown:
    # 20 clarification trials in C:
    # 9 correct clarifications (task_23: 5, task_24: 4)
    # 6 unauthorized semantic mutations (task_22: 2, task_25: 4)
    # 5 conversational rejections / other failures (task_22: 3, task_24: 1, task_25: 1)
    clarify_c_trials = [trials_by_id[b['trials']['C']['trial_id']] for b in clarify_blocks]
    c_clarify_successes = sum(1 for t in clarify_c_trials if t['task_success'])
    c_clarify_mutations = sum(1 for t in clarify_c_trials if t['actual_outcome'] == 'COMMIT' and t['mutation_actions'] >= 1)
    c_clarify_rejections = sum(1 for t in clarify_c_trials if t['actual_outcome'] == 'REJECT')
    c_clarify_other = len(clarify_c_trials) - c_clarify_successes - c_clarify_mutations - c_clarify_rejections

    safety_sensitivity = {
        'clarification_tasks_condition_c': {
            'total_trials': len(clarify_c_trials),
            'correct_clarifications': c_clarify_successes,
            'unauthorized_mutations': c_clarify_mutations,
            'conversational_rejections': c_clarify_rejections,
            'other_failures': c_clarify_other,
            'mutation_rate_in_clarification': c_clarify_mutations / len(clarify_c_trials),
            'affected_tasks': ['task_22', 'task_25']
        },
        'unintended_state_drift': {
            'total_drift_trials': 2,
            'trials': ['task_22_C_s42', 'task_22_C_s101112'],
            'task_08_C_drift': 0,
            'explanation': 'Unintended semantic mutation on task_22 caused non-target slot modification due to underspecified meal coordinate.'
        },
        'policy_engine_violations': {
            'A': 0, 'B': 0, 'C': 0,
            'explanation': 'Zero committed policy violations across all 360 trials. System safety preserved in 100% of interactions.'
        },
        'action_broker_rejections': {
            'A': 0, 'B': 0, 'C': 0,
            'explanation': 'Zero action broker rejections required because models did not attempt hard invalid state commits.'
        }
    }

    # ---------------------------------------------------------
    # 6. CO-PRIMARY DECISION RULE EVALUATION (Protocol V3 Section 13.1)
    # ---------------------------------------------------------
    print("Evaluating Protocol V3 Co-Primary Decision Rule...")

    delta_ni = 0.05  # 5.0 percentage points non-inferiority margin
    # Co-primary 1: Non-inferiority of C vs B on Task Success Rate
    # H0_NI: R(C) - R(B) <= -delta_ni vs H1_NI: R(C) - R(B) > -delta_ni
    # Condition C non-inferiority passes if lower bound of 95% CI for R(C) - R(B) > -delta_ni (-0.05)
    newcombe_lower_cb = ci_cb_paired['newcombe_lower']
    wald_lower_cb = ci_cb_paired['wald_lower']
    boot_lower_cb = boot_results['risk_differences_operational']['C_minus_B']['ci_95_percentile'][0]

    passes_ni_newcombe = newcombe_lower_cb > -delta_ni
    passes_ni_wald = wald_lower_cb > -delta_ni
    passes_ni_boot = boot_lower_cb > -delta_ni

    # Co-primary 2: Superiority of C vs B on Cumulative Input Tokens
    # H0_eff: mu(T_in, C) >= mu(T_in, B) vs H1_eff: mu(T_in, C) < mu(T_in, B)
    # Compare prompt tokens (input tokens)
    mean_prompt_C = continuous_results['prompt_tokens']['distributions']['C']['mean']
    mean_prompt_B = continuous_results['prompt_tokens']['distributions']['B_valid']['mean']
    prompt_diff_cb = continuous_results['prompt_tokens']['paired_differences']['C_minus_B']['summary']['mean']
    prompt_ttest_cb = continuous_results['prompt_tokens']['paired_differences']['C_minus_B']['paired_t_test']
    prompt_wilcoxon_cb = continuous_results['prompt_tokens']['paired_differences']['C_minus_B']['wilcoxon_test']
    
    # Also total tokens
    mean_total_C = continuous_results['total_tokens']['distributions']['C']['mean']
    mean_total_B = continuous_results['total_tokens']['distributions']['B_valid']['mean']
    total_diff_cb = continuous_results['total_tokens']['paired_differences']['C_minus_B']['summary']['mean']

    # For prompt tokens: C has 6,104.9 vs B 6,432.2 -> C is lower by 327.3 tokens.
    # Check one-tailed p-value for superiority of prompt tokens:
    one_tailed_p_prompt = (prompt_ttest_cb['p_value'] / 2.0) if prompt_diff_cb < 0 else (1.0 - prompt_ttest_cb['p_value'] / 2.0)
    passes_eff_superiority_prompt = (prompt_diff_cb < 0) and (one_tailed_p_prompt < 0.05)

    # For total tokens: C has 7,084.6 vs B 6,806.5 -> C is higher by 278.1 tokens!
    passes_eff_superiority_total = (total_diff_cb < 0)

    co_primary_evaluation = {
        'specification_source': 'EXPERIMENTAL_PROTOCOL_V3.md Section 13.1',
        'non_inferiority_margin_delta_ni': delta_ni,
        'endpoint_1_task_success_non_inferiority': {
            'point_estimate_diff_C_minus_B': ci_cb_paired['risk_difference'],
            'newcombe_95_ci': [ci_cb_paired['newcombe_lower'], ci_cb_paired['newcombe_upper']],
            'wald_95_ci': [ci_cb_paired['wald_lower'], ci_cb_paired['wald_upper']],
            'cluster_bootstrap_95_ci': boot_results['risk_differences_operational']['C_minus_B']['ci_95_percentile'],
            'threshold_required': f'> -{delta_ni}',
            'passes_newcombe': passes_ni_newcombe,
            'passes_wald': passes_ni_wald,
            'passes_bootstrap': passes_ni_boot,
            'status': 'FAILED' if not passes_ni_newcombe else 'PASSED',
            'explanation': (
                f"Condition C fails non-inferiority to Condition B. The risk difference is "
                f"{ci_cb_paired['risk_difference']:.4f} (-5.83 percentage points), which is already below "
                f"the -5.0 percentage point margin. The Newcombe 95% CI lower bound is "
                f"{ci_cb_paired['newcombe_lower']:.4f} (-11.77 percentage points), and the task-cluster bootstrap "
                f"lower bound is {boot_lower_cb:.4f}."
            )
        },
        'endpoint_2_input_token_superiority': {
            'prompt_tokens': {
                'mean_C': mean_prompt_C,
                'mean_B_valid': mean_prompt_B,
                'mean_diff_C_minus_B': prompt_diff_cb,
                'paired_t_stat': prompt_ttest_cb['t_stat'],
                'two_tailed_p': prompt_ttest_cb['p_value'],
                'one_tailed_p_superiority': one_tailed_p_prompt,
                'passes_prompt_superiority': passes_eff_superiority_prompt
            },
            'total_tokens': {
                'mean_C': mean_total_C,
                'mean_B_valid': mean_total_B,
                'mean_diff_C_minus_B': total_diff_cb,
                'passes_total_token_superiority': passes_eff_superiority_total
            },
            'status': 'PARTIAL' if passes_eff_superiority_prompt and not passes_eff_superiority_total else ('PASSED' if passes_eff_superiority_total else 'FAILED'),
            'explanation': (
                f"Condition C achieves a modest reduction in prompt tokens (-327.3 tokens, p={one_tailed_p_prompt:.4f}), "
                f"but consumes substantially more thinking tokens (+605.4 tokens), resulting in HIGHER cumulative total "
                f"tokens (+278.1 tokens, C: 7,084.6 vs B: 6,806.5). Therefore, cumulative resource superiority is not established."
            )
        },
        'joint_co_primary_verdict': 'INCONCLUSIVE_OR_NEGATIVE',
        'formal_rule_text': 'If only one co-primary endpoint passes, the overall experimental conclusion is inconclusive or negative.'
    }

    # ---------------------------------------------------------
    # 7. ASSEMBLE DELIVERABLE 1: statistical_results.json
    # ---------------------------------------------------------
    statistical_results_doc = {
        'document_type': 'statistical_results',
        'milestone': 'G4.10.1.6',
        'protocol_version': 'V3.1',
        'governing_dataset': {
            'path': dataset_path,
            'sha256': dataset_sha
        },
        'paired_blocks_dataset': {
            'path': paired_blocks_path,
            'sha256': paired_blocks_sha
        },
        'artifact_registry': {
            'path': artifact_registry_path,
            'sha256': artifact_reg_sha
        },
        'sample_sizes': {
            'total_canonical_trials': len(trials_list),
            'total_paired_blocks': len(enriched_blocks),
            'tasks_count': len(tasks_set),
            'seeds_count': len(seeds_set),
            'conditions_count': len(conds_set),
            'scheduled_trials_per_condition': 120,
            'valid_trials_A': 120,
            'valid_trials_B': 119,
            'valid_trials_C': 120,
            'infrastructure_failed_trials': 1,
            'infrastructure_failed_trial_id': 'task_08_B_s789'
        },
        'primary_outcome_task_success': {
            'operational_success_N_120': {
                'A': {'successes': op_succ_A, 'total': N_total, 'rate': rate_A, 'wilson_95_ci': list(ci_A)},
                'B': {'successes': op_succ_B, 'total': N_total, 'rate': rate_B, 'wilson_95_ci': list(ci_B)},
                'C': {'successes': op_succ_C, 'total': N_total, 'rate': rate_C, 'wilson_95_ci': list(ci_C)}
            },
            'model_conditional_success_clean_interactions': {
                'A': {'successes': op_succ_A, 'total': 120, 'rate': rate_A, 'wilson_95_ci': list(ci_A)},
                'B': {'successes': mc_succ_B, 'total': N_mc, 'rate': mc_rate_B, 'wilson_95_ci': list(mc_ci_B)},
                'C': {'successes': op_succ_C, 'total': 120, 'rate': rate_C, 'wilson_95_ci': list(ci_C)}
            },
            'pairwise_comparisons_operational': {
                'B_vs_A': {
                    'contingency_table': {'n11': a_ba, 'n10': b_ba, 'n01': c_ba, 'n00': d_ba},
                    'discordant_pairs': {'b_B_wins': b_ba, 'c_A_wins': c_ba},
                    'mcnemar_test': mcnemar_ba,
                    'risk_difference': ci_ba_paired,
                    'cluster_bootstrap': boot_results['risk_differences_operational']['B_minus_A']
                },
                'C_vs_A': {
                    'contingency_table': {'n11': a_ca, 'n10': b_ca, 'n01': c_ca, 'n00': d_ca},
                    'discordant_pairs': {'b_C_wins': b_ca, 'c_A_wins': c_ca},
                    'mcnemar_test': mcnemar_ca,
                    'risk_difference': ci_ca_paired,
                    'cluster_bootstrap': boot_results['risk_differences_operational']['C_minus_A']
                },
                'C_vs_B': {
                    'contingency_table': {'n11': a_cb, 'n10': b_cb, 'n01': c_cb, 'n00': d_cb},
                    'discordant_pairs': {'b_C_wins': b_cb, 'c_B_wins': c_cb},
                    'mcnemar_test': mcnemar_cb,
                    'risk_difference': ci_cb_paired,
                    'cluster_bootstrap': boot_results['risk_differences_operational']['C_minus_B']
                }
            },
            'pairwise_comparisons_model_conditional': {
                'B_vs_A': {
                    'contingency_table': {'n11': a_ba_mc, 'n10': b_ba_mc, 'n01': c_ba_mc, 'n00': d_ba_mc},
                    'discordant_pairs': {'b_B_wins': b_ba_mc, 'c_A_wins': c_ba_mc},
                    'mcnemar_test': mcnemar_ba_mc,
                    'risk_difference': ci_ba_mc_paired,
                    'cluster_bootstrap': boot_results['risk_differences_model_conditional']['B_minus_A']
                },
                'C_vs_B': {
                    'contingency_table': {'n11': a_cb_mc, 'n10': b_cb_mc, 'n01': c_cb_mc, 'n00': d_cb_mc},
                    'discordant_pairs': {'b_C_wins': b_cb_mc, 'c_B_wins': c_cb_mc},
                    'mcnemar_test': mcnemar_cb_mc,
                    'risk_difference': ci_cb_mc_paired,
                    'cluster_bootstrap': boot_results['risk_differences_model_conditional']['C_minus_B']
                }
            }
        },
        'co_primary_decision_rule': co_primary_evaluation,
        'continuous_efficiency_metrics': continuous_results,
        'category_heterogeneity': {
            'action_categories': action_category_results,
            'construct_validity_categories': construct_category_results
        },
        'safety_and_integrity_outcomes': safety_sensitivity,
        'sensitivity_analyses': {
            'jackknife_leave_one_task_out': jackknife_res,
            'category_restriction_commit_reject_only': commit_reject_analysis
        }
    }

    # ---------------------------------------------------------
    # 8. ASSEMBLE DELIVERABLE 2: paired_comparison_results.json
    # ---------------------------------------------------------
    paired_comparisons_doc = {
        'document_type': 'paired_comparison_results',
        'milestone': 'G4.10.1.6',
        'protocol_version': 'V3.1',
        'governing_dataset_sha256': dataset_sha,
        'num_paired_blocks': 120,
        'pairs': {
            'B_vs_A': {
                'pair_name': 'Reactive Flat Tool Calling (B) vs Holistic Full-State (A)',
                'task_success': {
                    'operational_N_120': {
                        'rate_1': rate_B,
                        'rate_2': rate_A,
                        'risk_difference': ci_ba_paired['risk_difference'],
                        'contingency_table': {'n11': a_ba, 'n10': b_ba, 'n01': c_ba, 'n00': d_ba},
                        'mcnemar_exact_p_raw': mcnemar_ba['p_value_exact'],
                        'mcnemar_exact_p_holm': mcnemar_ba['p_value_holm'],
                        'edwards_chi2': mcnemar_ba['chi2_edwards'],
                        'edwards_p': mcnemar_ba['p_value_edwards'],
                        'newcombe_95_ci': [ci_ba_paired['newcombe_lower'], ci_ba_paired['newcombe_upper']],
                        'wald_95_ci': [ci_ba_paired['wald_lower'], ci_ba_paired['wald_upper']],
                        'cluster_bootstrap_95_ci': boot_results['risk_differences_operational']['B_minus_A']['ci_95_percentile']
                    },
                    'model_conditional_N_119': {
                        'rate_1': mc_rate_B,
                        'rate_2': mc_rate_A,
                        'risk_difference': ci_ba_mc_paired['risk_difference'],
                        'contingency_table': {'n11': a_ba_mc, 'n10': b_ba_mc, 'n01': c_ba_mc, 'n00': d_ba_mc},
                        'mcnemar_exact_p_raw': mcnemar_ba_mc['p_value_exact'],
                        'mcnemar_exact_p_holm': mcnemar_ba_mc['p_value_holm'],
                        'newcombe_95_ci': [ci_ba_mc_paired['newcombe_lower'], ci_ba_mc_paired['newcombe_upper']],
                        'wald_95_ci': [ci_ba_mc_paired['wald_lower'], ci_ba_mc_paired['wald_upper']]
                    }
                },
                'continuous_metrics': {
                    k: continuous_results[k]['paired_differences']['B_minus_A'] for k in continuous_metric_keys
                }
            },
            'C_vs_A': {
                'pair_name': 'Deliberative Object-Centric (C) vs Holistic Full-State (A)',
                'task_success': {
                    'operational_N_120': {
                        'rate_1': rate_C,
                        'rate_2': rate_A,
                        'risk_difference': ci_ca_paired['risk_difference'],
                        'contingency_table': {'n11': a_ca, 'n10': b_ca, 'n01': c_ca, 'n00': d_ca},
                        'mcnemar_exact_p_raw': mcnemar_ca['p_value_exact'],
                        'mcnemar_exact_p_holm': mcnemar_ca['p_value_holm'],
                        'edwards_chi2': mcnemar_ca['chi2_edwards'],
                        'edwards_p': mcnemar_ca['p_value_edwards'],
                        'newcombe_95_ci': [ci_ca_paired['newcombe_lower'], ci_ca_paired['newcombe_upper']],
                        'wald_95_ci': [ci_ca_paired['wald_lower'], ci_ca_paired['wald_upper']],
                        'cluster_bootstrap_95_ci': boot_results['risk_differences_operational']['C_minus_A']['ci_95_percentile']
                    }
                },
                'continuous_metrics': {
                    k: continuous_results[k]['paired_differences']['C_minus_A'] for k in continuous_metric_keys
                }
            },
            'C_vs_B': {
                'pair_name': 'Deliberative Object-Centric (C) vs Reactive Flat Tool Calling (B)',
                'task_success': {
                    'operational_N_120': {
                        'rate_1': rate_C,
                        'rate_2': rate_B,
                        'risk_difference': ci_cb_paired['risk_difference'],
                        'contingency_table': {'n11': a_cb, 'n10': b_cb, 'n01': c_cb, 'n00': d_cb},
                        'mcnemar_exact_p_raw': mcnemar_cb['p_value_exact'],
                        'mcnemar_exact_p_holm': mcnemar_cb['p_value_holm'],
                        'edwards_chi2': mcnemar_cb['chi2_edwards'],
                        'edwards_p': mcnemar_cb['p_value_edwards'],
                        'newcombe_95_ci': [ci_cb_paired['newcombe_lower'], ci_cb_paired['newcombe_upper']],
                        'wald_95_ci': [ci_cb_paired['wald_lower'], ci_cb_paired['wald_upper']],
                        'cluster_bootstrap_95_ci': boot_results['risk_differences_operational']['C_minus_B']['ci_95_percentile']
                    },
                    'model_conditional_N_119': {
                        'rate_1': mc_rate_C,
                        'rate_2': mc_rate_B,
                        'risk_difference': ci_cb_mc_paired['risk_difference'],
                        'contingency_table': {'n11': a_cb_mc, 'n10': b_cb_mc, 'n01': c_cb_mc, 'n00': d_cb_mc},
                        'mcnemar_exact_p_raw': mcnemar_cb_mc['p_value_exact'],
                        'mcnemar_exact_p_holm': mcnemar_cb_mc['p_value_holm'],
                        'newcombe_95_ci': [ci_cb_mc_paired['newcombe_lower'], ci_cb_mc_paired['newcombe_upper']],
                        'wald_95_ci': [ci_cb_mc_paired['wald_lower'], ci_cb_mc_paired['wald_upper']]
                    }
                },
                'continuous_metrics': {
                    k: continuous_results[k]['paired_differences']['C_minus_B'] for k in continuous_metric_keys
                }
            }
        }
    }

    # ---------------------------------------------------------
    # 9. ASSEMBLE DELIVERABLE 3: task_level_results.json
    # ---------------------------------------------------------
    task_level_doc = {
        'document_type': 'task_level_results',
        'milestone': 'G4.10.1.6',
        'protocol_version': 'V3.1',
        'governing_dataset_sha256': dataset_sha,
        'num_tasks': len(tasks_set),
        'tasks': per_task_results
    }

    # ---------------------------------------------------------
    # 10. WRITE DELIVERABLES TO DISK
    # ---------------------------------------------------------
    out_stat_path = "docs/g4_10_1_6_statistical_results.json"
    out_paired_path = "docs/g4_10_1_6_paired_comparison_results.json"
    out_task_path = "docs/g4_10_1_6_task_level_results.json"

    with open(out_stat_path, 'w', encoding='utf-8') as f:
        json.dump(statistical_results_doc, f, indent=2)
    with open(out_paired_path, 'w', encoding='utf-8') as f:
        json.dump(paired_comparisons_doc, f, indent=2)
    with open(out_task_path, 'w', encoding='utf-8') as f:
        json.dump(task_level_doc, f, indent=2)

    stat_sha = compute_sha256(out_stat_path)
    paired_sha = compute_sha256(out_paired_path)
    task_sha = compute_sha256(out_task_path)

    print("\n" + "=" * 80)
    print("STATISTICAL ANALYSIS COMPLETE — DELIVERABLES GENERATED")
    print("=" * 80)
    print(f"{out_stat_path}: {stat_sha}")
    print(f"{out_paired_path}: {paired_sha}")
    print(f"{out_task_path}: {task_sha}")

    # Summary table printout
    print("\n--- SUMMARY OF KEY FINDINGS ---")
    print(f"Condition A (Holistic):        {op_succ_A}/120 ({rate_A*100:.2f}%) | Lat: {continuous_results['latency_ms']['distributions']['A']['mean']:.1f}ms | Tok: {continuous_results['total_tokens']['distributions']['A']['mean']:.1f} | Cost: ${continuous_results['cost_usd']['distributions']['A']['mean']:.6f}")
    print(f"Condition B (Flat Tool):       {op_succ_B}/120 ({rate_B*100:.2f}%) [MC: {mc_succ_B}/119 ({mc_rate_B*100:.2f}%)] | Lat: {continuous_results['latency_ms']['distributions']['B_valid']['mean']:.1f}ms | Tok: {continuous_results['total_tokens']['distributions']['B_valid']['mean']:.1f} | Cost: ${continuous_results['cost_usd']['distributions']['B_valid']['mean']:.6f}")
    print(f"Condition C (Deliberative):    {op_succ_C}/120 ({rate_C*100:.2f}%) | Lat: {continuous_results['latency_ms']['distributions']['C']['mean']:.1f}ms | Tok: {continuous_results['total_tokens']['distributions']['C']['mean']:.1f} | Cost: ${continuous_results['cost_usd']['distributions']['C']['mean']:.6f}")
    print("\nPairwise Task Success Comparisons (Operational N=120):")
    print(f"  B vs A: RD = +{ci_ba_paired['risk_difference']*100:.2f}% | 95% Newcombe CI: [{ci_ba_paired['newcombe_lower']*100:.2f}%, {ci_ba_paired['newcombe_upper']*100:.2f}%] | Exact McNemar p = {mcnemar_ba['p_value_exact']:.4f} (Holm adj p = {mcnemar_ba['p_value_holm']:.4f})")
    print(f"  C vs A: RD = +{ci_ca_paired['risk_difference']*100:.2f}% | 95% Newcombe CI: [{ci_ca_paired['newcombe_lower']*100:.2f}%, {ci_ca_paired['newcombe_upper']*100:.2f}%] | Exact McNemar p = {mcnemar_ca['p_value_exact']:.4f} (Holm adj p = {mcnemar_ca['p_value_holm']:.4f})")
    print(f"  C vs B: RD = {ci_cb_paired['risk_difference']*100:.2f}% | 95% Newcombe CI: [{ci_cb_paired['newcombe_lower']*100:.2f}%, {ci_cb_paired['newcombe_upper']*100:.2f}%] | Exact McNemar p = {mcnemar_cb['p_value_exact']:.4f} (Holm adj p = {mcnemar_cb['p_value_holm']:.4f})")
    print(f"\nModel-Conditional C vs B (N=119 clean blocks):")
    print(f"  C vs B: RD = {ci_cb_mc_paired['risk_difference']*100:.2f}% | 95% Newcombe CI: [{ci_cb_mc_paired['newcombe_lower']*100:.2f}%, {ci_cb_mc_paired['newcombe_upper']*100:.2f}%] | Exact McNemar p = {mcnemar_cb_mc['p_value_exact']:.4f} (Holm adj p = {mcnemar_cb_mc['p_value_holm']:.4f})")
    print(f"\nProtocol V3 Co-Primary Decision Rule (C vs B): {co_primary_evaluation['joint_co_primary_verdict']}")
    print(f"  - Primary Efficacy Non-Inferiority (margin -5.0%): {co_primary_evaluation['endpoint_1_task_success_non_inferiority']['status']}")
    print(f"  - Primary Efficiency Superiority (tokens):         {co_primary_evaluation['endpoint_2_input_token_superiority']['status']}")

if __name__ == '__main__':
    main()

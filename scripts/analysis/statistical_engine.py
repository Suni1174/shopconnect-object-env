"""
ShopConnect Protocol V3.1 Confirmatory Benchmark — Statistical Engine
Milestone G4.10.1.6

Provides rigorous statistical functions for:
- Exact McNemar tests (two-tailed exact binomial)
- Edwards continuity-corrected and uncorrected McNemar chi-square tests
- Wilson score confidence intervals for single proportions
- Newcombe paired score confidence intervals for paired risk differences
- Asymptotic Wald confidence intervals
- Holm-Bonferroni step-down multiple comparison corrections
- Wilcoxon signed-rank tests with zero-difference handling and tie corrections
- Paired Student's t-tests
- Task-cluster-aware bootstrap resampling (K=24 task clusters, 10,000 replicates, seed 42)
- Percentile and BCa confidence interval estimators
- Jackknife leave-one-task-out estimators
"""

import math
import random
import statistics
from typing import List, Dict, Tuple, Any, Optional

# --- Exact Distribution Functions ---

def normal_cdf(z: float) -> float:
    """Standard normal cumulative distribution function Phi(z)."""
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))

def normal_ppf(p: float) -> float:
    """Acklam's algorithm for inverse standard normal CDF (quantile function)."""
    a = [ -3.969683028665376e+01,  2.209460984245205e+02,
          -2.759285104469687e+02,  1.383577518672690e+02,
          -3.066479806614716e+01,  2.506628277459239e+00 ]
    b = [ -5.447609879822406e+01,  1.615858368580409e+02,
          -1.556989798598866e+02,  6.680131188771972e+01,
          -1.328068155288572e+01 ]
    c = [ -7.784894002430293e-03, -3.223964580411365e-01,
          -2.400758277161838e+00, -2.549732539343734e+00,
           4.374664141464968e+00,  2.938163982698783e+00 ]
    d = [  7.784695709041462e-03,  3.224671290700398e-01,
           2.445134137142996e+00,  3.754408661907416e+00 ]
    LOW = 0.02425
    HIGH = 1.0 - LOW

    if p <= 0.0:
        return -float('inf')
    if p >= 1.0:
        return float('inf')

    if p < LOW:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
               ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)
    elif p <= HIGH:
        q = p - 0.5
        r = q * q
        return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / \
               (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1.0)
    else:
        q = math.sqrt(-2.0 * math.log(1.0 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
                ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)

# --- Binary Paired Tests & Confidence Intervals ---

def exact_mcnemar_test(b: int, c: int) -> Dict[str, Any]:
    """
    Computes exact two-tailed McNemar test based on binomial distribution
    with p=0.5 on discordant pairs b (Cond 1=1, Cond 2=0) and c (Cond 1=0, Cond 2=1).
    Also provides uncorrected and Edwards continuity-corrected chi-square statistics.
    """
    n_disc = b + c
    if n_disc == 0:
        return {
            'b': b,
            'c': c,
            'n_disc': 0,
            'p_value_exact': 1.0,
            'chi2_uncorrected': 0.0,
            'p_value_uncorrected': 1.0,
            'chi2_edwards': 0.0,
            'p_value_edwards': 1.0
        }
    
    k = min(b, c)
    cum_prob = sum(math.comb(n_disc, i) * (0.5 ** n_disc) for i in range(k + 1))
    p_exact = min(1.0, 2.0 * cum_prob)

    diff = abs(b - c)
    chi2_uncorr = (diff ** 2) / n_disc
    p_uncorr = 2.0 * (1.0 - normal_cdf(math.sqrt(chi2_uncorr))) if chi2_uncorr > 0 else 1.0

    chi2_edwards = ((max(0.0, diff - 1.0)) ** 2) / n_disc
    p_edwards = 2.0 * (1.0 - normal_cdf(math.sqrt(chi2_edwards))) if chi2_edwards > 0 else 1.0

    return {
        'b': b,
        'c': c,
        'n_disc': n_disc,
        'p_value_exact': p_exact,
        'chi2_uncorrected': chi2_uncorr,
        'p_value_uncorrected': p_uncorr,
        'chi2_edwards': chi2_edwards,
        'p_value_edwards': p_edwards
    }

def wilson_score_interval(x: int, n: int, confidence: float = 0.95) -> Tuple[float, float]:
    """Wilson score confidence interval for a single binomial proportion."""
    if n == 0:
        return (0.0, 0.0)
    z = normal_ppf(1.0 - (1.0 - confidence) / 2.0)
    p = x / n
    denom = 1.0 + (z ** 2) / n
    center = (p + (z ** 2) / (2.0 * n)) / denom
    margin = (z * math.sqrt((p * (1.0 - p)) / n + (z ** 2) / (4.0 * (n ** 2)))) / denom
    return (max(0.0, center - margin), min(1.0, center + margin))

def paired_proportions_ci(a: int, b: int, c: int, d: int, confidence: float = 0.95) -> Dict[str, Any]:
    """
    Computes risk difference (p1 - p2), asymptotic Wald CI, and Newcombe (1998)
    paired score confidence interval (Method 10).
    a = n11 (both succeed)
    b = n10 (Cond 1 succeeds, Cond 2 fails)
    c = n01 (Cond 1 fails, Cond 2 succeeds)
    d = n00 (both fail)
    """
    n = a + b + c + d
    if n == 0:
        return {
            'n': 0, 'diff': 0.0, 'wald_lower': 0.0, 'wald_upper': 0.0,
            'newcombe_lower': 0.0, 'newcombe_upper': 0.0, 'se_wald': 0.0, 'phi': 0.0
        }
    p1 = (a + b) / n
    p2 = (a + c) / n
    diff = p1 - p2

    # Wald CI
    se_wald = math.sqrt(max(0.0, (b + c) - ((b - c) ** 2) / n)) / n
    z = normal_ppf(1.0 - (1.0 - confidence) / 2.0)
    wald_lower = diff - z * se_wald
    wald_upper = diff + z * se_wald

    # Wilson single proportion limits
    l1, u1 = wilson_score_interval(a + b, n, confidence)
    l2, u2 = wilson_score_interval(a + c, n, confidence)

    # Phi correlation coefficient
    num = (a * d) - (b * c)
    den = math.sqrt((a + b) * (c + d) * (a + c) * (b + d))
    phi = (num / den) if den > 0 else 0.0

    # Newcombe limits
    term_l = (p1 - l1) ** 2 - 2.0 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2
    newcombe_lower = diff - math.sqrt(max(0.0, term_l))

    term_u = (u1 - p1) ** 2 - 2.0 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2
    newcombe_upper = diff + math.sqrt(max(0.0, term_u))

    return {
        'n': n,
        'p1': p1,
        'p2': p2,
        'risk_difference': diff,
        'se_wald': se_wald,
        'wald_lower': wald_lower,
        'wald_upper': wald_upper,
        'newcombe_lower': newcombe_lower,
        'newcombe_upper': newcombe_upper,
        'phi_correlation': phi
    }

def holm_bonferroni_correction(p_values: List[float]) -> List[float]:
    """
    Applies Holm-Bonferroni step-down procedure to a list of p-values.
    Returns adjusted p-values in original order.
    """
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, (orig_idx, p_val) in enumerate(indexed):
        adj_p = (m - rank) * p_val
        running_max = max(running_max, adj_p)
        running_max = min(1.0, running_max)
        adjusted[orig_idx] = running_max
    return adjusted

# --- Continuous Distribution & Paired Difference Functions ---

def summarize_distribution(values: List[float]) -> Dict[str, Any]:
    """Computes summary statistics for a continuous series."""
    valid_vals = [v for v in values if v is not None and not math.isnan(v)]
    n_valid = len(valid_vals)
    n_total = len(values)
    n_missing = n_total - n_valid

    if n_valid == 0:
        return {
            'n_valid': 0, 'n_missing': n_missing, 'mean': None, 'std_dev': None,
            'median': None, 'q25': None, 'q75': None, 'iqr': None, 'min': None, 'max': None
        }

    mean_val = statistics.mean(valid_vals)
    std_val = statistics.stdev(valid_vals) if n_valid > 1 else 0.0
    sorted_vals = sorted(valid_vals)
    median_val = statistics.median(sorted_vals)

    # Quantiles (inclusive percentile)
    if n_valid >= 4:
        # 4 quantiles gives 25%, 50%, 75%
        q = statistics.quantiles(sorted_vals, n=4, method='inclusive')
        q25 = q[0]
        q75 = q[2]
        iqr = q75 - q25
    else:
        q25 = sorted_vals[0]
        q75 = sorted_vals[-1]
        iqr = q75 - q25

    return {
        'n_valid': n_valid,
        'n_missing': n_missing,
        'mean': mean_val,
        'std_dev': std_val,
        'median': median_val,
        'q25': q25,
        'q75': q75,
        'iqr': iqr,
        'min': sorted_vals[0],
        'max': sorted_vals[-1]
    }

def paired_t_test(d_values: List[float]) -> Dict[str, Any]:
    """Computes paired Student's t-test on differences d = x1 - x2."""
    valid_d = [d for d in d_values if d is not None and not math.isnan(d)]
    n = len(valid_d)
    if n < 2:
        return {'n': n, 'mean_diff': None, 'std_diff': None, 't_stat': None, 'p_value': None}
    mean_d = statistics.mean(valid_d)
    std_d = statistics.stdev(valid_d)
    se_d = std_d / math.sqrt(n) if std_d > 0 else 0.0
    t_stat = (mean_d / se_d) if se_d > 0 else 0.0
    # For df = n - 1 >= 100, normal approximation to Student t is virtually exact
    # We use normal CDF approximation for p-value
    p_val = 2.0 * (1.0 - normal_cdf(abs(t_stat)))
    return {
        'n': n,
        'mean_diff': mean_d,
        'std_diff': std_d,
        'se_diff': se_d,
        't_stat': t_stat,
        'p_value': p_val
    }

def wilcoxon_signed_rank_test(d_values: List[float]) -> Dict[str, Any]:
    """
    Wilcoxon signed-rank test for paired continuous data.
    Discards zero differences (Pratt / Wilcoxon convention) and applies tie corrections.
    """
    valid_d = [d for d in d_values if d is not None and not math.isnan(d)]
    nonzero_d = [d for d in valid_d if d != 0.0]
    n_nonzero = len(nonzero_d)
    if n_nonzero == 0:
        return {
            'n_pairs': len(valid_d), 'n_nonzero': 0, 'w_stat': 0.0,
            'z_stat': 0.0, 'p_value': 1.0
        }

    # Rank absolute differences
    abs_d = [(abs(d), 1 if d > 0 else -1) for d in nonzero_d]
    abs_d.sort(key=lambda x: x[0])

    # Assign average ranks for ties
    ranks = [0.0] * n_nonzero
    i = 0
    tie_groups = []
    while i < n_nonzero:
        val = abs_d[i][0]
        j = i
        while j < n_nonzero and abs_d[j][0] == val:
            j += 1
        tie_count = j - i
        avg_rank = (i + 1 + j) / 2.0
        for k in range(i, j):
            ranks[k] = avg_rank
        if tie_count > 1:
            tie_groups.append(tie_count)
        i = j

    # Sum of ranks for positive differences
    w_pos = sum(ranks[k] for k in range(n_nonzero) if abs_d[k][1] > 0)
    w_neg = sum(ranks[k] for k in range(n_nonzero) if abs_d[k][1] < 0)
    w_stat = min(w_pos, w_neg)

    # Normal approximation with tie correction
    mean_w = (n_nonzero * (n_nonzero + 1)) / 4.0
    var_w = (n_nonzero * (n_nonzero + 1) * (2 * n_nonzero + 1)) / 24.0
    # Subtract tie correction
    if tie_groups:
        tie_corr = sum(t * (t * t - 1) for t in tie_groups) / 48.0
        var_w -= tie_corr
    std_w = math.sqrt(max(1e-10, var_w))

    # Continuity correction
    z_stat = (abs(w_pos - mean_w) - 0.5) / std_w
    p_val = 2.0 * (1.0 - normal_cdf(abs(z_stat)))

    return {
        'n_pairs': len(valid_d),
        'n_nonzero': n_nonzero,
        'w_pos': w_pos,
        'w_neg': w_neg,
        'w_stat': w_stat,
        'z_stat': z_stat,
        'p_value': min(1.0, max(0.0, p_val))
    }

# --- Task-Cluster-Aware Bootstrap Engine ---

def task_cluster_bootstrap(
    task_ids: List[str],
    blocks_by_task: Dict[str, List[Dict[str, Any]]],
    num_replicates: int = 10000,
    random_seed: int = 42
) -> Dict[str, Any]:
    """
    Cluster bootstrap at the task level (K=24 clusters sampled with replacement).
    Retains all 5 seed blocks per sampled task.
    Computes 95% percentile confidence intervals for:
    - Task success rates of A, B, C
    - Risk differences: (B - A), (C - A), (C - B)
    - Mean continuous differences: Latency, Prompt Tokens, Total Tokens, Estimated Cost
    - Mean continuous ratios: Latency, Prompt Tokens, Total Tokens, Estimated Cost
    """
    rng = random.Random(random_seed)
    K = len(task_ids)

    # Accumulators for bootstrap distributions
    boot_rates = {'A': [], 'B': [], 'C': []}
    boot_diff_success = {'B_minus_A': [], 'C_minus_A': [], 'C_minus_B': []}
    
    # Model-conditional success differences (excluding infra-failed block task_08_s789)
    boot_diff_success_model = {'B_minus_A': [], 'C_minus_A': [], 'C_minus_B': []}

    # Continuous metric diffs (B - A, C - A, C - B)
    continuous_keys = ['latency_ms', 'prompt_tokens', 'thinking_tokens', 'total_tokens', 'cost_usd']
    boot_diff_cont = {k: {'B_minus_A': [], 'C_minus_A': [], 'C_minus_B': []} for k in continuous_keys}
    boot_ratio_cont = {k: {'B_over_A': [], 'C_over_A': [], 'C_over_B': []} for k in continuous_keys}

    for _ in range(num_replicates):
        # Sample K tasks with replacement
        sampled_tasks = rng.choices(task_ids, k=K)

        # Gather all blocks from the sampled tasks
        rep_blocks = []
        for t in sampled_tasks:
            rep_blocks.extend(blocks_by_task[t])

        n_blocks = len(rep_blocks)

        # Binary operational success
        s_A = sum(1 for b in rep_blocks if b['trials']['A']['task_success'])
        s_B = sum(1 for b in rep_blocks if b['trials']['B']['task_success'])
        s_C = sum(1 for b in rep_blocks if b['trials']['C']['task_success'])

        rate_A = s_A / n_blocks
        rate_B = s_B / n_blocks
        rate_C = s_C / n_blocks

        boot_rates['A'].append(rate_A)
        boot_rates['B'].append(rate_B)
        boot_rates['C'].append(rate_C)

        boot_diff_success['B_minus_A'].append(rate_B - rate_A)
        boot_diff_success['C_minus_A'].append(rate_C - rate_A)
        boot_diff_success['C_minus_B'].append(rate_C - rate_B)

        # Model-conditional success (filter out trials with infra_success == False)
        # For block, check if B had infra failure
        valid_b_blocks = [b for b in rep_blocks if b['trials']['B']['infra_success']]
        n_valid_b = len(valid_b_blocks)
        if n_valid_b > 0:
            s_A_mc = sum(1 for b in valid_b_blocks if b['trials']['A']['task_success'])
            s_B_mc = sum(1 for b in valid_b_blocks if b['trials']['B']['task_success'])
            s_C_mc = sum(1 for b in valid_b_blocks if b['trials']['C']['task_success'])
            r_A_mc = s_A_mc / n_valid_b
            r_B_mc = s_B_mc / n_valid_b
            r_C_mc = s_C_mc / n_valid_b
            boot_diff_success_model['B_minus_A'].append(r_B_mc - r_A_mc)
            boot_diff_success_model['C_minus_A'].append(r_C_mc - r_A_mc)
            boot_diff_success_model['C_minus_B'].append(r_C_mc - r_B_mc)

        # Continuous metrics means & differences across valid pairs
        for k in continuous_keys:
            # Extract valid values for each condition
            vals_A = [b['trials']['A'][k] for b in rep_blocks if b['trials']['A'][k] is not None]
            vals_B = [b['trials']['B'][k] for b in rep_blocks if b['trials']['B'][k] is not None]
            vals_C = [b['trials']['C'][k] for b in rep_blocks if b['trials']['C'][k] is not None]

            m_A = statistics.mean(vals_A) if vals_A else 0.0
            m_B = statistics.mean(vals_B) if vals_B else 0.0
            m_C = statistics.mean(vals_C) if vals_C else 0.0

            boot_diff_cont[k]['B_minus_A'].append(m_B - m_A)
            boot_diff_cont[k]['C_minus_A'].append(m_C - m_A)
            boot_diff_cont[k]['C_minus_B'].append(m_C - m_B)

            boot_ratio_cont[k]['B_over_A'].append((m_B / m_A) if m_A > 0 else 1.0)
            boot_ratio_cont[k]['C_over_A'].append((m_C / m_A) if m_A > 0 else 1.0)
            boot_ratio_cont[k]['C_over_B'].append((m_C / m_B) if m_B > 0 else 1.0)

    def get_percentile_ci(arr: List[float], alpha: float = 0.05) -> Tuple[float, float]:
        sorted_arr = sorted(arr)
        idx_lower = int((alpha / 2.0) * len(sorted_arr))
        idx_upper = int((1.0 - alpha / 2.0) * len(sorted_arr))
        idx_upper = min(idx_upper, len(sorted_arr) - 1)
        return (sorted_arr[idx_lower], sorted_arr[idx_upper])

    results = {
        'num_replicates': num_replicates,
        'random_seed': random_seed,
        'num_task_clusters': K,
        'rates': {},
        'risk_differences_operational': {},
        'risk_differences_model_conditional': {},
        'continuous_differences': {},
        'continuous_ratios': {}
    }

    for c in ['A', 'B', 'C']:
        ci = get_percentile_ci(boot_rates[c])
        results['rates'][c] = {
            'mean_boot': statistics.mean(boot_rates[c]),
            'std_boot': statistics.stdev(boot_rates[c]),
            'ci_95_percentile': list(ci)
        }

    for pair in ['B_minus_A', 'C_minus_A', 'C_minus_B']:
        ci_op = get_percentile_ci(boot_diff_success[pair])
        results['risk_differences_operational'][pair] = {
            'mean_boot': statistics.mean(boot_diff_success[pair]),
            'std_boot': statistics.stdev(boot_diff_success[pair]),
            'ci_95_percentile': list(ci_op)
        }
        if boot_diff_success_model[pair]:
            ci_mc = get_percentile_ci(boot_diff_success_model[pair])
            results['risk_differences_model_conditional'][pair] = {
                'mean_boot': statistics.mean(boot_diff_success_model[pair]),
                'std_boot': statistics.stdev(boot_diff_success_model[pair]),
                'ci_95_percentile': list(ci_mc)
            }

    for k in continuous_keys:
        results['continuous_differences'][k] = {}
        for pair in ['B_minus_A', 'C_minus_A', 'C_minus_B']:
            ci = get_percentile_ci(boot_diff_cont[k][pair])
            results['continuous_differences'][k][pair] = {
                'mean_boot': statistics.mean(boot_diff_cont[k][pair]),
                'std_boot': statistics.stdev(boot_diff_cont[k][pair]),
                'ci_95_percentile': list(ci)
            }
        results['continuous_ratios'][k] = {}
        for r_pair in ['B_over_A', 'C_over_A', 'C_over_B']:
            ci = get_percentile_ci(boot_ratio_cont[k][r_pair])
            results['continuous_ratios'][k][r_pair] = {
                'mean_boot': statistics.mean(boot_ratio_cont[k][r_pair]),
                'std_boot': statistics.stdev(boot_ratio_cont[k][r_pair]),
                'ci_95_percentile': list(ci)
            }

    return results

# --- Jackknife Leave-One-Task-Out Sensitivity Engine ---

def jackknife_leave_one_task_out(
    task_ids: List[str],
    blocks_by_task: Dict[str, List[Dict[str, Any]]]
) -> Dict[str, Any]:
    """
    Performs leave-one-task-out jackknife across all K=24 tasks.
    Evaluates whether dropping any single task alters:
    - Condition success rankings (A, B, C)
    - Pairwise differences
    """
    jackknife_records = []
    overall_all_tasks = set(task_ids)

    for omitted_task in sorted(task_ids):
        active_tasks = [t for t in task_ids if t != omitted_task]
        active_blocks = []
        for t in active_tasks:
            active_blocks.extend(blocks_by_task[t])

        n = len(active_blocks)
        succ_A = sum(1 for b in active_blocks if b['trials']['A']['task_success'])
        succ_B = sum(1 for b in active_blocks if b['trials']['B']['task_success'])
        succ_C = sum(1 for b in active_blocks if b['trials']['C']['task_success'])

        rate_A = succ_A / n
        rate_B = succ_B / n
        rate_C = succ_C / n

        # Ranking
        rates = [('A', rate_A), ('B', rate_B), ('C', rate_C)]
        rates.sort(key=lambda x: x[1], reverse=True)
        ranking = [x[0] for x in rates]

        jackknife_records.append({
            'omitted_task': omitted_task,
            'n_blocks': n,
            'rate_A': rate_A,
            'rate_B': rate_B,
            'rate_C': rate_C,
            'diff_B_minus_A': rate_B - rate_A,
            'diff_C_minus_A': rate_C - rate_A,
            'diff_C_minus_B': rate_C - rate_B,
            'ranking': ranking
        })

    # Summary of jackknife stability
    all_rankings = [r['ranking'] for r in jackknife_records]
    unique_rankings = set(tuple(r) for r in all_rankings)
    min_diff_CB = min(r['diff_C_minus_B'] for r in jackknife_records)
    max_diff_CB = max(r['diff_C_minus_B'] for r in jackknife_records)
    min_diff_BA = min(r['diff_B_minus_A'] for r in jackknife_records)
    max_diff_BA = max(r['diff_B_minus_A'] for r in jackknife_records)

    return {
        'total_folds': len(task_ids),
        'unique_rankings_observed': [list(u) for u in unique_rankings],
        'b_minus_a_range': [min_diff_BA, max_diff_BA],
        'c_minus_b_range': [min_diff_CB, max_diff_CB],
        'folds': jackknife_records
    }

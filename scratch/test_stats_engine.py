import json
import math
import random
import statistics

# Test mathematical helper functions
def normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))

def normal_ppf(p: float) -> float:
    # Approximation of normal quantile function (Beasley-Springer-Moro or Acklam)
    # Acklam's algorithm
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

def exact_mcnemar(b: int, c: int) -> dict:
    n_disc = b + c
    if n_disc == 0:
        return {'b': b, 'c': c, 'n_disc': 0, 'p_value_exact': 1.0, 'chi2_edwards': 0.0, 'p_value_edwards': 1.0}
    k = min(b, c)
    cum_p = sum(math.comb(n_disc, i) * (0.5 ** n_disc) for i in range(k + 1))
    p_exact = min(1.0, 2.0 * cum_p)

    diff = abs(b - c)
    chi2_edwards = ((diff - 1.0) ** 2) / n_disc if diff > 0 else 0.0
    p_edwards = 2.0 * (1.0 - normal_cdf(math.sqrt(chi2_edwards))) if chi2_edwards > 0 else 1.0

    chi2_uncorr = (diff ** 2) / n_disc
    p_uncorr = 2.0 * (1.0 - normal_cdf(math.sqrt(chi2_uncorr))) if chi2_uncorr > 0 else 1.0

    return {
        'b': b,
        'c': c,
        'n_disc': n_disc,
        'p_value_exact': p_exact,
        'chi2_edwards': chi2_edwards,
        'p_value_edwards': p_edwards,
        'chi2_uncorr': chi2_uncorr,
        'p_value_uncorr': p_uncorr
    }

def wilson_score_interval(x: int, n: int, confidence: float = 0.95) -> tuple:
    if n == 0:
        return (0.0, 0.0)
    z = normal_ppf(1.0 - (1.0 - confidence) / 2.0)
    p = x / n
    denom = 1.0 + (z ** 2) / n
    center = (p + (z ** 2) / (2.0 * n)) / denom
    margin = (z * math.sqrt((p * (1.0 - p)) / n + (z ** 2) / (4.0 * (n ** 2)))) / denom
    return (max(0.0, center - margin), min(1.0, center + margin))

def newcombe_paired_ci(a: int, b: int, c: int, d: int, confidence: float = 0.95) -> dict:
    n = a + b + c + d
    if n == 0:
        return {'diff': 0.0, 'ci_lower': 0.0, 'ci_upper': 0.0}
    p1 = (a + b) / n
    p2 = (a + c) / n
    diff = p1 - p2

    l1, u1 = wilson_score_interval(a + b, n, confidence)
    l2, u2 = wilson_score_interval(a + c, n, confidence)

    # phi correlation coefficient
    num = (a * d) - (b * c)
    den = math.sqrt((a + b) * (c + d) * (a + c) * (b + d))
    r = (num / den) if den > 0 else 0.0

    # Newcombe lower limit
    term_l = (p1 - l1) ** 2 - 2.0 * r * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2
    ci_lower = diff - math.sqrt(max(0.0, term_l))

    # Newcombe upper limit
    term_u = (u1 - p1) ** 2 - 2.0 * r * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2
    ci_upper = diff + math.sqrt(max(0.0, term_u))

    # Wald CI for comparison
    se_wald = math.sqrt(max(0.0, (b + c) - ((b - c) ** 2) / n)) / n
    z = normal_ppf(1.0 - (1.0 - confidence) / 2.0)
    wald_lower = diff - z * se_wald
    wald_upper = diff + z * se_wald

    return {
        'diff': diff,
        'ci_lower': ci_lower,
        'ci_upper': ci_upper,
        'wald_lower': wald_lower,
        'wald_upper': wald_upper,
        'se_wald': se_wald,
        'phi_correlation': r
    }

print("Testing exact McNemar and Newcombe CIs on test values...")
print("B vs A (b=9, c=1, a=107, d=3):")
res_ba = exact_mcnemar(9, 1)
ci_ba = newcombe_paired_ci(107, 9, 1, 3)
print(res_ba)
print(ci_ba)

print("\nC vs A (b=3, c=2, a=106, d=9):")
res_ca = exact_mcnemar(3, 2)
ci_ca = newcombe_paired_ci(106, 3, 2, 9)
print(res_ca)
print(ci_ca)

print("\nC vs B (b=1, c=8, a=108, d=3):")
res_cb = exact_mcnemar(1, 8)
ci_cb = newcombe_paired_ci(108, 1, 8, 3)
print(res_cb)
print(ci_cb)

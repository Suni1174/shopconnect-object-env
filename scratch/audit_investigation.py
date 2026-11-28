import json

# Load the reconciled dataset
dataset = json.load(open('docs/g4_10_1_5_3_final_reconciled_v31_dataset.json', 'r', encoding='utf-8'))
trials = dataset['trials']
print(f"Total trials in dataset: {len(trials)}")

# Check condition counts
counts = {'A': {'success': 0, 'total': 0}, 'B': {'success': 0, 'total': 0}, 'C': {'success': 0, 'total': 0}}
for t in trials:
    c = t['condition']
    counts[c]['total'] += 1
    if t.get('task_success') is True:
        counts[c]['success'] += 1

print("\n--- Operational Counts (N=120 per condition) ---")
for c in ['A', 'B', 'C']:
    s = counts[c]['success']
    tot = counts[c]['total']
    pct = s / tot * 100
    print(f"Condition {c}: {s}/{tot} = {pct:.4f}% ({s/tot:.6f})")

# Check RD
rd_b_a = (counts['B']['success'] / counts['B']['total']) - (counts['A']['success'] / counts['A']['total'])
print(f"Operational RD(B - A) = {rd_b_a*100:.4f}% ({rd_b_a:+.6f}) [in pp: {rd_b_a*100:+.2f} pp]")

rd_c_b = (counts['C']['success'] / counts['C']['total']) - (counts['B']['success'] / counts['B']['total'])
print(f"Operational RD(C - B) = {rd_c_b*100:.4f}% ({rd_c_b:+.6f}) [in pp: {rd_c_b*100:+.2f} pp]")

rd_c_a = (counts['C']['success'] / counts['C']['total']) - (counts['A']['success'] / counts['A']['total'])
print(f"Operational RD(C - A) = {rd_c_a*100:.4f}% ({rd_c_a:+.6f}) [in pp: {rd_c_a*100:+.2f} pp]")

# Load paired blocks
paired_blocks = json.load(open('docs/g4_10_1_5_1_unified_v31_paired_blocks.json', 'r', encoding='utf-8'))['paired_blocks']
print(f"\nTotal paired blocks: {len(paired_blocks)}")

def get_discordant(blocks, c1, c2):
    table = {'a': 0, 'b': 0, 'c': 0, 'd': 0}
    for pb in blocks:
        s1 = 1 if pb['condition_results'][c1]['task_success'] else 0
        s2 = 1 if pb['condition_results'][c2]['task_success'] else 0
        if s1 == 1 and s2 == 1:
            table['a'] += 1
        elif s1 == 1 and s2 == 0:
            table['b'] += 1
        elif s1 == 0 and s2 == 1:
            table['c'] += 1
        else:
            table['d'] += 1
    return table

print("\n--- Operational Paired Blocks (N=120) ---")
for c1, c2 in [('B', 'A'), ('C', 'B'), ('C', 'A')]:
    tbl = get_discordant(paired_blocks, c1, c2)
    n = len(paired_blocks)
    rd = (tbl['b'] - tbl['c']) / n
    print(f"Comparison {c1} vs {c2}: a={tbl['a']}, b={tbl['b']}, c={tbl['c']}, d={tbl['d']} | RD = (b-c)/N = {rd*100:.4f}% ({rd:+.4f})")

# Clean blocks: where has_infra_failure is False and has_structural_failure is False
clean_blocks = [pb for pb in paired_blocks if not pb['has_infra_failure'] and not pb['has_structural_failure']]
print(f"\nTotal clean blocks (no infra / structural failure): {len(clean_blocks)}")
print(f"Excluded block(s): {[pb['block_id'] for pb in paired_blocks if pb['has_infra_failure'] or pb['has_structural_failure']]}")

print("\n--- Clean Paired Blocks (N=119) ---")
for c in ['A', 'B', 'C']:
    s = sum(1 for pb in clean_blocks if pb['condition_results'][c]['task_success'])
    tot = len(clean_blocks)
    print(f"Condition {c}: {s}/{tot} = {s/tot*100:.4f}% ({s/tot:.6f})")

for c1, c2 in [('B', 'A'), ('C', 'B'), ('C', 'A')]:
    tbl = get_discordant(clean_blocks, c1, c2)
    n = len(clean_blocks)
    rd = (tbl['b'] - tbl['c']) / n
    print(f"Clean Comparison {c1} vs {c2}: a={tbl['a']}, b={tbl['b']}, c={tbl['c']}, d={tbl['d']} | RD = (b-c)/N = {rd*100:.4f}% ({rd:+.4f})")

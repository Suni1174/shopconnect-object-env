import json
import statistics
from pathlib import Path

# Load all three datasets
with open("docs/g4_10_1_3_6_task01_v31_reconciled_dataset.json", "r", encoding="utf-8") as f:
    t1_data = json.load(f)

with open("docs/g4_10_1_5_v31_confirmatory_normalized_dataset.json", "r", encoding="utf-8") as f:
    t3_25_data = json.load(f)

with open("docs/g4_10_1_5_1_unified_v31_confirmatory_dataset.json", "r", encoding="utf-8") as f:
    unified_data = json.load(f)

print("="*70)
print("1. TASK 01 CONDITION B TRIALS")
print("="*70)
t1_b_trials = [t for t in t1_data["trials"] if t["condition"] == "B"]
print(f"Task 01 Condition B trial count: {len(t1_b_trials)}")
t1_b_tokens = [t.get("total_reported_tokens") for t in t1_b_trials]
t1_b_costs = [t.get("estimated_cost_usd") for t in t1_b_trials]
print(f"  Tokens: {t1_b_tokens}")
print(f"  Sum tokens: {sum(t1_b_tokens)}")
print(f"  Mean tokens (N=5): {statistics.mean(t1_b_tokens)}")
print(f"  Costs: {t1_b_costs}")
print(f"  Sum costs: {sum(t1_b_costs)}")
print(f"  Mean cost (N=5): {statistics.mean(t1_b_costs):.6f}")

print("\n" + "="*70)
print("2. TASKS 03-25 CONDITION B TRIALS")
print("="*70)
t3_b_trials = [t for t in t3_25_data["trials"] if t["condition"] == "B"]
print(f"Tasks 03-25 Condition B trial count: {len(t3_b_trials)}")
t3_b_tokens_all = [t.get("total_reported_token_usage") for t in t3_b_trials]
t3_b_tokens_valid = [x for x in t3_b_tokens_all if x is not None]
t3_b_costs_all = [t.get("estimated_cost_usd") for t in t3_b_trials]
t3_b_costs_valid = [x for x in t3_b_costs_all if x is not None]

print(f"  Total trials: {len(t3_b_tokens_all)}")
print(f"  Valid token trials: {len(t3_b_tokens_valid)} (nulls: {len(t3_b_tokens_all) - len(t3_b_tokens_valid)})")
print(f"  Sum tokens: {sum(t3_b_tokens_valid)}")
print(f"  Mean tokens with N=114 (valid count): {sum(t3_b_tokens_valid) / 114:.4f}")
print(f"  Mean tokens with N=115 (total trials): {sum(t3_b_tokens_valid) / 115:.4f}")

print(f"\n  Valid cost trials: {len(t3_b_costs_valid)} (nulls: {len(t3_b_costs_all) - len(t3_b_costs_valid)})")
print(f"  Sum costs: {sum(t3_b_costs_valid):.6f}")
print(f"  Mean cost with N=114 (valid count): {sum(t3_b_costs_valid) / 114:.6f}")
print(f"  Mean cost with N=115 (total trials): {sum(t3_b_costs_valid) / 115:.6f}")

# Check which trial has null tokens/costs
for t in t3_b_trials:
    if t.get("total_reported_token_usage") is None or t.get("estimated_cost_usd") is None:
        print(f"  NULL record found: {t.get('trial_id')} | actual_outcome={t.get('actual_outcome')} | infra_success={t.get('infra_success')}")

print("\n" + "="*70)
print("3. UNIFIED DATASET CONDITION B TRIALS")
print("="*70)
unif_b_trials = [t for t in unified_data["trials"] if t["condition"] == "B"]
print(f"Unified Condition B trial count: {len(unif_b_trials)}")
unif_b_tokens_all = [t.get("total_reported_tokens") for t in unif_b_trials]
unif_b_tokens_valid = [x for x in unif_b_tokens_all if x is not None]
unif_b_costs_all = [t.get("estimated_cost_usd") for t in unif_b_trials]
unif_b_costs_valid = [x for x in unif_b_costs_all if x is not None]

print(f"  Total trials: {len(unif_b_tokens_all)}")
print(f"  Valid token trials: {len(unif_b_tokens_valid)} (nulls: {len(unif_b_tokens_all) - len(unif_b_tokens_valid)})")
print(f"  Sum tokens: {sum(unif_b_tokens_valid)}")
print(f"  Mean tokens with N=119 (valid count): {sum(unif_b_tokens_valid) / 119:.4f}")
print(f"  Mean tokens with N=120 (total trials): {sum(unif_b_tokens_valid) / 120:.4f}")

print(f"\n  Valid cost trials: {len(unif_b_costs_valid)} (nulls: {len(unif_b_costs_all) - len(unif_b_costs_valid)})")
print(f"  Sum costs: {sum(unif_b_costs_valid):.6f}")
print(f"  Mean cost with N=119 (valid count): {sum(unif_b_costs_valid) / 119:.6f}")
print(f"  Mean cost with N=120 (total trials): {sum(unif_b_costs_valid) / 120:.6f}")

print("\n" + "="*70)
print("4. COMPARISON WITH REPORTED VALUES")
print("="*70)
print("In Tasks 03-25 report:")
print("  Reported mean tokens: 6,701.3")
print("  Matches sum / 115? 770649 / 115 = 6701.29565 -> EXACT MATCH with N=115!")
print("  What about sum / 114? 770649 / 114 = 6760.0789")
print("  Reported mean cost: $0.004296")
print("  Matches sum / 115? 0.494054 / 115 = 0.0042961 -> EXACT MATCH with N=115!")
print("  What about sum / 114? 0.494054 / 114 = 0.0043338")

print("\nIn Unified report:")
print("  Reported mean tokens: 6,806.5")
print(f"  Matches sum / 119? {sum(unif_b_tokens_valid)} / 119 = {sum(unif_b_tokens_valid) / 119:.4f} -> EXACT MATCH with N=119!")
print(f"  What about sum / 120? {sum(unif_b_tokens_valid)} / 120 = {sum(unif_b_tokens_valid) / 120:.4f}")
print("  Reported mean cost: $0.004357")
print(f"  Matches sum / 119? {sum(unif_b_costs_valid)} / 119 = {sum(unif_b_costs_valid) / 119:.6f} -> EXACT MATCH with N=119!")
print(f"  What about sum / 120? {sum(unif_b_costs_valid)} / 120 = {sum(unif_b_costs_valid) / 120:.6f}")

import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
from observatory.data_loader import ObservatoryDataLoader

dl = ObservatoryDataLoader()
ov = dl.get_overview_data()
norm = json.load(open("docs/g4_7_1_normalized_token_dataset.json"))
pilot = json.load(open("docs/g4_7_task02_pilot_dataset.json"))
manifest = json.load(open("docs/g4_experiment_manifest.json"))

print("=== 1. KPI Validation ===")
kpis = ov["kpis"]
assert kpis["recorded_condition_attempt_records"] == 27
assert kpis["canonical_condition_seed_identities"] == 15
assert kpis["successful_paired_blocks"] == 3
assert kpis["failed_paired_blocks"] == 2
assert kpis["successful_condition_runs"] == 9
assert kpis["failed_condition_attempts"] == 12
assert kpis["isolated_cond_a_successful_attempts"] == 6
print("KPI counts: PASS")

print("=== 2. Recomputed Statistics Validation ===")
recomp = norm["recomputed_statistics"]["conditions"]
conf = ov["confirmatory_summary"]

for cond in ["A", "B", "C"]:
    cond_data = conf[f"condition_{cond.lower()}"]
    exp_stats = recomp[cond]
    
    assert cond_data["mean_latency_ms"] == exp_stats["latency_ms"]["mean"]
    assert cond_data["mean_cost_usd"] == exp_stats["estimated_cost_usd"]["mean"]
    assert cond_data["mean_prompt_tokens"] == exp_stats["prompt_tokens"]["mean"]
    assert cond_data["mean_candidate_tokens"] == exp_stats["candidate_tokens"]["mean"]
    assert cond_data["mean_thinking_tokens"] == exp_stats["thinking_tokens"]["mean"]
    assert cond_data["mean_total_tokens"] == exp_stats["total_tokens"]["mean"]
    print(f"Condition {cond} means match normalized dataset: PASS (Latency={cond_data['mean_latency_ms']}, Cost=${cond_data['mean_cost_usd']:.6f}, TotalTokens={cond_data['mean_total_tokens']})")

print("=== 3. Cryptographic Hashes Validation ===")
state_data = dl.get_state_inspector_data(seed=456)
hashes = state_data["hashes"]
assert hashes["initial_plan_sha256"] == "9730bea00ea84cb4c3de736e000cd358c3aae14a6370497c4cd87fbea429a9ad"
assert hashes["final_plan_sha256"] == "1d38b85489245f3e50e6b943bd877bdb5bc46d1f500b885882690b80de661239"
assert hashes["initial_basket_sha256"] == "d1d2c7be1058d1b195410676836f6e5f4493e836978efe9a331396d0ac004bae"
assert hashes["final_basket_sha256"] == "cf9950f9dd6301c06edb2927c19001f455a2056368f17465a6134b3bbfb19981"
print("State SHA-256 digests: PASS")

print("=== 4. Absent Metadata & Genuine Zeros Validation ===")
for att in [0, 1, 2]:
    t = dl.trials_map[(42, "B", att)]
    assert t["token_metadata_available"] is False
    assert t["prompt_tokens"] is None
    assert t["estimated_cost_usd"] is None
    assert t["estimated_cost_formatted"] == "N/A"
    assert t["latency_ms"] in [89.3, 72.4, 79.9]

t_zero = dl.trials_map[(123, "C", 1)]
assert t_zero["token_metadata_available"] is True
assert t_zero["thinking_tokens"] == 0
assert t_zero["prompt_tokens"] == 3216
print("Absent metadata & genuine zeros: PASS")

print("=== 5. Cassette Integrity Validation ===")
badge = ov["integrity_badge"]
assert badge["total_verified"] == 27
assert badge["manifest_verified_count"] == 21
assert badge["registry_verified_count"] == 6
print("Integrity badge verification: PASS")

print("ALL METRICS VALIDATED SUCCESSFULLY AGAINST SOURCE DATASETS!")

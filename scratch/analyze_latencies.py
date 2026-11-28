import json
from pathlib import Path
from datetime import datetime

cassette_dir = Path("artifacts/cassettes/gemini_3.8_flash")
seeds = [456, 789, 101112]
conditions = ["A", "B", "C"]

print("=== LATENCY AND WALL-TIME ANALYSIS ===")
for cond in conditions:
    print(f"\n--- Condition {cond} ---")
    trial_latencies = []
    trial_wall_times = []
    per_call_latencies_all = []
    
    for seed in seeds:
        cpath = cassette_dir / f"cassette_task_02_commit_scale_fri_dinner_servings_{cond}_s{seed}_r0_att0.json"
        with open(cpath, "r", encoding="utf-8") as f:
            c = json.load(f)
        
        interactions = c.get("interactions", [])
        per_call_lats = [i.get("latency_ms", 0) for i in interactions]
        sum_latency = sum(per_call_lats)
        trial_latencies.append(sum_latency)
        per_call_latencies_all.extend(per_call_lats)
        
        # Calculate wall time from timestamps if available
        ts_list = [datetime.fromisoformat(i["timestamp_utc"].replace("Z", "+00:00")) for i in interactions if "timestamp_utc" in i]
        if ts_list:
            start_ts = ts_list[0]
            # End time is last timestamp + last interaction latency
            end_ts = ts_list[-1]
            wall_ms = (end_ts - start_ts).total_seconds() * 1000 + per_call_lats[-1]
            trial_wall_times.append(wall_ms)
        else:
            trial_wall_times.append(sum_latency)

        print(f"Seed {seed}:")
        print(f"  turns: {len(interactions)}")
        print(f"  per-call latencies (ms): {[round(l, 1) for l in per_call_lats]}")
        print(f"  sum of call latencies: {sum_latency:.1f} ms")
        print(f"  estimated wall time: {trial_wall_times[-1]:.1f} ms")
    
    mean_lat = sum(trial_latencies) / len(trial_latencies)
    mean_per_call = sum(per_call_latencies_all) / len(per_call_latencies_all)
    mean_wall = sum(trial_wall_times) / len(trial_wall_times)
    print(f"Condition {cond} Aggregate:")
    print(f"  Mean Trial Latency (Sum of API calls): {mean_lat:.1f} ms")
    print(f"  Mean Per-Call Latency: {mean_per_call:.1f} ms")
    print(f"  Mean Trial Wall Time: {mean_wall:.1f} ms")

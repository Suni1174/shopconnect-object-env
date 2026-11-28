import json
from pathlib import Path

cassette_dir = Path("artifacts/cassettes/gemini_3.8_flash")
seeds = [456, 789, 101112]
conditions = ["A", "B", "C"]

for seed in seeds:
    for cond in conditions:
        cpath = cassette_dir / f"cassette_task_02_commit_scale_fri_dinner_servings_{cond}_s{seed}_r0_att0.json"
        with open(cpath, "r", encoding="utf-8") as f:
            c = json.load(f)
        interactions = c.get("interactions", [])
        interaction_latencies = [i.get("latency_ms", 0) for i in interactions]
        sum_interaction_latency = sum(interaction_latencies)
        print(f"Seed {seed} Cond {cond}:")
        print(f"  interaction count = {len(interactions)}")
        print(f"  interaction latencies = {interaction_latencies}")
        print(f"  sum interaction latency = {sum_interaction_latency}")

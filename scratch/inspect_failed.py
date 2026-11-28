import json
import sys
from pathlib import Path
sys.path.insert(0, ".")

from observatory.data_loader import ObservatoryDataLoader

dl = ObservatoryDataLoader()
print(f"Total trials loaded: {len(dl.trials)}")

for t in dl.trials:
    fname = t["filename"]
    c_data = dl.cassette_cache.get(fname, {})
    interactions = c_data.get("interactions", [])
    has_valid_usage = False
    for inter in interactions:
        res = inter.get("response")
        if isinstance(res, dict) and res.get("usage"):
            has_valid_usage = True
            break
    if not t["task_success"] or not has_valid_usage:
        print(f"Seed {t['seed']} {t['condition']} att{t['attempt']}: has_valid_usage={has_valid_usage} outcome={t['actual_outcome']} is_struct={t['is_structural_failure']} latency={t['latency_ms']}")





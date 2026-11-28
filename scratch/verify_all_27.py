import sys
sys.path.insert(0, ".")
from observatory.data_loader import ObservatoryDataLoader

dl = ObservatoryDataLoader()
print(f"Total records: {len(dl.trials)}")

for t in dl.trials:
    s = t["seed"]
    c = t["condition"]
    a = t["attempt"]
    co = t["condition_outcome"]
    po = t["paired_block_outcome"]
    avail = t["token_metadata_available"]
    prompt = t["prompt_tokens"]
    cand = t["candidate_tokens"]
    think = t["thinking_tokens"]
    cost = t["estimated_cost_formatted"]
    lat = t["latency_ms"]
    print(f"Seed {s:6d} | Cond {c} | Att {a} | CondOutcome: {co:7s} | PairedBlock: {po:8s} | TokenAvail: {str(avail):5s} | Prompt: {str(prompt):5s} | Think: {str(think):5s} | Cost: {cost:10s} | Lat: {lat} ms")

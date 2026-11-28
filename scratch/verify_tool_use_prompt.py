import json
import glob
import os

with open("docs/g4_7_task02_pilot_dataset.json", "r", encoding="utf-8") as f:
    pilot_data = json.load(f)

trial_files = [t["filename"] for t in pilot_data["trials"]]
print(f"Total trial filenames in pilot dataset: {len(trial_files)}")

# Locate each file on disk
found_paths = []
for fname in trial_files:
    for base_dir in ["artifacts/cassettes/gemini_3.8_flash", "artifacts/cassettes/pilot"]:
        p = os.path.join(base_dir, fname)
        if os.path.exists(p):
            found_paths.append(p)
            break

print(f"Total located cassette paths: {len(found_paths)}")

total_interactions = 0
found_keys = set()
field_occurrences = []

for fpath in found_paths:
    with open(fpath, "r", encoding="utf-8") as f:
        data = json.load(f)
    interactions = data.get("interactions", [])
    total_interactions += len(interactions)
    for idx, inter in enumerate(interactions):
        resp = inter.get("response") or {}
        usage = resp.get("usage") or {}
        raw_resp = resp.get("raw_response") or {}
        
        val_usage = usage.get("tool_use_prompt_token_count")
        val_raw = raw_resp.get("tool_use_prompt_token_count") if isinstance(raw_resp, dict) else None
        
        inter_str = json.dumps(inter)
        has_str = "tool_use_prompt_token_count" in inter_str
        
        field_occurrences.append({
            "file": os.path.basename(fpath),
            "turn": idx,
            "in_usage": val_usage,
            "in_raw": val_raw,
            "in_string": has_str
        })
        if isinstance(usage, dict):
            found_keys.update(usage.keys())

print(f"Total interactions: {total_interactions}")
print(f"Unique keys in response['usage']: {sorted(found_keys)}")

in_str_count = sum(1 for x in field_occurrences if x["in_string"])
print(f"Occurrences of 'tool_use_prompt_token_count' in raw JSON of any interaction: {in_str_count}")

# Check Anthropic Claude / Gemini API usage metadata field definitions

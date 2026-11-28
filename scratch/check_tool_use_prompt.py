import json
import glob
import os

cassette_dirs = [
    "artifacts/cassettes/gemini_3.8_flash",
    "artifacts/cassettes/pilot"
]

files = []
for d in cassette_dirs:
    if os.path.exists(d):
        files.extend(glob.glob(os.path.join(d, "*.json")))

files = sorted(set(files))
print(f"Total cassette files found: {len(files)}")

tool_use_prompt_found = []
all_usage_keys = set()
interactions_count = 0

for fpath in files:
    with open(fpath, "r", encoding="utf-8") as f:
        data = json.load(f)
    interactions = data.get("interactions", [])
    interactions_count += len(interactions)
    for idx, interaction in enumerate(interactions):
        usage = interaction.get("usage", {})
        all_usage_keys.update(usage.keys())
        val = usage.get("tool_use_prompt_token_count")
        tool_use_prompt_found.append({
            "file": os.path.basename(fpath),
            "turn": idx,
            "tool_use_prompt_token_count": val
        })

print(f"Total interactions across all cassettes: {interactions_count}")
print(f"All usage keys across all interactions: {sorted(all_usage_keys)}")

non_null = [x for x in tool_use_prompt_found if x["tool_use_prompt_token_count"] is not None]
print(f"Interactions with non-null tool_use_prompt_token_count: {len(non_null)}")
if non_null:
    print("Sample non-null:", non_null[:5])
else:
    print("tool_use_prompt_token_count is completely absent/None across all 54 interactions.")

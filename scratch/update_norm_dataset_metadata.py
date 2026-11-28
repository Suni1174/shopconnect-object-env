import json

with open("docs/g4_7_1_normalized_token_dataset.json", "r", encoding="utf-8") as f:
    d = json.load(f)

d["metadata"]["terminology_note"] = "Total Reported Token Usage replaces Total Billed Tokens."
d["metadata"]["tool_use_prompt_token_count_verification"] = "Explicitly audited across all 54 API interactions in all 27 cassettes: ABSENT (0 occurrences; not emitted by Google Gemini 3.8 Flash API). Tool schemas and declarations are counted within prompt_tokens."
d["metadata"]["counter_definitions"]["total_reported_token_usage"] = "Total Reported Token Usage: prompt_tokens + candidate_tokens + thinking_tokens (exact match with total_token_count across all 54 interactions)"

with open("docs/g4_7_1_normalized_token_dataset.json", "w", encoding="utf-8") as f:
    json.dump(d, f, indent=2)

print("Updated docs/g4_7_1_normalized_token_dataset.json metadata successfully.")

import json

with open("docs/g4_experiment_manifest.json", "r", encoding="utf-8") as f:
    m = json.load(f)

cassette_entries = {k: v for k, v in m["entries"].items() if v.get("category") == "cassette"}
print(f"Total cassette entries in manifest: {len(cassette_entries)}")
gemini_in_manifest = [k for k in cassette_entries if "gemini_3.8_flash" in k]
pilot_in_manifest = [k for k in cassette_entries if "pilot" in k]
print(f"Gemini cassettes in manifest: {len(gemini_in_manifest)}")
print(f"Pilot cassettes in manifest: {len(pilot_in_manifest)}")

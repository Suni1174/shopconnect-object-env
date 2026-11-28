import json
import os
import glob

# 1. Check reconciled dataset
with open('docs/g4_10_1_5_3_final_reconciled_v31_dataset.json', 'r', encoding='utf-8') as f:
    d = json.load(f)

models_in_dataset = set(t.get('model') for t in d['trials'])
print("Models in dataset:", models_in_dataset)

# 2. Check campaign manifest
with open('docs/g4_10_1_4_confirmatory_campaign_manifest.json', 'r', encoding='utf-8') as f:
    m = json.load(f)
print("Campaign manifest top-level keys:", list(m.keys()))
if 'model' in m:
    print("Manifest model:", m.get('model'))
if 'experiment_configuration' in m:
    print("Manifest experiment_configuration:", m.get('experiment_configuration'))

# 3. Check v31 experiment manifest
with open('docs/g4_v31_experiment_manifest.json', 'r', encoding='utf-8') as f:
    v31_m = json.load(f)
print("V31 experiment manifest configuration:", v31_m.get('experiment_configuration'))

# 4. Check sample raw cassettes
cassette_paths = glob.glob('artifacts/confirmatory_v3_1/**/cassette_*.json', recursive=True)
print(f"Total cassette files found: {len(cassette_paths)}")

cassette_configs = []
for cp in cassette_paths[:10]:
    with open(cp, 'r', encoding='utf-8') as f:
        cdata = json.load(f)
    cassette_configs.append({
        'path': cp,
        'model': cdata.get('model'),
        'provider': cdata.get('provider'),
        'config': cdata.get('config') or cdata.get('generation_config') or cdata.get('request_config') or cdata.get('parameters'),
        'request_sample': cdata.get('interactions', [{}])[0].get('request') if 'interactions' in cdata and cdata['interactions'] else None
    })

print("\nSample cassette inspect:")
for sc in cassette_configs[:3]:
    print(sc)

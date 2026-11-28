import json

transcript_path = r'C:\Users\deepu\.gemini\antigravity\brain\cd33e760-aea9-4d9e-8fbd-91c17a281190\.system_generated\logs\transcript.jsonl'
full_transcript_path = r'C:\Users\deepu\.gemini\antigravity\brain\cd33e760-aea9-4d9e-8fbd-91c17a281190\.system_generated\logs\transcript_full.jsonl'

with open(transcript_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

last_user_idx = None
for i, l in enumerate(lines):
    data = json.loads(l)
    if data.get('source') == 'USER_EXPLICIT' or data.get('type') == 'USER_INPUT':
        last_user_idx = i
        content = data.get('content', '')
        print(f"Line {i}: {content[:100]}... (len {len(content)})")

if last_user_idx is not None:
    print(f"\nReading line {last_user_idx} from full transcript:")
    with open(full_transcript_path, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(f):
            if idx == last_user_idx:
                full_data = json.loads(line)
                user_text = full_data.get('content', '')
                with open('scratch/last_user_prompt.txt', 'w', encoding='utf-8') as out:
                    out.write(user_text)
                print(f"Wrote {len(user_text)} chars to scratch/last_user_prompt.txt")
                break

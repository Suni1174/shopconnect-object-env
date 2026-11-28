import json
from pathlib import Path
from shopconnect_env.providers import InteractionCassette

cassette_dir = Path("artifacts/cassettes/gemini_3.8_flash")
files = sorted(list(cassette_dir.glob("*.json")))

print(f"Total cassettes found: {len(files)}")
for f in files:
    c = InteractionCassette.load(f)
    print("=" * 60)
    print(f"File: {f.name}")
    print(f"Cassette ID: {c.cassette_id}")
    print(f"Hash: {c.cassette_hash}")
    print(f"Interactions count: {len(c.interactions)}")
    print(f"Condition: {c.metadata.get('condition_id')}, Attempt: {c.metadata.get('attempt_index')}")
    for idx, inter in enumerate(c.interactions):
        print(f"  Interaction {idx}:")
        print(f"    Fingerprint: {inter.request_fingerprint}")
        print(f"    Latency ms: {inter.latency_ms:.2f}")
        if inter.error:
            et = inter.error.get("error_type")
            msg = str(inter.error.get("message"))
            print(f"    Error Type: {et}")
            print(f"    Error Msg: {msg[:160]}...")
        if inter.response:
            resp = inter.response
            print(f"    Model Identifier: {resp.get('model_identifier')}")
            print(f"    Finish Reason: {resp.get('finish_reason')}")
            usage = resp.get("usage") or {}
            print(f"    Usage: input={usage.get('input_tokens')}, output={usage.get('output_tokens')}, reasoning={usage.get('reasoning_tokens')}, total={usage.get('total_tokens')}")
            msg_data = resp.get("message") or {}
            content = msg_data.get("content")
            if content:
                print(f"    Content preview: {repr(content[:100])}")
            tc = msg_data.get("tool_calls") or []
            print(f"    Tool calls count: {len(tc)}")
            for t in tc:
                fn = t.get("function") or {}
                tname = fn.get("name") or t.get("name")
                targs = str(fn.get("arguments") or t.get("arguments"))
                print(f"      Tool: {tname} | call_id: {t.get('id')} | args: {targs[:80]}")
                if "_gemini_content" in t:
                    print("      Has _gemini_content envelope: True")
                    gcont = t["_gemini_content"]
                    parts = gcont.get("parts") or []
                    print(f"        _gemini_content parts count: {len(parts)}")
                    for pidx, p in enumerate(parts):
                        is_th = p.get("thought", False)
                        sig = p.get("thought_signature")
                        has_sig = sig is not None
                        fc = p.get("function_call")
                        print(f"        Part {pidx}: thought={is_th}, has_sig={has_sig}, has_fc={fc is not None}")

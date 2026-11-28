import json

with open("artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_C_s456_r0_att0.json", "r", encoding="utf-8") as f:
    c = json.load(f)

for idx, inter in enumerate(c["interactions"]):
    req = inter.get("canonical_request", {})
    msgs = req.get("messages", [])
    print(f"--- Interaction {idx} ---")
    print(f"Messages count: {len(msgs)}")
    for m_i, m in enumerate(msgs):
        role = m.get("role")
        name = m.get("name")
        tc_id = m.get("tool_call_id")
        content_preview = str(m.get("content"))[:80].replace("\n", " ")
        print(f"  msg {m_i}: role={role} name={name} tc_id={tc_id} content={content_preview}")

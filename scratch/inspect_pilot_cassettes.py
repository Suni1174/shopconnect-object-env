import json
from pathlib import Path
import sys

sys.path.insert(0, "src")
from shopconnect_env.providers import InteractionCassette

pilot_dir = Path("artifacts/cassettes/pilot")
for att in range(3):
    print(f"=== ATTEMPT {att} ===")
    for cond in ["A", "B", "C"]:
        p = pilot_dir / f"cassette_task_02_commit_scale_fri_dinner_servings_{cond}_s42_r0_att{att}.json"
        cass = InteractionCassette.load(p, verify=True)
        print(f"Condition {cond} (Attempt {att}):")
        print(f"  Cassette ID: {cass.cassette_id}")
        print(f"  Cassette Hash: {cass.cassette_hash}")
        print(f"  Metadata: attempt_index={cass.metadata.get('attempt_index')}, condition_id={cass.metadata.get('condition_id')}")
        print(f"  Interactions count: {len(cass.interactions)}")
        for i, inter in enumerate(cass.interactions):
            err = inter.error
            resp = inter.response
            toks = resp.get("token_usage") if isinstance(resp, dict) else getattr(resp, "token_usage", None)
            print(f"    Interaction {i}: has_error={bool(err)}, has_resp={bool(resp)}, tokens={toks}")
            if err:
                err_type = err.get("error_type") if isinstance(err, dict) else getattr(err, "error_type", str(type(err)))
                err_msg = err.get("message") if isinstance(err, dict) else getattr(err, "message", str(err))
                print(f"      Error: {err_type}: {str(err_msg)[:120]}...")
            if resp:
                tc = resp.get("tool_calls") if isinstance(resp, dict) else getattr(resp, "tool_calls", None) or []
                tc_str = f", tool_calls={tc}" if tc else ""
                content = (resp.get("content") if isinstance(resp, dict) else getattr(resp, "content", "")) or ""
                content_clean = content.replace("\n", " ")[:100]
                print(f"      Content: {content_clean}...{tc_str}")

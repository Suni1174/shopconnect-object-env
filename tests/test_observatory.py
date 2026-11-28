"""Tests for the ShopConnect Agent Evaluation Observatory.

Validates read-only data ingestion, cryptographic cassette hash verification,
10-stage event timeline extraction, privacy guardrails, synchronized comparison
playback, state invariance, and HTTP server endpoint responses.
"""

from __future__ import annotations

import json
import sys
import threading
import time
import urllib.request
from pathlib import Path

# Ensure workspace root is in sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import pytest

from observatory.data_loader import ObservatoryDataLoader, compute_sha256
from observatory.server import create_server


@pytest.fixture(scope="module")
def data_loader():
    """Module-level data loader fixture."""
    return ObservatoryDataLoader()


def test_data_loader_initialization(data_loader):
    """Verify data loader loads all datasets and manifest."""
    assert data_loader.manifest, "Manifest should not be empty"
    assert data_loader.pilot_dataset, "Pilot dataset should not be empty"
    assert data_loader.plan_fixtures, "Plan fixtures should not be empty"
    assert len(data_loader.trials) == 27, "Must contain exactly 27 recorded trials"


def test_cassette_cryptographic_verification(data_loader):
    """Verify all 27 Gemini 3.8 Flash cassettes match their cryptographic SHA-256 digests."""
    status = data_loader.cassette_hash_status
    assert len(status) == 27, "Must track all 27 cassettes"
    
    unverified = [k for k, v in status.items() if not v.get("verified")]
    assert len(unverified) == 0, f"All cassettes must be verified, but found unverified: {unverified}"


def test_overview_kpis_and_confirmatory_summary(data_loader):
    """Verify Overview KPIs, reconciled means, and n=3 paired pilot baseline figures."""
    ov = data_loader.get_overview_data()
    kpis = ov["kpis"]
    assert kpis["total_recorded_trials"] == 27
    assert kpis["successful_trials"] == 15  # 9 confirmatory/pilot + 6 Cond A attempts on 42/123
    assert kpis["structural_failures"] == 11  # 11 structural HTTP 400 + 1 protocol error

    conf = ov["confirmatory_summary"]
    assert conf["n_paired_seeds"] == 3
    assert conf["task_success_rate"] == "100% (9/9)"
    assert "pilot_baseline_label" in conf
    
    cond_a = conf["condition_a"]
    cond_b = conf["condition_b"]
    cond_c = conf["condition_c"]
    
    # Latency reconciliation
    assert cond_a["mean_latency_ms"] == 12408.4
    assert cond_b["mean_latency_ms"] == 9407.0
    assert cond_c["mean_latency_ms"] == 14916.1
    assert "Fastest overall" in cond_b["latency_comparison"]
    assert "Highest overall" in cond_c["latency_comparison"]

    # Token reconciliation
    assert cond_a["mean_total_tokens"] == 13769.3
    assert cond_b["mean_total_tokens"] == 11813.3
    assert cond_c["mean_total_tokens"] == 17864.3

    assert cond_a["mean_candidate_tokens"] == 1123.0
    assert cond_b["mean_candidate_tokens"] == 76.7
    assert cond_c["mean_candidate_tokens"] == 101.0

    assert cond_a["mean_prompt_tokens"] == 12376.0
    assert cond_b["mean_prompt_tokens"] == 11447.3
    assert cond_c["mean_prompt_tokens"] == 17451.7

    # Cost comparisons
    assert cond_a["mean_cost_usd"] == 0.011719
    assert cond_b["mean_cost_usd"] == 0.007777
    assert cond_c["mean_cost_usd"] == 0.010833
    assert cond_b["cost_diff_vs_a_pct"] == "-33.6%"
    assert cond_c["cost_diff_vs_a_pct"] == "-7.6%"


def test_privacy_guardrail_no_raw_thought_exposure(data_loader):
    """Verify that private model chain-of-thought strings are NEVER exposed in trace events."""
    # Check trace for Seed 456 Condition C
    trace = data_loader.get_trial_trace(seed=456, condition="C", attempt=0)
    events = trace.get("events", [])
    assert len(events) > 0

    forbidden_keys = {"thought", "thought_signature", "thinking_text", "thoughts"}
    for ev in events:
        details = ev.get("details", {})
        # Ensure no forbidden key with string content
        for k, v in details.items():
            assert k not in forbidden_keys, f"Found forbidden thought key {k} in event step {ev.get('step')}"
            if isinstance(v, dict):
                for sub_k in v:
                    assert sub_k not in forbidden_keys, f"Found forbidden sub-key {sub_k}"

        # Ensure thinking_tokens count is preserved
        if ev.get("type") == "MODEL_RESPONSE_RECEIVED":
            assert "thinking_tokens" in details
            assert details["thinking_tokens"] >= 0


def test_10_stage_event_pipeline(data_loader):
    """Verify that all 10 execution stages are properly modeled across trials."""
    trace_c = data_loader.get_trial_trace(seed=456, condition="C", attempt=0)
    event_types = {ev["type"] for ev in trace_c.get("events", [])}

    expected_stages = {
        "SESSION_INITIALIZED",
        "SYSTEM_PROMPT_CONFIGURED",
        "USER_REQUEST_INGESTED",
        "MODEL_REQUEST_DISPATCHED",
        "MODEL_RESPONSE_RECEIVED",
        "TOOL_CALL_REQUESTED",
        "POLICY_ENGINE_EVALUATION",
        "ACTION_BROKER_EXECUTION",
        "TERMINAL_STATE_VERIFICATION"
    }
    missing = expected_stages - event_types
    assert not missing, f"Missing execution stages: {missing}"


def test_side_by_side_comparison_playback(data_loader):
    """Verify side-by-side comparison data and 7 synchronized playback frames."""
    comp = data_loader.get_comparison_data(seed=456)
    frames = comp.get("playback_frames", [])
    assert len(frames) == 7, "Must contain exactly 7 playback frames"

    # Frame 0: Init
    assert frames[0]["condition_a"]["status"] == "Initializing"
    # Frame 1: Turn 0 (Cond A completed)
    assert frames[1]["condition_a"]["status"] == "COMPLETED"
    # Frame 3: Turn 2 (Cond B completed)
    assert frames[3]["condition_b"]["status"] == "COMPLETED"
    # Frame 5: Turn 4 (Cond C completed)
    assert frames[5]["condition_c"]["status"] == "COMPLETED"


def test_state_inspector_invariance_and_scaling(data_loader):
    """Verify 21-slot meal plan, 0% non-target drift, and exact cryptographic hashes."""
    state_data = data_loader.get_state_inspector_data(seed=456)
    assert state_data["total_slots"] == 21
    assert state_data["unchanged_slots_count"] == 20
    assert state_data["mutated_slots_count"] == 1
    assert state_data["unintended_drift_percentage"] == 0.0

    # Target slot check
    target_slot = [s for s in state_data["slots"] if s["is_mutated"]][0]
    assert target_slot["day"] == "Friday"
    assert target_slot["meal_type"] == "dinner"
    assert target_slot["initial_servings"] == 2
    assert target_slot["final_servings"] == 4
    assert target_slot["servings_delta"] == 2

    # Ingredient scaling check
    scaling = state_data["recipe_scaling"]
    assert scaling["scaling_factor"] == 2.0
    ing_map = {i["ingredient_id"]: i for i in scaling["ingredients"]}
    assert ing_map["ing_chicken_breast"]["delta"] == 350.0
    assert ing_map["ing_brown_rice"]["delta"] == 150.0
    assert ing_map["ing_carrot"]["delta"] == 2.0
    assert ing_map["ing_olive_oil"]["delta"] == 15.0

    # Cryptographic hashes
    hashes = state_data["hashes"]
    assert hashes["initial_plan_sha256"] == "9730bea00ea84cb4c3de736e000cd358c3aae14a6370497c4cd87fbea429a9ad"
    assert hashes["final_plan_sha256"] == "1d38b85489245f3e50e6b943bd877bdb5bc46d1f500b885882690b80de661239"
    assert hashes["initial_basket_sha256"] == "d1d2c7be1058d1b195410676836f6e5f4493e836978efe9a331396d0ac004bae"
    assert hashes["final_basket_sha256"] == "cf9950f9dd6301c06edb2927c19001f455a2056368f17465a6134b3bbfb19981"


def test_cassette_count_and_classification_reconciliation(data_loader):
    """Verify cassette count, attempt count, and pilot baseline classification reconciliation.
    
    Reconciliation requirements:
    1. 27 Gemini 3.8 Flash cassettes present on disk in artifacts/cassettes/gemini_3.8_flash/.
    2. 32 cassette entries in docs/g4_experiment_manifest.json (21 frozen Gemini cassettes
       for seeds 42, 123, 456 + 11 legacy pilot cassettes in artifacts/cassettes/pilot/).
    3. 6 post-freeze Gemini cassettes (seeds 789 and 101112) tracked in g4_5 and g4_6 registries.
    4. 27 condition-attempts total (15 base + 12 retries across seeds 42 and 123).
    5. 9 successful paired pilot trials (Seeds 456, 789, 101112; 3 blocks x 3 conditions).
    """
    cassette_dir = Path(root_dir) / "artifacts" / "cassettes" / "gemini_3.8_flash"
    gemini_cassettes = list(cassette_dir.glob("*.json"))
    assert len(gemini_cassettes) == 27, f"Expected 27 Gemini cassettes on disk, found {len(gemini_cassettes)}"

    # Check manifest entries
    manifest_entries = data_loader.manifest.get("entries", {})
    manifest_cassette_entries = [k for k in manifest_entries if "artifacts/cassettes/" in k]
    assert len(manifest_cassette_entries) == 32, (
        f"Expected 32 cassette entries in manifest (21 Gemini + 11 legacy), found {len(manifest_cassette_entries)}"
    )

    # Check attempts and trials
    assert len(data_loader.trials) == 27, "Expected exactly 27 recorded condition-attempts"
    successful_baseline_trials = [
        t for t in data_loader.trials 
        if t["seed"] in (456, 789, 101112) and t["attempt"] == 0 and t["task_success"]
    ]
    assert len(successful_baseline_trials) == 9, "Expected exactly 9 successful pilot baseline trials"


def test_g4_9_2_record_terminology_and_outcomes(data_loader):
    """Verify G4.9.2 record terminology, condition outcome, and paired-block outcome separation."""
    ov = data_loader.get_overview_data()
    kpis = ov["kpis"]
    
    # 1. Record Terminology
    assert kpis["recorded_condition_attempt_records"] == 27
    assert kpis["canonical_condition_seed_identities"] == 15
    assert kpis["successful_paired_blocks"] == 3
    assert kpis["failed_paired_blocks"] == 2
    assert kpis["successful_condition_runs"] == 9
    assert kpis["failed_condition_attempts"] == 12
    assert kpis["isolated_cond_a_successful_attempts"] == 6
    assert "not independent experimental observations" in kpis["attempt_independence_explanation"]
    
    # 2. Integrity badge verification
    badge = ov["integrity_badge"]
    assert badge["label"] == "27/27 Loaded Gemini Cassettes Hash-Verified"
    assert badge["manifest_verified_count"] == 21
    assert badge["registry_verified_count"] == 6
    assert badge["total_verified"] == 27
    assert "original G4.4.3.1 source-freeze manifest" in badge["description"]
    assert "artifact registries" in badge["description"]

    # 3. Separation of condition outcome and paired-block outcome
    trials = data_loader.trials
    assert len(trials) == 27
    
    # Seeds 42 and 123: Condition A is SUCCESS, B/C are FAIL, Paired Block is FAILED
    for t in trials:
        if t["seed"] in (42, 123):
            assert t["paired_block_outcome"] == "FAILED"
            assert t["paired_block_status"] == "FAILED"
            assert not t["is_paired_block_successful"]
            if t["condition"] == "A":
                assert t["condition_outcome"] == "SUCCESS"
                assert t["task_success"] is True
                assert t["actual_outcome"] == "COMMIT"
            else:  # Conditions B and C
                assert t["condition_outcome"] == "FAIL"
                assert t["task_success"] is False
                assert t["actual_outcome"] in ("ERROR", "PROTOCOL_ERROR")
        else:
            # Seeds 456, 789, 101112: All conditions SUCCESS, Paired Block is COMPLETE
            assert t["paired_block_outcome"] == "COMPLETE"
            assert t["paired_block_status"] == "COMPLETE"
            assert t["is_paired_block_successful"] is True
            assert t["condition_outcome"] == "SUCCESS"
            assert t["task_success"] is True
            assert t["actual_outcome"] == "COMMIT"

    # 4. Provenance source categorization
    manifest_provenance_count = 0
    registry_provenance_count = 0
    for fname, info in data_loader.cassette_hash_status.items():
        assert info["verified"] is True
        if info["provenance_category"] == "manifest_frozen":
            manifest_provenance_count += 1
            assert "source-freeze manifest" in info["provenance_source"]
        elif "registry" in info["provenance_category"]:
            registry_provenance_count += 1
            assert "artifact registry" in info["provenance_source"]

    assert manifest_provenance_count == 21
    assert registry_provenance_count == 6


def test_g4_9_3_absent_token_metadata_and_genuine_zeros(data_loader):
    """Verify G4.9.3 handling of absent raw token metadata vs genuine reported zeros.
    
    Requirements:
    1. Where raw token usage metadata is absent (e.g. Seed 42 Condition B att0, att1, att2):
       - token_metadata_available is False.
       - Token counts are None (UI renders UNAVAILABLE, not 0).
       - Estimated cost is None (UI renders N/A).
       - Actual request latency is strictly preserved (89.3, 72.4, 79.9 ms).
       - Original failure classification is preserved (is_structural_failure=True, actual_outcome='ERROR').
    2. Where genuine reported zero values exist (e.g. Seed 123 Condition C att1 thinking_tokens=0):
       - token_metadata_available is True.
       - genuine zero is preserved as integer 0.
    """
    trials_map = data_loader.trials_map
    
    # 1. Inspect Seed 42 Condition B attempts
    for att, exp_lat in [(0, 89.3), (1, 72.4), (2, 79.9)]:
        t = trials_map.get((42, "B", att))
        assert t is not None
        assert t["token_metadata_available"] is False
        assert t["prompt_tokens"] is None
        assert t["candidate_tokens"] is None
        assert t["thinking_tokens"] is None
        assert t["total_reported_token_usage"] is None
        assert t["estimated_cost_usd"] is None
        assert t["estimated_cost_formatted"] == "N/A"
        assert t["latency_ms"] == exp_lat
        assert t["is_structural_failure"] is True
        assert t["actual_outcome"] == "ERROR"
        assert t["error_details"] is not None

    # 2. Inspect Seed 123 Condition C att1: genuine reported thinking_tokens = 0
    t_123_c_1 = trials_map.get((123, "C", 1))
    assert t_123_c_1 is not None
    assert t_123_c_1["token_metadata_available"] is True
    assert t_123_c_1["prompt_tokens"] == 3216
    assert t_123_c_1["candidate_tokens"] == 24
    assert t_123_c_1["thinking_tokens"] == 0  # Genuine reported zero!
    assert t_123_c_1["total_reported_token_usage"] == 3240
    assert t_123_c_1["estimated_cost_usd"] == 0.001683
    assert t_123_c_1["estimated_cost_formatted"] == "$0.001683"
    assert t_123_c_1["latency_ms"] == 2882.4


def test_g4_9_3_1_dataset_classification_and_retries(data_loader):
    """Verify G4.9.3.1 dataset classification, retries, and display mapping.
    
    Validates:
    - Seed 456: A, B, C = condition SUCCESS; paired block COMPLETE.
    - Seed 789: A, B, C = condition SUCCESS; paired block COMPLETE.
    - Seed 101112: A, B, C = condition SUCCESS; paired block COMPLETE.
    - Seed 42: A = condition SUCCESS; B/C = condition FAIL; all paired block FAILED.
    - Seed 123: A = condition SUCCESS; B/C = condition FAIL; all paired block FAILED.
    - Every retry record (att0, att1, att2) evaluated separately.
    - Condition outcome is NEVER derived from paired block outcome.
    - Missing raw usage metadata yields UNAVAILABLE tokens and N/A cost.
    - Genuine numeric zero values are preserved.
    """
    trials_map = data_loader.trials_map
    trials = data_loader.trials
    assert len(trials) == 27, "Must contain exactly 27 recorded condition-attempt records"

    # 1. Successful Paired Baseline Seeds: 456, 789, 101112
    for s in (456, 789, 101112):
        for c in ("A", "B", "C"):
            rec = trials_map.get((s, c, 0))
            assert rec is not None, f"Missing record for seed {s} cond {c} att 0"
            assert rec["condition_outcome"] == "SUCCESS", f"Seed {s} Cond {c} condition outcome must be SUCCESS"
            assert rec["paired_block_outcome"] == "COMPLETE", f"Seed {s} Cond {c} paired block outcome must be COMPLETE"
            assert rec["task_success"] is True
            assert rec["token_metadata_available"] is True
            assert rec["total_reported_token_usage"] > 0
            assert rec["estimated_cost_usd"] > 0

    # 2. Failed Integration Block: Seed 42 across all retry records (att0, att1, att2)
    for att in (0, 1, 2):
        # Condition A: individual attempt is SUCCESS, paired block is FAILED
        rec_a = trials_map.get((42, "A", att))
        assert rec_a is not None
        assert rec_a["condition_outcome"] == "SUCCESS"
        assert rec_a["paired_block_outcome"] == "FAILED"
        assert rec_a["task_success"] is True

        # Condition B: individual attempt is FAIL, paired block is FAILED (missing metadata)
        rec_b = trials_map.get((42, "B", att))
        assert rec_b is not None
        assert rec_b["condition_outcome"] == "FAIL"
        assert rec_b["paired_block_outcome"] == "FAILED"
        assert rec_b["task_success"] is False
        assert rec_b["token_metadata_available"] is False
        assert rec_b["prompt_tokens"] is None
        assert rec_b["candidate_tokens"] is None
        assert rec_b["thinking_tokens"] is None
        assert rec_b["total_reported_token_usage"] is None
        assert rec_b["estimated_cost_usd"] is None
        assert rec_b["estimated_cost_formatted"] == "N/A"
        assert rec_b["latency_ms"] in (89.3, 72.4, 79.9)

        # Condition C: individual attempt is FAIL, paired block is FAILED
        rec_c = trials_map.get((42, "C", att))
        assert rec_c is not None
        assert rec_c["condition_outcome"] == "FAIL"
        assert rec_c["paired_block_outcome"] == "FAILED"
        assert rec_c["task_success"] is False
        assert rec_c["token_metadata_available"] is True
        assert rec_c["total_reported_token_usage"] > 0

    # 3. Failed Integration Block: Seed 123 across all retry records (att0, att1, att2)
    for att in (0, 1, 2):
        # Condition A: individual attempt is SUCCESS, paired block is FAILED
        rec_a = trials_map.get((123, "A", att))
        assert rec_a is not None
        assert rec_a["condition_outcome"] == "SUCCESS"
        assert rec_a["paired_block_outcome"] == "FAILED"
        assert rec_a["task_success"] is True

        # Condition B: individual attempt is FAIL, paired block is FAILED
        rec_b = trials_map.get((123, "B", att))
        assert rec_b is not None
        assert rec_b["condition_outcome"] == "FAIL"
        assert rec_b["paired_block_outcome"] == "FAILED"
        assert rec_b["task_success"] is False

        # Condition C: individual attempt is FAIL, paired block is FAILED
        rec_c = trials_map.get((123, "C", att))
        assert rec_c is not None
        assert rec_c["condition_outcome"] == "FAIL"
        assert rec_c["paired_block_outcome"] == "FAILED"
        assert rec_c["task_success"] is False

    # 4. Genuine reported numeric zero preservation
    genuine_zero_cases = [
        (123, "C", 1, "thinking_tokens"),
        (123, "A", 2, "thinking_tokens"),
        (42, "A", 1, "thinking_tokens"),
        (456, "B", 0, "thinking_tokens"),
    ]
    for s, c, a, field in genuine_zero_cases:
        r = trials_map.get((s, c, a))
        assert r is not None
        assert r["token_metadata_available"] is True
        assert r[field] == 0, f"Expected genuine zero for seed {s} cond {c} att {a} field {field}"

    # 5. Summary counts of the 27 records
    success_cond_count = sum(1 for t in trials if t["condition_outcome"] == "SUCCESS")
    fail_cond_count = sum(1 for t in trials if t["condition_outcome"] == "FAIL")
    complete_block_count = sum(1 for t in trials if t["paired_block_outcome"] == "COMPLETE")
    failed_block_count = sum(1 for t in trials if t["paired_block_outcome"] == "FAILED")

    assert success_cond_count == 15  # 9 paired baseline + 6 isolated Cond A on 42/123
    assert fail_cond_count == 12     # 12 failed condition attempts on 42/123
    assert complete_block_count == 9 # 3 blocks x 3 conditions = 9
    assert failed_block_count == 18   # 2 blocks x 9 attempts = 18


def test_analytics_and_construct_validity(data_loader):
    """Verify failure forensics and 24-task construct validity distribution."""
    an = data_loader.get_analytics_data()
    cases = an["forensic_cases"]
    assert len(cases) == 2, "Must contain 2 forensic case studies (Seed 42 and Seed 123)"
    
    cv = an["benchmark_construct_validity"]
    assert cv["total_confirmatory_tasks"] == 24
    fits = cv["primary_architectural_fit"]
    assert fits["condition_b_primary"]["count"] == 9
    assert fits["condition_c_primary"]["count"] == 9
    assert fits["condition_a_primary"]["count"] == 2
    assert fits["architecturally_neutral"]["count"] == 4
    total_classified = (
        fits["condition_b_primary"]["count"]
        + fits["condition_c_primary"]["count"]
        + fits["condition_a_primary"]["count"]
        + fits["architecturally_neutral"]["count"]
    )
    assert total_classified == 24


def test_http_server_endpoints():
    """Verify HTTP server launches and serves all REST API routes and static assets."""
    server = create_server(host="127.0.0.1", port=8181)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.3)

    base_url = "http://127.0.0.1:8181"
    try:
        # Test /api/overview
        with urllib.request.urlopen(f"{base_url}/api/overview") as res:
            assert res.status == 200
            data = json.loads(res.read().decode())
            assert data["kpis"]["total_recorded_trials"] == 27

        # Test /api/architectures
        with urllib.request.urlopen(f"{base_url}/api/architectures") as res:
            assert res.status == 200
            data = json.loads(res.read().decode())
            assert len(data["architectures"]) == 3

        # Test /api/trial
        with urllib.request.urlopen(f"{base_url}/api/trial?seed=456&condition=C&attempt=0") as res:
            assert res.status == 200
            data = json.loads(res.read().decode())
            assert len(data["events"]) > 0

        # Test /api/compare
        with urllib.request.urlopen(f"{base_url}/api/compare?seed=456") as res:
            assert res.status == 200
            data = json.loads(res.read().decode())
            assert len(data["playback_frames"]) == 7

        # Test /api/state
        with urllib.request.urlopen(f"{base_url}/api/state?seed=456") as res:
            assert res.status == 200
            data = json.loads(res.read().decode())
            assert data["total_slots"] == 21

        # Test /api/analytics
        with urllib.request.urlopen(f"{base_url}/api/analytics") as res:
            assert res.status == 200
            data = json.loads(res.read().decode())
            assert len(data["forensic_cases"]) == 2

        # Test /api/manifest
        with urllib.request.urlopen(f"{base_url}/api/manifest") as res:
            assert res.status == 200
            data = json.loads(res.read().decode())
            assert data["total_manifest_entries"] == 116

        # Test Static file: index.html
        with urllib.request.urlopen(f"{base_url}/") as res:
            assert res.status == 200
            content = res.read().decode()
            assert "ShopConnect Agent Observatory" in content

        # Test Static file: styles.css
        with urllib.request.urlopen(f"{base_url}/styles.css") as res:
            assert res.status == 200
            content = res.read().decode()
            assert "--color-cond-a" in content

        # Test Static file: app.js
        with urllib.request.urlopen(f"{base_url}/app.js") as res:
            assert res.status == 200
            content = res.read().decode()
            assert "playback" in content
    finally:
        server.shutdown()
        server.server_close()

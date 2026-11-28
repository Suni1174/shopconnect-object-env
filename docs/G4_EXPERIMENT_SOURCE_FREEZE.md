# ShopConnect Gemini Research — Experiment Source Freeze and Provenance Manifest
**Milestone:** G4.4.3.1 (Corrected & Completed G4 Source Freeze)  
**Date (UTC):** 2026-11-25  
**Target Pilot:** `task_02_commit_scale_fri_dinner_servings` | Canonical Seed 456 | Repetition 0  
**Status:** FROZEN & CRYPTOGRAPHICALLY ATTESTED (COMPLETE)  

---

## 1. Executive Summary & Provenance Attestation

This document establishes the official, reconciled cryptographic provenance freeze and source version manifest for the ShopConnect Gemini benchmark implementation following the successful execution of **TASK G4.4** (Seed 456, Repetition 0).

> [!IMPORTANT]
> **Working Tree Hash-Based Freeze Attestation**  
> This is a hash-based cryptographic freeze of the active working tree, which contains uncommitted changes across 9 tracked modified files on branch `main` at base commit `f4c30e2f9ca95e032f0e9ebbd38b90ff1c60e59e`.

In Task G4.4, the canonical paired experimental block for `task_02_commit_scale_fri_dinner_servings` achieved terminal `COMMIT` status across all three conditions on attempt 0 (`att0`):
- **Condition A (Text-only conversational planner):** 1 interaction, outcome `COMMIT`.
- **Condition B (Tool-calling reactive agent):** 3 interactions, outcome `COMMIT` (calling `get_schedule_slot`, `get_full_plan`, and `scale_recipe_servings`).
- **Condition C (Tool-calling deliberative agent with scratchpad/summary):** 5 interactions, outcome `COMMIT` (calling `get_schedule_slot`, `get_full_plan`, and `scale_recipe_servings`, followed by deliberate review and terminal `commit_meal_plan`).

All 116 files comprising the full execution surface—including 100% of runtime source files, validation engines, prompt templates, context builders, operations, benchmark assets, configuration, execution scripts, tests, and all historical and active cassettes—are indexed with SHA-256 digests in this document and in the canonical machine-readable JSON manifest [g4_experiment_manifest.json](file:///c:/Users/deepu/OneDrive/Desktop/shopconnect-object-env/docs/g4_experiment_manifest.json).

---

## 2. Repository Identity & Working Tree State

### 2.1 Git Repository Identity
- **Top-level Directory:** `C:/Users/deepu/OneDrive/Desktop/shopconnect-object-env`
- **Current Branch:** `main`
- **HEAD Commit:** `f4c30e2f9ca95e032f0e9ebbd38b90ff1c60e59e`
- **Worktrees:** Exactly 1 active worktree (`C:/Users/deepu/OneDrive/Desktop/shopconnect-object-env`)

### 2.2 Verified Git Log (`git log -5 --oneline`)
```text
f4c30e2 feat: add reproducible trial provenance and state hashing
6df1533 feat: align B/C interaction and information parity
50c319f feat: add shared B/C interaction budget and telemetry
5cd0c9c docs: add experimental protocol v3
0e2702e refactor: finalize M1 runtime contracts and rejection taxonomy
```
*Reconciliation Note:* Commit `1b0f507` cited in the initial G4.4.2 draft was confirmed in Task G4.4.3 to be an unverified documentation transcription error. The repository HEAD has consistently remained at `f4c30e2` across all G4 milestones.

### 2.3 Working Tree Status (`git status --short`)
```text
 M .env.example
 M src/shopconnect_env/agents/__init__.py
 M src/shopconnect_env/agents/condition_a_agent.py
 M src/shopconnect_env/agents/condition_b_agent.py
 M src/shopconnect_env/agents/condition_c_agent.py
 M src/shopconnect_env/agents/providers.py
 M src/shopconnect_env/evaluation/__init__.py
 M src/shopconnect_env/evaluation/metrics.py
 M src/shopconnect_env/evaluation/runner.py
```
`git diff --check` exits with status `0` (clean, zero whitespace/lint errors).

---

## 3. Manifest Summary by Category

| Category | File Count | Description |
| :--- | :---: | :--- |
| **`source`** | 42 | 100% of runtime Python source files under `src/shopconnect_env/` |
| **`benchmark_data`** | 3 | Canonical catalog, meal plan fixtures, and task definitions |
| **`configuration`** | 3 | Python requirements, pytest settings, and environment template |
| **`execution_script`** | 2 | Live Gemini pilot and smoke test runners |
| **`documentation`** | 3 | Protocol V3 and benchmark research specifications |
| **`test`** | 31 | Complete offline pytest suite (668 passing tests) |
| **`cassette`** | 32 | 21 Gemini cassettes (s456, s123, s42) + 11 historical baseline files |
| **TOTAL** | **116** | **Cryptographically verified entries** |

---

## 4. Environment and Protocol Configuration

| Parameter | Value | Verification |
| :--- | :--- | :--- |
| **Python Version** | `3.14.7` | `sys.version` |
| **Platform** | `win32` (`Windows 11`) | `sys.platform` |
| **Google GenAI SDK** | `3.1.0` | Distribution metadata |
| **Model** | `gemini-3.8-flash` | Provider configuration |
| **Thinking Level** | `medium` | `GenerateContentConfig(thinking_config=...)` |
| **Max Output Tokens** | `2048` | Bounded output token budget |
| **Temperature** | *Omitted* | Per Google GenAI SDK recommendation |
| **Active Coordinate** | Seed `456`, Repetition `0` | Canonical successful coordinate |
| **Canonical Seeds** | `[42, 123, 456, 789, 101112]` | Protocol V3 Section 3.2 |
| **Retry Policy** | Structural failures fail-fast closed; transient infra reruns up to 2x | Protocol V3 Section 6.5 |

---

## 5. Source Code Checksums (SHA-256)

### Runtime Source Files (`source`) (42 files)

| File Path | Size (Bytes) | SHA-256 Checksum |
| :--- | :---: | :--- |
| `src/shopconnect_env/__init__.py` | 203 | `1d8a00d909317aa1cd0f63767b3093796335348396b197ebc13a1bafc67bbd7e` |
| `src/shopconnect_env/agents/__init__.py` | 2,399 | `db5fbfca33fb751e15577b4898745ba9b2c2691a8b974e0e063e6c4c538d8572` |
| `src/shopconnect_env/agents/base.py` | 6,795 | `766b677044a71f6dbc8b903dd5c0bcb1fcfc64568e6212a4ecd13943afdf8b1a` |
| `src/shopconnect_env/agents/condition_a_agent.py` | 28,688 | `ed33ae46448c3915562b3e7e60fa3bec61686a46068e8c27cf449655df05a294` |
| `src/shopconnect_env/agents/condition_b_agent.py` | 42,624 | `c803b35958bf3d85f3b4631705bc959ac11c924c0cf7942eb87eb7ad524ec998` |
| `src/shopconnect_env/agents/condition_c_agent.py` | 46,490 | `413bb638bc28134252761fdd6ca86deaf02201b1cf10c96ea98d382d04d71e46` |
| `src/shopconnect_env/agents/interaction_budget.py` | 18,043 | `f0c9d784fc13fb2fb9963534fd5039aa1e4a2be4a209a26ae554e48498f62145` |
| `src/shopconnect_env/agents/mock_agent.py` | 18,627 | `3de15722cba7a55173b555762c89672275ef7c0b9255cbcbfcfdac8982fa4a7b` |
| `src/shopconnect_env/agents/providers.py` | 111,270 | `bd73555a6539b5acf93b277cd41b1486022186e3afcdb4ec8a439c0f6de26bd6` |
| `src/shopconnect_env/context/__init__.py` | 1,630 | `e619c4b26e38c820b70b5843b4c843664e716cfb2d1a4d03a6b3da1134c0e464` |
| `src/shopconnect_env/context/base.py` | 10,836 | `73c1e7077ab1ccfec83c6a4d1c92ba7dd8a81812f879ecc7e7723d48aba40ae6` |
| `src/shopconnect_env/context/full_state.py` | 5,696 | `e98def8f0d13aa7504cb32476fe7354d3ab626fb08eae522d01f295d51a8711b` |
| `src/shopconnect_env/context/object_context.py` | 25,490 | `54dbfc1a4e00f11b03e52d168e8a033de610ff94282d8d3bfd0dd91a8724a25f` |
| `src/shopconnect_env/context/tool_context.py` | 13,493 | `37d4d91957c7e33a3c2dc59a30ba72e7bcd7c13cb253ee3f92ba57e8b3b11ded` |
| `src/shopconnect_env/domain/__init__.py` | 763 | `4bafdfee6464e2f1b7f42bd72730b12dee2447acf02da30537cd758734c5101b` |
| `src/shopconnect_env/domain/models.py` | 17,131 | `f6b752f6f070f58cabccc9cea48ee91a10fbf4cc61bb7a9f0b10000fac6473ec` |
| `src/shopconnect_env/domain/query_service.py` | 12,536 | `e222ebd86f2860244c87f7559799e998282e8f2c8acb14665136760789fc9a04` |
| `src/shopconnect_env/evaluation/__init__.py` | 10,160 | `79d1898369c048346a852b9e1b64ab4328b85779ccbbba2a9c07d5277de79081` |
| `src/shopconnect_env/evaluation/dialogue_trace.py` | 15,283 | `bf0882ef33a4e00ac47601518d7d0bc33833fcc665204973433578bdfcb1290d` |
| `src/shopconnect_env/evaluation/gemini_pilot.py` | 58,741 | `6ddd67cd9782072282d5924c5f97879a727980590e4607f7228099f1d7f01489` |
| `src/shopconnect_env/evaluation/groq_pilot.py` | 93,577 | `e6f21f7df90ac3844ab0201c58bb88761024c788c45ba5551fa9ad7df23c8ffd` |
| `src/shopconnect_env/evaluation/metrics.py` | 32,494 | `beb10b11aad7031e93dbcc25dbfd8ae50334a4f4fd6e3fb61f2a493c898655bf` |
| `src/shopconnect_env/evaluation/ollama_pilot.py` | 44,311 | `a56374f6ca4faa3061ebd0d3999bd6e037d5b6f20f0c42e1cb961556386dac1d` |
| `src/shopconnect_env/evaluation/openrouter_pilot.py` | 42,011 | `bdf3dadb40fe78cdb71ac33439736c4e1c8f4d4e29360a235759e7ef68ab3d84` |
| `src/shopconnect_env/evaluation/pilot.py` | 31,778 | `60cda08d4aa6de8706b84173acdf1d7c8f2ffd467046b7850211f4be7ffc36b7` |
| `src/shopconnect_env/evaluation/quota_preflight.py` | 7,322 | `a6871f57df19ee9bd685232e8a66801977df0b1e2a8c79d1a0cca07ae2f50f8c` |
| `src/shopconnect_env/evaluation/repetition_runner.py` | 58,176 | `8de54975952174a2005a3cd5ba9f3f0c604592fd97a9a6859b6ea168240c3397` |
| `src/shopconnect_env/evaluation/runner.py` | 98,559 | `5b354aa02010ba23a9407fa8929caa6843977e490f60b003a9df44aeaab60589` |
| `src/shopconnect_env/evaluation/state_hasher.py` | 5,619 | `863c0670e5e826db0d93b621dc7e7a9b2f01858580fa097d2fc9b1522b9c5442` |
| `src/shopconnect_env/evaluation/tasks.py` | 21,101 | `d0276a09f238ad024c66d9a334d5e39fb820dbb3b0bdb1f0c987b314a65da3b6` |
| `src/shopconnect_env/operations/__init__.py` | 374 | `44f07b45ae63ab80e63599b59891b8a5d6b1bbea483c56cdb0de184a746b03ae` |
| `src/shopconnect_env/operations/basket_calculator.py` | 1,363 | `55a38b698e125e571c6d2c0a8345d13030ae8932d439e58d33ab4d6b1a3030f9` |
| `src/shopconnect_env/operations/mutations.py` | 4,986 | `67b7dc76159fc6f0d01e6cf866cd745c7c1fc4441eefcbe49e0af6d7cf0fd1c6` |
| `src/shopconnect_env/providers/__init__.py` | 1,206 | `33d4a58b427325f784cdabda33da50dfc67cadaabced792fa71b06b5e57513b0` |
| `src/shopconnect_env/providers/cache_replay_provider.py` | 12,523 | `66e843f2884658c780acfa3e18124f389bb56e2e16b79f59e8f51aeec400b9aa` |
| `src/shopconnect_env/providers/cassette.py` | 10,045 | `ed9bc3bf4f596be06f45a1a8caf790376cae58caa64cb99704cc76bd1569143e` |
| `src/shopconnect_env/providers/fingerprint.py` | 6,580 | `e28cfdba4835c55243d795ce216261eed96cf2fdb355b8d50f682f959769a3cb` |
| `src/shopconnect_env/providers/recording_provider.py` | 14,606 | `4d7910df7460b049fdb06bcf8477f8fc26cabd4ea5e1f61cd98c796aa11e8641` |
| `src/shopconnect_env/validation/__init__.py` | 878 | `941b3399a095d0af165b6dcd38a07d4fcea00175e56e7329d5528f44c72187c6` |
| `src/shopconnect_env/validation/broker.py` | 15,339 | `17ed17380547a3071d23e19153f7f615875845790434558ef047c51e101ba43f` |
| `src/shopconnect_env/validation/policy_engine.py` | 16,617 | `17e0a70e081b64f02c1fccf2794ce885264e7d7b3d4dd14cb16935de8282f26b` |
| `src/shopconnect_env/validation/schemas.py` | 10,333 | `bd65782264f6f2e701c8aebe2f655f7a276b7bab2206ae5988cd1a85428e6abc` |

### Benchmark Data Assets (`benchmark_data`) (3 files)

| File Path | Size (Bytes) | SHA-256 Checksum |
| :--- | :---: | :--- |
| `data/catalog_seed.json` | 16,610 | `7fc5b5f9f2e3fd0aa819f9eba1e111d1d17b19f432b49a10dac40b867c6b6aad` |
| `data/plan_fixtures.json` | 34,298 | `2f35d03eed7c72e40719d01fa353316549d1e37099629938f2fe8886e3586805` |
| `data/tasks.jsonl` | 14,476 | `ee5c03e6ed281e4aa81922bd5c61276551bfc5d913caf3d5f5a9776b227c6df4` |

### Configuration Files (`configuration`) (3 files)

| File Path | Size (Bytes) | SHA-256 Checksum |
| :--- | :---: | :--- |
| `.env.example` | 98 | `a6a3dedcfe4cada3defb8c62f8c2458e89ff240f2a514d20723f4174abbeb30f` |
| `pytest.ini` | 74 | `7bde1a0b2e600d709e1f5be695341db1e131e681af8947ca2aa27117a40e56c1` |
| `requirements.txt` | 343 | `d0a50e7112508db3ac2bd9e2fe28cd531c8e6573ce2dfcbd4655467ba1945bd5` |

### Execution Scripts (`execution_script`) (2 files)

| File Path | Size (Bytes) | SHA-256 Checksum |
| :--- | :---: | :--- |
| `scripts/run_gemini_function_calling_smoke_test.py` | 22,484 | `c353409a7e8ee204540beca2bc5571f07a1aff202f5a006a852e3198dfcabf45` |
| `scripts/run_gemini_pilot.py` | 22,626 | `86cdda301909fdfa0231daa7e5a2997fd655b72f079a8c39eca62ab096069a71` |

### Documentation Specifications (`documentation`) (3 files)

| File Path | Size (Bytes) | SHA-256 Checksum |
| :--- | :---: | :--- |
| `docs/EXPERIMENTAL_PROTOCOL_V3.md` | 61,171 | `21940bc2a2bd29343e7d6a9173692f2a9690eadec9072ec8b473a7947c1b3d06` |
| `docs/IMPLEMENTATION_STATUS.md` | 26,221 | `336dd31198b5f6d1ec5cc9b76e4bb4de73319188c16f0397766ad9db9f811d4f` |
| `docs/RESEARCH_SPEC.md` | 45,158 | `f9700e01a17a737403a2f47ac8b2c3f496d36ae598f0418e2181a685f17f424b` |

### Regression Test Suite (`test`) (31 files)

| File Path | Size (Bytes) | SHA-256 Checksum |
| :--- | :---: | :--- |
| `tests/test_action_broker.py` | 17,150 | `149277848a7ed84b0cc2e19cdc7a47e78e8def2c32e94def88926b2d595d3c55` |
| `tests/test_cache_replay.py` | 46,944 | `9906a84ec8117dc88e9dc52d74d6c2f4e8e2f1f68be73fd3831805c2d2807f9a` |
| `tests/test_condition_agents.py` | 56,473 | `c4e526888f964727a6012b4e88f3e9cd72d249653e50f4d29bedd221da170116` |
| `tests/test_condition_b_agent.py` | 40,581 | `70f314f1ea7eb3b223c2933229ec5c9b0cf5dceb82ec0cea5eb5aad4deca6121` |
| `tests/test_context_builders.py` | 26,506 | `faceb28cd3ff6c43c59700e641f7047b1ffeba11cb07181129c2537594ae01df` |
| `tests/test_dialogue_tracing.py` | 40,611 | `c3b8ced88bef391a5c8aeecfe9c485cf9e0ad80c572af03cf1c16a4ade406df9` |
| `tests/test_domain_models.py` | 7,574 | `9b7d3e1660dbe03945aca00878a5471449bdcd41383c8b8209774cf7e84b4fef` |
| `tests/test_evaluation_runner.py` | 36,924 | `4b7f9014d3f0efb6ec57e2889a85e97b5612b2d2f47c5986953e652141035955` |
| `tests/test_evaluation_tasks.py` | 21,802 | `3f15a4d6206b0aef511d26e6b44e97aa5ab1db129d3eafa73bb5cafecd3e5096` |
| `tests/test_gemini_guardrails.py` | 47,800 | `d18b838f27a2fd78e9663bd26851b5136ff1a6f301ff17e89237c9b4af89316e` |
| `tests/test_gemini_pilot.py` | 49,769 | `5eecae0815f17caac1fce800417adf3240315d3c651218cc08ae383bdddcdec3` |
| `tests/test_gemini_pilot_preparation.py` | 13,854 | `62a7a2038d465ed1c8aed089c05912a072e20aaebefb1360b4f9d8f96ec0c73d` |
| `tests/test_gemini_provider.py` | 27,122 | `bb1213427cc7f213b7ae874f3d262abe1cba651649647856b55325ea1c234e9a` |
| `tests/test_groq_pilot.py` | 83,172 | `534cd8ecf8072cbf44b6eb3532de8cbfff3a371083925f543c52b1691fd65e82` |
| `tests/test_groq_provider.py` | 12,106 | `3b4d3c6442520a7e799bef2b24cd973a951a3985b995714c30579814f34b493b` |
| `tests/test_interaction_budget.py` | 31,897 | `9e67d44d3f42c204aa945cbcfa17bb7f843d764207d89c0cbb32dcc9101c0749` |
| `tests/test_llm_providers.py` | 19,719 | `ff1a182ceaec2394c362af4b29e3b109ebe53776e49f0220efd9cef750ba16b2` |
| `tests/test_m1_contracts.py` | 25,488 | `7b2f3ba9a3eca5b25d2cbb2371701194064c0be49c990eab11c1b0f645798d5d` |
| `tests/test_offline_pipeline.py` | 31,846 | `2ac0887cb1499aa40e1f95e0bb3bceed4c585a85e1cca3816da4cc4e399b85bf` |
| `tests/test_ollama_pilot.py` | 16,092 | `38de8dced438024080f0fc8f7db3ee57dfbc0c7934629823e45377359b4a98e6` |
| `tests/test_ollama_provider.py` | 18,199 | `368361163f6b219c9071833e2ac9e485fb6f2a8480cac9da5e1ebe326b820fa7` |
| `tests/test_openrouter_pilot.py` | 15,789 | `83f881a9aa18fdc661363f98963b5aae9524724000641a4a86bbf52845e536e7` |
| `tests/test_openrouter_provider.py` | 13,850 | `1127653562210fe049b05412dc8c24cd21db8a7a53c0578d0d6eb238cb16bf77` |
| `tests/test_operations.py` | 12,736 | `6d097b7e74c47bad903405c8ab97907939f6e8d67a21d52c800d7935d007d363` |
| `tests/test_pilot_runner.py` | 21,909 | `f628cabfc70785efcc350624a94d1df6146969611f0d04ccb9567ce04a350634` |
| `tests/test_policy_engine.py` | 13,353 | `2cabdf9d5cb9ce2ad9661659098065c91bfac7f3e22f6fc50d655d2a8d497f78` |
| `tests/test_protocol_v2.py` | 54,265 | `f99b8319e4eaae5506e51810f3abb93d7a2f810c2bcae1c6737b8f37a7ab0b78` |
| `tests/test_rate_limit_and_failure_classification.py` | 15,034 | `aa8f527815946f1d83dcad883e1df794705508c6d5f6bee4f8d39791b3df510f` |
| `tests/test_repetition_runner.py` | 35,247 | `b0ed196c89984c3db93d8a2282b9fb2d01c88b1ae186150d1a61ff8046d661dd` |
| `tests/test_simulation_reproducibility.py` | 33,891 | `a17efee0063d1dfbe229b55d5fc7d5e1f03e0610b260d6472469a6eca0668622` |
| `tests/test_validation_schemas.py` | 7,353 | `5220acdcea572ff177e3d1c0e446ac2cff8ef3e27076dce7d2993fcdd7e9c122` |

---

## 6. Pilot Cassette Registry & Provenance Chain

All cassettes reside in their canonical filesystem locations and have been cryptographically verified.

### 6.1 Active Canonical Pilot: Seed 456 (`artifacts/cassettes/gemini_3.8_flash/`)
| File Path | Size (Bytes) | SHA-256 Checksum | Internal Hash | Turns | Outcome |
| :--- | :---: | :--- | :---: | :---: | :---: |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_A_s456_r0_att0.json` | 51,023 | `20bb97ef6931ffd43d9920bc937eed7fab418ebf2bc3868962ae7742f2acfb17` | `N/A...` | 1 | `COMMIT` |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_B_s456_r0_att0.json` | 68,090 | `8ea5223f93d344994476ba21116cb8d1b6a74c2b49ffc50adab90b5729fd7223` | `N/A...` | 3 | `COMMIT` |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_C_s456_r0_att0.json` | 123,978 | `2c3e67a4a44023eab4fa965e6b7aed6716a1e83d0ecf8a56b7df85c2f477e237` | `N/A...` | 5 | `COMMIT` |

### 6.2 Exhausted Pilot: Seed 123 (`artifacts/cassettes/gemini_3.8_flash/`)
| File Path | Size (Bytes) | SHA-256 Checksum | Internal Hash | Turns |
| :--- | :---: | :--- | :---: | :---: |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_A_s123_r0_att0.json` | 51,025 | `bdc17774457c3da888f4cedf7f5e0f3a16d36ff4b76236427ec5e6a996086c4e` | `N/A...` | 1 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_A_s123_r0_att1.json` | 51,038 | `240b396e5648c1355eb6430e33290b1f78f6a052a5aa55746c46e464434e20e1` | `N/A...` | 1 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_A_s123_r0_att2.json` | 51,037 | `2edb6150abd701d8701e9e58687c15837630f3d4600720f05610babb1319cb8b` | `N/A...` | 1 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_B_s123_r0_att0.json` | 43,702 | `75877c6412ea777aa9cf861286c6d33f924629adc6a513469fc2efeae98b1b5a` | `N/A...` | 2 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_B_s123_r0_att1.json` | 43,441 | `8e32d4f17ce3fdf9841b3ffc3081fca7eb3dfde5a01ae026e960568d6b617e60` | `N/A...` | 2 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_B_s123_r0_att2.json` | 43,600 | `a2ac7eb111f9bddc3938c52b072c181de88486ed94cd475aceb922f2314d2578` | `N/A...` | 2 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_C_s123_r0_att0.json` | 42,823 | `dd3f6f266abd8e14b1151d16e3285f9dcb76a506703f2d5c6db2b346668c1f3f` | `N/A...` | 2 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_C_s123_r0_att1.json` | 42,466 | `2f67b7aa424f57e025abedae868e809be1490653c51d478e331994966899b1c1` | `N/A...` | 2 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_C_s123_r0_att2.json` | 43,287 | `fbb5e272dd5a70d4eb07996250048f82a5b35081ab0c27d4a740a9765fd8f39f` | `N/A...` | 2 |

### 6.3 Exhausted Pilot: Seed 42 (`artifacts/cassettes/gemini_3.8_flash/`)
| File Path | Size (Bytes) | SHA-256 Checksum | Internal Hash | Turns |
| :--- | :---: | :--- | :---: | :---: |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_A_s42_r0_att0.json` | 51,021 | `1fa98a733d16ffcbb9ccc1b8e358942ca192e201b1533870b07e27984f1e5518` | `N/A...` | 1 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_A_s42_r0_att1.json` | 51,033 | `9eab8ecc0f1e17f04b5845d113c07f262a727e3ceb2da46049231a304cb04bf0` | `N/A...` | 1 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_A_s42_r0_att2.json` | 51,034 | `7fa05d36be765305acafd212768b1a3bda2774118226ecf33e96d6508d3997b9` | `N/A...` | 1 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_B_s42_r0_att0.json` | 21,022 | `5159a5344bbdef3e1e2dd5c85638334a1873b2290d73c2d3e2a85790f6b2997a` | `N/A...` | 1 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_B_s42_r0_att1.json` | 21,022 | `a3b594e2ba5d0c5c7a6701ff989bee576eea85c4fcabc05da2c485c2d3ede6a3` | `N/A...` | 1 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_B_s42_r0_att2.json` | 21,021 | `81390552d20be91011e5d1cedb79ccf86beaa55babbca480beb165e5c9be57fe` | `N/A...` | 1 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_C_s42_r0_att0.json` | 42,805 | `e4d91cc740ad0f51b5e9c8f93373e698e578abdb11d4ec64e3cf82f4ce96b999` | `N/A...` | 2 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_C_s42_r0_att1.json` | 43,240 | `b58b6f3e581d62596d6a01b05ca327ea78e7a93ecf2d1fdb954ef62f558424cf` | `N/A...` | 2 |
| `artifacts/cassettes/gemini_3.8_flash/cassette_task_02_commit_scale_fri_dinner_servings_C_s42_r0_att2.json` | 24,548 | `45ded923c1059873a252b1bde13d92bf34e5d51f9a557dce887e4789f542f94e` | `N/A...` | 1 |

### 6.4 Historical Pilot Baseline (`artifacts/cassettes/pilot/`)
| File Path | Size (Bytes) | SHA-256 Checksum |
| :--- | :---: | :--- |
| `artifacts/cassettes/pilot/cassette_task_02_commit_scale_fri_dinner_servings_A_s42_r0_att0.json` | 45,376 | `9df059c1ff35c2015690ce5048420b1fd2c08b1d7f953940520290a3b5edd7b1` |
| `artifacts/cassettes/pilot/cassette_task_02_commit_scale_fri_dinner_servings_A_s42_r0_att1.json` | 45,388 | `8fce2b57864cdaf686648752febba73be23b5ac7b9311b49ba78f05d7b270c3d` |
| `artifacts/cassettes/pilot/cassette_task_02_commit_scale_fri_dinner_servings_A_s42_r0_att2.json` | 45,388 | `9d42bf91d926f883bc2b1460f2267a035cfc25a5b7c7693fd2dbad118839df40` |
| `artifacts/cassettes/pilot/cassette_task_02_commit_scale_fri_dinner_servings_B_s42_r0_att0.json` | 20,726 | `258b16a4aa709967052cff15e3d7439b806240aa72e288a9bbea38487af0dddc` |
| `artifacts/cassettes/pilot/cassette_task_02_commit_scale_fri_dinner_servings_B_s42_r0_att1.json` | 18,538 | `a2345cc7bda8cc96abdddbca07b1a887a97a0faa1f99c0c00ce44757bf95cdf8` |
| `artifacts/cassettes/pilot/cassette_task_02_commit_scale_fri_dinner_servings_B_s42_r0_att2.json` | 18,692 | `a2f1565b4210fde4b044e7e68d7bc24c894aa99947d790a3f3fe6274bb7449c2` |
| `artifacts/cassettes/pilot/cassette_task_02_commit_scale_fri_dinner_servings_C_s42_r0_att0.json` | 38,680 | `dc627f70b50c05249f1315daddb37eda5f2ea36b2ee98a54bc683aaaca1f5032` |
| `artifacts/cassettes/pilot/cassette_task_02_commit_scale_fri_dinner_servings_C_s42_r0_att1.json` | 18,456 | `7d1acd842e7840f975cb18e4df34e7bf631f109f9b0b2c8f185c307e3e1666eb` |
| `artifacts/cassettes/pilot/cassette_task_02_commit_scale_fri_dinner_servings_C_s42_r0_att2.json` | 18,456 | `6d8e2ce66cf157ff8e08aa395d7c0c8a62a4ebe8d3f1987d70bb546fa75e2dbf` |
| `artifacts/cassettes/pilot/pilot_execution_summary.json` | 11,900 | `0f07e7e9aac3ec9e130bf9acced3987dbd9dfc9ff30db968827599d27cd49e20` |
| `artifacts/cassettes/pilot/pilot_parity_results.json` | 7,987 | `8e6162fd5e7afb337aac1e87c53cd38215d7bb82af2ff686cc5803fbdf2a3d72` |

---

## 7. Regression Baseline Verification

- **Execution Command:** `pytest`
- **Passed Tests:** 668
- **Failed Tests:** 0
- **Errors:** 0
- **Status:** 100% PASS across all 31 test modules

---

## 8. Final Governance Attestation

1. **Artifact Immutability:** All 32 cassette files across `artifacts/cassettes/gemini_3.8_flash/` and `artifacts/cassettes/pilot/` are permanently sealed.
2. **Campaign Coordinate:** The next unexecuted canonical coordinate under Protocol V3 is **Seed 789, Repetition 0**.
3. **Zero Credentials:** No environment variables or credentials from `.env` are included.


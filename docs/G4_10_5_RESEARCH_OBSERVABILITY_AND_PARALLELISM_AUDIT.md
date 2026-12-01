# G4.10.5 — Research Observability and Parallel Execution Audit

**Status:** Repository audit completed; implementation not yet started  
**Audit date:** 2026-12-01  
**Branch:** `research/g4-10-5-observability-parallelism`  
**Governing baseline:** Protocol V3.1 confirmatory benchmark; preserve all frozen inputs and historical results

## 1. Executive finding

ShopConnect already has meaningful research traceability and a custom browser-based Observatory. The next milestone is not to create a second tracing system from scratch. It is to:

1. preserve the existing V3.1 benchmark and its source-freeze guarantees;
2. add an **additive trial-level parallel execution path** for Conditions A, B, and C;
3. make provider/cassette state isolated per concurrent trial;
4. extend trace provenance where current records lack explicit run/span timing identifiers;
5. add Prometheus/Grafana for live aggregate metrics, while retaining JSONL, cassettes, manifests and state hashes as authoritative research evidence;
6. update or complement the current Observatory so it reads the V3.1 confirmatory artifacts rather than only the earlier G4.7 pilot dataset.

No runtime code, tests, benchmark data, cassettes, manifests, or requirements were changed during this audit.

## 2. Verified repository baseline

The current repository is `Suni1174/shopconnect-object-env`, default branch `main`.

The V3.1 source freeze manifest is `docs/g4_v31_experiment_manifest.json`. Its registered source/test/configuration/data entries include the following relevant protected files:

- `src/shopconnect_env/evaluation/runner.py`
- `src/shopconnect_env/evaluation/repetition_runner.py`
- `src/shopconnect_env/evaluation/dialogue_trace.py`
- `tests/test_evaluation_runner.py`
- `tests/test_repetition_runner.py`
- `tests/test_dialogue_tracing.py`
- `requirements.txt` and `pytest.ini`

The manifest declares 92 registered files. The inspected file blob SHAs at audit time were:

| File | Blob SHA |
|---|---|
| `docs/g4_v31_experiment_manifest.json` | `44e478b9971d4adc16cd455a763e54c095e9fedc` |
| `src/shopconnect_env/evaluation/runner.py` | `365eb913e6792fcbae90231a51081a32416f80e8` |
| `src/shopconnect_env/evaluation/repetition_runner.py` | `2f10ba0f02ad33f96e5430dbd1cd38931d2df8c8` |
| `src/shopconnect_env/evaluation/dialogue_trace.py` | `018d6cdb7f1f06cf79eec2f13a9eaba252256c3b` |
| `tests/test_repetition_runner.py` | `aa307b3ac0b4248a52ef99006e6eccf0333360bc` |
| `requirements.txt` | `10ddf1b310dfc11ccc7e46b84733a004acbfb5b2` |

**Freeze rule:** treat all 92 registered files as immutable for this milestone. Add new modules, optional dependency files, dashboards, tests and documentation without rewriting canonical V3.1 code or historical artifacts. Any proposed change to a frozen file requires a separate, explicit versioned protocol amendment and a new source freeze; it must not be smuggled into this work.

## 3. What already exists

### 3.1 Trial-level records and provenance

`RunRecord` in `runner.py` already captures substantial research metadata, including:

- experiment run ID and configuration version;
- task ID, fixture ID and condition ID;
- start/end UTC timestamps and end-to-end wall-clock latency;
- provider mode, provider/model identity, request IDs, SDK/backend fingerprint;
- per-request latencies and token usage/provenance;
- task and fixture dataset hashes and prompt-template hash;
- task ground truth for evaluator use;
- agent proposal, rationale, clarification and inspection trajectory;
- outcome/evaluation fields, state diff and metrics;
- protocol version, seed, repetition index, paired-block ID and attempt index;
- initial/final plan and basket hashes;
- cassette ID/hash/replay mode and dialogue trace.

This is a strong base for reproducible execution records.

### 3.2 Structured dialogue/execution tracing

`dialogue_trace.py` already defines a canonical event vocabulary:

- `model_request`
- `model_response`
- `tool_call`
- `tool_result`
- `action_proposal`
- `broker_decision`
- `policy_rejection`
- `infrastructure_failure`
- `trial_termination`

Each `TraceEvent` currently carries sequence index, event type, condition ID, turn index, tool-call ID/name, arguments, payload, latency, status and error category. Traces are sanitized before serialization. Existing tests cover chronological ordering, request/response/tool relationships, action and broker events, serialization, state immutability and credential redaction.

**Gap to evaluate:** the event schema does not currently expose top-level `run_id`, `trial_id`, `trace_id`, `span_id`, `parent_span_id` or an event timestamp. Some timing/provenance lives in `RunRecord` and model interaction cassettes, but the event object itself is not a complete OpenTelemetry span model. The additive telemetry adapter should bridge this gap without mutating historical trace files.

### 3.3 Cassettes and replay

The provider/cassette layer already records model requests/responses, request fingerprints, token usage, latency, timestamps and errors. Historical cassettes support zero-network replay and integrity checks. This should remain an authoritative source of detailed model-interaction evidence.

### 3.4 Current Observatory

The repository has a custom local browser-based Observatory under `observatory/`, with an HTTP server and pages for:

- experiment overview;
- architecture comparison;
- execution trace explorer;
- side-by-side playback;
- domain-state inspection;
- failure and benchmark analytics.

However, the inspected `observatory/data_loader.py` still points to earlier G4.7 pilot sources:

- `docs/g4_7_task02_pilot_dataset.json`
- `docs/g4_7_1_normalized_token_dataset.json`
- older pilot artifact registries and corresponding cassettes.

Its README describes 27 pilot condition-attempt records and a three-paired-seed successful Task 02 baseline. This is **not the 360-trial V3.1 confirmatory benchmark**. Preserve it as a historical pilot Observatory, or create a V3.1 data adapter/view. Do not silently relabel those pilot metrics as V3.1 results.

### 3.5 Existing metrics and parallelism

The code already computes task/condition aggregates, latency percentiles, token usage, cost and state-drift metrics.

Conditions B and C also support grouped parallel **read-only tool calls** under Protocol V3.1. This is within one agent trial and is different from parallelising independent benchmark trials.

## 4. Sequential execution finding

The inspected orchestration currently executes benchmark conditions sequentially:

1. `PairedRepetitionRunner.run_paired_block()` loops over active conditions and calls `ExperimentRunner.run_task()` once for each condition.
2. `PairedRepetitionRunner.run_repetition_experiment()` loops over seeds and target tasks and invokes one paired block at a time.
3. `ExperimentRunner.run_experiment()` loops over tasks and conditions and calls `run_task()` sequentially.

The repetition-runner tests verify deterministic ordering and paired-block invariants. They do not currently exercise trial-level concurrency.

The safest first parallelisation scope is **Conditions A/B/C within one paired task-seed block**, with a configurable worker count. Keep paired blocks sequential in the first implementation. This addresses the mentor's request while limiting the number of simultaneously active API requests and preserving whole-block retry governance.

## 5. Critical concurrency hazard: providers are stateful

Do not wrap the current condition loop in a thread pool while passing one shared provider instance.

Evidence from the current implementations:

- `ExperimentRunner.run_task()` calls provider `set_context()` and `set_seed()` with task, condition, seed, repetition and attempt metadata.
- `RecordingProvider.set_context()` mutates its active cassette and contextual metadata; `complete()` records into the currently active cassette.
- `CacheReplayProvider.set_context()` mutates active cassette/key/cursor state.

These are per-trial mutable states. A shared provider can cause request/cassette attribution errors, cursor interference or corrupted replay semantics even if an individual method contains a lock.

**Required design:** the parallel runner must accept a provider factory that creates a fresh provider (and recording/replay wrapper state) for each `(task_id, condition_id, seed, repetition_index, attempt_index)`. A live provider factory must also respect provider quota/rate limits with a shared concurrency limiter. A replay provider instance must have an independent cursor per trial. Never assume an existing provider object is safe to share.

## 6. Proposed additive architecture

### Phase A — Parallel trial orchestrator

Create a new module, provisionally:

`src/shopconnect_env/evaluation/parallel_runner.py`

It should compose the existing frozen `ExperimentRunner.run_task()` without editing it.

Proposed interface concepts:

- `provider_factory(trial_context) -> LLMProvider`
- `max_workers` (explicit, validated and recorded)
- `run_paired_block_parallel(...)`
- `run_parallel_experiment(...)`
- independent per-condition result collection;
- deterministic sorting of completed records by canonical task/seed/condition/attempt identity;
- whole-block retry semantics consistent with the existing runner;
- explicit queue/start/end timing and error isolation;
- a rate-limit/concurrency limiter independent of provider session state.

Initial scope: concurrent A/B/C trials within each paired block; paired blocks remain serial. A result must be considered complete only when the expected conditions exist, initial state hashes match and no infrastructure/structural failure invalidates the block.

### Phase B — Trace and event bridge

Create a new, versioned event/telemetry adapter outside the frozen event class. Each event should be joinable to:

- `experiment_run_id`
- `trial_id` / `paired_block_id`
- `task_id`
- `condition_id`
- `seed`
- `repetition_index`
- `attempt_index`
- `event_id`
- `trace_id`, `span_id`, and optional `parent_span_id`
- event timestamp and measured duration, where available
- code commit, protocol version, dataset/fixture hash and cassette hash

Use event sequence as an ordering guarantee; use timestamps for timing only when actually recorded. Do not invent timestamps for historical events. Mark derived/missing timing explicitly.

### Phase C — Prometheus and Grafana

Add optional observability dependencies/configuration without modifying the frozen `requirements.txt`. Prefer an optional file such as `requirements-observability.txt`.

Prometheus should receive aggregate, bounded-cardinality metrics such as:

- completed/failed trials by condition and outcome;
- trial duration histogram by condition;
- model-request count and request latency;
- tool-call count by bounded tool category;
- policy approve/reject count;
- evaluation pass/fail count;
- token totals where known;
- active workers, queue depth and run throughput.

Do **not** use unique `run_id`, `trial_id`, cassette IDs, request IDs, user prompt text or arbitrary tool arguments as Prometheus labels. Put those in trace/event records instead.

For live batch runs, expose metrics through a scrapeable endpoint while the campaign process is alive. Persist all final measurements to the versioned JSONL/CSV/manifest artifacts. Do not make Pushgateway or Grafana the source of truth for historical trials.

Grafana should show aggregate condition comparisons and operational behaviour. The custom Observatory should remain the detailed trial/state/evidence explorer unless a measured need justifies replacing it.

### Phase D — V3.1 dashboard data adapter

Add a separate V3.1 data path that reads the authoritative V3.1 reconciled dataset, paired-block records, cassette registries and current run artifacts. Validate schema versions and hashes before showing a result. Label pilot and confirmatory campaigns separately. Retain provenance links from each chart/table row to its source artifact.

## 7. Fair latency evaluation protocol

A parallel implementation alone does not establish a latency improvement. It changes scheduling and may create API contention. Report distinct estimands:

1. **Trial wall-clock latency:** one trial's start-to-terminal-evaluation duration.
2. **Model/API latency:** sum and distribution of provider request durations.
3. **Queue/scheduler wait:** time waiting for a worker or rate-limit slot.
4. **Paired-block makespan:** elapsed time from block launch until all conditions finish.
5. **Campaign throughput:** completed trials per unit time.

Use the same model identifier, generation parameters, task, fixture, seed set, protocol version and quota regime. Compare sequential and parallel modes using matched task-seed-condition identities. Record the concurrency level and submission/start order. Do not compare a sequential replay's local runtime with live API latency.

The first offline tests should use deterministic mock/cassette providers to establish parity. A later guarded live pilot can quantify real API latency and throughput. Live tests must remain opt-in and preserve existing API-cost/rate-limit guardrails.

Report p50/p95, means with uncertainty intervals, throughput, API errors, rate-limit counts, retries, token use and cost. Do not claim that concurrent scheduling reduces intrinsic per-trial latency unless the design and measurements establish that claim; it may primarily improve paired-block makespan or throughput.

## 8. Required tests and acceptance criteria

### Parallel runner

- `max_workers=1` matches sequential outcome/state/hash results under deterministic replay.
- `max_workers=3` returns the same per-trial outcomes and state hashes as sequential replay.
- every concurrent trial receives a unique provider instance;
- no cassette cursor/context contamination across conditions, seeds or retries;
- completion order does not change deterministic output ordering or aggregates;
- every block starts from matching initial plan and basket hashes;
- whole-block retry and structural-failure rules remain correct;
- exceptions and cancellation are attributed to the correct trial;
- no live network calls occur in offline tests.

### Traceability and observability

- each trial can be joined to its manifest, RunRecord, event log and cassette;
- every event has a schema version and stable event identity;
- required IDs and provenance fields are present in newly generated records;
- timestamps/durations are not fabricated;
- credentials and private reasoning content are not exposed;
- Prometheus metrics use bounded labels;
- dashboard values reconcile exactly with canonical artifact calculations;
- instrumentation on/off produces identical deterministic outcomes and final state hashes.

### Freeze and evidence protection

- all 92 V3.1 frozen files still match the existing manifest;
- canonical task JSON, cassettes, reconciled dataset and original results remain unchanged;
- all new campaign output is stored in a new, clearly versioned directory, e.g. `artifacts/parallel_latency_v1/`;
- no live run is executed without explicit user authorization and preflight checks.

## 9. Implementation sequence

1. **Audit baseline and freeze protections** — this document records the first pass.
2. **Finish concurrency design** — inspect provider factory construction, cassette saving and API quota controls.
3. **Implement additive parallel runner** — new module and new tests; preserve existing runners.
4. **Prove offline parity** — compare workers=1 and workers=3 with cassette replay.
5. **Add trace/event bridge** — correlate records and cassettes with event IDs and trace IDs.
6. **Add Prometheus instrumentation** — optional dependency and scrape endpoint.
7. **Build Grafana dashboards** — aggregate metrics by condition and stage.
8. **Connect the V3.1 dashboard** — keep the old pilot Observatory distinct.
9. **Run guarded live latency pilot** — only after offline parity and quota preflight pass.
10. **Analyse, visualise and document** — add supported claims, algorithms, diagrams and limitations to the paper.

## 10. Reusable engineering prompts

### Prompt 1 — Design review before coding

> Work only in the `research/g4-10-5-observability-parallelism` branch of `Suni1174/shopconnect-object-env`. First inspect the current provider classes, cassette recording/replay lifecycle, rate-limit handling, `ExperimentRunner.run_task()`, and paired-block retry semantics. Do not edit files yet. Design an additive trial-level parallel runner that executes Conditions A, B and C concurrently within one task-seed paired block. Each trial must receive an independent provider instance and independent cassette/replay cursor. Identify all shared mutable state, concurrency hazards, API quota constraints, deterministic ordering requirements, and how whole-block retries will work. Return a concrete module/API design, sequence diagram, test matrix, and a list of files that may be added. Treat all 92 files in `docs/g4_v31_experiment_manifest.json`, canonical datasets, cassettes and historical results as immutable. Do not run live model calls.

### Prompt 2 — Implement the parallel runner

> Implement the approved additive design in new files only. Do not modify the frozen `runner.py`, `repetition_runner.py`, `dialogue_trace.py`, tests registered in the V3.1 freeze, canonical task data, cassettes or historical result files. Add a provider factory that creates an isolated provider per trial context, a bounded thread-pool scheduler for Conditions A/B/C inside a paired block, deterministic result ordering, block integrity checks, and whole-block retry handling. Make concurrency configurable, default conservatively, and record it in the run manifest. Add new tests for workers=1 parity, workers=3 parity, provider isolation, replay cursor isolation, retries, initial-state hash equivalence and exception attribution. Use offline mock/cassette providers only. Run the new tests and the relevant existing regression tests, then report exact commands, counts, failures and file SHAs. Do not claim completion if any test was not run.

### Prompt 3 — Observability instrumentation

> Design and implement an additive ShopConnect observability layer. Preserve the existing RunRecord, dialogue traces, cassettes and source-freeze invariants. Define a versioned event envelope correlating run_id, trial_id, paired_block_id, task_id, condition_id, seed, repetition, attempt, event_id, trace_id, span_id, parent_span_id, component, event type, timestamp, duration, outcome and provenance hashes. Use OpenTelemetry for trace propagation/export and Prometheus for bounded-cardinality aggregate metrics. Keep high-cardinality trial identifiers and detailed payloads in structured event files, not Prometheus labels. Provide an optional requirements file rather than changing frozen requirements.txt. Include secret redaction, privacy limits, tests and a local scrape endpoint. Demonstrate that instrumentation does not alter deterministic outcomes or state hashes. Do not make live API calls.

### Prompt 4 — V3.1 Grafana and Observatory integration

> Inspect the current custom Observatory and identify every data source it reads. It currently contains an earlier G4.7 pilot data path; do not relabel pilot data as confirmatory. Add a separate V3.1 data adapter using the authoritative V3.1 reconciled dataset, paired-block results, cassette registries and new parallel-run artifacts. Build Grafana dashboards for condition-level success, latency p50/p95, request duration, throughput, retries, policy decisions and errors. Keep individual trial reconstruction in the custom Observatory or a trace backend. Reconcile every dashboard aggregate against a deterministic analysis script. Do not alter historical data.

### Prompt 5 — Latency experiment and analysis

> Design a controlled comparison of sequential versus parallel trial scheduling for Conditions A/B/C. State the estimands separately: trial wall latency, model/API latency, scheduler wait, paired-block makespan and campaign throughput. Use matched task-seed-condition identities, identical model/configuration/fixtures and recorded concurrency settings. Establish offline replay parity first; then provide a guarded live-pilot protocol with quota limits, warm-up, randomisation or synchronised block starts, retry accounting and cost limits. Analyse p50/p95, throughput, errors, retries, tokens and cost. Clearly distinguish scheduler throughput improvements from changes in individual trial latency. Do not run live calls until explicitly authorised.

### Prompt 6 — Paper integration

> Using only verified code and measured artifact evidence, revise the paper's methodology and system sections. Add the full component architecture, state-transition diagram, event schema, traceability/provenance model, pseudocode for agent execution and policy-gated commit, parallel experiment scheduler, and evaluation pipeline. Add Grafana/trace screenshots only after they are generated from the final V3.1-compatible dashboard. Cite every technical or empirical claim to a source file, test, manifest or result artifact. Distinguish the frozen V3.1 baseline from the new parallel-latency experiment. Report limitations and avoid unsupported causal claims.

## 11. Audit conclusion

The current repository already contains the core of a traceable research environment. The most urgent gaps are not "no observability" or "no metrics"; they are:

- no demonstrated trial-level parallel scheduler for the full A/B/C condition comparison;
- mutable provider/cassette context that makes naive shared-provider concurrency unsafe;
- a custom Observatory that is still backed by older pilot data;
- incomplete correlation metadata at the individual trace-event level;
- no Prometheus/Grafana metrics integration in the current dependency set.

The next implementation task should therefore be **provider-factory and concurrency design review**, followed by an additive parallel runner with offline parity tests. Prometheus/Grafana should be added after we define the event/metric contract, not before.

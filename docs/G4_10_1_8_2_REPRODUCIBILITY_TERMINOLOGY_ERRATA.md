# G4.10.1.8.2 — Final Reproducibility Terminology and Configuration Errata

> **Document Type:** Research Governance Errata & Methodological Clarification  
> **Milestone Context:** Pre-release reconciliation following G4.10.1.8 and G4.10.1.8.1  
> **Governing Protocol:** Protocol V3.1 (`docs/EXPERIMENTAL_PROTOCOL_V3_1.md`)  
> **Applicability:** All preceding milestone reports, academic manuscript drafts, and Git release documentation

---

## 1. Executive Summary & Purpose

This errata document establishes definitive methodological corrections and terminology safeguards regarding model configuration, infrastructure telemetry, generative variance, and reproducibility claims across the ShopConnect Object-Centric Agent research repository.

Academic manuscripts and project documentation must adhere to the four authoritative clarifications detailed below.

---

## 2. Erratum 1: Model Generation & Temperature Configuration

### 2.1 Prior Phrasing
Historical reports and conversational summaries intermittently stated:
> *"The Gemini model was configured at temperature 0.0 to ensure deterministic decoding."*

### 2.2 Corrected Empirical Record
Inspection of the frozen runner source files (`src/shopconnect_env/providers/gemini_provider.py`), pilot preparation scripts, and raw recorded interaction cassettes confirms:
- **Model:** `gemini-3.8-flash`
- **Thinking Configuration:** `thinking_config={"thinking_level": "low"}`
- **Token Ceiling:** `max_output_tokens=2048`
- **Temperature:** **Omitted entirely from request payloads.**

### 2.3 Scientific Implication
The generation parameters did not explicitly pass `temperature=0.0`. The Google Gemini API client omitted the `temperature` parameter, defaulting to the provider's server-side default decoding behavior. 

Manuscript authors must describe the model configuration strictly as:
> *"gemini-3.8-flash with thinking_level='low', max_output_tokens=2048, and temperature omitted."*

---

## 3. Erratum 2: Infrastructure Failure Telemetry & Token Accounting

### 3.1 Prior Phrasing
Previous closeout reports and summaries described the HTTP 503 infrastructure failure on trial `task_08_B_s789` as:
> *"The infrastructure outage consumed zero tokens / produced 0 tokens."*

### 3.2 Corrected Empirical Record
During trial `task_08_commit_veg_assign_thu_dinner_pasta` under Condition B, Seed 789, the client encountered upstream Google Gemini API HTTP 503 (`UNAVAILABLE`) responses across all three execution attempts (`att0`, `att1`, `att2`).
- The API server returned standard HTTP 503 error payloads without `usageMetadata`.
- No model completion response was delivered to the client.

### 3.3 Methodological Clarification
The token usage for this unexecuted trial is **unrecorded and missing**, not empirically proven to be zero. Client-side accounting records zero accumulated tokens because no completion payload was received; however, whether server-side computational resources or partial tokens were processed prior to gateway failure is unknowable from client telemetry.

Reporting rule:
> *"Trial task_08_B_s789 failed due to an upstream HTTP 503 service outage; token and latency telemetry for this unexecuted trial are missing."*

---

## 4. Erratum 3: Causal Attribution of LLM Generation Variance

### 4.1 Prior Phrasing
Prior narrative summaries asserted:
> *"Live LLM benchmark generation is non-deterministic even at temperature 0.0 due to GPU/TPU cluster batch scheduling and Mixture-of-Experts (MoE) dynamic routing."*

### 4.2 Methodological Correction
Attributing token-level generation variance to specific internal hardware or algorithmic mechanisms (such as GPU/TPU cluster concurrency, thread race conditions, dynamic tensor batching, or MoE token routing) is **unsubstantiated speculation**.
- The research team operates as an external client calling closed commercial API endpoints.
- No direct telemetry, hardware logs, or cluster diagnostics from Google's serving infrastructure are available.

### 4.3 Corrected Scientific Formulation
Client-side observations confirm empirical non-determinism across repeated API invocations under identical prompts. However, the precise causal mechanism cannot be confirmed from black-box API interactions.

Reporting rule:
> *"While recorded interaction cassettes achieve 100% deterministic replay parity in the local simulation environment, live re-execution against cloud-hosted LLM endpoints exhibits client-observed stochastic variance. The proprietary server-side architectural and infrastructure causes of this variance cannot be confirmed from external API observations."*

---

## 5. Erratum 4: Delineation of Reproducibility Tiers

To maintain strict scientific honesty and prevent misleading claims, all release materials must distinguish the four operational tiers of reproducibility:

```
+-----------------------------------------------------------------------------------------+
|                           TIERS OF REPRODUCIBILITY IN G4                                |
+-----------------------------------------------------------------------------------------+
| Tier 1: Offline Software Test Suite (727 / 727 Passed)                                  |
|         Deterministic unit, property, and integration tests running 100% offline with   |
|         mock providers, deterministic clocks, and socket-blocking guardrails.           |
+-----------------------------------------------------------------------------------------+
| Tier 2: Historical Cassette Replay Parity (359 / 359 Model Trials, 100.0%)               |
|         Bit-for-bit replay fidelity of recorded LLM interaction traces through the     |
|         deterministic ShopConnect environment, action broker, and validation harness.   |
|         (Strictly distinct from task success: failures replay faithfully as failures).  |
+-----------------------------------------------------------------------------------------+
| Tier 3: Upstream Infrastructure Outage (1 Unexecuted Trial)                             |
|         Trial task_08_B_s789 experienced persistent HTTP 503 gateway errors; no model   |
|         generation was recorded.                                                        |
+-----------------------------------------------------------------------------------------+
| Tier 4: Live Generation Reproducibility (Stochastic Non-Determinism)                    |
|         Live re-running of benchmark trials against external cloud APIs does NOT        |
|         guarantee identical token streams or trajectory replication.                    |
+-----------------------------------------------------------------------------------------+
```

---

## 6. Summary of Mandated Reporting Revisions

| Prior Term / Formulation | Mandated Authoritative Formulation | Rationale |
| :--- | :--- | :--- |
| `temperature: 0.0` | `temperature: omitted` | Request payloads omitted the parameter; default API behavior was active. |
| `0 tokens consumed on HTTP 503` | `Telemetry missing for HTTP 503` | No usage metadata was returned by the upstream gateway. |
| `Variability caused by TPU/MoE routing` | `Empirical client-side variability (unspecified backend cause)` | Avoids unverified speculation regarding closed proprietary infrastructure. |
| `The benchmark is 100% reproducible` | `Deterministic offline replay parity (359/359); live generation exhibits stochasticity` | Distinguishes static execution cache verification from live generative sampling. |

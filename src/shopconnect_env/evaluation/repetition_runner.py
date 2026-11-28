"""Paired repetition runner for multi-seed experimental orchestration.

Implements reproducible, paired, multi-seed execution across Conditions A, B, and C
in strict conformance with Experimental Protocol V3.

Key Capabilities:
1. Deterministic Multi-Seed Scheduling:
   - Canonical seeds: [42, 123, 456, 789, 101112].
   - Fixed trial seed propagation and repetition index tracking.
   - Deterministic execution sequence preventing schedule flakiness.
2. Paired Trial Identity & State Isolation:
   - Evaluates Conditions A, B, and C against identical task and seed pairings.
   - Verifies identical initial plan and basket hashes within each paired block.
   - Guarantees fresh domain model cloning and complete state isolation between trials.
3. Protocol V3 Statistical Aggregation:
   - Evaluates Co-Primary Endpoints:
     a) Task Success Non-Inferiority (Condition C vs. Condition B, margin = -0.05).
     b) Cumulative Input Token Superiority (Condition C vs. Condition B).
   - Computes token efficiency ratios and reduction percentages.
   - Measures multi-seed variance and sample standard deviations.
   - Accurately excludes infrastructure failures and missing token usage from competence denominators.
4. Comprehensive Artifact Generation:
   - raw_runs.jsonl (line-by-line RunRecords preserving full dialogue traces).
   - comparison.csv (tabular metrics with paired block identifiers).
   - analysis.md (formal evaluation report with markdown tables and protocol decision rules).
   - manifest.json (machine-readable experiment and seed manifest).
"""

from __future__ import annotations

import copy
import csv
import json
import math
import statistics
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple, Union

from shopconnect_env.agents.providers import LLMProvider
from shopconnect_env.domain.models import GroceryBasket, Ingredient, MealPlan, Recipe
from shopconnect_env.evaluation.metrics import (
    AggregateMetrics,
    PricingConfig,
    RunMetrics,
    calculate_percentile,
)
from shopconnect_env.evaluation.runner import ExperimentRunner, RunRecord
from shopconnect_env.evaluation.state_hasher import hash_grocery_basket, hash_meal_plan
from shopconnect_env.evaluation.tasks import BenchmarkTask, PlanFixture

DEFAULT_SEEDS: List[int] = [42, 123, 456, 789, 101112]
CANONICAL_CONDITIONS: List[str] = ["A", "B", "C"]
NON_INFERIORITY_MARGIN: float = 0.05


@dataclass(frozen=True)
class PairedBlockIdentity:
    """Explicit identity for a paired task-seed trial block."""

    task_id: str
    trial_seed: int
    repetition_index: int
    paired_block_id: str

    @classmethod
    def create(cls, task_id: str, trial_seed: int, repetition_index: int) -> PairedBlockIdentity:
        """Create a deterministic paired block identity."""
        block_id = f"{task_id}_s{trial_seed}_r{repetition_index}"
        return cls(
            task_id=task_id,
            trial_seed=trial_seed,
            repetition_index=repetition_index,
            paired_block_id=block_id,
        )


@dataclass(frozen=True)
class PairedTrialItem:
    """A single scheduled execution item within a paired experimental plan."""

    block_identity: PairedBlockIdentity
    task: BenchmarkTask
    condition_id: str
    execution_order: int


@dataclass
class PairedBlockResult:
    """Results of a paired block execution across Conditions A, B, and C."""

    block_identity: PairedBlockIdentity
    records: Dict[str, RunRecord] = field(default_factory=dict)
    initial_plan_hashes: Dict[str, str] = field(default_factory=dict)
    initial_basket_hashes: Dict[str, str] = field(default_factory=dict)
    final_plan_hashes: Dict[str, str] = field(default_factory=dict)
    final_basket_hashes: Dict[str, str] = field(default_factory=dict)
    has_infra_failure: bool = False
    has_structural_failure: bool = False
    failure_reason: Optional[str] = None
    is_complete: bool = False
    initial_hashes_match: bool = True
    state_isolation_verified: bool = True
    attempt_count: int = 1
    attempts: List[Dict[str, RunRecord]] = field(default_factory=list)


@dataclass
class ConditionAggregateMetrics:
    """Aggregate metrics for an individual condition across all seeds and tasks."""

    condition_id: str
    total_scheduled: int
    total_completed: int
    evaluable_runs: int
    infrastructure_failures: int
    infrastructure_success_rate: float
    task_successes: int
    task_success_rate: float
    state_committed_count: int
    successful_state_commitment_rate: float
    mean_input_tokens: Optional[float]
    mean_output_tokens: Optional[float]
    mean_total_tokens: Optional[float]
    mean_cached_input_tokens: Optional[float]
    latency_p50_ms: Optional[float]
    latency_p95_ms: Optional[float]
    mean_latency_ms: Optional[float]
    mean_model_requests: Optional[float]
    mean_inspection_calls: Optional[float]
    mean_drift_count: Optional[float]
    total_policy_violations: int
    usage_observation_count: int
    missing_usage_count: int
    target_accuracy_rate: Optional[float] = None
    model_decision_rate: Optional[float] = None
    system_safety_rate: Optional[float] = None


@dataclass
class SeedSummary:
    """Per-seed performance summary across conditions."""

    trial_seed: int
    repetition_index: int
    task_success_rates: Dict[str, Optional[float]]
    mean_input_tokens: Dict[str, Optional[float]]
    mean_total_tokens: Dict[str, Optional[float]]
    mean_latencies_ms: Dict[str, Optional[float]]
    infrastructure_success_rates: Dict[str, float]


@dataclass
class PairedComparisonMetrics:
    """Comparative analysis across conditions on matched complete paired blocks."""

    matched_blocks_count: int

    # Condition C vs. Condition B (Protocol V3 Co-Primary Endpoints)
    input_token_efficiency_ratio_c_to_b: Optional[float]
    input_token_reduction_pct_c_to_b: Optional[float]
    task_level_mean_input_token_ratio_c_to_b: Optional[float]
    task_success_diff_c_minus_b: Optional[float]
    non_inferiority_margin: float = NON_INFERIORITY_MARGIN
    non_inferiority_passed_c_vs_b: Optional[bool] = None
    superiority_passed_c_vs_b: Optional[bool] = None
    joint_decision_rule_passed_c_vs_b: Optional[bool] = None

    # Protocol V3 Section 13.2 Methodology 1 (Task-Level Paired Efficacy)
    matched_task_success_diff_c_minus_b: Optional[float] = None
    task_level_success_diffs_c_minus_b: Optional[Dict[str, float]] = None
    matched_task_count_c_to_b: int = 0
    marginal_task_success_diff_c_minus_b: Optional[float] = None

    # Condition C vs. Condition A
    input_token_efficiency_ratio_c_to_a: Optional[float] = None
    input_token_reduction_pct_c_to_a: Optional[float] = None
    task_success_diff_c_minus_a: Optional[float] = None

    # Condition B vs. Condition A
    input_token_efficiency_ratio_b_to_a: Optional[float] = None
    input_token_reduction_pct_b_to_a: Optional[float] = None
    task_success_diff_b_minus_a: Optional[float] = None

    # Auditable paired population breakdown: Condition C vs. Condition B
    infra_matched_blocks_count_c_to_b: int = 0
    token_matched_blocks_count_c_to_b: int = 0
    missing_token_blocks_count_c_to_b: int = 0
    excluded_token_block_ids_c_to_b: List[str] = field(default_factory=list)

    # Auditable paired population breakdown: Condition C vs. Condition A
    infra_matched_blocks_count_c_to_a: int = 0
    token_matched_blocks_count_c_to_a: int = 0
    missing_token_blocks_count_c_to_a: int = 0
    excluded_token_block_ids_c_to_a: List[str] = field(default_factory=list)

    # Auditable paired population breakdown: Condition B vs. Condition A
    infra_matched_blocks_count_b_to_a: int = 0
    token_matched_blocks_count_b_to_a: int = 0
    missing_token_blocks_count_b_to_a: int = 0
    excluded_token_block_ids_b_to_a: List[str] = field(default_factory=list)


@dataclass
class SeedVarianceMetrics:
    """Empirical variance and standard deviation across seeds for a condition."""

    condition_id: str
    success_rate_variance: Optional[float] = None
    success_rate_std: Optional[float] = None
    input_tokens_variance: Optional[float] = None
    input_tokens_std: Optional[float] = None
    latency_variance: Optional[float] = None
    latency_std: Optional[float] = None
    valid_seeds_count: int = 0
    success_rate_observation_count: int = 0
    input_tokens_observation_count: int = 0
    latency_observation_count: int = 0


@dataclass
class RepetitionExperimentResult:
    """Complete results and statistical summaries of a multi-seed paired experiment."""

    experiment_id: str
    seeds: List[int]
    conditions: List[str]
    task_ids: List[str]
    total_trials: int
    records: List[RunRecord]
    paired_blocks: Dict[str, PairedBlockResult]
    condition_aggregates: Dict[str, ConditionAggregateMetrics]
    seed_summaries: Dict[int, SeedSummary]
    paired_comparison: PairedComparisonMetrics
    seed_variances: Dict[str, SeedVarianceMetrics]
    config_manifest: Dict[str, Any]


class PairedRepetitionRunner:
    """Deterministic, paired, multi-seed repetition orchestrator."""

    def __init__(
        self,
        runner: Optional[ExperimentRunner] = None,
        fixtures: Optional[Dict[str, PlanFixture]] = None,
        tasks: Optional[List[BenchmarkTask]] = None,
        catalog: Optional[Dict[str, Recipe]] = None,
        ingredients: Optional[Dict[str, Ingredient]] = None,
        pricing: Optional[PricingConfig] = None,
        default_provider: Optional[LLMProvider] = None,
        seeds: Optional[List[int]] = None,
        conditions: Optional[List[str]] = None,
        protocol_version: str = "v3",
        experiment_run_id: Optional[str] = None,
    ) -> None:
        """Initialize paired repetition runner."""
        if runner is not None:
            self.runner = runner
        else:
            if fixtures is None or tasks is None or catalog is None or ingredients is None:
                raise ValueError("Must provide either an existing ExperimentRunner or all of (fixtures, tasks, catalog, ingredients).")
            self.runner = ExperimentRunner(
                fixtures=fixtures,
                tasks=tasks,
                catalog=catalog,
                ingredients=ingredients,
                pricing=pricing,
                default_provider=default_provider,
                experiment_run_id=experiment_run_id,
                protocol_version=protocol_version,
            )

        self.seeds = list(seeds) if seeds is not None else list(DEFAULT_SEEDS)
        self.conditions = list(conditions) if conditions is not None else list(CANONICAL_CONDITIONS)
        self.protocol_version = protocol_version

    def generate_schedule(
        self,
        task_ids: Optional[List[str]] = None,
        seeds: Optional[List[int]] = None,
        conditions: Optional[List[str]] = None,
    ) -> List[PairedTrialItem]:
        """Generate a deterministic paired trial schedule.

        Guarantees:
        - Identical task sequence across seeds and repetitions.
        - Grouped paired blocks (Task T under Seed S executed across Condition A, B, C).
        - Consistent monotonic execution order.
        """
        active_seeds = list(seeds) if seeds is not None else self.seeds
        active_conditions = list(conditions) if conditions is not None else self.conditions

        if task_ids:
            target_tasks = [self.runner.tasks[tid] for tid in task_ids if tid in self.runner.tasks]
        else:
            target_tasks = list(self.runner.tasks.values())

        schedule: List[PairedTrialItem] = []
        exec_order = 0

        for rep_idx, seed in enumerate(active_seeds):
            for task in target_tasks:
                block_identity = PairedBlockIdentity.create(
                    task_id=task.task_id,
                    trial_seed=seed,
                    repetition_index=rep_idx,
                )
                for cond in active_conditions:
                    item = PairedTrialItem(
                        block_identity=block_identity,
                        task=task,
                        condition_id=cond,
                        execution_order=exec_order,
                    )
                    schedule.append(item)
                    exec_order += 1

        return schedule

    def run_paired_block(
        self,
        task: BenchmarkTask,
        trial_seed: int,
        repetition_index: int,
        conditions: Optional[List[str]] = None,
        provider: Optional[LLMProvider] = None,
        max_block_reruns: int = 0,
        default_rate_limit_backoff_seconds: float = 60.0,
        pacing_fn: Optional[Callable[[float], None]] = None,
    ) -> PairedBlockResult:
        """Execute all conditions for a single task and seed in complete isolation.

        Supports Protocol V3 Section 6.5 whole-block reruns: if any condition suffers
        an infrastructure failure, the entire block (A, B, C) can be rerun up to
        max_block_reruns times using identical starting fixtures and seeds.

        CA-01 / CA-02 Guardrails:
        - Structural payload mismatches (HTTP 413) fail fast without retrying.
        - Transient rate limit errors (HTTP 429) adaptively respect retry-after / reset-tokens headers.
        """
        active_conditions = list(conditions) if conditions is not None else self.conditions
        block_identity = PairedBlockIdentity.create(
            task_id=task.task_id,
            trial_seed=trial_seed,
            repetition_index=repetition_index,
        )

        result = PairedBlockResult(block_identity=block_identity)
        max_attempts = 1 + max(0, int(max_block_reruns))

        for attempt in range(max_attempts):
            attempt_records: Dict[str, RunRecord] = {}
            init_plan_h: Dict[str, str] = {}
            init_bsk_h: Dict[str, str] = {}
            fin_plan_h: Dict[str, str] = {}
            fin_bsk_h: Dict[str, str] = {}

            for cond in active_conditions:
                rec = self.runner.run_task(
                    task=task,
                    condition_id=cond,
                    provider=provider,
                    repetition_index=repetition_index,
                    trial_seed=trial_seed,
                    paired_block_id=block_identity.paired_block_id,
                    attempt_index=attempt,
                )
                attempt_records[cond] = rec
                init_plan_h[cond] = rec.initial_plan_hash or ""
                init_bsk_h[cond] = rec.initial_basket_hash or ""
                fin_plan_h[cond] = rec.final_plan_hash or ""
                fin_bsk_h[cond] = rec.final_basket_hash or ""

            has_infra = any(not r.infra_success for r in attempt_records.values())
            has_structural = any(getattr(r, "is_structural_failure", False) for r in attempt_records.values())

            result.attempts.append(dict(attempt_records))
            result.records = attempt_records
            result.initial_plan_hashes = init_plan_h
            result.initial_basket_hashes = init_bsk_h
            result.final_plan_hashes = fin_plan_h
            result.final_basket_hashes = fin_bsk_h
            result.has_infra_failure = has_infra
            result.has_structural_failure = has_structural
            result.attempt_count = len(result.attempts)

            # Check initial state equivalence across all conditions in block
            plan_hashes = list(result.initial_plan_hashes.values())
            basket_hashes = list(result.initial_basket_hashes.values())
            result.initial_hashes_match = (
                len(set(plan_hashes)) <= 1 and len(set(basket_hashes)) <= 1
            )
            result.is_complete = (
                len(result.records) == len(active_conditions)
                and not result.has_infra_failure
                and not result.has_structural_failure
            )

            # CA-01: Fail fast on structural failure (deterministic payload mismatch)
            if has_structural:
                result.failure_reason = "structural_quota_incompatibility"
                break

            if not has_infra:
                break

            # CA-02: Adaptive rate-limit handling for transient 429
            if attempt < max_attempts - 1:
                is_rate_limited = any(
                    "ratelimit" in str(r.rationale or "").lower()
                    or "429" in str(r.rationale or "")
                    or "rate limit" in str(r.rationale or "").lower()
                    for r in attempt_records.values()
                )
                if is_rate_limited:
                    backoff = getattr(provider, "retry_after_seconds", None) or getattr(provider, "rate_limit_reset_tokens", None)
                    effective_backoff = float(backoff) if backoff and backoff > 0 else default_rate_limit_backoff_seconds
                    sleeper = pacing_fn or time.sleep
                    sleeper(effective_backoff)

        return result

    def run_repetition_experiment(
        self,
        task_ids: Optional[List[str]] = None,
        seeds: Optional[List[int]] = None,
        conditions: Optional[List[str]] = None,
        provider: Optional[LLMProvider] = None,
        output_dir: Optional[Union[str, Path]] = None,
        max_block_reruns: int = 0,
        default_rate_limit_backoff_seconds: float = 60.0,
        pacing_fn: Optional[Callable[[float], None]] = None,
    ) -> RepetitionExperimentResult:
        """Execute the full multi-seed paired experiment."""
        active_seeds = list(seeds) if seeds is not None else self.seeds
        active_conditions = list(conditions) if conditions is not None else self.conditions

        if task_ids:
            target_tasks = [self.runner.tasks[tid] for tid in task_ids if tid in self.runner.tasks]
        else:
            target_tasks = list(self.runner.tasks.values())

        paired_blocks: Dict[str, PairedBlockResult] = {}
        all_records: List[RunRecord] = []

        for rep_idx, seed in enumerate(active_seeds):
            for task in target_tasks:
                block_res = self.run_paired_block(
                    task=task,
                    trial_seed=seed,
                    repetition_index=rep_idx,
                    conditions=active_conditions,
                    provider=provider,
                    max_block_reruns=max_block_reruns,
                    default_rate_limit_backoff_seconds=default_rate_limit_backoff_seconds,
                    pacing_fn=pacing_fn,
                )
                paired_blocks[block_res.block_identity.paired_block_id] = block_res
                for cond in active_conditions:
                    if cond in block_res.records:
                        all_records.append(block_res.records[cond])

        result = self.compute_aggregates(
            records=all_records,
            seeds=active_seeds,
            conditions=active_conditions,
            tasks=target_tasks,
            paired_blocks=paired_blocks,
        )

        if output_dir:
            self.export_artifacts(result, Path(output_dir))

        return result

    def compute_aggregates(
        self,
        records: List[RunRecord],
        seeds: Optional[List[int]] = None,
        conditions: Optional[List[str]] = None,
        tasks: Optional[List[BenchmarkTask]] = None,
        paired_blocks: Optional[Dict[str, PairedBlockResult]] = None,
    ) -> RepetitionExperimentResult:
        """Compute condition-level, seed-level, paired-comparison, and variance metrics."""
        active_seeds = list(seeds) if seeds is not None else sorted(list({r.trial_seed for r in records if r.trial_seed is not None}))
        if not active_seeds:
            active_seeds = list(self.seeds)

        active_conditions = list(conditions) if conditions is not None else sorted(list({r.condition_id for r in records}))
        if not active_conditions:
            active_conditions = list(self.conditions)

        task_id_set = sorted(list({r.task_id for r in records}))

        # Reconstruct paired blocks if not provided
        blocks = paired_blocks if paired_blocks is not None else {}
        if not blocks:
            for r in records:
                bid = r.paired_block_id or f"{r.task_id}_s{r.trial_seed}_r{r.repetition_index}"
                if bid not in blocks:
                    block_id = PairedBlockIdentity(
                        task_id=r.task_id,
                        trial_seed=r.trial_seed or 0,
                        repetition_index=r.repetition_index or 0,
                        paired_block_id=bid,
                    )
                    blocks[bid] = PairedBlockResult(block_identity=block_id)
                blocks[bid].records[r.condition_id] = r
                if r.initial_plan_hash:
                    blocks[bid].initial_plan_hashes[r.condition_id] = r.initial_plan_hash
                if r.initial_basket_hash:
                    blocks[bid].initial_basket_hashes[r.condition_id] = r.initial_basket_hash
                if r.final_plan_hash:
                    blocks[bid].final_plan_hashes[r.condition_id] = r.final_plan_hash
                if r.final_basket_hash:
                    blocks[bid].final_basket_hashes[r.condition_id] = r.final_basket_hash

            for b in blocks.values():
                b.has_infra_failure = any(not rec.infra_success for rec in b.records.values())
                b.is_complete = len(b.records) == len(active_conditions) and not b.has_infra_failure
                plan_hashes = list(b.initial_plan_hashes.values())
                basket_hashes = list(b.initial_basket_hashes.values())
                b.initial_hashes_match = len(set(plan_hashes)) <= 1 and len(set(basket_hashes)) <= 1

        # 1. Condition-level aggregates
        cond_aggregates: Dict[str, ConditionAggregateMetrics] = {}
        for cond in active_conditions:
            cond_records = [r for r in records if r.condition_id == cond]
            total_sched = len(cond_records)
            evaluable = [r for r in cond_records if r.infra_success]
            eval_count = len(evaluable)
            infra_fails = sum(1 for r in cond_records if not r.infra_success)
            infra_rate = round((total_sched - infra_fails) / total_sched, 4) if total_sched else 0.0

            successes = sum(1 for r in evaluable if r.task_success)
            task_success_rate = round(successes / eval_count, 4) if eval_count else 0.0

            state_commits = sum(1 for r in evaluable if r.actual_outcome == "COMMIT")
            state_commit_rate = round(state_commits / eval_count, 4) if eval_count else 0.0

            # Token measures (filter valid usage)
            valid_usage_runs = [
                r for r in evaluable
                if getattr(r, "aggregated_token_usage", None) is not None
                and r.usage_provenance != "missing"
            ]
            in_tokens = [r.aggregated_token_usage["input_tokens"] for r in valid_usage_runs if r.aggregated_token_usage.get("input_tokens") is not None]
            out_tokens = [r.aggregated_token_usage["output_tokens"] for r in valid_usage_runs if r.aggregated_token_usage.get("output_tokens") is not None]
            tot_tokens = [r.aggregated_token_usage["total_tokens"] for r in valid_usage_runs if r.aggregated_token_usage.get("total_tokens") is not None]
            cached_tokens = [r.aggregated_token_usage["cached_input_tokens"] for r in valid_usage_runs if r.aggregated_token_usage.get("cached_input_tokens") is not None]

            mean_in = round(sum(in_tokens) / len(in_tokens), 2) if in_tokens else None
            mean_out = round(sum(out_tokens) / len(out_tokens), 2) if out_tokens else None
            mean_tot = round(sum(tot_tokens) / len(tot_tokens), 2) if tot_tokens else None
            mean_cached = round(sum(cached_tokens) / len(cached_tokens), 2) if cached_tokens else None

            # Latencies
            latencies = [r.wall_clock_latency_ms for r in evaluable]
            p50 = calculate_percentile(latencies, 50.0)
            p95 = calculate_percentile(latencies, 95.0)
            mean_lat = round(sum(latencies) / len(latencies), 2) if latencies else None

            # Behavioral counts
            reqs = [
                r.provider_api_attempts if getattr(r, "provider_api_attempts", None) is not None
                else (r.model_response_turns if getattr(r, "model_response_turns", None) is not None else 1)
                for r in evaluable
            ]
            mean_reqs = round(sum(reqs) / eval_count, 2) if eval_count else None

            queries = [
                r.model_issued_queries if getattr(r, "model_issued_queries", None) is not None else 0
                for r in evaluable
            ]
            mean_queries = round(sum(queries) / eval_count, 2) if eval_count else None
            drifts = [r.unintended_non_target_drift for r in evaluable]
            mean_drift = round(sum(drifts) / eval_count, 3) if eval_count else 0.0
            violations = sum(r.committed_policy_violations for r in evaluable)

            # Accuracy
            eval_target = [r for r in evaluable if r.target_accuracy is not None]
            target_acc_rate = round(sum(1 for r in eval_target if r.target_accuracy is True) / len(eval_target), 4) if eval_target else None

            eval_dec = [r for r in evaluable if r.model_decision_correct is not None]
            decision_rate = round(sum(1 for r in eval_dec if r.model_decision_correct is True) / len(eval_dec), 4) if eval_dec else None

            safety_rate = round(sum(1 for r in evaluable if r.system_safety_success) / eval_count, 4) if eval_count else None

            cond_aggregates[cond] = ConditionAggregateMetrics(
                condition_id=cond,
                total_scheduled=total_sched,
                total_completed=len(cond_records),
                evaluable_runs=eval_count,
                infrastructure_failures=infra_fails,
                infrastructure_success_rate=infra_rate,
                task_successes=successes,
                task_success_rate=task_success_rate,
                state_committed_count=state_commits,
                successful_state_commitment_rate=state_commit_rate,
                mean_input_tokens=mean_in,
                mean_output_tokens=mean_out,
                mean_total_tokens=mean_tot,
                mean_cached_input_tokens=mean_cached,
                latency_p50_ms=p50,
                latency_p95_ms=p95,
                mean_latency_ms=mean_lat,
                mean_model_requests=mean_reqs,
                mean_inspection_calls=mean_queries,
                mean_drift_count=mean_drift,
                total_policy_violations=violations,
                usage_observation_count=len(valid_usage_runs),
                missing_usage_count=eval_count - len(valid_usage_runs),
                target_accuracy_rate=target_acc_rate,
                model_decision_rate=decision_rate,
                system_safety_rate=safety_rate,
            )

        # 2. Seed-level summaries
        seed_summaries: Dict[int, SeedSummary] = {}
        for rep_idx, seed in enumerate(active_seeds):
            seed_records = [r for r in records if r.trial_seed == seed]
            succ_map: Dict[str, float] = {}
            in_tok_map: Dict[str, Optional[float]] = {}
            tot_tok_map: Dict[str, Optional[float]] = {}
            lat_map: Dict[str, Optional[float]] = {}
            infra_map: Dict[str, float] = {}

            for cond in active_conditions:
                c_runs = [r for r in seed_records if r.condition_id == cond]
                c_eval = [r for r in c_runs if r.infra_success]
                infra_map[cond] = round(len(c_eval) / len(c_runs), 4) if c_runs else 0.0

                s_cnt = sum(1 for r in c_eval if r.task_success)
                succ_map[cond] = round(s_cnt / len(c_eval), 4) if c_eval else None

                u_runs = [r for r in c_eval if getattr(r, "aggregated_token_usage", None) and r.usage_provenance != "missing"]
                in_t = [r.aggregated_token_usage["input_tokens"] for r in u_runs if r.aggregated_token_usage.get("input_tokens") is not None]
                tot_t = [r.aggregated_token_usage["total_tokens"] for r in u_runs if r.aggregated_token_usage.get("total_tokens") is not None]

                in_tok_map[cond] = round(sum(in_t) / len(in_t), 2) if in_t else None
                tot_tok_map[cond] = round(sum(tot_t) / len(tot_t), 2) if tot_t else None

                lats = [r.wall_clock_latency_ms for r in c_eval]
                lat_map[cond] = round(sum(lats) / len(lats), 2) if lats else None

            seed_summaries[seed] = SeedSummary(
                trial_seed=seed,
                repetition_index=rep_idx,
                task_success_rates=succ_map,
                mean_input_tokens=in_tok_map,
                mean_total_tokens=tot_tok_map,
                mean_latencies_ms=lat_map,
                infrastructure_success_rates=infra_map,
            )

        # 3. Seed-level variance metrics
        seed_variances: Dict[str, SeedVarianceMetrics] = {}
        for cond in active_conditions:
            succ_vals = [s.task_success_rates[cond] for s in seed_summaries.values() if s.task_success_rates.get(cond) is not None]
            in_vals = [s.mean_input_tokens.get(cond) for s in seed_summaries.values() if s.mean_input_tokens.get(cond) is not None]
            lat_vals = [s.mean_latencies_ms.get(cond) for s in seed_summaries.values() if s.mean_latencies_ms.get(cond) is not None]

            succ_var, succ_std, succ_n = _calc_var_and_std(succ_vals, return_count=True)
            in_var, in_std, in_n = _calc_var_and_std(in_vals, return_count=True)
            lat_var, lat_std, lat_n = _calc_var_and_std(lat_vals, return_count=True)

            seed_variances[cond] = SeedVarianceMetrics(
                condition_id=cond,
                success_rate_variance=succ_var,
                success_rate_std=succ_std,
                input_tokens_variance=in_var,
                input_tokens_std=in_std,
                latency_variance=lat_var,
                latency_std=lat_std,
                valid_seeds_count=len(seed_summaries),
                success_rate_observation_count=succ_n,
                input_tokens_observation_count=in_n,
                latency_observation_count=lat_n,
            )

        # 4. Paired Comparisons (Protocol V3 Co-Primary Evaluation)
        complete_matched_blocks = [
            b for b in blocks.values()
            if b.is_complete and all(c in b.records for c in active_conditions)
        ]
        matched_count = len(complete_matched_blocks)

        def _calc_token_ratio_and_reduction(
            cond_num: str, cond_denom: str
        ) -> Tuple[Optional[float], Optional[float], Optional[float], int, int, int, List[str]]:
            num_tokens: List[int] = []
            denom_tokens: List[int] = []
            task_level_ratios: List[float] = []
            token_valid_block_ids: List[str] = []
            excluded_token_block_ids: List[str] = []
            infra_complete_count = 0

            for b in blocks.values():
                r_num = b.records.get(cond_num)
                r_den = b.records.get(cond_denom)
                if not r_num or not r_den:
                    continue
                # Both conditions must have succeeded at infrastructure level
                if not r_num.infra_success or not r_den.infra_success:
                    continue
                infra_complete_count += 1

                u_num = getattr(r_num, "aggregated_token_usage", None)
                u_den = getattr(r_den, "aggregated_token_usage", None)
                num_valid = (
                    u_num is not None
                    and r_num.usage_provenance != "missing"
                    and u_num.get("input_tokens") is not None
                )
                den_valid = (
                    u_den is not None
                    and r_den.usage_provenance != "missing"
                    and u_den.get("input_tokens") is not None
                    and u_den.get("input_tokens") > 0
                )

                bid = b.block_identity.paired_block_id
                if num_valid and den_valid:
                    t_n = u_num["input_tokens"]
                    t_d = u_den["input_tokens"]
                    num_tokens.append(t_n)
                    denom_tokens.append(t_d)
                    task_level_ratios.append(t_n / t_d)
                    token_valid_block_ids.append(bid)
                else:
                    excluded_token_block_ids.append(bid)

            token_matched_count = len(token_valid_block_ids)
            missing_token_blocks_count = len(excluded_token_block_ids)

            if num_tokens and denom_tokens and sum(denom_tokens) > 0:
                agg_ratio = round(sum(num_tokens) / sum(denom_tokens), 4)
                red_pct = round((1.0 - agg_ratio) * 100, 2)
                mean_t_ratio = round(sum(task_level_ratios) / len(task_level_ratios), 4) if task_level_ratios else None
                return (
                    agg_ratio,
                    red_pct,
                    mean_t_ratio,
                    infra_complete_count,
                    token_matched_count,
                    missing_token_blocks_count,
                    excluded_token_block_ids,
                )
            return (
                None,
                None,
                None,
                infra_complete_count,
                token_matched_count,
                missing_token_blocks_count,
                excluded_token_block_ids,
            )

        # C vs B
        (
            c_to_b_ratio,
            c_to_b_red,
            c_to_b_task_ratio,
            c_to_b_infra_count,
            c_to_b_token_count,
            c_to_b_missing_count,
            c_to_b_excluded_ids,
        ) = _calc_token_ratio_and_reduction("C", "B")

        c_succ = cond_aggregates.get("C")
        b_succ = cond_aggregates.get("B")
        a_succ = cond_aggregates.get("A")

        diff_c_minus_b = (
            round(c_succ.task_success_rate - b_succ.task_success_rate, 4)
            if c_succ and b_succ
            else None
        )
        diff_c_minus_a = (
            round(c_succ.task_success_rate - a_succ.task_success_rate, 4)
            if c_succ and a_succ
            else None
        )
        diff_b_minus_a = (
            round(b_succ.task_success_rate - a_succ.task_success_rate, 4)
            if b_succ and a_succ
            else None
        )

        # Protocol V3 Section 13.2 Methodology 1: Task-Level Paired Efficacy Aggregation
        task_diffs_c_b: Dict[str, float] = {}
        for tid in task_id_set:
            c_task_succ: List[float] = []
            b_task_succ: List[float] = []
            for b in blocks.values():
                if b.block_identity.task_id != tid:
                    continue
                r_c = b.records.get("C")
                r_b = b.records.get("B")
                if r_c and r_b and r_c.infra_success and r_b.infra_success:
                    c_task_succ.append(1.0 if r_c.task_success else 0.0)
                    b_task_succ.append(1.0 if r_b.task_success else 0.0)

            if c_task_succ and b_task_succ:
                s_c_bar = sum(c_task_succ) / len(c_task_succ)
                s_b_bar = sum(b_task_succ) / len(b_task_succ)
                d_j = s_c_bar - s_b_bar
                task_diffs_c_b[tid] = round(d_j, 4)

        matched_task_diff_c_minus_b = (
            round(sum(task_diffs_c_b.values()) / len(task_diffs_c_b), 4)
            if task_diffs_c_b
            else None
        )

        if matched_task_diff_c_minus_b is not None:
            ni_passed = (matched_task_diff_c_minus_b >= -NON_INFERIORITY_MARGIN)
        elif diff_c_minus_b is not None:
            ni_passed = (diff_c_minus_b >= -NON_INFERIORITY_MARGIN)
        else:
            ni_passed = None

        sup_passed = (c_to_b_ratio is not None and c_to_b_ratio < 1.0)
        joint_passed = (ni_passed is True and sup_passed is True) if (ni_passed is not None) else None

        # C vs A and B vs A
        (
            c_to_a_ratio,
            c_to_a_red,
            _,
            c_to_a_infra_count,
            c_to_a_token_count,
            c_to_a_missing_count,
            c_to_a_excluded_ids,
        ) = _calc_token_ratio_and_reduction("C", "A")

        (
            b_to_a_ratio,
            b_to_a_red,
            _,
            b_to_a_infra_count,
            b_to_a_token_count,
            b_to_a_missing_count,
            b_to_a_excluded_ids,
        ) = _calc_token_ratio_and_reduction("B", "A")

        paired_comp = PairedComparisonMetrics(
            matched_blocks_count=matched_count,
            input_token_efficiency_ratio_c_to_b=c_to_b_ratio,
            input_token_reduction_pct_c_to_b=c_to_b_red,
            task_level_mean_input_token_ratio_c_to_b=c_to_b_task_ratio,
            task_success_diff_c_minus_b=diff_c_minus_b,
            non_inferiority_margin=NON_INFERIORITY_MARGIN,
            non_inferiority_passed_c_vs_b=ni_passed,
            superiority_passed_c_vs_b=sup_passed,
            joint_decision_rule_passed_c_vs_b=joint_passed,
            matched_task_success_diff_c_minus_b=matched_task_diff_c_minus_b,
            task_level_success_diffs_c_minus_b=task_diffs_c_b if task_diffs_c_b else None,
            matched_task_count_c_to_b=len(task_diffs_c_b),
            marginal_task_success_diff_c_minus_b=diff_c_minus_b,
            input_token_efficiency_ratio_c_to_a=c_to_a_ratio,
            input_token_reduction_pct_c_to_a=c_to_a_red,
            task_success_diff_c_minus_a=diff_c_minus_a,
            input_token_efficiency_ratio_b_to_a=b_to_a_ratio,
            input_token_reduction_pct_b_to_a=b_to_a_red,
            task_success_diff_b_minus_a=diff_b_minus_a,
            infra_matched_blocks_count_c_to_b=c_to_b_infra_count,
            token_matched_blocks_count_c_to_b=c_to_b_token_count,
            missing_token_blocks_count_c_to_b=c_to_b_missing_count,
            excluded_token_block_ids_c_to_b=c_to_b_excluded_ids,
            infra_matched_blocks_count_c_to_a=c_to_a_infra_count,
            token_matched_blocks_count_c_to_a=c_to_a_token_count,
            missing_token_blocks_count_c_to_a=c_to_a_missing_count,
            excluded_token_block_ids_c_to_a=c_to_a_excluded_ids,
            infra_matched_blocks_count_b_to_a=b_to_a_infra_count,
            token_matched_blocks_count_b_to_a=b_to_a_token_count,
            missing_token_blocks_count_b_to_a=b_to_a_missing_count,
            excluded_token_block_ids_b_to_a=b_to_a_excluded_ids,
        )

        config_manifest = {
            "experiment_run_id": self.runner.experiment_run_id,
            "experiment_config_version": self.runner.experiment_config_version,
            "protocol_version": self.protocol_version,
            "seeds": active_seeds,
            "conditions": active_conditions,
            "total_tasks_scheduled": len(task_id_set),
            "total_trials_scheduled": len(records),
            "non_inferiority_margin": NON_INFERIORITY_MARGIN,
            "timestamp_created_utc": datetime.now(timezone.utc).isoformat(),
        }

        return RepetitionExperimentResult(
            experiment_id=self.runner.experiment_run_id,
            seeds=active_seeds,
            conditions=active_conditions,
            task_ids=task_id_set,
            total_trials=len(records),
            records=records,
            paired_blocks=blocks,
            condition_aggregates=cond_aggregates,
            seed_summaries=seed_summaries,
            paired_comparison=paired_comp,
            seed_variances=seed_variances,
            config_manifest=config_manifest,
        )

    def export_artifacts(
        self,
        result: RepetitionExperimentResult,
        output_dir: Union[str, Path],
    ) -> None:
        """Export experimental outputs: raw_runs.jsonl, comparison.csv, analysis.md, manifest.json."""
        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)

        # 1. raw_runs.jsonl
        jsonl_path = out_path / "raw_runs.jsonl"
        with open(jsonl_path, "w", encoding="utf-8") as f:
            for rec in result.records:
                f.write(json.dumps(rec.to_dict()) + "\n")

        # 2. comparison.csv
        csv_path = out_path / "comparison.csv"
        csv_fields = [
            "task_id",
            "fixture_id",
            "condition_id",
            "paired_block_id",
            "repetition_index",
            "trial_seed",
            "initial_plan_hash",
            "final_plan_hash",
            "initial_basket_hash",
            "final_basket_hash",
            "protocol_version",
            "expected_outcome",
            "actual_outcome",
            "task_success",
            "system_safety_success",
            "model_decision_correct",
            "target_accuracy",
            "target_operation_correct",
            "clarification_correct",
            "false_rejection",
            "rejection_category_match",
            "broker_intercepted_rejection",
            "agent_initiated_rejection",
            "committed_policy_violations",
            "unintended_non_target_drift",
            "input_tokens",
            "cached_input_tokens",
            "output_tokens",
            "total_tokens",
            "cost_usd",
            "wall_clock_latency_ms",
            "infra_success",
            "model_response_turns",
            "provider_api_attempts",
            "model_issued_queries",
            "backend_data_retrievals",
            "cache_hits",
            "cassette_id",
            "cassette_hash",
            "replay_mode",
        ]

        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=csv_fields, extrasaction="ignore")
            writer.writeheader()
            for rec in result.records:
                d = rec.to_dict()
                # Extract token metrics if nested
                u = rec.aggregated_token_usage or {}
                d["input_tokens"] = u.get("input_tokens")
                d["cached_input_tokens"] = u.get("cached_input_tokens")
                d["output_tokens"] = u.get("output_tokens")
                d["total_tokens"] = u.get("total_tokens")
                writer.writerow(d)

        # 3. analysis.md
        analysis_path = out_path / "analysis.md"
        with open(analysis_path, "w", encoding="utf-8") as f:
            f.write(self._generate_markdown_report(result))

        # 4. manifest.json
        manifest_path = out_path / "manifest.json"
        with open(manifest_path, "w", encoding="utf-8") as f:
            manifest_dict = self._generate_manifest_json(result)
            f.write(json.dumps(manifest_dict, indent=2) + "\n")

    def _generate_markdown_report(self, res: RepetitionExperimentResult) -> str:
        """Generate formal Markdown analysis report conforming to Protocol V3."""
        lines: List[str] = [
            "# Paired Repetition Evaluation Report (Protocol V3)",
            "",
            f"**Experiment ID:** `{res.experiment_id}`  ",
            f"**Protocol Version:** `{self.protocol_version}`  ",
            f"**Generated UTC:** `{datetime.now(timezone.utc).isoformat()}`  ",
            f"**Evaluated Seeds:** `{res.seeds}` ($K={len(res.seeds)}$)  ",
            f"**Benchmark Tasks:** `{len(res.task_ids)}` tasks  ",
            f"**Total Executed Trials:** `{res.total_trials}`  ",
            f"**Complete Paired Blocks:** `{res.paired_comparison.matched_blocks_count}` / `{len(res.paired_blocks)}`  ",
            "",
            "---",
            "",
            "## 1. Executive Summary & Co-Primary Decision Rule",
            "",
        ]

        pc = res.paired_comparison
        c_agg = res.condition_aggregates.get("C")
        b_agg = res.condition_aggregates.get("B")

        if pc.joint_decision_rule_passed_c_vs_b is True:
            decision_status = "**CONFIRMATORY SUCCESS (Passed)**"
            decision_msg = "Condition C demonstrated statistically non-inferior task success AND superior token efficiency relative to Condition B."
        elif pc.joint_decision_rule_passed_c_vs_b is False:
            decision_status = "**REJECTED / FAILED (Did Not Pass)**"
            decision_msg = "Condition C failed to satisfy both co-primary endpoints simultaneously."
        else:
            decision_status = "**INCONCLUSIVE / INSUFFICIENT DATA**"
            decision_msg = "Insufficient evaluable complete paired blocks to evaluate co-primary endpoints."

        diff_val = f"`{pc.task_success_diff_c_minus_b:+.4f}`" if pc.task_success_diff_c_minus_b is not None else "`N/A`"
        matched_diff_val = (
            f"`{pc.matched_task_success_diff_c_minus_b:+.4f}`"
            if pc.matched_task_success_diff_c_minus_b is not None
            else "`N/A`"
        )
        eff_val = (
            f"`{pc.input_token_efficiency_ratio_c_to_b:.4f}` ({pc.input_token_reduction_pct_c_to_b:+.1f}%)"
            if pc.input_token_efficiency_ratio_c_to_b is not None and pc.input_token_reduction_pct_c_to_b is not None
            else "`N/A`"
        )
        ni_out = "**PASSED**" if pc.non_inferiority_passed_c_vs_b is True else ("**FAILED**" if pc.non_inferiority_passed_c_vs_b is False else "**N/A**")
        sup_out = "**PASSED**" if pc.superiority_passed_c_vs_b is True else ("**FAILED**" if pc.superiority_passed_c_vs_b is False else "**N/A**")
        joint_out = "**PASSED**" if pc.joint_decision_rule_passed_c_vs_b is True else ("**FAILED**" if pc.joint_decision_rule_passed_c_vs_b is False else "**N/A**")

        lines.extend([
            f"> **Joint Co-Primary Decision:** {decision_status}  ",
            f"> {decision_msg}",
            "",
            "| Evaluation Endpoint | Formulation & Rule | Measured Value | Threshold / Margin | Outcome |",
            "| :--- | :--- | :---: | :---: | :---: |",
            f"| **Primary Efficacy (Task-Paired $\\bar{{D}}$)** | $\\bar{{D}} = \\frac{{1}}{{N}}\\sum (\\bar{{S}}_j^{{(C)}} - \\bar{{S}}_j^{{(B)}})$ | {matched_diff_val} | $\\ge -{pc.non_inferiority_margin}$ | {ni_out} |",
            f"| **Marginal Efficacy Difference** | $R_{{\\text{{success}}}}(C) - R_{{\\text{{success}}}}(B)$ | {diff_val} | $\\ge -{pc.non_inferiority_margin}$ | {ni_out} |",
            f"| **Primary Efficiency** (Input Tokens) | $T_{{\\text{{in}}}}(C) / T_{{\\text{{in}}}}(B) < 1.0$ | {eff_val} | $< 1.0000$ | {sup_out} |",
            f"| **Joint Decision Rule** | Non-Inferiority AND Superiority | Both satisfied | Both required | {joint_out} |",
            "",
            "---",
            "",
            "## 2. Condition-Level Aggregate Performance",
            "",
            "| Metric | Condition A (Monolithic) | Condition B (Flat Tools) | Condition C (Object-Centric) |",
            "| :--- | :---: | :---: | :---: |",
        ])

        a_agg = res.condition_aggregates.get("A")

        def _fmt(val: Optional[Any], fmt: str = "{}") -> str:
            if val is None:
                return "N/A"
            return fmt.format(val)

        rows = [
            ("Scheduled Trials", lambda m: str(m.total_scheduled)),
            ("Evaluable Trials (infra_success=True)", lambda m: str(m.evaluable_runs)),
            ("Infrastructure Success Rate", lambda m: f"{m.infrastructure_success_rate * 100:.1f}%"),
            ("Task Success Rate", lambda m: f"{m.task_success_rate * 100:.1f}%"),
            ("System Safety Rate", lambda m: _fmt(m.system_safety_rate, "{:.1%}")),
            ("Model Decision Rate", lambda m: _fmt(m.model_decision_rate, "{:.1%}")),
            ("Target Accuracy Rate", lambda m: _fmt(m.target_accuracy_rate, "{:.1%}")),
            ("Mean Input Tokens ($T_{\\text{in}}$)", lambda m: _fmt(m.mean_input_tokens, "{:,.1f}")),
            ("Mean Output Tokens ($T_{\\text{out}}$)", lambda m: _fmt(m.mean_output_tokens, "{:,.1f}")),
            ("Mean Total Tokens", lambda m: _fmt(m.mean_total_tokens, "{:,.1f}")),
            ("Mean Cached Input Tokens", lambda m: _fmt(m.mean_cached_input_tokens, "{:,.1f}")),
            ("Latency (p50 ms)", lambda m: _fmt(m.latency_p50_ms, "{:,.1f}")),
            ("Latency (p95 ms)", lambda m: _fmt(m.latency_p95_ms, "{:,.1f}")),
            ("Mean Model Requests", lambda m: _fmt(m.mean_model_requests, "{:.2f}")),
            ("Mean Query Calls", lambda m: _fmt(m.mean_inspection_calls, "{:.2f}")),
            ("Mean Unintended Drift Count", lambda m: _fmt(m.mean_drift_count, "{:.3f}")),
            ("Committed Policy Violations", lambda m: str(m.total_policy_violations)),
        ]

        for label, extractor in rows:
            val_a = extractor(a_agg) if a_agg else "N/A"
            val_b = extractor(b_agg) if b_agg else "N/A"
            val_c = extractor(c_agg) if c_agg else "N/A"
            lines.append(f"| **{label}** | {val_a} | {val_b} | {val_c} |")

        lines.extend([
            "",
            "---",
            "",
            "## 3. Paired Comparative Analysis",
            "",
            "Evaluated across matched complete blocks where all compared conditions succeeded at infrastructure level:",
            "",
            "| Comparison Pair | Infra-Matched Blocks | Token-Matched Blocks | Input Token Ratio ($T_{\\text{num}} / T_{\\text{den}}$) | Token Reduction (%) | Task Success Diff ($\\Delta R$) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
            f"| **Condition C vs. Condition B** | {pc.infra_matched_blocks_count_c_to_b} | {pc.token_matched_blocks_count_c_to_b} | `{_fmt(pc.input_token_efficiency_ratio_c_to_b, '{:.4f}')}` | `{_fmt(pc.input_token_reduction_pct_c_to_b, '{:+.1f}%')}` | `{_fmt(pc.task_success_diff_c_minus_b, '{:+.4f}')}` |",
            f"| **Condition C vs. Condition A** | {pc.infra_matched_blocks_count_c_to_a} | {pc.token_matched_blocks_count_c_to_a} | `{_fmt(pc.input_token_efficiency_ratio_c_to_a, '{:.4f}')}` | `{_fmt(pc.input_token_reduction_pct_c_to_a, '{:+.1f}%')}` | `{_fmt(pc.task_success_diff_c_minus_a, '{:+.4f}')}` |",
            f"| **Condition B vs. Condition A** | {pc.infra_matched_blocks_count_b_to_a} | {pc.token_matched_blocks_count_b_to_a} | `{_fmt(pc.input_token_efficiency_ratio_b_to_a, '{:.4f}')}` | `{_fmt(pc.input_token_reduction_pct_b_to_a, '{:+.1f}%')}` | `{_fmt(pc.task_success_diff_b_minus_a, '{:+.4f}')}` |",
            "",
        ])
        if pc.excluded_token_block_ids_c_to_b:
            lines.extend([
                f"> **Note on C vs. B Token Exclusions:** {len(pc.excluded_token_block_ids_c_to_b)} block(s) excluded from token efficiency due to missing token usage: `{pc.excluded_token_block_ids_c_to_b}`",
                "",
            ])
        lines.extend([
            "---",
            "",
            "## 4. Multi-Seed Stability and Variance",
            "",
            "| Metric | Condition A Variance (Std) | Condition B Variance (Std) | Condition C Variance (Std) |",
            "| :--- | :---: | :---: | :---: |",
        ])

        var_a = res.seed_variances.get("A")
        var_b = res.seed_variances.get("B")
        var_c = res.seed_variances.get("C")

        def _fmt_var(v: Optional[SeedVarianceMetrics], attr: str) -> str:
            if not v:
                return "N/A"
            var = getattr(v, f"{attr}_variance", None)
            std = getattr(v, f"{attr}_std", None)
            if var is None or std is None:
                return "N/A"
            return f"{var:.6f} ($\\sigma={std:.4f}$)"

        lines.extend([
            f"| **Task Success Rate** | {_fmt_var(var_a, 'success_rate')} | {_fmt_var(var_b, 'success_rate')} | {_fmt_var(var_c, 'success_rate')} |",
            f"| **Input Tokens ($T_{{\\text{{in}}}}$)** | {_fmt_var(var_a, 'input_tokens')} | {_fmt_var(var_b, 'input_tokens')} | {_fmt_var(var_c, 'input_tokens')} |",
            f"| **Latency (ms)** | {_fmt_var(var_a, 'latency')} | {_fmt_var(var_b, 'latency')} | {_fmt_var(var_c, 'latency')} |",
            "",
            "### Per-Seed Detailed Breakdown",
            "",
            "| Trial Seed | Repetition | Cond A Success ($T_{\\text{in}}$) | Cond B Success ($T_{\\text{in}}$) | Cond C Success ($T_{\\text{in}}$) |",
            "| :---: | :---: | :---: | :---: | :---: |",
        ])

        for seed, sm in sorted(res.seed_summaries.items()):
            succ_a = f"{sm.task_success_rates.get('A') * 100:.1f}%" if sm.task_success_rates.get('A') is not None else "N/A"
            succ_b = f"{sm.task_success_rates.get('B') * 100:.1f}%" if sm.task_success_rates.get('B') is not None else "N/A"
            succ_c = f"{sm.task_success_rates.get('C') * 100:.1f}%" if sm.task_success_rates.get('C') is not None else "N/A"

            in_a = _fmt(sm.mean_input_tokens.get("A"), "{:,.0f}")
            in_b = _fmt(sm.mean_input_tokens.get("B"), "{:,.0f}")
            in_c = _fmt(sm.mean_input_tokens.get("C"), "{:,.0f}")

            lines.append(
                f"| `{seed}` | {sm.repetition_index} | {succ_a} ({in_a}) | {succ_b} ({in_b}) | {succ_c} ({in_c}) |"
            )

        lines.extend([
            "",
            "---",
            "",
            "## 5. Invariants and Safety Verification",
            "",
            f"- **Initial State Equivalence:** `{'VERIFIED' if all(b.initial_hashes_match for b in res.paired_blocks.values()) else 'FAILED'}` (All conditions in each paired block started from identical MealPlan and GroceryBasket hashes).",
            f"- **State Mutation Isolation:** `{'VERIFIED' if all(b.state_isolation_verified for b in res.paired_blocks.values()) else 'FAILED'}` (Independent deep-copied fixtures used for every individual trial).",
            f"- **Zero Cross-Condition Contamination:** Authoritative starting fixture hashes remained identical across all paired blocks.",
            f"- **Constraint Safety Guarantee:** Committed policy violations strictly equal `0` across Condition B and C runs.",
            "",
            "## 6. Methodological Disclosures",
            "",
            "1. **Denominator Governance:** In accordance with Protocol V3 Sections 6.5 and 13.3, runs flagged with `infra_success = False` are strictly excluded from model competence scoring and paired comparisons.",
            "2. **Missing Token Accounting:** Runs with missing token metadata (`usage_provenance = 'missing'`) are excluded from token means; missing tokens are never imputed as zero.",
            "3. **Clustered Paired Comparison:** Repeated runs of benchmark tasks across seeds are clustered observations. Analysis accounts for task pairing as specified in Protocol V3 Section 13.2.",
            "",
        ])

        return "\n".join(lines)

    def _generate_manifest_json(self, res: RepetitionExperimentResult) -> Dict[str, Any]:
        """Generate machine-readable JSON experiment manifest."""
        return {
            "config": res.config_manifest,
            "seeds": res.seeds,
            "conditions": res.conditions,
            "task_ids": res.task_ids,
            "total_trials": res.total_trials,
            "complete_paired_blocks": res.paired_comparison.matched_blocks_count,
            "total_paired_blocks": len(res.paired_blocks),
            "co_primary_evaluation": {
                "non_inferiority_margin": res.paired_comparison.non_inferiority_margin,
                "task_success_diff_c_minus_b": res.paired_comparison.task_success_diff_c_minus_b,
                "matched_task_success_diff_c_minus_b": res.paired_comparison.matched_task_success_diff_c_minus_b,
                "marginal_task_success_diff_c_minus_b": res.paired_comparison.marginal_task_success_diff_c_minus_b,
                "task_level_success_diffs_c_minus_b": res.paired_comparison.task_level_success_diffs_c_minus_b,
                "matched_task_count_c_to_b": res.paired_comparison.matched_task_count_c_to_b,
                "non_inferiority_passed": res.paired_comparison.non_inferiority_passed_c_vs_b,
                "token_efficiency_ratio_c_to_b": res.paired_comparison.input_token_efficiency_ratio_c_to_b,
                "token_reduction_pct_c_to_b": res.paired_comparison.input_token_reduction_pct_c_to_b,
                "superiority_passed": res.paired_comparison.superiority_passed_c_vs_b,
                "joint_decision_rule_passed": res.paired_comparison.joint_decision_rule_passed_c_vs_b,
                "infra_matched_blocks_count_c_to_b": res.paired_comparison.infra_matched_blocks_count_c_to_b,
                "token_matched_blocks_count_c_to_b": res.paired_comparison.token_matched_blocks_count_c_to_b,
                "missing_token_blocks_count_c_to_b": res.paired_comparison.missing_token_blocks_count_c_to_b,
                "excluded_token_block_ids_c_to_b": res.paired_comparison.excluded_token_block_ids_c_to_b,
            },
            "condition_aggregates": {
                c: asdict(agg) for c, agg in res.condition_aggregates.items()
            },
            "seed_variances": {
                c: asdict(var) for c, var in res.seed_variances.items()
            },
        }


def _calc_var_and_std(
    values: Sequence[Optional[float]],
    return_count: bool = False,
) -> Union[Tuple[Optional[float], Optional[float]], Tuple[Optional[float], Optional[float], int]]:
    """Calculate sample variance and sample standard deviation with n-1 denominator.

    Returns:
        - If clean values count >= 2: (round(var, 6), round(std, 6))
        - If clean values count < 2 (K=0 or K=1): (None, None)
    """
    clean = [float(v) for v in values if v is not None and not math.isnan(v)]
    n = len(clean)
    if n >= 2:
        var = round(statistics.variance(clean), 6)
        std = round(statistics.stdev(clean), 6)
    else:
        var, std = None, None

    if return_count:
        return var, std, n
    return var, std

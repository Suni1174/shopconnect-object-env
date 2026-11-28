"""Quota preflight validation for benchmark recording campaigns (CA-05).

Compares:
- Condition A estimated input tokens.
- Aggregate expected paired-block input tokens.
- Verified account ITPM.
- Verified account RPM.
- Expected retry budget.

Guarantees a recording campaign does not start if the model's account quota
is structurally incapable of executing the required tasks.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from shopconnect_env.agents.providers import StructuralQuotaExceededError


@dataclass(frozen=True)
class QuotaPreflightResult:
    """Detailed outcome of a static quota preflight check."""

    passed: bool
    model: str
    verified_itpm: Optional[int]
    verified_rpm: Optional[int]
    condition_a_estimated_tokens: int
    aggregate_block_tokens: int
    max_block_reruns: int
    estimated_worst_case_block_tokens: int
    recommended_pacing_seconds: float
    errors: List[str]
    warnings: List[str]
    verified_rpd: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "passed": self.passed,
            "model": self.model,
            "verified_itpm": self.verified_itpm,
            "verified_rpm": self.verified_rpm,
            "verified_rpd": self.verified_rpd,
            "condition_a_estimated_tokens": self.condition_a_estimated_tokens,
            "aggregate_block_tokens": self.aggregate_block_tokens,
            "max_block_reruns": self.max_block_reruns,
            "estimated_worst_case_block_tokens": self.estimated_worst_case_block_tokens,
            "recommended_pacing_seconds": self.recommended_pacing_seconds,
            "errors": list(self.errors),
            "warnings": list(self.warnings),
        }


class QuotaPreflightChecker:
    """Performs static preflight quota validation prior to recording campaigns."""

    DEFAULT_COND_A_TOKENS: int = 12500
    DEFAULT_COND_B_TOKENS: int = 4000
    DEFAULT_COND_C_TOKENS: int = 7500

    def __init__(
        self,
        model: str = "qwen/qwen3.8-27b",
        verified_itpm: Optional[int] = None,
        verified_rpm: Optional[int] = None,
        verified_rpd: Optional[int] = None,
        condition_a_tokens: int = DEFAULT_COND_A_TOKENS,
        condition_b_tokens: int = DEFAULT_COND_B_TOKENS,
        condition_c_tokens: int = DEFAULT_COND_C_TOKENS,
        max_block_reruns: int = 2,
        require_verified_limits: bool = False,
    ) -> None:
        self.model = model
        self.verified_itpm = verified_itpm
        self.verified_rpm = verified_rpm
        self.verified_rpd = verified_rpd
        self.condition_a_tokens = condition_a_tokens
        self.condition_b_tokens = condition_b_tokens
        self.condition_c_tokens = condition_c_tokens
        self.max_block_reruns = max_block_reruns
        self.require_verified_limits = require_verified_limits

    def check(self) -> QuotaPreflightResult:
        """Run preflight comparison without executing network requests."""
        errors: List[str] = []
        warnings: List[str] = []

        agg_block_tokens = (
            self.condition_a_tokens
            + self.condition_b_tokens
            + self.condition_c_tokens
        )
        max_attempts = 1 + max(0, self.max_block_reruns)
        worst_case_block_tokens = agg_block_tokens * max_attempts

        # Enforce verified limit requirement if strict mode is enabled
        if self.require_verified_limits:
            if self.verified_itpm is None:
                errors.append(
                    f"Verified TPM/ITPM limit for model '{self.model}' is required but not configured. "
                    "Live execution refused until verified against account rate limits."
                )
            if self.verified_rpm is None:
                errors.append(
                    f"Verified RPM limit for model '{self.model}' is required but not configured. "
                    "Live execution refused until verified against account rate limits."
                )
            if self.verified_rpd is None:
                errors.append(
                    f"Verified RPD limit for model '{self.model}' is required but not configured. "
                    "Live execution refused until verified against account rate limits."
                )

        # Check ITPM compatibility
        pacing_seconds = 5.0
        if self.verified_itpm is not None:
            if self.condition_a_tokens > self.verified_itpm:
                errors.append(
                    f"Structural quota incompatibility: Condition A prompt requires ~{self.condition_a_tokens} input tokens, "
                    f"which exceeds the verified account limit of {self.verified_itpm} ITPM for model '{self.model}'. "
                    f"A single request will fail deterministically with HTTP 413."
                )
            elif agg_block_tokens > self.verified_itpm:
                pacing_seconds = 65.0
                warnings.append(
                    f"Aggregate block token demand (~{agg_block_tokens} tokens) exceeds 1-minute ITPM limit ({self.verified_itpm}). "
                    f"Enforcing minimum inter-condition pacing of {pacing_seconds}s to prevent HTTP 429 quota exhaustion."
                )
        else:
            if not self.require_verified_limits:
                warnings.append("Verified account ITPM is not configured. Actual provider limits unknown.")

        # Check RPM compatibility
        expected_reqs_per_attempt = 1 + 1 + 2  # A:1, B:1, C:2
        if self.verified_rpm is not None:
            if expected_reqs_per_attempt > self.verified_rpm:
                errors.append(
                    f"Expected requests per attempt ({expected_reqs_per_attempt}) exceeds account RPM limit ({self.verified_rpm})."
                )

        # Check RPD compatibility
        if self.verified_rpd is not None:
            worst_case_reqs = expected_reqs_per_attempt * max_attempts
            if worst_case_reqs > self.verified_rpd:
                errors.append(
                    f"Worst-case requests per block ({worst_case_reqs}) exceeds account RPD limit ({self.verified_rpd})."
                )

        passed = len(errors) == 0

        return QuotaPreflightResult(
            passed=passed,
            model=self.model,
            verified_itpm=self.verified_itpm,
            verified_rpm=self.verified_rpm,
            condition_a_estimated_tokens=self.condition_a_tokens,
            aggregate_block_tokens=agg_block_tokens,
            max_block_reruns=self.max_block_reruns,
            estimated_worst_case_block_tokens=worst_case_block_tokens,
            recommended_pacing_seconds=pacing_seconds,
            errors=errors,
            warnings=warnings,
            verified_rpd=self.verified_rpd,
        )

    def assert_ready(self) -> QuotaPreflightResult:
        """Assert that preflight checks pass; raise StructuralQuotaExceededError if failed."""
        res = self.check()
        if not res.passed:
            raise StructuralQuotaExceededError(
                f"Quota Preflight FAILED for model '{self.model}':\n" + "\n".join(res.errors),
                status_code=413,
                requested_tokens=res.condition_a_estimated_tokens,
                limit_tokens=res.verified_itpm,
            )
        return res

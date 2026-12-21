"""Time estimation for MAXAPI.

Implements T = (N × C × R) / W + T_overhead with calibration.

- N  = number of operations in the plan
- C  = planned tests per operation (average)
- R  = average request duration in seconds (starts at 2.0, updated by calibration)
- W  = effective concurrency (default 8)
- T_overhead = auth setup + evidence write + retry amplification

Returns Estimate(p50_seconds, p90_seconds, request_count, confidence).

Design contract (from M1 review):
- "Never promise fixed completion times."
- "Provide a confidence range."
- "After a calibration batch, update the estimate using actual timings."

The estimator is STATELESS across calls — the caller (M7 executor) must
pass back any calibrated R on the next estimate. This keeps M6 pure.
"""
from __future__ import annotations

from dataclasses import dataclass, field


DEFAULT_R = 2.0         # seconds per request (conservative)
DEFAULT_WORKERS = 8     # bounded concurrency
DEFAULT_OVERHEAD_BASE = 5.0      # seconds (setup, teardown)
DEFAULT_OVERHEAD_PER_AUTH = 3.0  # seconds per auth profile setup
DEFAULT_RETRY_AMPLIFIER = 1.15   # 15% of requests are retried


@dataclass(frozen=True)
class Estimate:
    p50_seconds: float
    p90_seconds: float
    request_count: int
    confidence: str  # "low" (uncalibrated) / "medium" (calibrated once) / "high"

    @property
    def p50_human(self) -> str:
        return _humanize(self.p50_seconds)

    @property
    def p90_human(self) -> str:
        return _humanize(self.p90_seconds)


@dataclass
class Estimator:
    """Stateful estimator. Call `estimate()` then (after execution) `calibrate()`."""
    avg_request_duration: float = DEFAULT_R
    workers: int = DEFAULT_WORKERS
    overhead_base: float = DEFAULT_OVERHEAD_BASE
    overhead_per_auth: float = DEFAULT_OVERHEAD_PER_AUTH
    retry_amplifier: float = DEFAULT_RETRY_AMPLIFIER
    calibration_history: list[tuple[int, float]] = field(default_factory=list)

    def estimate(
        self,
        operation_count: int,
        tests_per_operation: float,
        auth_profile_count: int = 0,
    ) -> Estimate:
        """Produce an estimate for N operations × C tests per operation.

        Returns p50 (nominal) and p90 (worst-case) with a confidence label.
        """
        if operation_count <= 0:
            return Estimate(
                p50_seconds=0.0, p90_seconds=0.0,
                request_count=0, confidence="high",
            )

        request_count = int(round(operation_count * tests_per_operation * self.retry_amplifier))
        if request_count == 0:
            return Estimate(p50_seconds=0.0, p90_seconds=0.0,
                            request_count=0, confidence="high")

        overhead = self.overhead_base + self.overhead_per_auth * auth_profile_count
        total_seconds = (request_count * self.avg_request_duration) / max(self.workers, 1)
        p50 = total_seconds + overhead

        # Confidence widening
        if not self.calibration_history:
            confidence = "low"
            p90 = p50 * 3.0  # first-time estimates are rough
        elif len(self.calibration_history) == 1:
            confidence = "medium"
            p90 = p50 * 1.6
        else:
            confidence = "high"
            p90 = p50 * 1.4

        return Estimate(
            p50_seconds=p50, p90_seconds=p90,
            request_count=request_count, confidence=confidence,
        )

    def calibrate(self, actual_duration_seconds: float, requests_sent: int) -> float:
        """Update avg_request_duration from an actual batch.

        Caller passes the actual wall-clock time and count of requests. The
        estimator recomputes R = Σduration / Σrequests across all batches.
        Returns the new avg_request_duration.
        """
        if requests_sent <= 0 or actual_duration_seconds <= 0:
            return self.avg_request_duration
        self.calibration_history.append((requests_sent, actual_duration_seconds))
        total_requests = sum(r for r, _ in self.calibration_history)
        total_duration = sum(d for _, d in self.calibration_history)
        self.avg_request_duration = total_duration / total_requests
        return self.avg_request_duration


def _humanize(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.0f}s"
    if seconds < 3600:
        return f"{seconds / 60:.1f}m"
    if seconds < 86400:
        return f"{seconds / 3600:.1f}h"
    return f"{seconds / 86400:.1f}d"


def estimate_for_plan(plan, estimator: Estimator | None = None,
                       auth_profile_count: int = 0) -> Estimate:
    """Convenience: estimate from a TestPlan.

    Counts PLANNED entries as the tests that will actually run. UNPLANNED
    and NOT_APPLICABLE are excluded.
    """
    estimator = estimator or Estimator()
    planned = plan.planned
    op_count = len({e.operation_id for e in planned})
    if op_count == 0:
        return Estimate(0.0, 0.0, 0, "high")
    tests_per_op = len(planned) / op_count
    return estimator.estimate(op_count, tests_per_op, auth_profile_count)

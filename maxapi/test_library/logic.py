"""Assertion logic for MAXAPI (Phase 1).

An AssertionLogic declares HOW the test verdict is derived from its
assertion results. This addresses the M8 heuristic gap:

- `all_must_pass`        — every assertion passes → PASSED; any fail → POTENTIAL
                            (used for tests where a single missing control is
                            a finding, e.g. AUTH-TOKEN-001 with 1 assertion)
- `any_failure_flags`    — each assertion failure is independently a finding
                            (used for MISCONF-HEADERS-001 where each missing
                            header is its own finding)
- `any_pass_means_secure`— at least one assertion must pass → PASSED
                            (used for "must have at least one of..." tests)
- `cross_compare`        — verdict from comparing against another identity's
                            response (for BOLA/BFLA — Phase 4)

The default is `all_must_pass` (matches M8's current behavior for most tests).
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from pydantic import BaseModel, Field



class LogicMode(str, Enum):
    ALL_MUST_PASS = "all_must_pass"  # nosec B105 — enum label, not a password
    ANY_FAILURE_FLAGS = "any_failure_flags"
    ANY_PASS_MEANS_SECURE = "any_pass_means_secure"  # nosec B105 — enum label
    CROSS_COMPARE = "cross_compare"


class AssertionLogic(BaseModel):
    """How the verdict is derived from assertion results."""
    mode: LogicMode = LogicMode.ALL_MUST_PASS
    cross_compare_ref: str | None = None  # e.g. "{OTHER_IDENTITY}"
    notes: str | None = None

    model_config = {"extra": "forbid"}


@dataclass
class LogicDecision:
    """The verdict derived from a list of assertion outcomes."""
    outcome: TestOutcome
    reason: str


def evaluate_logic(
    *,
    logic: AssertionLogic,
    passed_count: int,
    failed_count: int,
    total: int,
    has_response: bool,
    has_server_error: bool,
    cross_compare_result: bool | None = None,
) -> LogicDecision:
    """Derive a TestOutcome from the assertion counts + context.

    Mirrors M8's verify_exchange semantics for `all_must_pass` and adds
    the `any_failure_flags` behavior for header-style tests.

    Lazy import of TestOutcome to avoid circular import with schemas.py
    (which imports AssertionLogic from this module).
    """
    from maxapi.test_library.schemas import TestOutcome

    if not has_response:
        return LogicDecision(
            outcome=TestOutcome.ERROR,
            reason="no response captured (network failure from executor)",
        )
    if has_server_error:
        return LogicDecision(
            outcome=TestOutcome.INCONCLUSIVE,
            reason="server error 5xx — probe cannot verify",
        )
    if total == 0:
        return LogicDecision(
            outcome=TestOutcome.INCONCLUSIVE,
            reason="no verification assertions defined",
        )

    mode = logic.mode

    if mode == LogicMode.ALL_MUST_PASS:
        if failed_count == 0:
            return LogicDecision(
                outcome=TestOutcome.PASSED,
                reason=f"all {total} assertion(s) passed",
            )
        if passed_count == 0:
            return LogicDecision(
                outcome=TestOutcome.INCONCLUSIVE,
                reason=f"all {total} assertion(s) failed — probe likely misconfigured",
            )
        return LogicDecision(
            outcome=TestOutcome.POTENTIAL,
            reason=f"{failed_count} of {total} assertion(s) failed",
        )

    if mode == LogicMode.ANY_FAILURE_FLAGS:
        # Each failing assertion is independently a finding. Even one
        # failure → POTENTIAL. All pass → PASSED. All fail → POTENTIAL
        # (not INCONCLUSIVE — for header tests, all-missing really IS
        # the vulnerability).
        if failed_count == 0:
            return LogicDecision(
                outcome=TestOutcome.PASSED,
                reason=f"all {total} assertion(s) passed",
            )
        return LogicDecision(
            outcome=TestOutcome.POTENTIAL,
            reason=f"{failed_count} of {total} assertion(s) failed (any failure flags)",
        )

    if mode == LogicMode.ANY_PASS_MEANS_SECURE:
        if passed_count > 0:
            return LogicDecision(
                outcome=TestOutcome.PASSED,
                reason=f"at least one assertion passed ({passed_count}/{total})",
            )
        return LogicDecision(
            outcome=TestOutcome.POTENTIAL,
            reason=f"no assertion passed ({total} failed)",
        )

    if mode == LogicMode.CROSS_COMPARE:
        # Phase 4: real cross-identity comparison. A baseline response
        # from another identity must have been captured and compared;
        # without one, this is INCONCLUSIVE (never PASS).
        if cross_compare_result is None:
            return LogicDecision(
                outcome=TestOutcome.INCONCLUSIVE,
                reason="cross-compare: no baseline captured — cannot verify",
            )
        if cross_compare_result:
            return LogicDecision(
                outcome=TestOutcome.PASSED,
                reason=f"cross-compare: baseline comparison passed ({total} assertion(s))",
            )
        return LogicDecision(
            outcome=TestOutcome.POTENTIAL,
            reason=f"cross-compare: divergence from baseline ({failed_count}/{total} failed)",
        )

    return LogicDecision(
        outcome=TestOutcome.INCONCLUSIVE,
        reason=f"unknown logic mode {mode}",
    )

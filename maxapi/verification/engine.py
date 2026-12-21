"""Verification engine for MAXAPI (M8).

Runs a test case's verification_assertions against a captured HTTP response
and produces a TestOutcome.

The outcome mapping (from M1 §17):
- PASSED         — all assertions passed → secure behaviour confirmed
- POTENTIAL      — at least one assertion failed, at least one passed
                    → the assertion model suggests a problem, but not enough
                    to CONFIRM. Human review (M8C/M11) decides.
- INCONCLUSIVE   — response body missing/unparseable, or all assertions
                    failed in a way that suggests the request itself didn't
                    work as intended (e.g. 500 server error on a test for
                    missing auth)
- ERROR          — the exchange had no response (network failure from M7)
- NOT_APPLICABLE — the test was not applicable (from M6 planner)

CRITICAL: automated code NEVER produces CONFIRMED. Per manager's M1 §17:
"Do not automatically confirm vulnerabilities based on HTTP status codes
alone... Require defined verification assertions and evidence."
CONFIRMED is set by M11's human-review flow. M8's job ends at POTENTIAL.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from maxapi.executor.http_client import CapturedExchange
from maxapi.test_library.schemas import (
    TestCaseDefinition,
    TestOutcome,
    VerificationAssertion,
)
from maxapi.verification.assertions import AssertionResult, run_assertion


@dataclass
class VerificationResult:
    outcome: TestOutcome
    assertion_results: list[AssertionResult] = field(default_factory=list)
    reason: str = ""
    severity_if_triggered: str | None = None


# 5xx on a probe almost always means the request was malformed (missing
# params, bad auth, etc.) — not that the test "passed". Treat as INCONCLUSIVE.
_SERVER_ERROR_THRESHOLD = 500


def _extract_baseline_value(body: str, path: str):
    """Extract a dotted JSON path from a baseline response body."""
    import json
    try:
        data = json.loads(body) if body else {}
    except Exception:
        return (False, None)
    cur = data
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list):
            try:
                cur = cur[int(part)]
            except Exception:
                return (False, None)
        else:
            return (False, None)
    return (True, cur)




def verify_sequence(
    exchanges: list[CapturedExchange],
    test_definition: TestCaseDefinition,
) -> VerificationResult:
    """Phase 6 — verify a multi-request sequence.

    A sequence (e.g. idempotency: fresh request then replay) is verified
    against the LAST exchange — the replay. The earlier exchanges are the
    "setup" requests whose effect the last exchange checks.

    This is a deliberate simplification for Phase 6: which exchange gets
    verified is not configurable per-assertion yet. If the sequence is
    empty, returns ERROR; if it has one exchange, behaves exactly like
    verify_exchange().
    """
    if not exchanges:
        return VerificationResult(
            outcome=TestOutcome.ERROR,
            reason="empty request sequence — nothing to verify",
        )
    last = exchanges[-1]
    result = verify_exchange(last, test_definition)
    if len(exchanges) > 1:
        result.reason = f"[sequence of {len(exchanges)}, verified last] {result.reason}"
    return result


def verify_exchange(
    exchange: CapturedExchange,
    test_definition: TestCaseDefinition,
) -> VerificationResult:
    """Run all verification_assertions for `test_definition` against `exchange`.

    Returns VerificationResult with a TestOutcome.
    """
    # No response at all -> the request failed (M7 already captured error)
    # Phase 2: BLOCKED — the executor marked a placeholder as unresolved
    # (from apply_mutations in maxapi.test_library.mutations). The request
    # never hit the wire. Report as BLOCKED, not ERROR.
    if exchange.error and exchange.error.startswith("blocked:"):
        return VerificationResult(
            outcome=TestOutcome.BLOCKED,
            reason=exchange.error,
        )

    if exchange.response is None:
        return VerificationResult(
            outcome=TestOutcome.ERROR,
            reason=f"no response: {exchange.error or 'unknown error'}",
        )

    # Server errors on the probe -> can't conclude
    if exchange.response.status_code >= _SERVER_ERROR_THRESHOLD:
        return VerificationResult(
            outcome=TestOutcome.INCONCLUSIVE,
            reason=f"server error {exchange.response.status_code} — probe cannot verify",
        )

    assertions: list[VerificationAssertion] = test_definition.verification_assertions
    if not assertions:
        return VerificationResult(
            outcome=TestOutcome.INCONCLUSIVE,
            reason="no verification assertions defined for this test case",
        )

    # Phase 4: resolve the baseline response for cross-identity comparison.
    # `exchange.baseline` is an identity-keyed map ({"user_a": CapturedResponse}).
    # `logic.cross_compare_ref` names which identity's baseline to use.
    logic = test_definition.assertion_logic
    baseline_map = exchange.baseline or {}
    baseline_ref = getattr(logic, "cross_compare_ref", None)
    baseline_resp = baseline_map.get(baseline_ref) if baseline_ref else None

    results: list[AssertionResult] = []
    for a in assertions:
        params = dict(a.params or {})
        # Inject baseline_value for cross-identity assertions when a
        # baseline response was resolved. If not resolved, params stays
        # without baseline_value -> runner fails closed.
        if a.kind.startswith("cross_identity_") and baseline_resp is not None:
            path = params.get("path", "")
            found, bval = _extract_baseline_value(baseline_resp.body_excerpt or "", path)
            if found:
                params["baseline_value"] = bval
        r = run_assertion(a.kind, exchange.response, params)
        results.append(r)

    passed_count = sum(1 for r in results if r.passed)
    failed_count = len(results) - passed_count

    # Phase 2: use evaluate_logic from Phase 1 — honors the per-test logic mode
    # (all_must_pass / any_failure_flags / any_pass_means_secure / cross_compare)
    from maxapi.test_library.logic import evaluate_logic
    cross_compare_result = (
        (failed_count == 0 and len(results) > 0)
        if baseline_resp is not None else None
    )
    decision = evaluate_logic(
        logic=logic,
        passed_count=passed_count,
        failed_count=failed_count,
        total=len(results),
        has_response=True,
        has_server_error=False,
        cross_compare_result=cross_compare_result,
    )

    failed_details = [r.detail for r in results if not r.passed]
    reason = decision.reason
    if failed_details and decision.outcome == TestOutcome.POTENTIAL:
        reason = "; ".join(failed_details)

    return VerificationResult(
        outcome=decision.outcome,
        assertion_results=results,
        reason=reason,
        severity_if_triggered=None,
    )


def severity_for_outcome(outcome: TestOutcome,
                         test_definition: TestCaseDefinition) -> str:
    """Determine a default severity for a finding based on the outcome + test.

    - POTENTIAL from a test with `manual_review_required=True` -> LOW (needs human)
    - POTENTIAL from a test with `manual_review_required=False` -> MEDIUM
    - Anything else -> INFO

    Severity is NEVER invented from thin air — it's derived from the test's
    own classification. M11's human review can raise or lower it.
    """
    if outcome != TestOutcome.POTENTIAL:
        return "INFO"
    if test_definition.manual_review_required:
        return "LOW"
    return "MEDIUM"

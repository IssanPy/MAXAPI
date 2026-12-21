"""Findings creation for MAXAPI (M8).

Creates Finding rows from POTENTIAL test outcomes. The rules:

1. Only POTENTIAL creates a finding. PASSED/INCONCLUSIVE/ERROR/NOT_APPLICABLE
   do not.
2. Finding.lifecycle is ALWAYS "potential" — NEVER "confirmed".
   Human review (M11) is what promotes a finding to confirmed.
3. Finding.status mirrors lifecycle in M8 ("potential"). M11 will refine.
4. Severity comes from `severity_for_outcome()` in M8B — never invented.
5. evidence_ids links the finding to M7's evidence (sha256 hashes).

The manager's M1 §17 rule:
    "A test execution and a vulnerability finding are separate entities."
So the finding references the execution_id but is not the same row.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from maxapi.storage.models import Finding, TestExecution
from maxapi.test_library.schemas import TestCaseDefinition, TestOutcome
from maxapi.verification.engine import (
    VerificationResult,
    severity_for_outcome,
)


def maybe_create_finding(
    session: Session,
    test_execution: TestExecution,
    test_definition: TestCaseDefinition,
    verification: VerificationResult,
    *,
    evidence_id: str | None = None,
) -> Finding | None:
    """Create a Finding if the verification outcome is POTENTIAL.

    Returns the Finding or None. Never creates a CONFIRMED finding.
    """
    if verification.outcome != TestOutcome.POTENTIAL:
        return None

    severity = severity_for_outcome(verification.outcome, test_definition)

    evidence_ids = [evidence_id] if evidence_id else []

    finding = Finding(
        assessment_id=test_execution.assessment_id,
        execution_id=test_execution.id,
        title=f"{test_definition.name} — potential issue on {test_execution.operation_id}",
        severity=severity,
        owasp_category=test_definition.owasp_category,
        lifecycle="potential",  # ALWAYS potential from automated code
        status="potential",
        description=verification.reason or test_definition.objective,
        impact="See known_limitations and expected_secure_behaviour in the test case.",
        remediation=(
            "Review the test case's verification assertions and the evidence "
            "to confirm or dismiss this finding. Manual review required per "
            "test case definition."
        ),
        evidence_ids=evidence_ids,
        disposition_reason=None,  # set by human review in M11
    )
    session.add(finding)
    session.flush()
    return finding


def update_execution_with_outcome(
    session: Session,
    test_execution: TestExecution,
    verification: VerificationResult,
) -> None:
    """Update the TestExecution.result JSON with the verification outcome.

    The TestExecution.status is set to the TestOutcome value
    (passed / potential / inconclusive / error / not_applicable).
    """
    test_execution.status = verification.outcome.value
    result = dict(test_execution.result or {})
    result["verification"] = {
        "outcome": verification.outcome.value,
        "reason": verification.reason,
        "assertion_results": [
            {"kind": r.kind, "passed": r.passed, "detail": r.detail}
            for r in verification.assertion_results
        ],
    }
    test_execution.result = result
    session.flush()

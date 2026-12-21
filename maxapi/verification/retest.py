"""Retest lifecycle for MAXAPI (M11).

The retest flow:
1. Given a Finding, look up its original TestExecution → test_id, operation_id
2. Re-run the SAME test against the SAME operation via M7's Executor
3. Run M8 verification on the new exchange
4. Create a NEW TestExecution (never modify the old one)
5. If the new outcome is POTENTIAL, create a NEW Finding (linked to the new execution)
6. Compare original vs new outcome and update the ORIGINAL finding's lifecycle:
   - POTENTIAL -> PASSED       → lifecycle="fixed"
   - POTENTIAL -> POTENTIAL    → lifecycle="recurring"
   - POTENTIAL -> INCONCLUSIVE → lifecycle unchanged (no verdict)
   - PASSED -> POTENTIAL       → new finding created (lifecycle="potential")
   - CONFIRMED -> PASSED       → lifecycle="fixed" + note appended to disposition_reason
   - CONFIRMED -> POTENTIAL    → lifecycle="recurring" + note appended

CRITICAL RULE (survives from M8):
- Automated retest code NEVER sets lifecycle="confirmed"
- Once confirmed (by human review), the finding stays confirmed until a
  retest proves it's fixed (PASSED) — the human's decision is preserved
  by appending a note to disposition_reason, never erasing it

Human-review helper: `confirm_finding(session, finding_id, reason)` sets
lifecycle="confirmed" + disposition_reason. The caller must be a human-review
UI (M12+), NOT automated code. This function exists so the human path has
a stable API — but no automated code path calls it.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from maxapi.core.exceptions import MaxApiError
from maxapi.evidence.store import EvidenceStore
from maxapi.executor.engine import (
    EngineConfig,
    Executor,
    _build_request_for_test,
    _exchange_to_dict,
)
from maxapi.executor.http_client import CapturedExchange, HttpClient
from maxapi.executor.scope_guard import ScopeConfig
from maxapi.intelligence.planner import Priority
from maxapi.storage.models import (
    AuthProfile,
    Finding,
    Operation,
    TestExecution,
)
from maxapi.test_library.registry import Registry
from maxapi.verification.engine import VerificationResult, verify_exchange
from maxapi.verification.findings import (
    maybe_create_finding,
    update_execution_with_outcome,
)


class RetestError(MaxApiError):
    code = "RETEST_ERROR"


def _append_note(existing: str | None, note: str) -> str:
    """Append a note to a disposition_reason without erasing history."""
    if not existing:
        return note
    return f"{existing}\n{note}"


def _outcome_for_reason(outcome_value: str) -> str:
    return outcome_value.lower()


def confirm_finding(
    session: Session,
    finding_id: str,
    *,
    reason: str,
) -> Finding:
    """HUMAN-REVIEW PATH ONLY: promote a finding to lifecycle='confirmed'.

    This is the only function in the codebase that sets lifecycle='confirmed'.
    Per the manager's M1 §17, automated code must NEVER confirm findings.
    Callers must be M12+/M14 UI code that explicitly represents a human
    decision.

    If the finding is already confirmed, appends `reason` to disposition_reason
    (does not overwrite).
    """
    finding = session.get(Finding, finding_id)
    if finding is None:
        raise RetestError(f"finding {finding_id} does not exist")
    if not reason or not reason.strip():
        raise RetestError("reason is required for human confirmation")

    if finding.lifecycle == "confirmed":
        finding.disposition_reason = _append_note(
            finding.disposition_reason,
            f"[{datetime.now(timezone.utc).isoformat(timespec='seconds')}] "
            f"re-confirmed: {reason}",
        )
    else:
        finding.lifecycle = "confirmed"
        finding.status = "confirmed"
        finding.disposition_reason = _append_note(
            finding.disposition_reason,
            f"[{datetime.now(timezone.utc).isoformat(timespec='seconds')}] "
            f"confirmed by human review: {reason}",
        )
    session.flush()
    return finding


async def retest_finding(
    session: Session,
    finding_id: str,
    *,
    scope: ScopeConfig,
    registry: Registry,
    operations_by_id: dict[str, Operation],
    auth_profiles_by_ref: dict[str, AuthProfile],
    evidence_store: EvidenceStore | None = None,
) -> dict:
    """Retest a finding — re-run the same test on the same operation.

    Returns a dict:
        {
          "finding_id": str,
          "original_outcome": str,
          "new_outcome": str,
          "new_execution_id": str,
          "new_finding_id": str | None,
          "lifecycle_change": str | None,   # old -> new, e.g. "potential -> fixed"
          "note": str,
        }

    Creates a NEW TestExecution and (if applicable) a NEW Finding. Does not
    modify the original execution or erase the original finding's evidence.
    """
    finding = session.get(Finding, finding_id)
    if finding is None:
        raise RetestError(f"finding {finding_id} does not exist")
    if finding.execution_id is None:
        raise RetestError(
            f"finding {finding_id} has no execution_id — cannot determine original test"
        )

    original_exec = session.get(TestExecution, finding.execution_id)
    if original_exec is None:
        raise RetestError(
            f"original execution {finding.execution_id} not found"
        )

    operation = operations_by_id.get(original_exec.operation_id)
    if operation is None:
        raise RetestError(
            f"operation {original_exec.operation_id} not found in provided map"
        )

    # Build the request using the same logic as M7
    auth_profile = None
    if original_exec.auth_profile_ref:
        auth_profile = auth_profiles_by_ref.get(original_exec.auth_profile_ref)
    method, url, headers, body = _build_request_for_test(
        operation, original_exec.test_id, auth_profile,
    )

    # Scope guard
    from maxapi.executor.scope_guard import ScopeGuard, ScopeViolation
    guard = ScopeGuard(scope)
    try:
        guard.check(method, url)
    except ScopeViolation as exc:
        raise RetestError(f"retest blocked by scope guard: {exc}") from exc

    # Execute via M7's HttpClient
    client = HttpClient()
    exchange = await client.execute(
        method=method, url=url, headers=headers, body=body,
        operation_id=operation.id, test_id=original_exec.test_id,
        auth_profile_ref=auth_profile.profile_ref if auth_profile else None,
    )

    # Evidence
    store = evidence_store or EvidenceStore()
    ev_dict = _exchange_to_dict(exchange)
    evidence_id, _ = store.save(finding.assessment_id, ev_dict)

    # Create the NEW TestExecution (never modify the original)
    new_exec = TestExecution(
        assessment_id=finding.assessment_id,
        operation_id=operation.id,
        environment_id=original_exec.environment_id,
        test_id=original_exec.test_id,
        test_version=original_exec.test_version,
        status="completed",
        auth_profile_ref=original_exec.auth_profile_ref,
        business_role=original_exec.business_role,
        started_at=datetime.now(timezone.utc),
        finished_at=datetime.now(timezone.utc),
        result={"evidence_id": evidence_id, "is_retest": True},
    )
    session.add(new_exec)
    session.flush()

    # Verify with M8 engine
    test_def = registry.get(original_exec.test_id)
    if test_def is None:
        raise RetestError(f"test definition {original_exec.test_id} not in registry")

    vr = verify_exchange(exchange, test_def.definition)
    update_execution_with_outcome(session, new_exec, vr)

    # Create new finding if POTENTIAL
    new_finding = maybe_create_finding(
        session, new_exec, test_def.definition, vr, evidence_id=evidence_id,
    )

    # Compare and update original finding
    original_outcome = original_exec.status  # "potential" / "passed" / etc
    new_outcome = vr.outcome.value
    lifecycle_change: str | None = None
    note = ""

    if original_outcome == "potential" and new_outcome == "passed":
        if finding.lifecycle == "confirmed":
            # Preserve the human decision, mark fixed
            finding.lifecycle = "fixed"
            note = (
                f"Retest on {datetime.now(timezone.utc).isoformat(timespec='seconds')} "
                f"returned PASSED — marked fixed (original human confirmation preserved)."
            )
            finding.disposition_reason = _append_note(finding.disposition_reason, note)
        else:
            finding.lifecycle = "fixed"
            note = (
                f"Retest returned PASSED — marked fixed."
            )
            finding.disposition_reason = _append_note(finding.disposition_reason, note)
        lifecycle_change = "potential -> fixed"

    elif original_outcome == "potential" and new_outcome == "potential":
        if finding.lifecycle == "confirmed":
            finding.lifecycle = "recurring"
            note = "Retest returned POTENTIAL again — still recurring."
            finding.disposition_reason = _append_note(finding.disposition_reason, note)
        else:
            finding.lifecycle = "recurring"
            note = "Retest returned POTENTIAL again — recurring."
            finding.disposition_reason = _append_note(finding.disposition_reason, note)
        lifecycle_change = "potential -> recurring"

    elif original_outcome in ("inconclusive", "error", "skipped", "blocked"):
        note = f"Original outcome was {original_outcome!r}; retest outcome {new_outcome!r}."
        # No lifecycle change — original wasn't a strong verdict

    else:
        note = f"Original outcome {original_outcome!r}, retest outcome {new_outcome!r}."

    session.flush()

    return {
        "finding_id": finding.id,
        "original_outcome": original_outcome,
        "new_outcome": new_outcome,
        "new_execution_id": new_exec.id,
        "new_finding_id": new_finding.id if new_finding else None,
        "lifecycle_change": lifecycle_change,
        "note": note,
    }


def dismiss_finding(
    session: Session,
    finding_id: str,
    *,
    reason: str,
) -> Finding:
    """HUMAN-REVIEW PATH ONLY: mark a POTENTIAL finding as a false positive.

    Sets lifecycle='false_positive', status='false_positive'. Requires a
    non-empty reason (appended to disposition_reason, never overwritten).

    Refuses to dismiss a CONFIRMED finding — a confirmed finding cannot be
    flipped silently; there is no re-open function yet (out of Phase 11
    scope), so a confirmed finding stays confirmed.
    """
    finding = session.get(Finding, finding_id)
    if finding is None:
        raise RetestError(f"finding {finding_id} does not exist")
    if not reason or not reason.strip():
        raise RetestError("reason is required for human dismissal")
    if finding.lifecycle == "confirmed":
        raise RetestError(
            f"finding {finding_id} is CONFIRMED — cannot dismiss a confirmed "
            f"finding; it must be re-opened explicitly"
        )

    if finding.lifecycle == "false_positive":
        finding.disposition_reason = _append_note(
            finding.disposition_reason,
            f"[{datetime.now(timezone.utc).isoformat(timespec='seconds')}] "
            f"re-dismissed: {reason}",
        )
    else:
        finding.lifecycle = "false_positive"
        finding.status = "false_positive"
        finding.disposition_reason = _append_note(
            finding.disposition_reason,
            f"[{datetime.now(timezone.utc).isoformat(timespec='seconds')}] "
            f"dismissed as false positive by human review: {reason}",
        )
    session.flush()
    return finding

"""Assessment lifecycle states + guarded transitions (M16, directive §4).

The directive's lifecycle: DISCOVER -> IMPORT -> NORMALIZE -> INVENTORY ->
CLASSIFY -> MAP IDENTITIES -> PLAN -> AUTHORIZE -> EXECUTE -> VERIFY ->
RECORD -> REPORT -> RETEST.

The model stores `Assessment.status` (free-text String(32)); this module is
the single guard that validates transitions. The DB itself has no CHECK
constraint on status (adding one needs a destructive migration — forbidden).
"""
from __future__ import annotations

from maxapi.core.exceptions import MaxApiError


class LifecycleError(MaxApiError):
    code = "LIFECYCLE_ERROR"


# Canonical states (in lifecycle order). Additive — nothing renames the
# existing default "created".
ASSESSMENT_STATES: tuple[str, ...] = (
    "created",      # row exists, nothing imported
    "importing",    # parser running, ledger being written
    "imported",     # inventory persisted
    "planned",      # TestPlan built
    "executing",    # executor running (scope declared)
    "executed",     # execution finished
    "reported",     # report generated
    "failed",       # any stage failed (reachable from anywhere)
)

# Allowed forward transitions + recovery to "failed".
ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "created":    {"importing", "failed"},
    "importing":  {"imported", "failed"},
    "imported":   {"planned", "importing", "failed"},   # re-import allowed
    "planned":    {"executing", "imported", "failed"},  # re-plan allowed
    "executing":  {"executed", "failed"},
    "executed":   {"reported", "executing", "failed"},  # re-execute allowed
    "reported":   {"executing", "failed"},   # re-execute or fail; "retested" lands in M20
    "failed":     {"importing", "imported", "planned", "executing"},  # recover
    "retested":   {"reported", "failed"},
}


def can_transition(current: str, new: str) -> bool:
    if current == new:
        return True
    return new in ALLOWED_TRANSITIONS.get(current, set())


def set_assessment_status(session, assessment_id: str, new_status: str):
    """Validate + set Assessment.status; returns the Assessment row.

    Raises LifecycleError on an illegal transition or unknown status.
    No-op (but still returns the row) if the assessment is already in
    `new_status`.
    """
    from maxapi.storage.models import Assessment

    if new_status not in ASSESSMENT_STATES and new_status != "retested":
        raise LifecycleError(
            f"unknown assessment status {new_status!r}; "
            f"allowed: {sorted(ASSESSMENT_STATES)}",
        )
    a = session.get(Assessment, assessment_id)
    if a is None:
        raise LifecycleError(f"assessment {assessment_id!r} does not exist")
    current = a.status or "created"
    if current == new_status:
        return a
    if not can_transition(current, new_status):
        raise LifecycleError(
            f"illegal assessment transition {current!r} -> {new_status!r}; "
            f"from {current!r} you can go to {sorted(ALLOWED_TRANSITIONS.get(current, set()))}",
        )
    a.status = new_status
    session.flush()
    return a

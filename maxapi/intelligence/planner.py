"""Deterministic test planner for MAXAPI.

Given an assessment's operations, role matrix, and scan profile, produce
a TestPlan — the canonical list of (operation × test) pairs with their
applicability status.

Statuses (per M1 review):
- PLANNED        — operation × test will be executed in M7
- NOT_APPLICABLE — test structurally doesn't apply to this operation
- UNPLANNED      — test would apply but a precondition is missing
                    (e.g. no role matrix); the tester must fix config

Planner NEVER marks a test PLANNED without passing M5's applicability
rule with applicable=True. It also NEVER includes NOT_IMPLEMENTED OWASP
categories (those are manual-plan only, per M5's registry).

Priority ordering:
- HIGH   — API2 (auth) and API5 (function auth)
- MEDIUM — API1 (BOLA — needs ownership map)
- LOW    — API8 (misconfig — passive)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from maxapi.intelligence.profiles import ScanProfile, included_tests_for_profile
from maxapi.test_library.applicability import (
    ApplicabilityResult,
    OperationContext,
    is_applicable,
)
from maxapi.test_library.registry import Registry


class PlanStatus(str, Enum):
    PLANNED = "planned"
    NOT_APPLICABLE = "not_applicable"
    UNPLANNED = "unplanned"


class Priority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


# Priority by OWASP category. Unknown categories default to LOW.
_CATEGORY_PRIORITY: dict[str, Priority] = {
    "API2:2023": Priority.HIGH,
    "API5:2023": Priority.HIGH,
    "API1:2023": Priority.MEDIUM,
    "API8:2023": Priority.LOW,
}


@dataclass
class PlannedTest:
    """One entry in a TestPlan."""
    operation_id: str
    test_id: str
    status: PlanStatus
    reason: str
    priority: Priority
    owasp_category: str
    test_version: str
    max_requests: int = 1  # Phase 6: honored by the executor

    def is_runnable(self) -> bool:
        return self.status == PlanStatus.PLANNED


@dataclass
class TestPlan:
    # Tell pytest not to try collecting this as a test class
    __test__ = False

    assessment_id: str
    profile: ScanProfile
    entries: list[PlannedTest] = field(default_factory=list)

    @property
    def planned(self) -> list[PlannedTest]:
        return [e for e in self.entries if e.status == PlanStatus.PLANNED]

    @property
    def unplanned(self) -> list[PlannedTest]:
        return [e for e in self.entries if e.status == PlanStatus.UNPLANNED]

    @property
    def not_applicable(self) -> list[PlannedTest]:
        return [e for e in self.entries if e.status == PlanStatus.NOT_APPLICABLE]

    @property
    def operation_count(self) -> int:
        return len({e.operation_id for e in self.entries})


def _priority_for_category(category: str) -> Priority:
    return _CATEGORY_PRIORITY.get(category, Priority.LOW)


def _plan_for_operation(
    operation_id: str,
    ctx: OperationContext,
    registry: Registry,
    allowed_test_ids: set[str],
    include_custom: bool,
    approval: bool = False,
    auth_profile_count: int | None = None,
) -> list[PlannedTest]:
    """Return a list of PlannedTest entries for one operation.

    Iterates over the registry's loaded test cases, filtered by the profile's
    allowed_test_ids. For L4, include_custom=True means all registry tests
    are considered (regardless of profile set).
    """
    out: list[PlannedTest] = []
    for case in registry.list_all():
        test_id = case.test_id
        # Profile filter
        if not include_custom and test_id not in allowed_test_ids:
            continue

        result: ApplicabilityResult = is_applicable(test_id, ctx)

        if result.applicable is True:
            status = PlanStatus.PLANNED
            reason = result.reason
        elif result.applicable is False:
            status = PlanStatus.NOT_APPLICABLE
            reason = result.reason
        else:
            # None -> precondition missing
            status = PlanStatus.UNPLANNED
            reason = result.reason

        # Phase 6 — enforce execution_limitations so declared limits are real.
        # Only applies when the entry would otherwise be PLANNED; a NOT_APPLICABLE
        # or already-UNPLANNED entry keeps its original reason.
        limits = case.definition.execution_limitations or {}
        max_requests = int(limits.get("max_requests_per_operation", 1) or 1)
        if status == PlanStatus.PLANNED:
            if limits.get("requires_approval") and not approval:
                status = PlanStatus.UNPLANNED
                reason = "requires approval — not approved for this run"
            elif auth_profile_count is not None:
                # Gate only when the caller supplied a count. None means
                # "caller did not say" -> backward-compatible (no gate).
                need_profiles = int(limits.get("requires_auth_profiles", 0) or 0)
                if need_profiles > auth_profile_count:
                    status = PlanStatus.UNPLANNED
                    reason = (
                        f"requires {need_profiles} auth profile(s), "
                        f"have {auth_profile_count}"
                    )

        out.append(PlannedTest(
            operation_id=operation_id,
            test_id=test_id,
            status=status,
            reason=reason,
            priority=_priority_for_category(case.owasp_category),
            owasp_category=case.owasp_category,
            test_version=case.version,
            max_requests=max_requests,
        ))
    return out


def _context_from_operation(op, *, has_role_matrix: bool,
                            has_ownership_map: bool) -> OperationContext:
    """Build an OperationContext from a storage Operation row."""
    # The Operation.parameters column carries {"query": {...}, "path": [...]}
    params = op.parameters or {}
    path_params = list(params.get("path", []))
    return OperationContext(
        method=op.method,
        path=op.normalized_path,
        host=op.host,
        path_params=path_params,
        query_params=dict(params.get("query", {})),
        auth=op.auth_requirements or {},
        has_role_matrix=has_role_matrix,
        has_ownership_map=has_ownership_map,
    )


def build_plan(
    assessment_id: str,
    profile: ScanProfile,
    operations: list,
    registry: Registry,
    *,
    has_role_matrix: bool = False,
    has_ownership_map: bool = False,
    approval: bool = False,
    auth_profile_count: int | None = None,
) -> TestPlan:
    """Build a deterministic TestPlan for the given assessment.

    Arguments:
    - operations: list of Operation ORM rows (from storage)
    - registry: built from test_library.loader
    - has_role_matrix, has_ownership_map: precondition flags from M4
      (planner uses these to decide PLANNED vs UNPLANNED)
    """
    plan = TestPlan(assessment_id=assessment_id, profile=profile)

    allowed = included_tests_for_profile(profile)
    include_custom = profile == ScanProfile.L4

    for op in operations:
        ctx = _context_from_operation(
            op,
            has_role_matrix=has_role_matrix,
            has_ownership_map=has_ownership_map,
        )
        entries = _plan_for_operation(
            op.id, ctx, registry, allowed, include_custom,
            approval=approval, auth_profile_count=auth_profile_count,
        )
        plan.entries.extend(entries)

    # Sort deterministically: operation_id, then priority (HIGH first), then test_id
    _priority_order = {Priority.HIGH: 0, Priority.MEDIUM: 1, Priority.LOW: 2}
    plan.entries.sort(key=lambda e: (
        e.operation_id,
        _priority_order[e.priority],
        e.test_id,
    ))
    return plan


def planner_preconditions(session, assessment_id: str) -> dict:
    """Read the real DB for the planner's precondition flags (M18).

    - has_role_matrix  = build_role_matrix(session, aid) returned a non-empty dict
    - auth_profile_count = count of AuthProfile rows for the assessment
    - has_ownership_map = False (no ownership table exists in the DB;
                          the Phase 4 fixture was test-only — honest False)

    Returns a kwargs dict ready for build_plan(..., **preconditions).
    """
    from maxapi.auth.roles import build_role_matrix
    from maxapi.storage.models import AuthProfile

    n_profiles = session.query(AuthProfile).filter(
        AuthProfile.assessment_id == assessment_id
    ).count()
    try:
        matrix = build_role_matrix(session, assessment_id) or {}
    except Exception:
        matrix = {}
    # ownership map: stored as JSON in Assessment.config["ownership_map"]
    # e.g. {"pet-1": "user_a", "pet-2": "user_b"} — no schema migration needed
    from maxapi.storage.models import Assessment as _A
    _a = session.get(_A, assessment_id)
    _omap = (_a.config or {}).get("ownership_map") if _a else None
    return {
        "has_role_matrix": bool(matrix),
        "auth_profile_count": n_profiles,
        "has_ownership_map": bool(_omap),
    }

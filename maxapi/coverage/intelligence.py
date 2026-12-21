"""Coverage intelligence for MAXAPI (Phase 9).

Gap analysis, score, and recommendations on top of the Phase 0 coverage
counts (inventory / plan / execution / role / env / per-op).

Honesty rule: coverage is NOT vulnerability coverage. A 100% endpoint
coverage score does not mean the API is secure. The score here measures
"how much of what the planner could test was actually executed", with an
honest denominator that excludes NOT_APPLICABLE entries and surfaces
everything UNPLANNED with its reason.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from maxapi.coverage.matrix import (
    OperationDetail,
    compute_operation_details,
)
from maxapi.intelligence.planner import PlanStatus, TestPlan
from maxapi.test_library.registry import OWASP_CATEGORIES

# Map the raw UNPLANNED reason strings (from applicability.py + planner.py)
# to stable, human-readable keys for the rollup.
_REASON_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("missing_ownership_map", re.compile(r"precondition missing: ownership map", re.I)),
    ("missing_role_matrix", re.compile(r"precondition missing: role matrix", re.I)),
    ("requires_approval", re.compile(r"requires approval", re.I)),
    ("insufficient_auth_profiles", re.compile(r"requires \d+ auth profile", re.I)),
    ("no_applicability_rule", re.compile(r"no applicability rule registered", re.I)),
]


def normalize_unplanned_reason(reason: str) -> str:
    """Map a raw UNPLANNED reason string to a stable key (or 'other')."""
    for key, pat in _REASON_PATTERNS:
        if pat.search(reason or ""):
            return key
    return "other"


@dataclass
class CoverageGaps:
    assessment_id: str
    operations_with_zero_planned: list[OperationDetail] = field(default_factory=list)
    operations_with_zero_executed: list[OperationDetail] = field(default_factory=list)
    unplanned_reasons: dict[str, int] = field(default_factory=dict)
    other_reasons: dict[str, int] = field(default_factory=dict)
    uncovered_owasp_categories: list[str] = field(default_factory=list)
    manual_only_categories: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "assessment_id": self.assessment_id,
            "operations_with_zero_planned": len(self.operations_with_zero_planned),
            "operations_with_zero_executed": len(self.operations_with_zero_executed),
            "unplanned_reasons": dict(self.unplanned_reasons),
            "other_reasons": dict(self.other_reasons),
            "uncovered_owasp_categories": list(self.uncovered_owasp_categories),
            "manual_only_categories": list(self.manual_only_categories),
        }


def compute_coverage_gaps(
    session: Session,
    assessment_id: str,
    plan: TestPlan | None = None,
) -> CoverageGaps:
    """Compute coverage gaps for one assessment.

    - Operations with zero planned tests / zero executed tests come from
      the per-op detail (works without a plan).
    - The unplanned-reason rollup and OWASP-category gaps need `plan`
      (they walk plan.entries). With plan=None those are empty.
    """
    gaps = CoverageGaps(assessment_id=assessment_id)

    # Plan-based rollup first (works without a session).
    if plan is not None:
        reasons: dict[str, int] = {}
        others: dict[str, int] = {}
        planned_categories: set[str] = set()
        for e in plan.entries:
            if e.status == PlanStatus.UNPLANNED:
                key = normalize_unplanned_reason(e.reason)
                if key == "other":
                    others[e.reason or "unknown"] = others.get(e.reason or "unknown", 0) + 1
                else:
                    reasons[key] = reasons.get(key, 0) + 1
            elif e.status == PlanStatus.PLANNED:
                planned_categories.add(e.owasp_category)
        gaps.unplanned_reasons = reasons
        gaps.other_reasons = others

        # All 10 OWASP categories — those with zero planned tests are uncovered.
        all_cats = set(OWASP_CATEGORIES.keys())
        gaps.uncovered_owasp_categories = sorted(all_cats - planned_categories)

    # Per-operation gaps (need a session — plan=None or a fake session skips).
    if session is not None:
        details = compute_operation_details(session, assessment_id)
        gaps.operations_with_zero_planned = [d for d in details if d.planned == 0]
        gaps.operations_with_zero_executed = [
            d for d in details if d.planned > 0 and d.executed == 0
        ]

    gaps.manual_only_categories = sorted(
        cat for cat, (_name, impl) in OWASP_CATEGORIES.items() if not impl
    )
    return gaps

@dataclass
class CoverageScore:
    """A single coverage number with an honest denominator (Phase 9).

    - `applicable` = planned + unplanned (NOT_APPLICABLE excluded — not testable)
    - `score` = executed / applicable, capped below 1.0 when anything is
      unplanned (you cannot score higher than the fraction you planned)
    - `capped` = True when unplanned > 0 (the score is capped)
    """
    assessment_id: str
    score: float = 0.0
    applicable: int = 0
    planned: int = 0
    unplanned: int = 0
    executed: int = 0
    not_applicable: int = 0
    capped: bool = False
    unplanned_by_reason: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "assessment_id": self.assessment_id,
            "score": self.score,
            "applicable": self.applicable,
            "planned": self.planned,
            "unplanned": self.unplanned,
            "executed": self.executed,
            "not_applicable": self.not_applicable,
            "capped": self.capped,
            "unplanned_by_reason": dict(self.unplanned_by_reason),
        }


def compute_coverage_score(
    session: Session,
    assessment_id: str,
    plan: TestPlan,
) -> CoverageScore:
    """Compute a coverage score with an honest denominator.

    score = executed / (planned + unplanned), NOT_APPLICABLE excluded.
    Capped at planned/applicable when unplanned > 0 (you cannot claim
    coverage of applicable tests you never planned).
    """
    from maxapi.coverage.matrix import (
        compute_execution_coverage,
        compute_plan_coverage,
    )

    pc = compute_plan_coverage(plan)
    ec = compute_execution_coverage(session, assessment_id)

    applicable = pc.planned + pc.unplanned
    score = CoverageScore(
        assessment_id=assessment_id,
        applicable=applicable,
        planned=pc.planned,
        unplanned=pc.unplanned,
        executed=ec.executed,
        not_applicable=pc.not_applicable,
        capped=pc.unplanned > 0,
    )

    if applicable == 0:
        score.score = 0.0
        return score

    raw = ec.executed / applicable
    if pc.unplanned > 0:
        raw = min(raw, pc.planned / applicable)
    score.score = round(raw, 4)

    # attach the unplanned-reason rollup (plan-based, no session needed)
    gaps = compute_coverage_gaps(session=None, assessment_id=assessment_id, plan=plan)
    score.unplanned_by_reason = dict(gaps.unplanned_reasons)
    return score

@dataclass
class Recommendation:
    """One concrete action to raise coverage (Phase 9)."""
    action: str
    reason_key: str
    unblocks_count: int = 0
    severity: str = "medium"  # "high" | "medium" | "low"

    def to_dict(self) -> dict:
        return {
            "action": self.action,
            "reason_key": self.reason_key,
            "unblocks_count": self.unblocks_count,
            "severity": self.severity,
        }


_REASON_ACTIONS: dict[str, tuple[str, str]] = {
    "missing_ownership_map": (
        "Provide an ownership map (two identities + owned object IDs)",
        "high",
    ),
    "missing_role_matrix": (
        "Build a role matrix (admin/manager/user/anon deny expectations)",
        "high",
    ),
    "requires_approval": (
        "Grant approval for the requires_approval tests",
        "medium",
    ),
    "insufficient_auth_profiles": (
        "Configure the required number of auth profiles",
        "medium",
    ),
    "no_applicability_rule": (
        "Add an applicability predicate for the test",
        "low",
    ),
}


def recommend_coverage_improvements(gaps: CoverageGaps) -> list[Recommendation]:
    """Turn a CoverageGaps into a sorted list of concrete recommendations.

    Sorted by unblocks_count desc (biggest win first), then severity
    (high > medium > low), then reason_key (stable).
    """
    recs: list[Recommendation] = []

    for key, count in (gaps.unplanned_reasons or {}).items():
        action, severity = _REASON_ACTIONS.get(
            key, ("Review the unplanned reason manually", "low")
        )
        recs.append(Recommendation(
            action=action, reason_key=key, unblocks_count=count, severity=severity,
        ))

    for raw_reason, count in (gaps.other_reasons or {}).items():
        recs.append(Recommendation(
            action=f"Review the unplanned reason manually: {raw_reason}",
            reason_key="other",
            unblocks_count=count,
            severity="low",
        ))

    for cat in gaps.uncovered_owasp_categories or []:
        recs.append(Recommendation(
            action=f"No applicable test planned for {cat} — the applicability predicate returned False for every operation in this assessment",
            reason_key="uncovered_category",
            unblocks_count=1,
            severity="high",
        ))

    for cat in gaps.manual_only_categories or []:
        recs.append(Recommendation(
            action=f"No automated test exists for {cat} — manual review recommended",
            reason_key="manual_only_category",
            unblocks_count=0,
            severity="medium",
        ))

    _sev = {"high": 0, "medium": 1, "low": 2}
    recs.sort(key=lambda r: (-r.unblocks_count, _sev.get(r.severity, 9), r.reason_key))
    return recs

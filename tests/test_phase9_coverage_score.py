"""Phase 9 — coverage score with honest denominator."""
from __future__ import annotations

import pytest

from maxapi.coverage.intelligence import (
    CoverageScore,
    compute_coverage_score,
)
from maxapi.intelligence.planner import PlannedTest, PlanStatus, Priority, TestPlan
from maxapi.intelligence.profiles import ScanProfile


def _entry(test_id, status, reason="", category="API1:2023"):
    return PlannedTest(
        operation_id="op1", test_id=test_id, status=status, reason=reason,
        priority=Priority.MEDIUM, owasp_category=category, test_version="1.0.0",
    )


def _plan(entries):
    p = TestPlan(assessment_id="a", profile=ScanProfile.L2)
    p.entries = entries
    return p


class _ExecSession:
    """Fake session for compute_execution_coverage — returns TestExecution-shaped
    objects via .scalars().all() (the aggregator now dedupes by latest (op,test))."""
    def __init__(self, executed: int):
        self._executed = executed

    def execute(self, *a, **k):
        class _TE:
            # distinct (op,test) per row so dedupe keeps all N
            def __init__(self, i):
                self.operation_id = f"op{i}"; self.test_id = f"T{i}"
                self.status = "passed"; self.started_at = None; self.id = f"e{i}"
        class _R:
            def __init__(self, n):
                self._n = n
            def scalars(self_inner):
                return self_inner
            def all(self_inner):
                return [_TE(i) for i in range(self_inner._n)]
        return _R(self._executed)


def test_score_zero_when_nothing_applicable():
    plan = _plan([_entry("X-001", PlanStatus.NOT_APPLICABLE, "nope")])
    s = compute_coverage_score(_ExecSession(0), "a", plan)
    assert s.applicable == 0
    assert s.score == 0.0
    assert s.capped is False


def test_score_full_when_all_planned_and_executed():
    plan = _plan([
        _entry("A-001", PlanStatus.PLANNED, "ok"),
        _entry("B-001", PlanStatus.PLANNED, "ok"),
    ])
    s = compute_coverage_score(_ExecSession(2), "a", plan)
    assert s.applicable == 2
    assert s.score == 1.0
    assert s.capped is False


def test_score_capped_below_one_when_anything_unplanned():
    # 2 planned, 1 unplanned, 2 executed -> raw 2/3, cap 2/3 -> 0.6667 (not 1.0)
    plan = _plan([
        _entry("A-001", PlanStatus.PLANNED, "ok"),
        _entry("B-001", PlanStatus.PLANNED, "ok"),
        _entry("C-001", PlanStatus.UNPLANNED, "precondition missing: ownership map (two identities + owned object IDs)"),
    ])
    s = compute_coverage_score(_ExecSession(2), "a", plan)
    assert s.applicable == 3
    assert s.capped is True
    assert s.score == round(2 / 3, 4)
    assert s.score < 1.0


def test_score_excludes_not_applicable_from_denominator():
    # 1 planned + 3 not_applicable, 1 executed -> applicable 1, score 1.0
    plan = _plan([
        _entry("A-001", PlanStatus.PLANNED, "ok"),
        _entry("B-001", PlanStatus.NOT_APPLICABLE, "no"),
        _entry("C-001", PlanStatus.NOT_APPLICABLE, "no"),
        _entry("D-001", PlanStatus.NOT_APPLICABLE, "no"),
    ])
    s = compute_coverage_score(_ExecSession(1), "a", plan)
    assert s.applicable == 1
    assert s.not_applicable == 3
    assert s.score == 1.0


def test_score_partial_execution_no_unplanned():
    # 2 planned, 1 executed, 0 unplanned -> score 0.5, capped False
    plan = _plan([
        _entry("A-001", PlanStatus.PLANNED, "ok"),
        _entry("B-001", PlanStatus.PLANNED, "ok"),
    ])
    s = compute_coverage_score(_ExecSession(1), "a", plan)
    assert s.score == 0.5
    assert s.capped is False


def test_score_carries_unplanned_reason_rollup():
    plan = _plan([
        _entry("AUTHZ-BOLA-001", PlanStatus.UNPLANNED,
               "precondition missing: ownership map (two identities + owned object IDs)"),
        _entry("AUTHZ-BFLA-001", PlanStatus.UNPLANNED,
               "precondition missing: role matrix (M4 build_role_matrix output)"),
    ])
    s = compute_coverage_score(_ExecSession(0), "a", plan)
    assert s.unplanned_by_reason["missing_ownership_map"] == 1
    assert s.unplanned_by_reason["missing_role_matrix"] == 1


def test_score_to_dict_shape():
    s = CoverageScore(assessment_id="a", score=0.5, applicable=2)
    d = s.to_dict()
    assert d["assessment_id"] == "a"
    assert d["score"] == 0.5
    assert set(d.keys()) == {
        "assessment_id", "score", "applicable", "planned", "unplanned",
        "executed", "not_applicable", "capped", "unplanned_by_reason",
    }

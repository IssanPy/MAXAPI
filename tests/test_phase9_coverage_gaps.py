"""Phase 9 — coverage gap analysis + unplanned-reason rollup."""
from __future__ import annotations

from pathlib import Path

import pytest

from maxapi.coverage.intelligence import (
    CoverageGaps,
    compute_coverage_gaps,
    normalize_unplanned_reason,
)
from maxapi.intelligence.planner import PlannedTest, PlanStatus, Priority, TestPlan
from maxapi.intelligence.profiles import ScanProfile


def test_normalize_ownership_map():
    assert normalize_unplanned_reason(
        "precondition missing: ownership map (two identities + owned object IDs)"
    ) == "missing_ownership_map"


def test_normalize_role_matrix():
    assert normalize_unplanned_reason(
        "precondition missing: role matrix (M4 build_role_matrix output)"
    ) == "missing_role_matrix"


def test_normalize_requires_approval():
    assert normalize_unplanned_reason(
        "requires approval — not approved for this run"
    ) == "requires_approval"


def test_normalize_auth_profiles_with_number():
    assert normalize_unplanned_reason("requires 2 auth profile(s), have 0") == "insufficient_auth_profiles"
    assert normalize_unplanned_reason("requires 1 auth profile(s), have 0") == "insufficient_auth_profiles"


def test_normalize_no_rule():
    assert normalize_unplanned_reason("no applicability rule registered for X-001") == "no_applicability_rule"


def test_normalize_unknown_is_other():
    assert normalize_unplanned_reason("something completely different") == "other"


def test_normalize_empty_is_other():
    assert normalize_unplanned_reason("") == "other"


def _plan_with(entries):
    p = TestPlan(assessment_id="a", profile=ScanProfile.L2)
    p.entries = entries
    return p


def _entry(test_id, status, reason, category="API1:2023"):
    return PlannedTest(
        operation_id="op1", test_id=test_id, status=status, reason=reason,
        priority=Priority.MEDIUM, owasp_category=category, test_version="1.0.0",
    )


def test_gaps_rollup_counts_unplanned_reasons():
    plan = _plan_with([
        _entry("AUTHZ-BOLA-001", PlanStatus.UNPLANNED, "precondition missing: ownership map (two identities + owned object IDs)"),
        _entry("BOPLA-001", PlanStatus.UNPLANNED, "precondition missing: ownership map (two identities + owned object IDs)"),
        _entry("AUTHZ-BFLA-001", PlanStatus.UNPLANNED, "precondition missing: role matrix (M4 build_role_matrix output)"),
        _entry("FLOW-001", PlanStatus.UNPLANNED, "requires approval — not approved for this run"),
    ])
    gaps = compute_coverage_gaps(session=None, assessment_id="a", plan=plan)
    assert gaps.unplanned_reasons["missing_ownership_map"] == 2
    assert gaps.unplanned_reasons["missing_role_matrix"] == 1
    assert gaps.unplanned_reasons["requires_approval"] == 1


def test_gaps_uncovered_owasp_categories():
    plan = _plan_with([
        _entry("AUTHZ-BOLA-001", PlanStatus.PLANNED, "ok", category="API1:2023"),
        _entry("MISCONF-HEADERS-001", PlanStatus.PLANNED, "ok", category="API8:2023"),
    ])
    gaps = compute_coverage_gaps(session=None, assessment_id="a", plan=plan)
    # 10 categories total, only API1 + API8 planned -> 8 uncovered
    assert len(gaps.uncovered_owasp_categories) == 8
    assert "API1:2023" not in gaps.uncovered_owasp_categories
    assert "API8:2023" not in gaps.uncovered_owasp_categories


def test_gaps_to_dict_shape():
    gaps = CoverageGaps(assessment_id="a")
    d = gaps.to_dict()
    assert set(d.keys()) == {
        "assessment_id", "operations_with_zero_planned",
        "operations_with_zero_executed", "unplanned_reasons",
        "other_reasons", "uncovered_owasp_categories", "manual_only_categories",
    }


def test_gaps_without_plan_or_session_has_empty_rollup():
    """plan=None and session=None -> empty reason rollup, no DB touched."""
    gaps = compute_coverage_gaps(session=None, assessment_id="a", plan=None)
    assert gaps.unplanned_reasons == {}
    assert gaps.uncovered_owasp_categories == []
    assert gaps.operations_with_zero_planned == []
    assert gaps.operations_with_zero_executed == []

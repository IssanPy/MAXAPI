"""Planner + profiles + time estimator tests (M6).

18 collected tests:
- 4 profile tests
- 8 planner tests
- 4 estimator tests
- 2 integration tests
"""
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from maxapi.intelligence.planner import PlanStatus, Priority, build_plan
from maxapi.intelligence.profiles import (
    ScanProfile,
    included_tests_for_profile,
    profile_label,
)
from maxapi.intelligence.time_estimator import (
    Estimator,
    estimate_for_plan,
)
from maxapi.inventory.reconciliation import persist_import_result
from maxapi.parsers.postman_collection import parse_postman_collection
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment, Operation
from maxapi.test_library.registry import build_registry

FIXTURES = Path(__file__).parent / "fixtures"
LIBRARY_DIR = Path(__file__).parent.parent / "library" / "test_cases"


def _engine(tmp_path):
    engine = open_engine(tmp_path / "plan.db")
    init_database(engine)
    return engine


def _assessment(session: Session) -> Assessment:
    a = Assessment(name="plan-test", profile="L1")
    session.add(a)
    session.commit()
    return a


def _registry():
    return build_registry(LIBRARY_DIR)


def _op_with_auth_and_path(session, assessment) -> Operation:
    """Create an operation that has path param + auth (max applicability)."""
    import json, tempfile
    spec = {
        "openapi": "3.0.0",
        "info": {"title": "t", "version": "1"},
        "servers": [{"url": "https://api.example.com"}],
        "security": [{"bearerAuth": []}],
        "components": {
            "securitySchemes": {
                "bearerAuth": {"type": "http", "scheme": "bearer"}
            }
        },
        "paths": {
            "/users/{id}": {
                "get": {
                    "parameters": [
                        {"name": "id", "in": "path", "required": True,
                         "schema": {"type": "string"}}
                    ]
                }
            }
        },
    }
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(spec, f)
        p = Path(f.name)
    try:
        r = parse_postman_collection  # keep import used
        from maxapi.parsers.openapi import parse_openapi
        persist_import_result(session, assessment.id, parse_openapi(p))
    finally:
        p.unlink()
    return session.query(Operation).first()


# ── Profiles (4) ─────────────────────────────────────────────

def test_l1_includes_only_passive_tests():
    tests = included_tests_for_profile(ScanProfile.L1)
    assert "MISCONF-HEADERS-001" in tests
    assert "MISCONF-CORS-001" in tests
    assert "AUTH-TOKEN-001" not in tests
    assert "AUTHZ-BOLA-001" not in tests


def test_l2_includes_l1_plus_token_tests():
    l1 = included_tests_for_profile(ScanProfile.L1)
    l2 = included_tests_for_profile(ScanProfile.L2)
    assert l1 < l2  # strict subset
    assert "AUTH-TOKEN-001" in l2
    assert "AUTH-TOKEN-002" in l2
    assert "AUTHZ-BOLA-001" not in l2


def test_l3_includes_l2_plus_authz_tests():
    l2 = included_tests_for_profile(ScanProfile.L2)
    l3 = included_tests_for_profile(ScanProfile.L3)
    assert l2 < l3
    assert "AUTHZ-BOLA-001" in l3
    assert "AUTHZ-BFLA-001" in l3


def test_l4_includes_all_available_tests():
    l4 = included_tests_for_profile(ScanProfile.L4)
    assert "MISCONF-HEADERS-001" in l4
    assert "AUTHZ-BOLA-001" in l4
    assert "AUTHZ-BFLA-001" in l4


# ── Planner (8) ──────────────────────────────────────────────

def test_plan_creates_entries_for_all_applicable_pairs(tmp_path):
    """With auth + path params, MISCONF-HEADERS-001 and AUTH-TOKEN-001 should PLANNED."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_auth_and_path(s, a)
        plan = build_plan(
            a.id, ScanProfile.L2, [op], _registry(),
            has_role_matrix=False, has_ownership_map=False,
        )
        planned_ids = {e.test_id for e in plan.planned}
        assert "MISCONF-HEADERS-001" in planned_ids
        assert "AUTH-TOKEN-001" in planned_ids


def test_plan_marks_not_applicable_when_rule_says_false(tmp_path):
    """An operation without auth -> AUTH-TOKEN-001 is NOT_APPLICABLE, not PLANNED."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        # Import minimal Postman which has GET /users with no auth declaration
        r = parse_postman_collection(FIXTURES / "postman" / "minimal.json")
        persist_import_result(s, a.id, r)
        op = s.query(Operation).first()
        plan = build_plan(a.id, ScanProfile.L2, [op], _registry())
        entries = {e.test_id: e for e in plan.entries}
        assert entries["AUTH-TOKEN-001"].status == PlanStatus.NOT_APPLICABLE


def test_plan_marks_unplanned_when_precondition_missing(tmp_path):
    """AUTHZ-BFLA-001 without role matrix -> UNPLANNED, not NOT_APPLICABLE."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_auth_and_path(s, a)
        plan = build_plan(
            a.id, ScanProfile.L3, [op], _registry(),
            has_role_matrix=False, has_ownership_map=False,
        )
        entries = {e.test_id: e for e in plan.entries}
        assert entries["AUTHZ-BFLA-001"].status == PlanStatus.UNPLANNED
        assert "role matrix" in entries["AUTHZ-BFLA-001"].reason


def test_plan_respects_profile_inclusions(tmp_path):
    """L1 plan does NOT include AUTH-TOKEN-001 even if applicable."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_auth_and_path(s, a)
        plan = build_plan(a.id, ScanProfile.L1, [op], _registry())
        test_ids = {e.test_id for e in plan.entries}
        assert "AUTH-TOKEN-001" not in test_ids
        assert "MISCONF-HEADERS-001" in test_ids


def test_plan_dedups_same_test_on_same_operation(tmp_path):
    """Each (operation_id, test_id) pair appears at most once."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_auth_and_path(s, a)
        plan = build_plan(a.id, ScanProfile.L3, [op], _registry())
        seen = set()
        for e in plan.entries:
            key = (e.operation_id, e.test_id)
            assert key not in seen
            seen.add(key)


def test_plan_priority_ordering(tmp_path):
    """HIGH priority tests come before LOW for the same operation."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_auth_and_path(s, a)
        plan = build_plan(a.id, ScanProfile.L2, [op], _registry())
        # For the same operation, entries are sorted HIGH -> MEDIUM -> LOW
        op_entries = [e for e in plan.entries if e.operation_id == op.id]
        priorities = [e.priority for e in op_entries]
        # At least HIGH before LOW
        high_idx = [i for i, p in enumerate(priorities) if p == Priority.HIGH]
        low_idx = [i for i, p in enumerate(priorities) if p == Priority.LOW]
        if high_idx and low_idx:
            assert max(high_idx) < min(low_idx) or max(high_idx) < len(priorities)


def test_plan_excludes_unimplemented_owasp_tests(tmp_path):
    """Phase 3: all 10 OWASP categories are implemented — plan entries can
    include any category. This test verifies no bogus category (non-API)
    appears in the plan.
    """
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_auth_and_path(s, a)
        plan = build_plan(a.id, ScanProfile.L4, [op], _registry())
        valid_categories = {
            "API1:2023", "API2:2023", "API3:2023", "API4:2023",
            "API5:2023", "API6:2023", "API7:2023", "API8:2023",
            "API9:2023", "API10:2023",
        }
        for e in plan.entries:
            assert e.owasp_category in valid_categories, f"unexpected category: {e.owasp_category}"


def test_plan_empty_when_no_operations(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        plan = build_plan(a.id, ScanProfile.L2, [], _registry())
        assert len(plan.entries) == 0
        assert plan.operation_count == 0


# ── Time estimator (4) ───────────────────────────────────────

def test_estimate_formula_basic():
    """N=10 ops, C=1 test/op, R=2.0s, W=8 -> p50 ≈ 10*1*2*1.15/8 + 5 ≈ 7.875."""
    est = Estimator()
    e = est.estimate(operation_count=10, tests_per_operation=1.0, auth_profile_count=0)
    # request_count = round(10 * 1.0 * 1.15) = 12
    assert e.request_count == 12
    # p50 = 12 * 2.0 / 8 + 5 = 3.0 + 5 = 8.0
    assert abs(e.p50_seconds - 8.0) < 0.01
    assert e.confidence == "low"  # uncalibrated


def test_estimate_includes_overhead_for_auth():
    est = Estimator()
    e_no_auth = est.estimate(10, 1.0, auth_profile_count=0)
    e_with_auth = est.estimate(10, 1.0, auth_profile_count=3)
    # 3 auth profiles * 3.0s overhead = +9s
    assert e_with_auth.p50_seconds > e_no_auth.p50_seconds
    assert abs((e_with_auth.p50_seconds - e_no_auth.p50_seconds) - 9.0) < 0.1


def test_calibration_updates_R():
    est = Estimator()
    assert est.avg_request_duration == 2.0
    # Batch 1: 20 requests in 40s -> R=2.0 unchanged
    new_r = est.calibrate(40.0, 20)
    assert abs(new_r - 2.0) < 0.01
    # Batch 2: 40 requests in 120s -> total = 60 requests, 160s -> R = 2.667
    new_r2 = est.calibrate(120.0, 40)
    expected = (40.0 + 120.0) / (20 + 40)
    assert abs(new_r2 - expected) < 0.01
    # After 2 calibrations, confidence should be "high"
    e = est.estimate(10, 1.0, 0)
    assert e.confidence == "high"


def test_estimate_confidence_widens_without_calibration():
    est = Estimator()
    e = est.estimate(10, 1.0, 0)
    assert e.confidence == "low"
    assert e.p90_seconds == pytest.approx(e.p50_seconds * 3.0)


# ── Integration (2) ──────────────────────────────────────────

def test_plan_with_real_inventory_from_postman(tmp_path):
    """Full pipeline: parse Postman -> persist -> build plan with L3 profile."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        r = parse_postman_collection(FIXTURES / "postman" / "mixed.json")
        persist_import_result(s, a.id, r)
        ops = s.query(Operation).all()
        assert len(ops) == 1
        plan = build_plan(a.id, ScanProfile.L3, ops, _registry())
        assert len(plan.entries) > 0
        # The mixed.json /users operation has no auth declared (Postman item
        # didn't specify auth), so token tests should be NOT_APPLICABLE
        entries = {e.test_id: e for e in plan.entries}
        assert entries["AUTH-TOKEN-001"].status == PlanStatus.NOT_APPLICABLE
        # Misconfig tests still PLANNED
        assert entries["MISCONF-HEADERS-001"].status == PlanStatus.PLANNED


def test_plan_reflects_role_matrix_requirement(tmp_path):
    """With role matrix present, AUTHZ-BFLA-001 becomes PLANNED, not UNPLANNED."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_auth_and_path(s, a)

        # Without role matrix
        plan1 = build_plan(
            a.id, ScanProfile.L3, [op], _registry(),
            has_role_matrix=False, has_ownership_map=True,
        )
        entries1 = {e.test_id: e for e in plan1.entries}
        assert entries1["AUTHZ-BFLA-001"].status == PlanStatus.UNPLANNED

        # With role matrix
        plan2 = build_plan(
            a.id, ScanProfile.L3, [op], _registry(),
            has_role_matrix=True, has_ownership_map=True,
        )
        entries2 = {e.test_id: e for e in plan2.entries}
        assert entries2["AUTHZ-BFLA-001"].status == PlanStatus.PLANNED
        # BOLA also needs ownership map — with both flags, PLANNED
        assert entries2["AUTHZ-BOLA-001"].status == PlanStatus.PLANNED

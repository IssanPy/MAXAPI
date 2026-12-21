"""Coverage center tests (M9).

15 collected tests:
- 4 inventory coverage
- 4 test-plan coverage
- 3 execution coverage
- 2 role + environment coverage
- 2 per-operation detail
"""
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from maxapi.coverage.ledger import (
    compute_inventory_coverage,
    disposition_counts,
)
from maxapi.coverage.matrix import (
    compute_environment_coverage,
    compute_execution_coverage,
    compute_operation_details,
    compute_plan_coverage,
    compute_role_coverage,
)
from maxapi.intelligence.planner import (
    PlannedTest,
    PlanStatus,
    Priority,
    TestPlan,
)
from maxapi.intelligence.profiles import ScanProfile
from maxapi.inventory.reconciliation import persist_import_result
from maxapi.parsers.postman_collection import parse_postman_collection
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import (
    Assessment,
    Environment,
    Operation,
    SourceRecord,
    TestExecution,
)

FIXTURES = Path(__file__).parent / "fixtures"


def _engine(tmp_path):
    e = open_engine(tmp_path / "m9.db")
    init_database(e)
    return e


def _assessment(session: Session) -> Assessment:
    a = Assessment(name="m9", profile="L2")
    session.add(a)
    session.commit()
    return a


def _op(session: Session, assessment: Assessment,
        method: str = "GET", path: str = "/users") -> Operation:
    op = Operation(
        assessment_id=assessment.id,
        method=method,
        normalized_path=path,
        host="api.example.com",
        auth_requirements={},
        parameters={},
        object_references=[],
        sensitive_properties=[],
        metadata_={},
    )
    session.add(op)
    session.flush()
    return op


def _te(session: Session, assessment: Assessment, op: Operation,
        test_id: str = "TEST-1", status: str = "passed",
        business_role: str | None = None,
        environment_id: str | None = None) -> TestExecution:
    te = TestExecution(
        assessment_id=assessment.id,
        operation_id=op.id,
        environment_id=environment_id,
        test_id=test_id,
        test_version="1.0.0",
        status=status,
        business_role=business_role,
        result={},
    )
    session.add(te)
    session.flush()
    return te


# ── 4 inventory coverage ────────────────────────────────────

def test_inventory_coverage_empty_assessment(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        cov = compute_inventory_coverage(s, a.id)
        assert cov.total_source_items == 0
        assert cov.fully_reconciled is False  # nothing to reconcile
        assert cov.reconciliation_percent == 100.0


def test_inventory_coverage_aggregates_dispositions(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        # Import mixed.json → 1 normalized, 1 duplicate, 1 excluded, 2 invalid, 1 unsupported
        r = parse_postman_collection(FIXTURES / "postman" / "mixed.json")
        persist_import_result(s, a.id, r)
        cov = compute_inventory_coverage(s, a.id)
        assert cov.total_source_items == 6
        assert cov.normalized == 1
        assert cov.duplicate == 1
        assert cov.excluded == 1
        assert cov.invalid == 2
        assert cov.unsupported == 1
        assert cov.fully_reconciled is True
        assert cov.reconciliation_percent == 100.0


def test_inventory_coverage_per_file(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        r1 = parse_postman_collection(FIXTURES / "postman" / "mixed.json")
        r2 = parse_postman_collection(FIXTURES / "postman" / "minimal.json")
        persist_import_result(s, a.id, r1)
        persist_import_result(s, a.id, r2)
        cov = compute_inventory_coverage(s, a.id)
        assert len(cov.per_file) == 2


def test_disposition_counts_matches_rollup(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        r = parse_postman_collection(FIXTURES / "postman" / "mixed.json")
        persist_import_result(s, a.id, r)
        cov = compute_inventory_coverage(s, a.id)
        counts = disposition_counts(s, a.id)
        assert counts["normalized"] == cov.normalized
        assert counts["duplicate"] == cov.duplicate
        assert counts["invalid"] == cov.invalid


# ── 4 test-plan coverage ────────────────────────────────────

def _plan_entry(op_id: str, test_id: str, status: PlanStatus) -> PlannedTest:
    return PlannedTest(
        operation_id=op_id, test_id=test_id,
        status=status, reason="test",
        priority=Priority.LOW, owasp_category="API8:2023",
        test_version="1.0.0",
    )


def test_plan_coverage_counts(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op(s, a)
        plan = TestPlan(
            assessment_id=a.id, profile=ScanProfile.L2,
            entries=[
                _plan_entry(op.id, "T1", PlanStatus.PLANNED),
                _plan_entry(op.id, "T2", PlanStatus.PLANNED),
                _plan_entry(op.id, "T3", PlanStatus.UNPLANNED),
                _plan_entry(op.id, "T4", PlanStatus.NOT_APPLICABLE),
            ],
        )
        cov = compute_plan_coverage(plan)
        assert cov.planned == 2
        assert cov.unplanned == 1
        assert cov.not_applicable == 1
        assert cov.total == 4
        assert cov.planned_rate == 0.5


def test_plan_coverage_empty_plan(tmp_path):
    plan = TestPlan(assessment_id="a1", profile=ScanProfile.L1, entries=[])
    cov = compute_plan_coverage(plan)
    assert cov.total == 0
    assert cov.planned_rate == 0.0


def test_plan_coverage_never_counts_not_applicable_as_planned(tmp_path):
    plan = TestPlan(
        assessment_id="a1", profile=ScanProfile.L2,
        entries=[_plan_entry("op-1", "T1", PlanStatus.NOT_APPLICABLE)],
    )
    cov = compute_plan_coverage(plan)
    assert cov.planned == 0
    assert cov.not_applicable == 1


def test_plan_coverage_unplanned_not_counted_as_planned(tmp_path):
    plan = TestPlan(
        assessment_id="a1", profile=ScanProfile.L2,
        entries=[_plan_entry("op-1", "T1", PlanStatus.UNPLANNED)],
    )
    cov = compute_plan_coverage(plan)
    assert cov.planned == 0
    assert cov.unplanned == 1


# ── 3 execution coverage ────────────────────────────────────

def test_execution_coverage_aggregates_statuses(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op(s, a)
        _te(s, a, op, "T1", "passed")
        _te(s, a, op, "T2", "potential")
        _te(s, a, op, "T3", "inconclusive")
        _te(s, a, op, "T4", "blocked")
        _te(s, a, op, "T5", "error")
        _te(s, a, op, "T6", "skipped")
        s.commit()
        cov = compute_execution_coverage(s, a.id)
        assert cov.passed == 1
        assert cov.potential == 1
        assert cov.inconclusive == 1
        assert cov.blocked == 1
        assert cov.error == 1
        assert cov.skipped == 1
        assert cov.executed == 3  # passed + potential + inconclusive


def test_execution_coverage_never_counts_skipped_as_executed(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op(s, a)
        _te(s, a, op, "T1", "skipped")
        _te(s, a, op, "T2", "blocked")
        _te(s, a, op, "T3", "error")
        s.commit()
        cov = compute_execution_coverage(s, a.id)
        assert cov.executed == 0


def test_execution_coverage_empty(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        cov = compute_execution_coverage(s, a.id)
        assert cov.total == 0
        assert cov.executed == 0
        assert cov.executed_rate == 0.0


# ── 2 role + environment coverage ────────────────────────────

def test_role_coverage_breaks_down_by_business_role(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op(s, a)
        _te(s, a, op, "T1", "passed", business_role="Customer")
        _te(s, a, op, "T2", "potential", business_role="Customer")
        _te(s, a, op, "T3", "passed", business_role="Admin")
        _te(s, a, op, "T4", "blocked", business_role="Admin")
        s.commit()
        roles = compute_role_coverage(s, a.id)
        assert len(roles) == 2
        by_name = {r.business_role: r for r in roles}
        assert by_name["Customer"].executed == 2
        assert by_name["Customer"].passed == 1
        assert by_name["Customer"].potential == 1
        assert by_name["Admin"].executed == 1
        assert by_name["Admin"].passed == 1


def test_environment_coverage_per_environment(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        env1 = Environment(assessment_id=a.id, name="UAT",
                           base_url="https://uat.example.com")
        env2 = Environment(assessment_id=a.id, name="PROD",
                           base_url="https://api.example.com")
        s.add_all([env1, env2])
        s.flush()
        op = _op(s, a)
        _te(s, a, op, "T1", "passed", environment_id=env1.id)
        _te(s, a, op, "T2", "potential", environment_id=env1.id)
        _te(s, a, op, "T3", "passed", environment_id=env2.id)
        s.commit()
        cov = compute_environment_coverage(s, a.id)
        assert len(cov) == 2
        by_id = {c.environment_id: c for c in cov}
        assert by_id[env1.id].executed == 2
        assert by_id[env1.id].potential == 1
        assert by_id[env2.id].executed == 1


# ── 2 per-operation detail ──────────────────────────────────

def test_operation_detail_reflects_test_states(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op(s, a)
        _te(s, a, op, "T1", "passed")
        _te(s, a, op, "T2", "potential")
        _te(s, a, op, "T3", "inconclusive")
        _te(s, a, op, "T4", "blocked")
        _te(s, a, op, "T5", "error")
        s.commit()
        details = compute_operation_details(s, a.id)
        assert len(details) == 1
        d = details[0]
        assert d.operation_id == op.id
        assert d.executed == 3  # passed + potential + inconclusive
        assert d.passed == 1
        assert d.potential == 1
        assert d.inconclusive == 1
        assert d.blocked == 1
        assert d.error == 1


def test_operation_detail_includes_zero_execution_ops(tmp_path):
    """Operations with no test executions appear with all-zero counts."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op1 = _op(s, a, "GET", "/users")
        op2 = _op(s, a, "POST", "/users")
        _te(s, a, op1, "T1", "passed")
        s.commit()
        details = compute_operation_details(s, a.id)
        assert len(details) == 2
        by_id = {d.operation_id: d for d in details}
        assert by_id[op1.id].executed == 1
        assert by_id[op2.id].executed == 0
        assert by_id[op2.id].passed == 0

def test_execution_coverage_dedupes_reruns(tmp_path):
    """Phase 2 — re-runs do not double-count: latest (op, test) only."""
    from maxapi.storage.database import open_engine
    from maxapi.storage.migrations import init_database
    from maxapi.storage.models import Assessment, TestExecution, Operation
    from maxapi.coverage.matrix import compute_execution_coverage
    from datetime import datetime, timezone, timedelta
    e = open_engine(tmp_path / "cov.db"); init_database(e)
    with Session(e) as s:
        a = Assessment(name="c", profile="L2"); s.add(a); s.flush()
        op = Operation(assessment_id=a.id, method="GET", normalized_path="/x")
        s.add(op); s.flush()
        t0 = datetime.now(timezone.utc)
        # two rows for the SAME (op, test) — older potential, newer passed
        s.add(TestExecution(assessment_id=a.id, operation_id=op.id, test_id="T-1",
                            status="potential", test_version="1", started_at=t0,
                            finished_at=t0))
        s.add(TestExecution(assessment_id=a.id, operation_id=op.id, test_id="T-1",
                            status="passed", test_version="1",
                            started_at=t0 + timedelta(seconds=5),
                            finished_at=t0 + timedelta(seconds=5)))
        s.commit()
        cov = compute_execution_coverage(s, a.id)
        assert cov.total == 1, f"dedupe by (op,test) expected 1, got {cov.total}"
        assert cov.passed == 1 and cov.potential == 0, "latest execution should win"
    e.dispose()

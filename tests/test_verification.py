"""Verification engine tests (M8).

15 collected tests:
- 5 assertion runner tests (one per kind)
- 4 engine outcome tests
- 3 findings creation tests
- 3 human-review gate tests
"""
from datetime import datetime, timezone

import pytest
from sqlalchemy.orm import Session

from maxapi.executor.http_client import (
    CapturedExchange,
    CapturedRequest,
    CapturedResponse,
)
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment, Finding, Operation, TestExecution
from maxapi.test_library.schemas import (
    SafetyClassification,
    TestCaseDefinition,
    TestOutcome,
    VerificationAssertion,
)
from maxapi.verification.assertions import run_assertion
from maxapi.verification.engine import (
    VerificationResult,
    severity_for_outcome,
    verify_exchange,
)
from maxapi.verification.findings import (
    maybe_create_finding,
    update_execution_with_outcome,
)


def _resp(status: int = 200, headers: dict | None = None, body: str = "") -> CapturedResponse:
    return CapturedResponse(
        status_code=status,
        headers=headers or {},
        body_excerpt=body,
        body_bytes=len(body),
        truncated=False,
        content_type="application/json",
        elapsed_ms=50.0,
    )


def _exchange(resp: CapturedResponse | None, error: str | None = None) -> CapturedExchange:
    req = CapturedRequest(method="GET", url="https://api.example.com/users",
                          headers={}, body=None)
    return CapturedExchange(
        request=req, response=resp, error=error,
        auth_profile_ref=None, operation_id="op-1", test_id="TEST-1",
    )


def _testdef(assertions: list[VerificationAssertion], *,
             manual_review: bool = True) -> TestCaseDefinition:
    return TestCaseDefinition(
        test_id="TEST-1",
        version="1.0.0",
        name="Test case",
        description="Test",
        owasp_category="API2:2023",
        objective="Test",
        applicability="always",
        required_roles=[],
        preconditions=[],
        expected_secure_behaviour="Secure",
        vulnerability_indicators=[],
        verification_assertions=assertions,
        evidence_requirements=[],
        safety_classification=SafetyClassification.SAFE,
        manual_review_required=manual_review,
        known_limitations=[],
        execution_limitations={},
    )


def _op(session, assessment) -> "Operation":
    """Create a parent Operation row for FK constraints on test_executions."""
    op = Operation(
        assessment_id=assessment.id,
        method="GET",
        normalized_path="/users",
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


def _engine(tmp_path):
    e = open_engine(tmp_path / "m8.db")
    init_database(e)
    return e


# ── 5 assertion runner tests ────────────────────────────────

def test_status_code_in_passes():
    r = run_assertion("status_code_in", _resp(200), {"allowed": [200, 201]})
    assert r.passed is True
    assert "200" in r.detail


def test_status_code_in_fails():
    r = run_assertion("status_code_in", _resp(500), {"allowed": [200]})
    assert r.passed is False
    assert "500" in r.detail


def test_header_present_passes_and_fails():
    r_ok = run_assertion("header_present", _resp(200, {"X-Frame-Options": "DENY"}),
                         {"headers": ["X-Frame-Options"]})
    assert r_ok.passed is True
    r_missing = run_assertion("header_present", _resp(200, {}),
                              {"headers": ["X-Frame-Options"]})
    assert r_missing.passed is False
    assert "X-Frame-Options" in r_missing.detail


def test_header_combination_not_detects_forbidden_combo():
    resp = _resp(200, {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Credentials": "true",
    })
    r = run_assertion("header_combination_not", resp, {
        "forbidden_combos": [{
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Credentials": "true",
        }]
    })
    assert r.passed is False
    assert "forbidden" in r.detail.lower()


def test_response_body_does_not_contain_detects_leak():
    resp = _resp(200, {}, body='{"user":"alice","email":"alice@example.com"}')
    r = run_assertion(
        "response_body_does_not_contain", resp,
        {"forbidden_strings": ["alice@example.com"]},
    )
    assert r.passed is False
    assert "alice@example.com" in r.detail


# ── 4 engine outcome tests ──────────────────────────────────

def test_engine_all_assertions_pass_gives_passed():
    td = _testdef([
        VerificationAssertion(kind="status_code_in", params={"allowed": [200]}),
    ])
    ex = _exchange(_resp(200))
    vr = verify_exchange(ex, td)
    assert vr.outcome == TestOutcome.PASSED


def test_engine_mixed_assertions_gives_potential():
    """One passes, one fails → POTENTIAL (not CONFIRMED)."""
    td = _testdef([
        VerificationAssertion(kind="status_code_in", params={"allowed": [200]}),
        VerificationAssertion(kind="header_present", params={"headers": ["X-Frame-Options"]}),
    ])
    ex = _exchange(_resp(200, {}))  # status ok, no X-Frame-Options
    vr = verify_exchange(ex, td)
    assert vr.outcome == TestOutcome.POTENTIAL
    assert "X-Frame-Options" in vr.reason


def test_engine_5xx_gives_inconclusive():
    td = _testdef([
        VerificationAssertion(kind="status_code_in", params={"allowed": [200]}),
    ])
    ex = _exchange(_resp(500))
    vr = verify_exchange(ex, td)
    assert vr.outcome == TestOutcome.INCONCLUSIVE


def test_engine_no_response_gives_error():
    td = _testdef([
        VerificationAssertion(kind="status_code_in", params={"allowed": [200]}),
    ])
    ex = _exchange(None, error="timeout")
    vr = verify_exchange(ex, td)
    assert vr.outcome == TestOutcome.ERROR
    assert "timeout" in vr.reason


# ── 3 findings creation tests ───────────────────────────────

def test_finding_created_for_potential(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = Assessment(name="m8", profile="L2")
        s.add(a)
        s.flush()
        op = _op(s, a)
        te = TestExecution(
            assessment_id=a.id,
            operation_id=op.id,
            test_id="TEST-1",
            test_version="1.0.0",
            status="potential",
            result={},
        )
        s.add(te)
        s.flush()
        td = _testdef([
            VerificationAssertion(kind="status_code_in", params={"allowed": [200]}),
            VerificationAssertion(kind="header_present", params={"headers": ["X-Frame-Options"]}),
        ])
        vr = VerificationResult(
            outcome=TestOutcome.POTENTIAL,
            reason="X-Frame-Options missing",
            assertion_results=[],
        )
        finding = maybe_create_finding(s, te, td, vr, evidence_id="ev-1")
        s.commit()
        assert finding is not None
        assert finding.lifecycle == "potential"
        assert finding.execution_id == te.id
        assert finding.owasp_category == "API2:2023"


def test_no_finding_created_for_passed(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = Assessment(name="m8", profile="L2")
        s.add(a)
        s.flush()
        op = _op(s, a)
        te = TestExecution(
            assessment_id=a.id, operation_id=op.id,
            test_id="TEST-1", test_version="1.0.0", status="passed", result={},
        )
        s.add(te)
        s.flush()
        td = _testdef([])
        vr = VerificationResult(outcome=TestOutcome.PASSED, reason="ok")
        finding = maybe_create_finding(s, te, td, vr, evidence_id="ev-1")
        s.commit()
        assert finding is None


def test_severity_mapped_from_manual_review_flag():
    """POTENTIAL + manual_review_required=True → LOW.
    POTENTIAL + manual_review_required=False → MEDIUM."""
    td_manual = _testdef([], manual_review=True)
    td_auto = _testdef([], manual_review=False)
    assert severity_for_outcome(TestOutcome.POTENTIAL, td_manual) == "LOW"
    assert severity_for_outcome(TestOutcome.POTENTIAL, td_auto) == "MEDIUM"
    # Any non-POTENTIAL -> INFO
    assert severity_for_outcome(TestOutcome.PASSED, td_manual) == "INFO"


# ── 3 human-review gate tests ───────────────────────────────

def test_automated_code_never_sets_confirmed_lifecycle(tmp_path):
    """The critical rule from M1 §17: automated code cannot create a CONFIRMED finding."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = Assessment(name="m8", profile="L2")
        s.add(a)
        s.flush()
        op = _op(s, a)
        te = TestExecution(
            assessment_id=a.id, operation_id=op.id,
            test_id="TEST-1", test_version="1.0.0", status="potential", result={},
        )
        s.add(te)
        s.flush()
        td = _testdef([], manual_review=True)
        vr = VerificationResult(outcome=TestOutcome.POTENTIAL, reason="some reason")
        finding = maybe_create_finding(s, te, td, vr, evidence_id="ev-1")
        s.commit()
        # The finding's lifecycle MUST be "potential" — never "confirmed"
        assert finding.lifecycle == "potential"
        assert finding.disposition_reason is None  # not set by automated code


def test_update_execution_with_outcome_sets_status_and_result(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = Assessment(name="m8", profile="L2")
        s.add(a)
        s.flush()
        op = _op(s, a)
        te = TestExecution(
            assessment_id=a.id, operation_id=op.id,
            test_id="TEST-1", test_version="1.0.0", status="completed",
            result={"evidence_id": "ev-1"},
        )
        s.add(te)
        s.flush()
        vr = VerificationResult(
            outcome=TestOutcome.POTENTIAL,
            reason="X-Frame-Options missing",
            assertion_results=[],
        )
        update_execution_with_outcome(s, te, vr)
        s.commit()
        assert te.status == "potential"
        assert te.result["verification"]["outcome"] == "potential"
        assert "X-Frame-Options" in te.result["verification"]["reason"]


def test_passed_execution_updates_status_without_finding(tmp_path):
    """PASSED updates the execution but creates no finding."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = Assessment(name="m8", profile="L2")
        s.add(a)
        s.flush()
        op = _op(s, a)
        te = TestExecution(
            assessment_id=a.id, operation_id=op.id,
            test_id="TEST-1", test_version="1.0.0", status="completed", result={},
        )
        s.add(te)
        s.flush()
        td = _testdef([])
        vr = VerificationResult(outcome=TestOutcome.PASSED, reason="all ok")
        update_execution_with_outcome(s, te, vr)
        finding = maybe_create_finding(s, te, td, vr, evidence_id="ev-1")
        s.commit()
        assert te.status == "passed"
        assert finding is None

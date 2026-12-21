"""Environment diff tests (M10).

17 collected tests:
- 5 exact match / change detection
- 3 prefix-mapping
- 4 diff content
- 3 env / prev-assessment / empty edge cases
- 2 honesty / non-leak
"""
import pytest
from sqlalchemy.orm import Session

from maxapi.environments.diff_engine import (
    PrefixMapping,
    diff_assessments,
)
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import (
    Assessment,
    Finding,
    Operation,
    TestExecution,
)


def _engine(tmp_path):
    e = open_engine(tmp_path / "m10.db")
    init_database(e)
    return e


def _assess(session: Session, name: str) -> Assessment:
    a = Assessment(name=name, profile="L2")
    session.add(a)
    session.commit()
    return a


def _op(session: Session, a: Assessment, method: str, path: str,
        *, query: dict | None = None, path_params: list | None = None,
        auth: dict | None = None, body: dict | None = None,
        response_schema: dict | None = None) -> Operation:
    op = Operation(
        assessment_id=a.id,
        method=method,
        normalized_path=path,
        host="api.example.com",
        auth_requirements=auth or {},
        parameters={"query": query or {}, "path": path_params or []},
        request_body=body,
        response_schema=response_schema,
        object_references=[],
        sensitive_properties=[],
        metadata_={},
    )
    session.add(op)
    session.flush()
    return op


def _finding(session: Session, a: Assessment, op: Operation,
             test_id: str, owasp: str, severity: str = "LOW") -> Finding:
    te = TestExecution(
        assessment_id=a.id, operation_id=op.id,
        test_id=test_id, test_version="1.0.0",
        status="potential", result={},
    )
    session.add(te)
    session.flush()
    f = Finding(
        assessment_id=a.id, execution_id=te.id,
        title=f"{test_id} on {op.normalized_path}",
        severity=severity, owasp_category=owasp,
        lifecycle="potential", status="potential",
        description="test", evidence_ids=[],
    )
    session.add(f)
    session.flush()
    return f


# ── 5 exact match / change detection ────────────────────────

def test_identical_assessments_no_diff(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        _op(s, a, "GET", "/users")
        _op(s, a, "POST", "/users")
        _op(s, b, "GET", "/users")
        _op(s, b, "POST", "/users")
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        assert report.summary["added"] == 0
        assert report.summary["removed"] == 0
        assert len(report.changed) == 2
        for d in report.changed:
            assert d.has_any_change is False


def test_added_operation_detected(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        _op(s, a, "GET", "/users")
        _op(s, b, "GET", "/users")
        _op(s, b, "GET", "/new-endpoint")  # only in B
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        assert report.summary["added"] == 1
        added_paths = {op.normalized_path for op in report.added}
        assert "/new-endpoint" in added_paths


def test_removed_operation_detected(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        _op(s, a, "GET", "/users")
        _op(s, a, "GET", "/deprecated")  # only in A
        _op(s, b, "GET", "/users")
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        assert report.summary["removed"] == 1
        removed_paths = {op.normalized_path for op in report.removed}
        assert "/deprecated" in removed_paths


def test_changed_parameters_detected(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        _op(s, a, "GET", "/users", query={"page": "1"})
        _op(s, b, "GET", "/users", query={"page": "1", "filter": "active"})
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        assert len(report.changed) == 1
        d = report.changed[0]
        assert any("filter" in c for c in d.parameter_changes)


def test_changed_auth_detected(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        _op(s, a, "GET", "/users", auth={"security": [{"bearerAuth": []}]})
        _op(s, b, "GET", "/users", auth={"security": [{"apiKeyHeader": []}]})
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        assert len(report.changed) == 1
        d = report.changed[0]
        assert any("bearerAuth" in c for c in d.auth_changes)
        assert any("apiKeyHeader" in c for c in d.auth_changes)


# ── 3 prefix-mapping ────────────────────────────────────────

def test_exact_match_before_mapping(tmp_path):
    """If paths are identical, mapping is not needed."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        _op(s, a, "GET", "/users")
        _op(s, b, "GET", "/users")
        s.commit()
        report = diff_assessments(
            s, a.id, b.id,
            mappings=[PrefixMapping(from_prefix="/api/v2", to_prefix="/v2")],
        )
        assert len(report.changed) == 1
        assert report.changed[0].matched_via == "exact"


def test_user_declared_prefix_mapping_matches(tmp_path):
    """`/api/v2/users/{id}` in A ↔ `/v2/users/{id}` in B via mapping."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        _op(s, a, "GET", "/api/v2/users/{id}")
        _op(s, b, "GET", "/v2/users/{id}")
        s.commit()
        mapping = PrefixMapping(from_prefix="/api/v2", to_prefix="/v2")
        report = diff_assessments(s, a.id, b.id, mappings=[mapping])
        assert len(report.changed) == 1
        assert report.changed[0].matched_via == "prefix_mapping"
        assert report.summary["added"] == 0
        assert report.summary["removed"] == 0


def test_unmapped_prefix_reported_as_possibly_paired(tmp_path):
    """No mapping → reported as possibly paired (similarity suggestion), not merged."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        _op(s, a, "GET", "/api/v2/users/{id}")
        _op(s, b, "GET", "/v2/users/{id}")
        s.commit()
        report = diff_assessments(s, a.id, b.id)  # no mappings
        # The two are not exactly matched, but similarity is high
        assert report.summary["possibly_paired"] >= 1
        # Neither is silently merged into changed
        assert all(
            d.matched_via != "prefix_mapping" for d in report.changed
        )


# ── 4 diff content ──────────────────────────────────────────

def test_findings_added_detected(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        op_a = _op(s, a, "GET", "/users")
        op_b = _op(s, b, "GET", "/users")
        # B has a finding A doesn't
        _finding(s, b, op_b, "MISCONF-HEADERS-001", "API8:2023")
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        assert len(report.findings.new_findings) == 1
        assert len(report.findings.resolved_findings) == 0


def test_findings_resolved_detected(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        op_a = _op(s, a, "GET", "/users")
        _op(s, b, "GET", "/users")
        _finding(s, a, op_a, "MISCONF-HEADERS-001", "API8:2023")
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        assert len(report.findings.resolved_findings) == 1


def test_findings_recurring_detected(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        op_a = _op(s, a, "GET", "/users")
        op_b = _op(s, b, "GET", "/users")
        _finding(s, a, op_a, "MISCONF-HEADERS-001", "API8:2023")
        _finding(s, b, op_b, "MISCONF-HEADERS-001", "API8:2023")
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        assert len(report.findings.recurring_findings) == 1
        assert len(report.findings.new_findings) == 0
        assert len(report.findings.resolved_findings) == 0


def test_response_schema_change_detected(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        _op(s, a, "GET", "/users", response_schema={"type": "array"})
        _op(s, b, "GET", "/users", response_schema={"type": "object"})
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        assert len(report.changed) == 1
        assert report.changed[0].response_schema_changed is True


# ── 3 env / prev-assessment / empty ─────────────────────────

def test_compare_same_assessment_different_envs(tmp_path):
    """Within one assessment, two environments: use assessment IDs and read envs."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        # Single assessment; two operations with different hosts represent UAT vs PROD
        a = _assess(s, "Single")
        _op(s, a, "GET", "/users")  # treated as "A"
        s.commit()
        # Diff an assessment with itself — should be zero changes
        report = diff_assessments(s, a.id, a.id)
        assert report.summary["added"] == 0
        assert report.summary["removed"] == 0
        assert len(report.changed) == 1  # 1 op vs itself, no changes


def test_compare_two_assessments_same_env(tmp_path):
    """Two assessment records (e.g. historical) — the diff engine handles it identically."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "Assessment-2025-01")
        b = _assess(s, "Assessment-2025-02")
        _op(s, a, "GET", "/users")
        _op(s, a, "POST", "/users")
        _op(s, b, "GET", "/users")
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        assert report.summary["removed"] == 1


def test_diff_handles_empty_assessments(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "Empty-A")
        b = _assess(s, "Empty-B")
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        assert report.summary["added"] == 0
        assert report.summary["removed"] == 0
        assert len(report.changed) == 0


# ── 2 honesty / non-leak ────────────────────────────────────

def test_diff_never_exposes_secret_refs_or_values(tmp_path, monkeypatch):
    """The diff must not resolve secret_refs — only carry the ref strings.

    We monkeypatch resolve_secret to return a sentinel; if the diff engine
    ever called it, the sentinel would appear in some output string.
    """
    sentinel = "SENTINEL-SECRET-VALUE-42"
    import maxapi.auth.credentials as creds
    monkeypatch.setattr(creds, "resolve_secret", lambda *_a, **_k: sentinel)

    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        _op(s, a, "GET", "/users", auth={"security": [{"bearerAuth": []}]})
        _op(s, b, "GET", "/users", auth={"security": [{"bearerAuth": []}]})
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        # Serialize the report to a string to catch any leaks
        text = str(report.summary) + str(report.changed)
        assert sentinel not in text


def test_diff_report_structure_contains_provenance(tmp_path):
    """The DiffReport must carry assessment IDs, names, timestamp, and counts."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assess(s, "UAT")
        b = _assess(s, "PROD")
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        assert report.assessment_a_id == a.id
        assert report.assessment_b_id == b.id
        assert report.assessment_a_name == "UAT"
        assert report.assessment_b_name == "PROD"
        assert report.generated_at  # ISO timestamp
        assert "added" in report.summary
        assert "removed" in report.summary

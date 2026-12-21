"""Reporting tests (M12).

17 collected tests:
- 4 ReportModel assembly
- 6 renderer tests (HTML, PDF, CSV, JSON, manual plan, env diff)
- 4 report-consistency (JSON == DB, HTML contains JSON numbers, CSV rows
  == JSON findings, evidence appendix valid)
- 3 honesty (NOT_IMPLEMENTED in report, no auto-confirm, secret redaction)
"""
import csv
import json
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from maxapi.environments.diff_engine import diff_assessments
from maxapi.reporting.csv_export import write_findings_csv
from maxapi.reporting.data import build_report_model
from maxapi.reporting.env_diff_html import render_env_diff_html, write_env_diff_html
from maxapi.reporting.html import render_html, write_html
from maxapi.reporting.json_export import render_json, write_json
from maxapi.reporting.manual_plan import render_manual_plan, write_manual_plan
from maxapi.reporting.pdf import PdfRenderError, write_pdf
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import (
    Assessment,
    AuthProfile,
    Finding,
    Operation,
    TestExecution,
)


def _engine(tmp_path):
    e = open_engine(tmp_path / "m12.db")
    init_database(e)
    return e


def _assessment(session: Session, name: str = "m12-report") -> Assessment:
    a = Assessment(name=name, profile="L2", status="completed",
                   description="Test assessment for reporting")
    session.add(a)
    session.commit()
    return a


def _op(session: Session, a: Assessment, method: str, path: str) -> Operation:
    op = Operation(
        assessment_id=a.id, method=method, normalized_path=path,
        host="api.example.com", auth_requirements={}, parameters={},
        object_references=[], sensitive_properties=[], metadata_={},
    )
    session.add(op)
    session.flush()
    return op


def _finding(session: Session, a: Assessment, op: Operation,
             lifecycle: str = "potential", owasp: str = "API8:2023",
             severity: str = "LOW", test_id: str = "MISCONF-HEADERS-001") -> Finding:
    te = TestExecution(
        assessment_id=a.id, operation_id=op.id,
        test_id=test_id, test_version="1.0.0",
        status=lifecycle, result={},
    )
    session.add(te)
    session.flush()
    f = Finding(
        assessment_id=a.id, execution_id=te.id,
        title=f"{test_id} on {op.normalized_path}",
        severity=severity, owasp_category=owasp,
        lifecycle=lifecycle, status=lifecycle,
        description="test", evidence_ids=["ev-1"],
    )
    session.add(f)
    session.flush()
    return f


def _setup_full_assessment(session: Session) -> tuple[Assessment, Operation, Finding]:
    a = _assessment(session)
    op = _op(session, a, "GET", "/users")
    f = _finding(session, a, op, lifecycle="potential", owasp="API8:2023", severity="LOW")
    # Auth profile (secret_ref is a REFERENCE — never a value)
    ap = AuthProfile(
        assessment_id=a.id, profile_ref="AUTH-USER-01",
        auth_type="bearer", business_role="Customer",
        secret_ref="env:MAXAPI_UAT_TOKEN", config={},
    )
    session.add(ap)
    session.commit()
    return a, op, f


# ── 4 ReportModel assembly ──────────────────────────────────

def test_build_report_model_counts(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a, op, f = _setup_full_assessment(s)
        model = build_report_model(s, a.id)
        assert model.assessment_id == a.id
        assert model.assessment_name == "m12-report"
        assert model.operation_count == 1
        assert model.finding_count == 1
        assert len(model.findings_potential) == 1
        assert len(model.findings_confirmed) == 0


def test_report_model_separates_lifecycles(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op(s, a, "GET", "/x")
        _finding(s, a, op, lifecycle="potential")
        _finding(s, a, op, lifecycle="confirmed", test_id="T2")
        _finding(s, a, op, lifecycle="fixed", test_id="T3")
        s.commit()
        model = build_report_model(s, a.id)
        assert len(model.findings_potential) == 1
        assert len(model.findings_confirmed) == 1
        assert len(model.findings_fixed) == 1
        assert model.finding_count == 3


def test_report_model_includes_manual_plan_section(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        s.commit()
        model = build_report_model(s, a.id)
        # Phase 3: all 10 OWASP categories are implemented. The section now
        # returns 1 positive ALL_IMPLEMENTED entry, not 6 NOT_IMPLEMENTED entries.
        assert len(model.manual_test_plan_sections) == 1
        entry = model.manual_test_plan_sections[0]
        assert entry["status"] == "ALL_IMPLEMENTED"
        assert entry["category"] == "NONE"


def test_report_model_empty_assessment(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        s.commit()
        model = build_report_model(s, a.id)
        assert model.operation_count == 0
        assert model.finding_count == 0
        assert model.execution_count == 0
        assert len(model.all_findings()) == 0


# ── 6 renderer tests ────────────────────────────────────────

def test_html_renderer_produces_html(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a, op, f = _setup_full_assessment(s)
        model = build_report_model(s, a.id)
        html = render_html(model)
        assert "<!DOCTYPE html>" in html
        assert "MAXAPI Assessment Report" in html
        assert a.name in html
        assert "Potential Findings" in html


def test_pdf_renderer_produces_pdf(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a, op, f = _setup_full_assessment(s)
        model = build_report_model(s, a.id)
        out = tmp_path / "report.pdf"
        try:
            write_pdf(model, out)
            assert out.exists()
            assert out.stat().st_size > 0
            # PDF magic bytes
            assert out.read_bytes()[:4] == b"%PDF"
        except PdfRenderError as exc:
            pytest.skip(f"WeasyPrint unavailable: {exc}")


def test_csv_renderer_produces_rows(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a, op, f = _setup_full_assessment(s)
        model = build_report_model(s, a.id)
        out = tmp_path / "findings.csv"
        write_findings_csv(model, out)
        with out.open(encoding="utf-8") as fh:
            rows = list(csv.reader(fh))
        assert len(rows) == 2  # header + 1 finding
        assert rows[0][0] == "id"
        assert rows[1][2] == "LOW"  # severity


def test_json_renderer_produces_valid_json(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a, op, f = _setup_full_assessment(s)
        model = build_report_model(s, a.id)
        json_str = render_json(model)
        data = json.loads(json_str)
        assert data["assessment_id"] == a.id
        assert data["finding_count"] == 1
        assert "findings_potential" in data


def test_manual_plan_markdown(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        s.commit()
        model = build_report_model(s, a.id)
        md = render_manual_plan(model)
        assert "# MAXAPI — Manual Testing Requirements" in md
        # Phase 3: all 10 categories implemented → positive status, no NOT_IMPLEMENTED
        assert "ALL_IMPLEMENTED" in md
        assert "All 10 OWASP API Security Top 10" in md


def test_env_diff_html_renderer(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s, "UAT")
        b = _assessment(s, "PROD")
        _op(s, a, "GET", "/users")
        _op(s, b, "GET", "/users")
        _op(s, b, "GET", "/new")
        s.commit()
        report = diff_assessments(s, a.id, b.id)
        html = render_env_diff_html(report)
        assert "<!DOCTYPE html>" in html
        assert "Environment Diff Report" in html
        assert "/new" in html
        out = tmp_path / "diff.html"
        write_env_diff_html(report, out)
        assert out.exists()


# ── 4 report-consistency tests ──────────────────────────────

def test_json_matches_db(tmp_path):
    """Every JSON field for assessment/finding counts must match DB."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a, op, f = _setup_full_assessment(s)
        model = build_report_model(s, a.id)
        data = json.loads(render_json(model))

        # Query DB directly for comparison
        from sqlalchemy import select, func
        db_ops = s.execute(
            select(func.count(Operation.id))
            .where(Operation.assessment_id == a.id)
        ).scalar_one()
        db_findings = s.execute(
            select(func.count(Finding.id))
            .where(Finding.assessment_id == a.id)
        ).scalar_one()

        assert data["operation_count"] == db_ops
        assert data["finding_count"] == db_findings


def test_html_contains_json_numbers(tmp_path):
    """Key numbers from JSON must also appear in the rendered HTML."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        for i in range(3):
            op = _op(s, a, "GET", f"/x{i}")
            _finding(s, a, op, lifecycle="potential", test_id=f"T{i}")
        s.commit()
        model = build_report_model(s, a.id)
        data = json.loads(render_json(model))
        html = render_html(model)

        # operation_count and finding_count must appear as strings in HTML
        assert f"<strong>{data['operation_count']}</strong>" in html
        assert f"<strong>{data['finding_count']}</strong>" in html


def test_csv_row_count_matches_json_findings(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        for i in range(4):
            op = _op(s, a, "GET", f"/x{i}")
            _finding(s, a, op, lifecycle="potential", test_id=f"T{i}")
        s.commit()
        model = build_report_model(s, a.id)
        data = json.loads(render_json(model))

        out = tmp_path / "findings.csv"
        write_findings_csv(model, out)
        with out.open(encoding="utf-8") as fh:
            rows = list(csv.reader(fh))

        # 1 header + N data rows
        assert len(rows) - 1 == data["findings_total"]
        assert data["findings_total"] == data["finding_count"]


def test_evidence_appendix_references_valid_ids(tmp_path):
    """evidence_ids in a finding must be a list (empty or populated)."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a, op, f = _setup_full_assessment(s)
        model = build_report_model(s, a.id)
        data = json.loads(render_json(model))
        for finding in data["findings_potential"] + data["findings_confirmed"]:
            assert isinstance(finding["evidence_ids"], list)
            for eid in finding["evidence_ids"]:
                assert isinstance(eid, str)


# ── 3 honesty tests ────────────────────────────────────────

def test_report_includes_not_implemented_categories(tmp_path):
    """Phase 3: all 10 OWASP categories are implemented.

    The report now shows the ALL_IMPLEMENTED status in the manual testing
    section (instead of listing 6 NOT_IMPLEMENTED categories).
    """
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        s.commit()
        model = build_report_model(s, a.id)
        html = render_html(model)
        # The all-implemented message is present
        assert "ALL_IMPLEMENTED" in html
        assert "All 10 OWASP API Security Top 10" in html
        # Honesty note still present
        assert "never auto-confirms" in html.lower()


def test_report_never_contains_confirmed_without_human_review(tmp_path):
    """A potential finding must not appear in the confirmed section."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op(s, a, "GET", "/x")
        _finding(s, a, op, lifecycle="potential", test_id="T1")
        s.commit()
        model = build_report_model(s, a.id)
        html = render_html(model)
        # The confirmed section header exists but is empty
        assert "No confirmed findings" in html
        # The potential finding IS shown in the potential section
        assert "Potential Findings" in html


def test_report_never_exposes_raw_secret_refs(tmp_path):
    """The report must show that a secret_ref exists, never the raw value."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        # Create auth profile with a secret_ref
        ap = AuthProfile(
            assessment_id=a.id, profile_ref="AUTH-SECRET-01",
            auth_type="bearer", business_role="Admin",
            secret_ref="env:MAXAPI_SUPER_SECRET_TOKEN_NAME", config={},
        )
        s.add(ap)
        s.commit()
        model = build_report_model(s, a.id)
        # Model must not contain the secret_ref value — only the profile_ref
        html = render_html(model)
        assert "AUTH-SECRET-01" in html  # profile_ref is fine
        assert "MAXAPI_SUPER_SECRET_TOKEN_NAME" not in html  # secret_ref value is NOT exposed
        # The ReportAuthProfile carries secret_ref_present=True but not the ref itself
        profiles = model.auth_profiles
        assert any(p.secret_ref_present for p in profiles)


# ── 3 honesty tests (continued) — XSS escaping ──────────────

def test_html_report_escapes_script_tags(tmp_path):
    """A finding title containing <script> must be HTML-escaped in the report.

    Verifies Jinja2 autoescape is on and effective for the fields that
    can come from an imported API spec (title, description, owasp_category).
    If this test fails, MAXAPI reports are vulnerable to HTML injection.
    """
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op(s, a, "GET", "/x")
        # Create a finding with an XSS-style title
        te = TestExecution(
            assessment_id=a.id, operation_id=op.id,
            test_id="MISCONF-HEADERS-001", test_version="1.0.0",
            status="potential", result={},
        )
        s.add(te); s.flush()
        finding = Finding(
            assessment_id=a.id, execution_id=te.id,
            title="<script>alert('xss')</script>",
            severity="LOW", owasp_category="API8:2023",
            lifecycle="potential", status="potential",
            description="<img src=x onerror=alert(1)>",
            evidence_ids=[],
        )
        s.add(finding); s.commit()

        model = build_report_model(s, a.id)
        html = render_html(model)

        # The raw <script> tag must NOT appear anywhere in the rendered HTML
        assert "<script>alert" not in html, "XSS: script tag not escaped"
        assert "<img src=x onerror" not in html, "XSS: img tag not escaped"
        # The escaped version MUST appear
        assert "&lt;script&gt;" in html, "escaped script not present"
        # Title should be shown (escaped) — proving the finding renders
        assert "alert" in html  # at least the text content

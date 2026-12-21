"""Phase 9 — coverage intelligence surfaced in reporting."""
from __future__ import annotations

from maxapi.coverage.intelligence import (
    CoverageGaps,
    CoverageScore,
    Recommendation,
)
from maxapi.reporting.coverage_section import coverage_section
from maxapi.reporting.data import ReportData


def _model(**overrides) -> ReportData:
    """Minimal ReportData for the coverage-section tests."""
    defaults = dict(
        assessment_id="a",
        assessment_name="t",
        profile="L2",
        status="completed",
        description="",
        created_at="",
        generated_at="",
        maxapi_version="0.1.0",
        operation_count=1,
        source_item_count=1,
        finding_count=0,
        execution_count=0,
        findings_confirmed=[],
        findings_potential=[],
        findings_fixed=[],
        findings_other=[],
        inventory_coverage=None,
        execution_coverage=None,
        operation_details=[],
        auth_profiles=[],
        manual_test_plan_sections=[],
        limitations=[],
    )
    defaults.update(overrides)
    return ReportData(**defaults)


def test_reportdata_has_three_new_fields():
    m = _model()
    assert m.coverage_gaps is None
    assert m.coverage_score is None
    assert m.coverage_recommendations == []


def test_section_has_disclaimer_always():
    lines = coverage_section(_model())
    assert any("Endpoint coverage does not equal vulnerability coverage." in ln for ln in lines)


def test_section_without_score_says_unavailable():
    lines = coverage_section(_model())
    assert any("unavailable" in ln.lower() for ln in lines)


def test_section_with_score_shows_percentage():
    score = CoverageScore(
        assessment_id="a", score=0.5, applicable=2, planned=2,
        unplanned=0, executed=1, not_applicable=0, capped=False,
    )
    lines = coverage_section(_model(coverage_score=score))
    assert any("50.00%" in ln for ln in lines)


def test_section_with_capped_score_notes_cap():
    score = CoverageScore(
        assessment_id="a", score=0.6667, applicable=3, planned=2,
        unplanned=1, executed=2, not_applicable=0, capped=True,
    )
    lines = coverage_section(_model(coverage_score=score))
    assert any("CAPPED" in ln for ln in lines)


def test_section_renders_unplanned_reasons():
    gaps = CoverageGaps(
        assessment_id="a",
        unplanned_reasons={"missing_ownership_map": 2, "requires_approval": 1},
    )
    lines = coverage_section(_model(coverage_gaps=gaps))
    joined = "\n".join(lines)
    assert "missing_ownership_map: 2" in joined
    assert "requires_approval: 1" in joined


def test_section_renders_top_3_recommendations():
    recs = [
        Recommendation(action=f"do {i}", reason_key=f"k{i}",
                       unblocks_count=10 - i, severity="high")
        for i in range(5)
    ]
    lines = coverage_section(_model(coverage_recommendations=recs))
    rec_lines = [ln for ln in lines if "do " in ln]
    assert len(rec_lines) == 3  # only top 3


def test_section_renders_zero_planned_and_manual_only():
    gaps = CoverageGaps(
        assessment_id="a",
        operations_with_zero_planned=[object(), object()],
        manual_only_categories=["API99:2099"],
    )
    lines = coverage_section(_model(coverage_gaps=gaps))
    joined = "\n".join(lines)
    assert "zero planned tests: 2" in joined
    assert "API99:2099" in joined

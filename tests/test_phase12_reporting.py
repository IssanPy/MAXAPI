"""Phase 12 — coverage intelligence surfaced in HTML + JSON reports."""
from __future__ import annotations

from maxapi.coverage.intelligence import CoverageGaps, CoverageScore, Recommendation
from maxapi.reporting.html import render_html
from maxapi.reporting.json_export import _model_to_json_dict
from tests.test_phase9_reporting import _model


def test_html_has_coverage_intelligence_section():
    html = render_html(_model())
    assert "11. Coverage Intelligence" in html


def test_html_shows_disclaimer():
    html = render_html(_model())
    assert "Endpoint coverage does not equal vulnerability coverage." in html


def test_html_shows_score_when_present():
    score = CoverageScore(assessment_id="a", score=0.5, applicable=2, planned=2,
                          unplanned=0, executed=1, not_applicable=0, capped=False)
    html = render_html(_model(coverage_score=score))
    assert "50.00%" in html
    assert "1 executed / 2 applicable" in html


def test_html_shows_unplanned_reasons_and_recs():
    gaps = CoverageGaps(assessment_id="a",
                        unplanned_reasons={"missing_ownership_map": 2})
    recs = [Recommendation(action="Provide an ownership map",
                           reason_key="missing_ownership_map",
                           unblocks_count=2, severity="high")]
    html = render_html(_model(coverage_gaps=gaps, coverage_recommendations=recs))
    assert "missing_ownership_map" in html
    assert "Provide an ownership map" in html


def test_json_includes_three_coverage_intelligence_fields():
    d = _model_to_json_dict(_model())
    assert "coverage_gaps" in d
    assert "coverage_score" in d
    assert "coverage_recommendations" in d

"""Phase 9 — recommendations from coverage gaps."""
from __future__ import annotations

from maxapi.coverage.intelligence import (
    CoverageGaps,
    Recommendation,
    recommend_coverage_improvements,
)


def test_recommendation_to_dict_shape():
    r = Recommendation(action="do x", reason_key="k", unblocks_count=3, severity="high")
    assert r.to_dict() == {
        "action": "do x", "reason_key": "k", "unblocks_count": 3, "severity": "high",
    }


def test_recommendation_maps_ownership_map():
    gaps = CoverageGaps(assessment_id="a", unplanned_reasons={"missing_ownership_map": 3})
    recs = recommend_coverage_improvements(gaps)
    assert len(recs) == 1
    assert "ownership map" in recs[0].action.lower()
    assert recs[0].unblocks_count == 3
    assert recs[0].severity == "high"


def test_recommendation_maps_role_matrix():
    gaps = CoverageGaps(assessment_id="a", unplanned_reasons={"missing_role_matrix": 2})
    recs = recommend_coverage_improvements(gaps)
    assert recs[0].reason_key == "missing_role_matrix"
    assert recs[0].unblocks_count == 2
    assert recs[0].severity == "high"


def test_recommendations_sorted_by_unblocks_count():
    gaps = CoverageGaps(
        assessment_id="a",
        unplanned_reasons={
            "missing_ownership_map": 1,
            "missing_role_matrix": 5,
            "requires_approval": 2,
        },
    )
    recs = recommend_coverage_improvements(gaps)
    counts = [r.unblocks_count for r in recs]
    assert counts == sorted(counts, reverse=True)
    assert recs[0].unblocks_count == 5


def test_recommendations_include_uncovered_categories():
    gaps = CoverageGaps(
        assessment_id="a",
        uncovered_owasp_categories=["API1:2023", "API5:2023"],
    )
    recs = recommend_coverage_improvements(gaps)
    keys = {r.reason_key for r in recs}
    assert "uncovered_category" in keys
    # two uncovered categories -> two recommendations
    assert sum(1 for r in recs if r.reason_key == "uncovered_category") == 2


def test_recommendations_include_manual_only_categories():
    gaps = CoverageGaps(assessment_id="a", manual_only_categories=["API99:2099"])
    recs = recommend_coverage_improvements(gaps)
    manual = [r for r in recs if r.reason_key == "manual_only_category"]
    assert len(manual) == 1
    assert "manual" in manual[0].action.lower()


def test_recommendations_include_other_reasons():
    gaps = CoverageGaps(assessment_id="a", other_reasons={"weird reason": 1})
    recs = recommend_coverage_improvements(gaps)
    others = [r for r in recs if r.reason_key == "other"]
    assert len(others) == 1
    assert "weird reason" in others[0].action


def test_empty_gaps_yield_no_recommendations():
    gaps = CoverageGaps(assessment_id="a")
    assert recommend_coverage_improvements(gaps) == []

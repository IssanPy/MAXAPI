"""Text renderer for the Phase 9 coverage-intelligence section.

Pure function: takes a ReportData and returns a list of text lines.
HTML/PDF template wiring is deferred — this is the canonical text form
the report's coverage section should show.
"""
from __future__ import annotations

from maxapi.reporting.data import ReportData

_DISCLAIMER = "Endpoint coverage does not equal vulnerability coverage."


def coverage_section(model: ReportData) -> list[str]:
    """Render the coverage-intelligence section for a ReportData."""
    lines: list[str] = ["## Coverage Intelligence"]

    score = getattr(model, "coverage_score", None)
    gaps = getattr(model, "coverage_gaps", None)
    recs = getattr(model, "coverage_recommendations", None) or []

    if score is not None:
        lines.append(
            f"- Coverage score: {score.score:.2%} "
            f"({score.executed} executed / {score.applicable} applicable; "
            f"planned {score.planned}, unplanned {score.unplanned}, "
            f"not-applicable {score.not_applicable})"
        )
        if score.capped:
            lines.append(
                "- Note: score is CAPPED below 100% because "
                f"{score.unplanned} applicable test(s) were unplanned."
            )
    else:
        lines.append(
            "- Coverage score: unavailable (no TestPlan supplied to the "
            "report loader)."
        )

    lines.append(f"- {_DISCLAIMER}")

    if gaps is not None:
        if getattr(gaps, "unplanned_reasons", None):
            lines.append("- Unplanned reason breakdown:")
            for key, count in sorted(gaps.unplanned_reasons.items()):
                lines.append(f"    - {key}: {count}")
        if getattr(gaps, "operations_with_zero_planned", None):
            lines.append(
                f"- Operations with zero planned tests: "
                f"{len(gaps.operations_with_zero_planned)}"
            )
        if getattr(gaps, "operations_with_zero_executed", None):
            lines.append(
                f"- Operations planned but not executed: "
                f"{len(gaps.operations_with_zero_executed)}"
            )
        if getattr(gaps, "uncovered_owasp_categories", None):
            lines.append(
                f"- OWASP categories with no planned test: "
                f"{', '.join(gaps.uncovered_owasp_categories)}"
            )
        if getattr(gaps, "manual_only_categories", None):
            lines.append(
                f"- Categories with no automated test (manual only): "
                f"{', '.join(gaps.manual_only_categories)}"
            )

    if recs:
        lines.append("- Top recommendations:")
        for r in recs[:3]:
            lines.append(
                f"    - [{r.severity}] {r.action} (unblocks {r.unblocks_count})"
            )

    return lines

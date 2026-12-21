"""Manual test plan markdown export (M12).

Uses M5's `manual_test_plan_section()` — the honest list of OWASP categories
that v1.0 does NOT implement. The report makes this visible so the reader
does not assume comprehensive coverage.
"""
from __future__ import annotations

from pathlib import Path

from maxapi.reporting.data import ReportData


def render_manual_plan(model: ReportData) -> str:
    lines = [
        "# MAXAPI — Manual Testing Requirements",
        "",
        f"**Assessment:** {model.assessment_name}",
        f"**Generated:** {model.generated_at}",
        f"**Tool:** MAXAPI v{model.maxapi_version}",
        "",
        "The following OWASP API Security Top 10 categories are **not**",
        "automatically tested in this version of MAXAPI. Manual review is",
        "required for these categories:",
        "",
    ]
    for s in model.manual_test_plan_sections:
        lines.append(f"## {s['category']} — {s['name']}")
        lines.append("")
        lines.append(f"**Status:** {s['status']}")
        lines.append("")
        lines.append(f"**Recommendation:** {s['recommendation']}")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Automated Coverage Summary")
    lines.append("")
    lines.append(f"- Operations inventoried: {model.operation_count}")
    lines.append(f"- Tests executed: {model.execution_coverage.executed}")
    lines.append(f"- Passed: {model.execution_coverage.passed}")
    lines.append(f"- Potential findings: {model.execution_coverage.potential}")
    lines.append(f"- Confirmed findings (human-reviewed): {len(model.findings_confirmed)}")
    lines.append("")
    lines.append("Endpoints tested do **not** equal endpoints comprehensively tested.")
    return "\n".join(lines)


def write_manual_plan(model: ReportData, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_manual_plan(model), encoding="utf-8")
    return path

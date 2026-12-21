"""Environment diff HTML renderer (M12).

Renders an M10 DiffReport as HTML. Standalone — does not need the full
assessment ReportData.
"""
from __future__ import annotations

from pathlib import Path

from maxapi.environments.diff_engine import DiffReport


def _esc(s) -> str:
    return (str(s)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;"))


def render_env_diff_html(report: DiffReport) -> str:
    parts = [
        "<!DOCTYPE html>",
        "<html><head><meta charset='utf-8'>",
        f"<title>MAXAPI Environment Diff — {_esc(report.assessment_a_name)} vs {_esc(report.assessment_b_name)}</title>",
        "<style>body{font-family:Segoe UI,Arial,sans-serif;margin:24px}",
        "table{width:100%;border-collapse:collapse;margin:12px 0}",
        "th,td{border:1px solid #cbd5e1;padding:7px 9px;text-align:left;font-size:10pt}",
        "th{background:#f1f5f9}h1,h2{color:#0b1220}</style></head><body>",
        "<h1>Environment Diff Report</h1>",
        f"<p><strong>{_esc(report.assessment_a_name)}</strong> "
        f"({_esc(report.assessment_a_id)}) vs "
        f"<strong>{_esc(report.assessment_b_name)}</strong> "
        f"({_esc(report.assessment_b_id)})</p>",
        f"<p class='small'>Generated: {_esc(report.generated_at)}</p>",
        f"<h2>Summary</h2><ul>",
        f"<li>Added operations: {len(report.added)}</li>",
        f"<li>Removed operations: {len(report.removed)}</li>",
        f"<li>Changed operations: {len(report.changed)}</li>",
        f"<li>Possibly paired (similarity, not auto-merged): {len(report.possibly_paired)}</li>",
        f"<li>New findings: {len(report.findings.new_findings)}</li>",
        f"<li>Resolved findings: {len(report.findings.resolved_findings)}</li>",
        f"<li>Recurring findings: {len(report.findings.recurring_findings)}</li>",
        "</ul>",
    ]
    if report.added:
        parts.append("<h2>Added Operations (in B, not in A)</h2><table><tr><th>Method</th><th>Path</th></tr>")
        for op in report.added:
            parts.append(f"<tr><td>{_esc(op.method)}</td><td><code>{_esc(op.normalized_path)}</code></td></tr>")
        parts.append("</table>")
    if report.removed:
        parts.append("<h2>Removed Operations (in A, not in B)</h2><table><tr><th>Method</th><th>Path</th></tr>")
        for op in report.removed:
            parts.append(f"<tr><td>{_esc(op.method)}</td><td><code>{_esc(op.normalized_path)}</code></td></tr>")
        parts.append("</table>")
    if report.changed:
        parts.append("<h2>Changed Operations</h2><table><tr><th>Method</th><th>Path A</th><th>Path B</th><th>Matched Via</th><th>Parameter Changes</th><th>Auth Changes</th></tr>")
        for d in report.changed:
            parts.append(
                f"<tr><td>{_esc(d.method)}</td>"
                f"<td><code>{_esc(d.path_a)}</code></td>"
                f"<td><code>{_esc(d.path_b)}</code></td>"
                f"<td>{_esc(d.matched_via)}</td>"
                f"<td>{_esc('; '.join(d.parameter_changes) or '—')}</td>"
                f"<td>{_esc('; '.join(d.auth_changes) or '—')}</td></tr>"
            )
        parts.append("</table>")
    if report.possibly_paired:
        parts.append("<h2>Possibly Paired (Manual Review Required)</h2>")
        parts.append("<p>These operations are similar but were NOT auto-merged. "
                     "Review and declare an environment mapping if they represent "
                     "the same logical endpoint.</p>")
        parts.append("<table><tr><th>Side</th><th>Method</th><th>Path</th><th>Closest Counterpart</th><th>Similarity</th></tr>")
        for sp in report.possibly_paired:
            parts.append(
                f"<tr><td>{_esc(sp.side)}</td><td>{_esc(sp.method)}</td>"
                f"<td><code>{_esc(sp.path)}</code></td>"
                f"<td><code>{_esc(sp.closest_counterpart_path or '')}</code></td>"
                f"<td>{sp.similarity:.2f}</td></tr>"
            )
        parts.append("</table>")

    parts.append("</body></html>")
    return "\n".join(parts)


def write_env_diff_html(report: DiffReport, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_env_diff_html(report), encoding="utf-8")
    return path

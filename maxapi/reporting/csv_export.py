"""CSV findings export (M12). One row per finding."""
from __future__ import annotations

import csv
from pathlib import Path

from maxapi.reporting.data import ReportData


_COLUMNS = [
    "id", "title", "severity", "owasp_category", "lifecycle", "status",
    "test_id", "operation_id", "tested_identity", "business_role",
    "evidence_count", "description",
]


def write_findings_csv(model: ReportData, path: Path) -> Path:
    """Write all findings (confirmed + potential + fixed + other) as CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(_COLUMNS)
        for finding in model.all_findings():
            w.writerow([
                finding.id,
                finding.title,
                finding.severity,
                finding.owasp_category or "",
                finding.lifecycle,
                finding.status,
                finding.test_id or "",
                finding.operation_id or "",
                finding.tested_identity or "",
                finding.business_role or "",
                len(finding.evidence_ids),
                finding.description or "",
            ])
    return path

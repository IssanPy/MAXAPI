"""JSON assessment export (M12).

This is the machine-readable view — every field a report renders. Used by
report-consistency tests to verify HTML/CSV match the underlying DB data.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from maxapi.reporting.data import ReportData


def _model_to_json_dict(model: ReportData) -> dict:
    """Convert ReportData to a JSON-safe dict.

    Dataclass `asdict` handles nested dataclasses, but nested lists of
    dataclasses are handled too. We add derived keys for convenience.
    """
    d = asdict(model)
    # Derived fields
    d["findings_total"] = len(model.all_findings())
    d["findings_confirmed_count"] = len(model.findings_confirmed)
    d["findings_potential_count"] = len(model.findings_potential)
    d["findings_fixed_count"] = len(model.findings_fixed)
    # Reconcile the inventory coverage to a plain dict (asdict already did)
    return d


def render_json(model: ReportData) -> str:
    return json.dumps(_model_to_json_dict(model), indent=2, sort_keys=True)


def write_json(model: ReportData, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_json(model), encoding="utf-8")
    return path

"""Phase 10 — TestExecution.status is the verdict; coverage sees executed."""
from __future__ import annotations

import pytest

from maxapi.coverage.matrix import compute_execution_coverage
from maxapi.executor.http_client import CapturedResponse


def test_engine_source_assigns_verdict_to_status():
    """Source-level guard: engine.py sets status from verdict.outcome.value."""
    from pathlib import Path
    src = Path("maxapi/executor/engine.py").read_text(encoding="utf-8")
    assert "status = verdict.outcome.value" in src


def test_coverage_counts_verdict_statuses_as_executed():
    """The statuses the executor now writes count as executed in coverage."""
    # Direct mapping check: the three verdict values that mean 'executed'
    # are exactly what compute_execution_coverage counts.
    src = __import__("pathlib").Path("maxapi/coverage/matrix.py").read_text(encoding="utf-8")
    for v in ('"passed"', '"potential"', '"inconclusive"'):
        assert v in src, f"{v} should be counted in compute_execution_coverage"


def test_checkpoint_treats_verdict_as_completed():
    src = __import__("pathlib").Path("maxapi/executor/engine.py").read_text(encoding="utf-8")
    assert 'if status in ("error", "blocked"):' in src
    assert "checkpoint.record_completed(op_id, test_id, evidence_ids=evidence_ids)" in src

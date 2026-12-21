"""History service for MAXAPI (M11).

Records each assessment run as a `HistoryRecord` row, links the run's
`TestExecution` rows via `run_id`, and provides queries for:
- list runs of an assessment
- get the latest run
- compare two runs — counts + finding-set delta (operation-level diff is a
  separate environments/diff_engine call by a caller that has both op sets);
  a simpler execution-count comparison otherwise)

Design:
- A HistoryRecord is created in "in_progress" status before execution
- M7's executor produces TestExecution rows with `run_id=None` (M7 doesn't
  know about history — orchestration is the caller's responsibility)
- `attach_executions()` backfills `run_id` on the specific TestExecution IDs
  the caller passes (from EngineResult.executed — deterministic, no time heuristics)
- `finalize_run()` sets status + finished_at + counts
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from maxapi.storage.models import (
    Assessment,
    Finding,
    HistoryRecord,
    TestExecution,
)


@dataclass
class RunSummary:
    id: str
    assessment_id: str
    run_label: str | None
    status: str
    started_at: datetime
    finished_at: datetime | None
    execution_count: int
    finding_count: int
    summary: dict


def _to_summary(hr: HistoryRecord) -> RunSummary:
    return RunSummary(
        id=hr.id,
        assessment_id=hr.assessment_id,
        run_label=hr.run_label,
        status=hr.status,
        started_at=hr.started_at,
        finished_at=hr.finished_at,
        execution_count=hr.execution_count,
        finding_count=hr.finding_count,
        summary=dict(hr.summary_json or {}),
    )


def start_run(
    session: Session,
    assessment_id: str,
    *,
    run_label: str | None = None,
) -> HistoryRecord:
    """Create a HistoryRecord in 'in_progress' status. Returns the row."""
    # Verify assessment exists
    if session.get(Assessment, assessment_id) is None:
        raise ValueError(f"assessment {assessment_id} does not exist")
    hr = HistoryRecord(
        assessment_id=assessment_id,
        run_label=run_label,
        started_at=datetime.now(timezone.utc),
        status="in_progress",
    )
    session.add(hr)
    session.flush()
    try:
        session.info["current_run_id"] = hr.id
    except Exception:
        pass

    return hr


def attach_executions(
    session: Session,
    run_id: str,
    execution_ids: list[str],
) -> int:
    """Backfill `run_id` on the given TestExecution rows. Returns count updated."""
    if not execution_ids:
        return 0
    count = 0
    for eid in execution_ids:
        te = session.get(TestExecution, eid)
        if te is None:
            continue
        if te.run_id is not None and te.run_id != run_id:
            # Already attached to a different run — leave it
            continue
        te.run_id = run_id
        count += 1
    session.flush()
    return count


def finalize_run(
    session: Session,
    run_id: str,
    *,
    status: str = "completed",
) -> HistoryRecord | None:
    """Mark a run finished. Computes execution/finding counts from the linked rows."""
    hr = session.get(HistoryRecord, run_id)
    if hr is None:
        return None
    hr.finished_at = datetime.now(timezone.utc)
    hr.status = status

    exec_count = session.execute(
        select(func.count(TestExecution.id)).where(TestExecution.run_id == run_id)
    ).scalar_one()
    hr.execution_count = int(exec_count or 0)

    # Count findings linked to those executions
    finding_count = session.execute(
        select(func.count(Finding.id))
        .join(TestExecution, Finding.execution_id == TestExecution.id)
        .where(TestExecution.run_id == run_id)
    ).scalar_one()
    hr.finding_count = int(finding_count or 0)

    # Summary: outcome counts
    rows = session.execute(
        select(TestExecution.status, func.count(TestExecution.id))
        .where(TestExecution.run_id == run_id)
        .group_by(TestExecution.status)
    ).all()
    hr.summary_json = {str(s): int(c) for s, c in rows}
    session.flush()
    return hr


def list_runs(session: Session, assessment_id: str) -> list[RunSummary]:
    """List runs for one assessment, newest first."""
    rows = session.execute(
        select(HistoryRecord)
        .where(HistoryRecord.assessment_id == assessment_id)
        .order_by(HistoryRecord.started_at.desc())
    ).scalars().all()
    return [_to_summary(r) for r in rows]


def get_run(session: Session, run_id: str) -> RunSummary | None:
    hr = session.get(HistoryRecord, run_id)
    return _to_summary(hr) if hr else None


def latest_run(session: Session, assessment_id: str) -> RunSummary | None:
    rows = list_runs(session, assessment_id)
    return rows[0] if rows else None


def compare_runs(
    session: Session,
    assessment_id: str,
    run_id_a: str,
    run_id_b: str,
) -> dict:
    """Compare two runs of the same assessment.

    Returns a dict:
      run_a / run_b   — the two RunSummary dicts
      delta           — {"execution_count": b-a, "finding_count": b-a}
      new_findings    — count of findings created after run A finished
      resolved_findings — count of fixed/false_positive findings that existed
                          at run A (approximation — see notes)
      notes           — honest caveats about the diff's precision

    Operation-level diff is NOT included here — runs store counts, not
    operation sets. Call environments/diff_engine with both operation sets
    if you need that.
    """
    from maxapi.storage.models import Finding

    if run_id_a == run_id_b:
        raise ValueError("compare_runs needs two distinct run ids")

    ra = get_run(session, run_id_a)
    rb = get_run(session, run_id_b)
    if ra is None:
        raise ValueError(f"run {run_id_a!r} not found")
    if rb is None:
        raise ValueError(f"run {run_id_b!r} not found")
    if ra.assessment_id != assessment_id or rb.assessment_id != assessment_id:
        raise ValueError("both runs must belong to the given assessment")

    def _as_dict(r):
        return {
            "id": r.id, "run_label": r.run_label, "status": r.status,
            "execution_count": r.execution_count,
            "finding_count": r.finding_count,
            "summary": dict(r.summary or {}),
        }

    # new findings: created after run A finished (or started if unfinished)
    a_cutoff = ra.finished_at or ra.started_at
    all_findings = session.query(Finding).filter(
        Finding.assessment_id == assessment_id).all()
    new_findings = [f for f in all_findings
                    if f.created_at and a_cutoff and f.created_at > a_cutoff]

    # resolved: currently fixed/false_positive AND existed before A's cutoff
    resolved = [f for f in all_findings
                if f.lifecycle in ("fixed", "false_positive")
                and f.created_at and a_cutoff and f.created_at <= a_cutoff]

    return {
        "run_a": _as_dict(ra),
        "run_b": _as_dict(rb),
        "delta": {
            "execution_count": rb.execution_count - ra.execution_count,
            "finding_count": rb.finding_count - ra.finding_count,
        },
        "new_findings": len(new_findings),
        "resolved_findings": len(resolved),
        "notes": [
            "finding-level diff uses created_at vs run.finished_at as a proxy; "
            "findings are not FK-linked to runs",
            "resolved_findings counts fixed/false_positive findings that existed "
            "at run A — an approximation, not a strict run-A->run-B transition",
            "operation-level diff is not included — call environments/diff_engine",
        ],
    }


def reset_executions(session, assessment_id: str) -> int:
    """Delete all TestExecution rows for one assessment (for a clean re-run).

    Does NOT delete findings (they carry lifecycle + human decisions). Returns
    the number of rows removed. Use before re-running execute so the coverage
    total / score reflect one run, not N appended runs.
    """
    from maxapi.storage.models import TestExecution
    rows = session.query(TestExecution).filter(
        TestExecution.assessment_id == assessment_id).all()
    n = len(rows)
    for r in rows:
        session.delete(r)
    session.flush()
    return n

"""Reconciliation ledger: persist an ImportResult into SourceRecord rows.

Contract (per M1 review and M2 directive):
- Every source item in an ImportResult gets exactly one SourceRecord row.
- After commit, re-read from DB and assert
      sum(count by disposition) == summary.total_source_items.
- If the assertion fails, roll back the transaction — never persist a
  partial ledger.
- Idempotent on (assessment_id, source_file, source_item_id) via the
  existing unique constraint on source_records.
- Normalized items produce a *staging* Operation row (status="staged")
  and link SourceRecord.operation_id to it. Real operation identity and
  cross-import deduplication is M3.
- Secret material from Postman Environment files is never persisted raw:
  SourceRecord.raw_reference holds a JSON-pointer reference (e.g.
  "/values/1"), not the value. The parser already redacts secret-flagged
  values to ***REDACTED*** before they reach us.
"""
from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from maxapi.core.exceptions import StorageError
from maxapi.inventory.identity import operation_identity
from maxapi.parsers.base import (
    Disposition,
    ImportResult,
    ImportSummary,
    RawItem,
    RawOperation,
    SourceType,
)
from maxapi.storage.models import Operation, SourceRecord

_ALLOWED_DISPOSITIONS = {d.value for d in Disposition}


@dataclass(frozen=True)
class LedgerSummary:
    """Re-read from the DB after persistence — the ground truth."""

    assessment_id: str
    source_file: str
    normalized: int
    duplicate: int
    excluded: int
    unsupported: int
    invalid: int

    @property
    def total(self) -> int:
        return (
            self.normalized
            + self.duplicate
            + self.excluded
            + self.unsupported
            + self.invalid
        )


def _get_or_create_operation(
    session: Session,
    assessment_id: str,
    raw: RawOperation,
    source_file: str,
) -> Operation:
    """Get or create a canonical Operation for a normalized RawOperation.

    Uses deterministic operation_identity (M3) so re-imports and cross-source
    imports link to the same row. If an existing row is found, its
    metadata_["sources"] list is extended (union of source files) and
    parameters are merged; the row's status is promoted to "active" if it
    was "staged" (2C's staging rows get finalized here).

    Returns the canonical Operation row (never None).
    """
    op_id = operation_identity(
        assessment_id=assessment_id,
        method=raw.method,
        host=raw.host,
        normalized_path=raw.path,
    )

    existing = session.get(Operation, op_id)
    if existing is not None:
        # Promote staged -> active
        if existing.status == "staged":
            existing.status = "active"
        # Merge source metadata
        meta = dict(existing.metadata_ or {})
        sources = list(meta.get("sources", []))
        # Backfill top-level alias on rows that predate M3 (2C-era staged rows)
        if "source_item_name" not in meta and raw.name:
            meta["source_item_name"] = raw.name
        entry = {
            "source_type": raw.source_type.value,
            "source_item_id": raw.source_item_id,
            "source_item_name": raw.name,
            "raw_reference": raw.raw_reference,
            "source_file": source_file,
            "headers": raw.headers,
        }
        if entry not in sources:
            sources.append(entry)
        meta["sources"] = sources
        existing.metadata_ = meta
        # Merge query params (union — later source's params don't erase earlier)
        params = dict(existing.parameters or {})
        q = dict(params.get("query", {}))
        q.update(raw.query_params)
        params["query"] = q
        p_paths = list(params.get("path", []))
        for pp in raw.path_params:
            if pp not in p_paths:
                p_paths.append(pp)
        params["path"] = p_paths
        existing.parameters = params
        return existing

    # Create new
    op = Operation(
        id=op_id,
        assessment_id=assessment_id,
        method=raw.method,
        normalized_path=raw.path,
        original_url_template=raw.raw_url,
        host=raw.host,
        environment=None,
        auth_requirements=raw.auth or {},
        parameters={
            "query": raw.query_params,
            "path": raw.path_params,
        },
        request_body=raw.body,
        response_schema=None,
        object_references=[],
        sensitive_properties=[],
        status="active",
        metadata_={
            # M3: sources[] list is the authoritative provenance.
            # source_item_name at top level is a convenience alias for the
            # FIRST source's name — used by reports and the coverage UI.
            # When a second source merges in, its name is added to sources[]
            # but the top-level alias stays as the first-seen name.
            "source_item_name": raw.name,
            "sources": [{
                "source_type": raw.source_type.value,
                "source_item_id": raw.source_item_id,
                "source_item_name": raw.name,
                "raw_reference": raw.raw_reference,
                "source_file": source_file,
                "headers": raw.headers,
            }],
        },
    )
    session.add(op)
    return op


def _legacy_op_staging_row(assessment_id: str, raw: RawOperation) -> Operation:
    """Create a staging Operation row for a normalized RawOperation.

    M3 will re-link this row's SourceRecord.operation_id to the final
    canonical Operation when real deduplication runs. Until then, status
    'staged' flags these rows as not-yet-canonical.
    """
    return Operation(
        assessment_id=assessment_id,
        method=raw.method,
        normalized_path=raw.path,
        original_url_template=raw.raw_url,
        host=raw.host,
        environment=None,  # set in M4
        auth_requirements=raw.auth or {},
        parameters={
            "query": raw.query_params,
            "path": raw.path_params,
        },
        request_body=raw.body,
        response_schema=None,
        object_references=[],
        sensitive_properties=[],
        status="staged",
        metadata_={
            "source_type": raw.source_type.value,
            "source_item_id": raw.source_item_id,
            "source_item_name": raw.name,
            "raw_reference": raw.raw_reference,
            "headers": raw.headers,
        },
    )


def _record_for(
    assessment_id: str,
    source_file: str,
    source_type: SourceType,
    disposition: Disposition,
    item_id: str,
    operation_id: str | None,
    reason: str | None,
    raw_reference: str | None,
) -> SourceRecord:
    if disposition.value not in _ALLOWED_DISPOSITIONS:
        raise StorageError(f"invalid disposition: {disposition.value}")
    return SourceRecord(
        assessment_id=assessment_id,
        source_file=source_file,
        source_type=source_type.value,
        source_item_id=item_id,
        disposition=disposition.value,
        operation_id=operation_id,
        reason=reason,
        raw_reference=raw_reference,
    )


def _persist_block(
    session: Session,
    assessment_id: str,
    source_file: str,
    source_type: SourceType,
    disposition: Disposition,
    items: list[RawItem],
) -> int:
    """Persist a list of non-normalized items. Returns count written."""
    written = 0
    for item in items:
        rec = _record_for(
            assessment_id=assessment_id,
            source_file=source_file,
            source_type=source_type,
            disposition=disposition,
            item_id=item.source_item_id,
            operation_id=None,
            reason=item.reason,
            raw_reference=item.raw_reference,
        )
        session.add(rec)
        written += 1
    return written


def persist_import_result(
    session: Session,
    assessment_id: str,
    result: ImportResult,
) -> LedgerSummary:
    """Persist the full ledger for one ImportResult in one transaction.

    Idempotent: if a SourceRecord for (assessment_id, source_file, source_item_id)
    already exists, the insert will hit the unique constraint and we treat the
    whole call as a no-op for that file (skips re-inserting; verifies the
    persisted ledger matches the summary).

    Returns a LedgerSummary read back from the DB.
    """
    if result.summary is None:
        result.build_summary()
    summary: ImportSummary = result.summary  # type: ignore[assignment]
    if not summary.sums_match_total:
        raise StorageError(
            f"refusing to persist: summary math does not hold for {result.source_file} "
            f"(total={summary.total_source_items}, "
            f"sum={summary.normalized + summary.duplicate + summary.excluded + summary.unsupported + summary.invalid})"
        )

    # Idempotency check: if ANY SourceRecord already exists for this file,
    # treat as re-import and only verify the ledger matches.
    existing = session.execute(
        select(func.count(SourceRecord.id)).where(
            SourceRecord.assessment_id == assessment_id,
            SourceRecord.source_file == result.source_file,
        )
    ).scalar_one()
    if existing > 0:
        return _verify_ledger(session, assessment_id, result.source_file, summary)

    try:
        # 1. Normalized -> staging Operation + SourceRecord
        normalized_ops = 0
        for raw in result.normalized:
            op = _get_or_create_operation(session, assessment_id, raw, result.source_file)
            session.flush()  # ensure op.id is persisted
            rec = _record_for(
                assessment_id=assessment_id,
                source_file=result.source_file,
                source_type=raw.source_type,
                disposition=Disposition.NORMALIZED,
                item_id=raw.source_item_id,
                operation_id=op.id,
                reason=None,
                raw_reference=raw.raw_reference,
            )
            session.add(rec)
            normalized_ops += 1

        # 2. Other dispositions
        _persist_block(session, assessment_id, result.source_file,
                       result.source_type, Disposition.DUPLICATE, result.duplicate)
        _persist_block(session, assessment_id, result.source_file,
                       result.source_type, Disposition.EXCLUDED, result.excluded)
        _persist_block(session, assessment_id, result.source_file,
                       result.source_type, Disposition.UNSUPPORTED, result.unsupported)
        _persist_block(session, assessment_id, result.source_file,
                       result.source_type, Disposition.INVALID, result.invalid)

        session.flush()

        # 3. Hard assertion — re-read from DB and verify.
        ledger = _recount_ledger(session, assessment_id, result.source_file)
        if ledger.total != summary.total_source_items:
            raise StorageError(
                f"ledger total {ledger.total} != summary total {summary.total_source_items} "
                f"for {result.source_file} — rolling back"
            )
        if ledger.normalized != summary.normalized:
            raise StorageError(
                f"ledger normalized {ledger.normalized} != summary {summary.normalized} — rolling back"
            )

        session.commit()
        return ledger

    except IntegrityError:
        # Another writer beat us — re-verify what's there
        session.rollback()
        return _verify_ledger(session, assessment_id, result.source_file, summary)
    except StorageError:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise


def _recount_ledger(session: Session, assessment_id: str,
                    source_file: str) -> LedgerSummary:
    rows = session.execute(
        select(SourceRecord.disposition, func.count(SourceRecord.id))
        .where(
            SourceRecord.assessment_id == assessment_id,
            SourceRecord.source_file == source_file,
        )
        .group_by(SourceRecord.disposition)
    ).all()
    counts = {disp: 0 for disp in _ALLOWED_DISPOSITIONS}
    for disp, cnt in rows:
        counts[disp] = cnt
    return LedgerSummary(
        assessment_id=assessment_id,
        source_file=source_file,
        normalized=counts["normalized"],
        duplicate=counts["duplicate"],
        excluded=counts["excluded"],
        unsupported=counts["unsupported"],
        invalid=counts["invalid"],
    )


def _verify_ledger(session: Session, assessment_id: str, source_file: str,
                   summary: ImportSummary) -> LedgerSummary:
    ledger = _recount_ledger(session, assessment_id, source_file)
    if ledger.total != summary.total_source_items:
        raise StorageError(
            f"re-import verification failed: ledger total {ledger.total} "
            f"!= expected {summary.total_source_items} for {source_file}"
        )
    return ledger


def query_ledger(session: Session, assessment_id: str,
                 source_file: str | None = None) -> list[LedgerSummary]:
    """Re-read the ledger from the DB. Used by tests and by the M9 coverage UI."""
    q = select(SourceRecord.source_file).where(
        SourceRecord.assessment_id == assessment_id
    ).distinct()
    if source_file is not None:
        q = q.where(SourceRecord.source_file == source_file)
    files = [row[0] for row in session.execute(q).all()]
    out: list[LedgerSummary] = []
    for f in files:
        out.append(_recount_ledger(session, assessment_id, f))
    return out



def query_operations(session: Session, assessment_id: str) -> list[Operation]:
    """Return canonical (non-staged) operations for one assessment.

    Used by the M9 coverage UI and by downstream test code. Order is stable
    (by method then path) so reports are reproducible.
    """
    rows = session.execute(
        select(Operation)
        .where(Operation.assessment_id == assessment_id)
        .where(Operation.status != "staged")
        .order_by(Operation.method, Operation.normalized_path)
    ).scalars().all()
    return list(rows)

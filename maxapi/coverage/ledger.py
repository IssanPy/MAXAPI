"""Inventory coverage — the reconciliation ledger rollup.

Answers: "Were all source operations accounted for?"

Reads `source_records` (the reconciliation ledger from M2C/M3). Every source
item has exactly one disposition: normalized / duplicate / excluded /
unsupported / invalid. The invariant (proven in M2C) is:

    sum(dispositions per file) == total_source_items per file

Inventory coverage is the aggregate view across all files for an assessment.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from maxapi.inventory.reconciliation import LedgerSummary, query_ledger
from maxapi.storage.models import SourceRecord


@dataclass
class InventoryCoverage:
    assessment_id: str
    total_source_items: int = 0
    normalized: int = 0
    duplicate: int = 0
    excluded: int = 0
    unsupported: int = 0
    invalid: int = 0
    per_file: list[LedgerSummary] = field(default_factory=list)

    @property
    def fully_reconciled(self) -> bool:
        """True iff every source item got exactly one disposition (the invariant holds)."""
        return (
            self.normalized
            + self.duplicate
            + self.excluded
            + self.unsupported
            + self.invalid
            == self.total_source_items
        ) and self.total_source_items > 0

    @property
    def reconciliation_percent(self) -> float:
        if self.total_source_items == 0:
            return 100.0
        accounted = (
            self.normalized
            + self.duplicate
            + self.excluded
            + self.unsupported
            + self.invalid
        )
        return round(100.0 * accounted / self.total_source_items, 2)


def compute_inventory_coverage(session: Session, assessment_id: str) -> InventoryCoverage:
    """Aggregate the reconciliation ledger for one assessment."""
    per_file = query_ledger(session, assessment_id)
    cov = InventoryCoverage(assessment_id=assessment_id, per_file=per_file)
    for f in per_file:
        cov.total_source_items += f.total
        cov.normalized += f.normalized
        cov.duplicate += f.duplicate
        cov.excluded += f.excluded
        cov.unsupported += f.unsupported
        cov.invalid += f.invalid
    return cov


def disposition_counts(session: Session, assessment_id: str) -> dict[str, int]:
    """Direct DB query — disposition counts for one assessment.

    Independent of `compute_inventory_coverage` for verification purposes:
    the two should always agree.
    """
    rows = session.execute(
        select(SourceRecord.disposition, func.count(SourceRecord.id))
        .where(SourceRecord.assessment_id == assessment_id)
        .group_by(SourceRecord.disposition)
    ).all()
    counts: dict[str, int] = {
        "normalized": 0, "duplicate": 0, "excluded": 0,
        "unsupported": 0, "invalid": 0,
    }
    for disp, cnt in rows:
        counts[disp] = cnt
    return counts

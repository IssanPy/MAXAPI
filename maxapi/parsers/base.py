"""Parser base types for MAXAPI.

Every parser returns an ImportResult with:
- normalized: list[RawOperation]  (parsed requests)
- duplicate: list[RawItem]        (matched an already-seen identity)
- excluded: list[RawItem]         (parsed but intentionally excluded)
- unsupported: list[RawItem]      (Postman item type we don't handle)
- invalid: list[RawItem]          (malformed — parse failure)
- summary: ImportSummary          (counts + total_source_items)

Hard reconciliation contract:
    len(normalized) + len(duplicate) + len(excluded) + len(unsupported) + len(invalid)
    == summary.total_source_items
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class SourceType(str, Enum):
    POSTMAN_COLLECTION = "postman_collection"
    POSTMAN_ENV = "postman_env"
    OPENAPI = "openapi"
    HAR = "har"
    CSV = "csv"
    TXT = "txt"
    CURL = "curl"
    INSOMNIA = "insomnia"
    GRAPHQL = "graphql"


class Disposition(str, Enum):
    NORMALIZED = "normalized"
    DUPLICATE = "duplicate"
    EXCLUDED = "excluded"
    UNSUPPORTED = "unsupported"
    INVALID = "invalid"


@dataclass
class RawOperation:
    """A request parsed from a source file — pre-inventory."""

    source_type: SourceType
    source_item_id: str        # stable per-source-item identifier (e.g. Postman item _postman_id or path)
    method: str                # upper-cased HTTP method
    path: str                  # normalized path (path params templated: /users/{id})
    host: str | None = None
    raw_url: str | None = None
    raw_reference: str | None = None   # JSON-pointer-ish path to the source item
    headers: dict[str, str] = field(default_factory=dict)
    query_params: dict[str, str] = field(default_factory=dict)
    path_params: list[str] = field(default_factory=list)
    body: dict[str, Any] | None = None
    auth: dict[str, Any] = field(default_factory=dict)
    name: str | None = None    # Postman item name


@dataclass
class RawItem:
    """A source item that did not normalize. Records reason for audit."""

    source_item_id: str
    raw_reference: str | None
    reason: str
    raw: dict[str, Any] | None = None


@dataclass
class ImportSummary:
    """Counts for the reconciliation ledger. Hard contract holds."""

    source_file: str
    source_type: SourceType
    total_source_items: int
    normalized: int
    duplicate: int
    excluded: int
    unsupported: int
    invalid: int

    @property
    def sums_match_total(self) -> bool:
        return (
            self.normalized
            + self.duplicate
            + self.excluded
            + self.unsupported
            + self.invalid
            == self.total_source_items
        )


@dataclass
class ImportResult:
    source_file: str
    source_type: SourceType
    normalized: list[RawOperation] = field(default_factory=list)
    duplicate: list[RawItem] = field(default_factory=list)
    excluded: list[RawItem] = field(default_factory=list)
    unsupported: list[RawItem] = field(default_factory=list)
    invalid: list[RawItem] = field(default_factory=list)
    summary: ImportSummary | None = None
    warnings: list[str] = field(default_factory=list)

    def build_summary(self) -> ImportSummary:
        self.summary = ImportSummary(
            source_file=self.source_file,
            source_type=self.source_type,
            total_source_items=(
                len(self.normalized)
                + len(self.duplicate)
                + len(self.excluded)
                + len(self.unsupported)
                + len(self.invalid)
            ),
            normalized=len(self.normalized),
            duplicate=len(self.duplicate),
            excluded=len(self.excluded),
            unsupported=len(self.unsupported),
            invalid=len(self.invalid),
        )
        return self.summary

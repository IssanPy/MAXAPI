"""CSV endpoint inventory parser.

Expected columns (case-insensitive header match):
- method (required)
- path (required)
- host (optional)
- name (optional)

Blank lines and comment lines (starting with #) are skipped silently — they
are not source items. A row that has a method+path is normalized. A row
missing both is invalid. A row with a method but invalid method token is
invalid. Duplicates by (method, host, path) are recorded.

Header validation: a CSV with no recognizable headers -> the file-level
INVALID (one entry).
"""
from __future__ import annotations

import csv
from pathlib import Path

from maxapi.parsers.base import ImportResult, RawItem, RawOperation, SourceType

_VALID_METHODS = {
    "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "TRACE", "CONNECT",
}


def _find_col(headers: list[str], *candidates: str) -> int | None:
    lower = [h.strip().lower() for h in headers]
    for cand in candidates:
        if cand in lower:
            return lower.index(cand)
    return None


def parse_csv_inventory(path: Path, *, delimiter: str = ",") -> ImportResult:
    """Parse a CSV file into an ImportResult."""
    source_file = str(path)
    result = ImportResult(source_file=source_file, source_type=SourceType.CSV)

    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        result.invalid.append(RawItem(
            source_item_id="__file__", raw_reference=str(path),
            reason=f"cannot read file: {exc}",
        ))
        result.build_summary()
        return result

    reader = csv.reader(text.splitlines(), delimiter=delimiter)
    rows = [row for row in reader]
    if not rows:
        result.invalid.append(RawItem(
            source_item_id="__file__", raw_reference=str(path),
            reason="CSV file has no rows",
        ))
        result.build_summary()
        return result

    headers = rows[0]
    method_idx = _find_col(headers, "method")
    path_idx = _find_col(headers, "path", "endpoint", "url")
    host_idx = _find_col(headers, "host")
    name_idx = _find_col(headers, "name", "label")

    if method_idx is None or path_idx is None:
        result.invalid.append(RawItem(
            source_item_id="__file__", raw_reference=str(path),
            reason="CSV header must contain 'method' and 'path' columns",
        ))
        result.build_summary()
        return result

    seen_identities: dict[tuple[str, str, str], str] = {}

    for row_num, row in enumerate(rows[1:], start=2):  # 1-based line numbers
        if not row or all(cell.strip() == "" for cell in row):
            continue
        if row[0].lstrip().startswith("#"):
            continue

        # Pad short rows
        if len(row) <= max(method_idx, path_idx):
            result.invalid.append(RawItem(
                source_item_id=f"row{row_num}",
                raw_reference=f"line {row_num}",
                reason="row is too short to contain method and path",
            ))
            continue

        method_raw = row[method_idx].strip()
        path_raw = row[path_idx].strip()
        host = row[host_idx].strip() if host_idx is not None and host_idx < len(row) else None
        name = row[name_idx].strip() if name_idx is not None and name_idx < len(row) else None

        if not method_raw or not path_raw:
            result.invalid.append(RawItem(
                source_item_id=f"row{row_num}",
                raw_reference=f"line {row_num}",
                reason="missing method or path",
            ))
            continue

        method = method_raw.upper()
        if method not in _VALID_METHODS:
            result.invalid.append(RawItem(
                source_item_id=f"row{row_num}",
                raw_reference=f"line {row_num}",
                reason=f"invalid method {method_raw!r}",
            ))
            continue

        normalized = path_raw if path_raw.startswith("/") else "/" + path_raw
        identity = (method, host or "", normalized)
        if identity in seen_identities:
            result.duplicate.append(RawItem(
                source_item_id=f"row{row_num}",
                raw_reference=f"line {row_num}",
                reason=f"duplicate of {seen_identities[identity]}",
            ))
            continue
        seen_identities[identity] = f"row{row_num}"

        result.normalized.append(RawOperation(
            source_type=SourceType.CSV,
            source_item_id=f"row{row_num}",
            method=method,
            path=normalized,
            host=host or None,
            raw_url=path_raw,
            raw_reference=f"line {row_num}",
            headers={},
            query_params={},
            path_params=[],
            body=None,
            auth={},
            name=name,
        ))

    result.build_summary()
    return result

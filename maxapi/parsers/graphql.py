"""GraphQL document parser for MAXAPI (Phase 8).

Reads a GraphQL query document or SDL file and emits one RawOperation
per named operation (query / mutation / subscription).

All operations are normalized to:
    method          = POST
    path            = /graphql   (the conventional GraphQL endpoint)
    body            = {"query": "<operation text>", "variables": {}}
    name            = operation name (or "anonymous")

A document with no named operations produces a single anonymous
operation carrying the whole document. Malformed input produces an
`invalid` RawItem — never a silent empty result.

Scope note: this parser is GraphQL-OVER-HTTP only. WebSocket and gRPC
transports are NOT SUPPORTED by the executor (httpx, HTTP-only) and are
not claimed here.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from maxapi.parsers.base import (
    Disposition,
    ImportResult,
    RawItem,
    RawOperation,
    SourceType,
)

# Match the start of a named operation. Good enough for query/mutation
# documents; not a full GraphQL grammar (that would need a real lexer).
_OP_RE = re.compile(
    r"\b(query|mutation|subscription)\s+([A-Za-z_][A-Za-z0-9_]*)\b",
)

_DEFAULT_PATH = "/graphql"


def _extract_operations(doc: str) -> list[tuple[str, str]]:
    """Return [(operation_name, operation_text)] from a GraphQL document.

    Uses the positions of named-operation keywords to slice the document
    into one chunk per operation. Anonymous operations (no name) yield a
    single ("anonymous", doc) entry.
    """
    matches = list(_OP_RE.finditer(doc))
    if not matches:
        stripped = doc.strip()
        return [("anonymous", stripped)] if stripped else []
    out: list[tuple[str, str]] = []
    for i, m in enumerate(matches):
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(doc)
        out.append((m.group(2), doc[start:end].strip()))
    return out


def parse_graphql(path: Path, *, host: str | None = None) -> ImportResult:
    """Parse a GraphQL document file into an ImportResult."""
    result = ImportResult(source_file=str(path), source_type=SourceType.GRAPHQL)

    try:
        doc = Path(path).read_text(encoding="utf-8")
    except Exception as exc:  # noqa: BLE001
        result.invalid.append(RawItem(
            source_item_id=str(path),
            raw_reference=None,
            reason=f"could not read file: {exc}",
        ))
        result.build_summary()
        return result

    if not doc.strip():
        result.invalid.append(RawItem(
            source_item_id=str(path),
            raw_reference=None,
            reason="empty GraphQL document",
        ))
        result.build_summary()
        return result

    ops = _extract_operations(doc)
    if not ops:
        result.invalid.append(RawItem(
            source_item_id=str(path),
            raw_reference=None,
            reason="no GraphQL operations found in document",
        ))
        result.build_summary()
        return result

    for name, text in ops:
        result.normalized.append(RawOperation(
            source_type=SourceType.GRAPHQL,
            source_item_id=f"graphql:{name}",
            method="POST",
            path=_DEFAULT_PATH,
            host=host,
            raw_url=_DEFAULT_PATH,
            raw_reference=None,
            headers={"Content-Type": "application/json"},
            query_params={},
            path_params=[],
            body={"query": text, "variables": {}},
            auth={},
            name=name,
        ))

    result.build_summary()
    return result

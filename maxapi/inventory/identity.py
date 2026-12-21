"""Deterministic operation identity for MAXAPI.

An operation's identity is the canonical triple (assessment, host, method, path).
Same triple -> same ID across all re-imports, all sources, all runs. This is
the foundation of cross-source deduplication.

Design notes:
- Assessment-scoped: two assessments can have the same logical API but they
  must not share Operation rows (they are independent assessments).
- Host and method are normalized (case-insensitive) before hashing.
- Path is preserved verbatim (already OpenAPI-style {id} from the parsers).
- SHA-256 truncated to 32 hex chars = 128 bits of collision resistance;
  well beyond any realistic API inventory scale.
"""
from __future__ import annotations

import hashlib


def operation_identity(assessment_id: str, method: str, host: str | None,
                       normalized_path: str) -> str:
    """Stable, deterministic 32-char hex ID for one API operation.

    The same (assessment_id, method, host, normalized_path) always produces
    the same ID. Different assessments produce different IDs even for the
    same logical endpoint.
    """
    canonical = (
        f"{assessment_id}|"
        f"{(host or '').lower()}|"
        f"{method.upper()}|"
        f"{normalized_path}"
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:32]

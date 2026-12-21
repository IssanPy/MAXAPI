"""Insomnia export parser.

Insomnia exports JSON. Recognized shapes:
- Modern (v4+): {"_format": "insomnia", "resources": [...]} where the
  `resources` list contains entries with `_type` ("request", "request_group",
  "workspace", ...). Requests have `method`, `url`, `headers`, ...
- Legacy (v3): {"__export_format": 4, "resources": [...]}

Anything else -> UNSUPPORTED at file level.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from maxapi.parsers.base import ImportResult, RawItem, RawOperation, SourceType

_VALID_METHODS = {
    "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS",
}


def _extract_url(raw_url: Any) -> str | None:
    if isinstance(raw_url, str) and raw_url.strip():
        return raw_url.strip()
    return None


def parse_insomnia(path: Path) -> ImportResult:
    """Parse an Insomnia export JSON. Every resource item gets a disposition."""
    source_file = str(path)
    result = ImportResult(source_file=source_file, source_type=SourceType.INSOMNIA)

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        result.invalid.append(RawItem(
            source_item_id="__file__", raw_reference=str(path),
            reason=f"invalid JSON: {exc}",
        ))
        result.build_summary()
        return result
    except OSError as exc:
        result.invalid.append(RawItem(
            source_item_id="__file__", raw_reference=str(path),
            reason=f"cannot read file: {exc}",
        ))
        result.build_summary()
        return result

    if not isinstance(data, dict):
        result.unsupported.append(RawItem(
            source_item_id="__file__", raw_reference=str(path),
            reason="top-level JSON is not an object",
        ))
        result.build_summary()
        return result

    resources = data.get("resources")
    if not isinstance(resources, list):
        result.unsupported.append(RawItem(
            source_item_id="__file__", raw_reference=str(path),
            reason="not an Insomnia export (missing 'resources' array)",
        ))
        result.build_summary()
        return result

    seen_identities: dict[tuple[str, str, str], str] = {}

    for i, res in enumerate(resources):
        if not isinstance(res, dict):
            result.invalid.append(RawItem(
                source_item_id=f"resources/{i}",
                raw_reference=f"/resources/{i}",
                reason="resource is not an object",
            ))
            continue
        rtype = res.get("_type")
        if rtype != "request":
            # Non-request resources (workspaces, groups, envs) — not source items
            # Skip silently (they are containers, not requests).
            continue

        method_raw = res.get("method")
        if not isinstance(method_raw, str) or method_raw.upper() not in _VALID_METHODS:
            result.invalid.append(RawItem(
                source_item_id=str(res.get("_id") or f"resources/{i}"),
                raw_reference=f"/resources/{i}",
                reason=f"invalid method {method_raw!r}",
            ))
            continue
        method = method_raw.upper()

        url = _extract_url(res.get("url"))
        if not url:
            result.invalid.append(RawItem(
                source_item_id=str(res.get("_id") or f"resources/{i}"),
                raw_reference=f"/resources/{i}",
                reason="request has no URL",
            ))
            continue

        parts = urlsplit(url)
        host = parts.netloc or None
        path_raw = parts.path or "/"
        normalized = path_raw if path_raw.startswith("/") else "/" + path_raw

        identity = (method, host or "", normalized)
        if identity in seen_identities:
            result.duplicate.append(RawItem(
                source_item_id=str(res.get("_id") or f"resources/{i}"),
                raw_reference=f"/resources/{i}",
                reason=f"duplicate of {seen_identities[identity]}",
            ))
            continue
        seen_identities[identity] = str(res.get("_id") or f"resources/{i}")

        headers: dict[str, str] = {}
        for h in (res.get("headers") or []):
            if isinstance(h, dict) and h.get("name"):
                headers[h["name"]] = h.get("value", "")

        body_data: dict | None = None
        if res.get("body"):
            body_data = {"mode": "raw", "raw": res["body"]}

        result.normalized.append(RawOperation(
            source_type=SourceType.INSOMNIA,
            source_item_id=str(res.get("_id") or f"resources/{i}"),
            method=method,
            path=normalized,
            host=host,
            raw_url=url,
            raw_reference=f"/resources/{i}",
            headers=headers,
            query_params={},
            path_params=[],
            body=body_data,
            auth={},
            name=res.get("name"),
        ))

    result.build_summary()
    return result

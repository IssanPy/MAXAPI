"""HAR 1.2 parser.

HAR (HTTP Archive) is produced by browser devtools and Burp/Mitmproxy exports.
A HAR file has the structure:
{
  "log": {
    "version": "1.2",
    "entries": [
      {"request": {"method": "GET", "url": "...", "headers": [...], "queryString": [...]}, ...}
    ]
  }
}

Each entry -> one RawOperation (or duplicate / invalid per contract).
An empty HAR (no entries) is valid with total=0.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from maxapi.parsers.base import (
    ImportResult,
    RawItem,
    RawOperation,
    SourceType,
)

# Same method whitelist as Postman parser
_VALID_METHODS = {
    "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "TRACE", "CONNECT",
}


def _extract_query(url: str, qs_array: list[Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    if isinstance(qs_array, list):
        for q in qs_array:
            if isinstance(q, dict) and q.get("name"):
                out[q["name"]] = q.get("value", "")
    if not out and "?" in url:
        query = url.split("?", 1)[1].split("#", 1)[0]
        for pair in query.split("&"):
            if "=" in pair:
                k, v = pair.split("=", 1)
                out[k] = v
            elif pair:
                out[pair] = ""
    return out


def _extract_headers(headers_array: list[Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    if isinstance(headers_array, list):
        for h in headers_array:
            if isinstance(h, dict) and h.get("name"):
                out[h["name"]] = h.get("value", "")
    return out


def parse_har(path: Path) -> ImportResult:
    """Parse a HAR file. Every entry gets exactly one disposition."""
    source_file = str(path)
    result = ImportResult(source_file=source_file, source_type=SourceType.HAR)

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

    if not isinstance(data, dict) or not isinstance(data.get("log"), dict):
        result.unsupported.append(RawItem(
            source_item_id="__file__", raw_reference=str(path),
            reason="not a HAR document (missing 'log' object)",
        ))
        result.build_summary()
        return result

    log = data["log"]
    entries = log.get("entries")
    if not isinstance(entries, list):
        result.invalid.append(RawItem(
            source_item_id="__file__", raw_reference=str(path),
            reason="HAR 'log.entries' is not an array",
        ))
        result.build_summary()
        return result

    seen_identities: dict[tuple[str, str, str], str] = {}

    for i, entry in enumerate(entries):
        if not isinstance(entry, dict):
            result.invalid.append(RawItem(
                source_item_id=f"entries/{i}",
                raw_reference=f"/log/entries/{i}",
                reason="entry is not an object",
            ))
            continue
        req = entry.get("request")
        if not isinstance(req, dict):
            result.invalid.append(RawItem(
                source_item_id=f"entries/{i}",
                raw_reference=f"/log/entries/{i}",
                reason="entry has no 'request' object",
            ))
            continue

        method_raw = req.get("method")
        if not isinstance(method_raw, str) or method_raw.upper() not in _VALID_METHODS:
            result.invalid.append(RawItem(
                source_item_id=f"entries/{i}",
                raw_reference=f"/log/entries/{i}",
                reason=f"invalid method {method_raw!r}",
            ))
            continue
        method = method_raw.upper()

        url = req.get("url")
        if not isinstance(url, str) or not url.strip():
            result.invalid.append(RawItem(
                source_item_id=f"entries/{i}",
                raw_reference=f"/log/entries/{i}",
                reason="request has no URL",
            ))
            continue

        parts = urlsplit(url)
        host = parts.netloc or None
        raw_path = parts.path or "/"
        # HAR paths already use {id}-style — preserve as-is. Collapse // only.
        normalized = raw_path.strip() or "/"
        if not normalized.startswith("/"):
            normalized = "/" + normalized
        # Path params are not marked in HAR; treat as static path
        path_params: list[str] = []

        identity = (method, host or "", normalized)
        if identity in seen_identities:
            result.duplicate.append(RawItem(
                source_item_id=f"entries/{i}",
                raw_reference=f"/log/entries/{i}",
                reason=f"duplicate of {seen_identities[identity]}",
            ))
            continue
        seen_identities[identity] = f"entries/{i}"

        query_params = _extract_query(url, req.get("queryString"))
        headers = _extract_headers(req.get("headers"))
        body = None
        post_data = req.get("postData")
        if isinstance(post_data, dict):
            body = {
                "mode": "raw",
                "mimeType": post_data.get("mimeType"),
                "raw": post_data.get("text", ""),
            }

        result.normalized.append(RawOperation(
            source_type=SourceType.HAR,
            source_item_id=f"entries/{i}",
            method=method,
            path=normalized,
            host=host,
            raw_url=url,
            raw_reference=f"/log/entries/{i}",
            headers=headers,
            query_params=query_params,
            path_params=path_params,
            body=body,
            auth={},
            name=entry.get("comment") or f"{method} {normalized}",
        ))

    result.build_summary()
    return result

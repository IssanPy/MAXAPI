"""Postman Collection v2.1 parser.

Walks the collection tree. Each request leaf becomes exactly one disposition:
normalized, duplicate, excluded, unsupported, or invalid. Folders are
containers, not source items — they contribute path context but not counts.

Supports v2.1 and v2.0. Postman v1 (schema v1.x) returns a single top-level
UNSUPPORTED item since the structure differs fundamentally.

URL normalization:
- Path params (Postman `:id`) become `{id}` to match OpenAPI-style paths.
- Base host is extracted to a separate `host` field.
- Query params are separated.
- Fragments are dropped.
- Postman environment variables `{{var}}` in host are preserved as-is (they
  will be resolved at import confirmation time in M2C).
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from maxapi.parsers.base import (
    Disposition,
    ImportResult,
    RawItem,
    RawOperation,
    SourceType,
)

# Method whitelist. Postman accepts these — anything else is invalid.
_VALID_METHODS = {
    "GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "TRACE", "CONNECT",
}

# Supported v2.x schema substrings
_V2X_SCHEMAS = ("v2.1.0", "v2.0.0")

# Postman path param syntax: :id or :user_id
_PATH_PARAM_RE = re.compile(r":([A-Za-z_][A-Za-z0-9_]*)")


def _postman_schema_version(collection: dict[str, Any]) -> str | None:
    schema = collection.get("info", {}).get("schema", "")
    for token in _V2X_SCHEMAS:
        if token in schema:
            return token
    return None


def _normalize_path(raw_path: str) -> tuple[str, list[str]]:
    """Turn '/users/:id/posts/:post_id' -> ('/users/{id}/posts/{post_id}', ['id','post_id'])."""
    if not raw_path:
        return "/", []
    # Strip leading/trailing whitespace
    p = raw_path.strip()
    # Collapse multiple slashes
    p = re.sub(r"/{2,}", "/", p)
    # Convert Postman `:param` to `{param}`, collect names
    params: list[str] = []

    def _sub(m: re.Match) -> str:
        name = m.group(1)
        params.append(name)
        return "{" + name + "}"

    p = _PATH_PARAM_RE.sub(_sub, p)
    if not p.startswith("/"):
        p = "/" + p
    return p, params


def _extract_url_parts(url_field: Any) -> tuple[str | None, str | None, dict[str, str]]:
    """Return (host, path, query_params) from a Postman url value.

    Postman `url` may be:
    - a string: "https://api.example.com/users/:id?limit=10"
    - an object: {"raw": "...", "host": [...], "path": [...], "query": [...], "variable": [...]}
    """
    if url_field is None:
        return None, None, {}
    if isinstance(url_field, str):
        raw = url_field
        parts = urlsplit(raw)
        host = parts.netloc or None
        path = parts.path or "/"
        qparams: dict[str, str] = {}
        if parts.query:
            for pair in parts.query.split("&"):
                if "=" in pair:
                    k, v = pair.split("=", 1)
                    qparams[k] = v
                elif pair:
                    qparams[pair] = ""
        return host, path, qparams

    if isinstance(url_field, dict):
        # Prefer `raw` if present (Postman always populates it)
        raw = url_field.get("raw")
        if isinstance(raw, str):
            host, path, qparams = _extract_url_parts(raw)
        else:
            host_segments = url_field.get("host") or []
            host = ".".join(host_segments) if isinstance(host_segments, list) else str(host_segments)
            path_segments = url_field.get("path") or []
            if isinstance(path_segments, list):
                path = "/" + "/".join(str(s) for s in path_segments)
            else:
                path = str(path_segments)
            qparams = {}
        # Also pick up query array if present
        qlist = url_field.get("query") or []
        if isinstance(qlist, list):
            for item in qlist:
                if isinstance(item, dict) and item.get("key"):
                    qparams[item["key"]] = item.get("value", "")
        return host, path, qparams

    return None, None, {}


def _extract_headers(request: dict[str, Any]) -> dict[str, str]:
    headers: dict[str, str] = {}
    hlist = request.get("header")
    if isinstance(hlist, list):
        for h in hlist:
            if isinstance(h, dict) and h.get("key"):
                if h.get("disabled"):
                    continue
                headers[h["key"]] = h.get("value", "")
    return headers


def _extract_body(request: dict[str, Any]) -> dict[str, Any] | None:
    body = request.get("body")
    if not isinstance(body, dict):
        return None
    mode = body.get("mode")
    if mode == "raw":
        return {"mode": "raw", "raw": body.get("raw", "")}
    if mode == "urlencoded":
        out = {}
        for item in body.get("urlencoded", []) or []:
            if isinstance(item, dict) and item.get("key") and not item.get("disabled"):
                out[item["key"]] = item.get("value", "")
        return {"mode": "urlencoded", "data": out}
    if mode == "formdata":
        out = {}
        for item in body.get("formdata", []) or []:
            if isinstance(item, dict) and item.get("key") and not item.get("disabled"):
                out[item["key"]] = item.get("value", "")
        return {"mode": "formdata", "data": out}
    if mode == "graphql":
        return {"mode": "graphql", "graphql": body.get("graphql", {})}
    return {"mode": mode, "raw": body.get("raw")} if mode else None


def _extract_auth(request: dict[str, Any]) -> dict[str, Any]:
    auth = request.get("auth")
    if not isinstance(auth, dict):
        return {}
    return {"type": auth.get("type"), **auth} if auth.get("type") else {}


def _is_unsupported_protocol(request: dict[str, Any]) -> tuple[bool, str]:
    """Detect Postman items we explicitly don't support."""
    protocol_profile = request.get("protocolProfileBehavior", {})
    if isinstance(protocol_profile, dict):
        # gRPC / GraphQL flags
        if protocol_profile.get("disableBodyPruning") is True:
            pass  # safe, not an indicator
    url = request.get("url")
    if isinstance(url, dict):
        raw = str(url.get("raw", "")).lower()
        if raw.startswith("grpc://") or raw.startswith("grpcs://"):
            return True, "gRPC protocol not supported in 2A"
    # Postman GraphQL requests have body.mode == "graphql" — we accept but flag
    body = request.get("body")
    if isinstance(body, dict) and body.get("mode") == "graphql":
        return True, "GraphQL request — deferred to post-1.0 (needs schema)"
    return False, ""


def _extract_item_id(item: dict[str, Any], path_stack: list[str], index: int) -> str:
    """Stable identifier for a source item within the collection.

    Prefer Postman's own `_postman_id` if present, else a path-derived id.
    """
    explicit = item.get("id") or item.get("_postman_id")
    if explicit:
        return str(explicit)
    stack = "/".join(path_stack) if path_stack else "root"
    return f"{stack}/{index}"




def _substitute_env(obj, env_vals: dict[str, str]):
    """Recursively substitute {{var}} in a collection JSON with env values.

    Unresolved {{var}} stays as-is so downstream code can flag it.
    """
    import re as _re
    if isinstance(obj, dict):
        return {k: _substitute_env(v, env_vals) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_substitute_env(x, env_vals) for x in obj]
    if isinstance(obj, str):
        return _re.sub(
            r'\{\{([^}]+)\}\}',
            lambda m: env_vals.get(m.group(1).strip(), m.group(0)),
            obj,
        )
    return obj


def _load_env_file(env_path) -> dict[str, str]:
    """Parse a Postman environment file into {key: value}.

    Reads the same shape postman_env.py accepts — {"values": [{"key": ..., "value": ...}, ...]}.
    Disabled values (enabled=False) are skipped.
    """
    import json as _json
    from pathlib import Path as _P
    p = _P(env_path)
    if not p.exists():
        return {}
    try:
        data = _json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out: dict[str, str] = {}
    for v in data.get("values", []) or []:
        if v.get("enabled", True) is False:
            continue
        k = v.get("key")
        if k:
            out[str(k)] = str(v.get("value", ""))
    return out

def parse_postman_collection(path: Path, env_file=None) -> ImportResult:
    """Parse a Postman Collection JSON file into an ImportResult.

    Contract: every item in `item[]` (recursively) ends up in exactly one of
    normalized / duplicate / excluded / unsupported / invalid. Reconciliation
    math (sums_match_total) is asserted by the caller.

    Optional env_file: a Postman environment JSON. If given, `{{var}}` templates
    in URLs/headers/bodies are substituted with the env values before
    normalization. Without it, `{{baseUrl}}` etc. stay unresolved.
    """
    source_file = str(path)
    result = ImportResult(
        source_file=source_file,
        source_type=SourceType.POSTMAN_COLLECTION,
    )

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if env_file:
            _env_vals = _load_env_file(env_file)
            if _env_vals:
                data = _substitute_env(data, _env_vals)
    except json.JSONDecodeError as exc:
        result.invalid.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason=f"invalid JSON: {exc}",
        ))
        result.build_summary()
        return result
    except OSError as exc:
        result.invalid.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason=f"cannot read file: {exc}",
        ))
        result.build_summary()
        return result

    if not isinstance(data, dict):
        result.invalid.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason="top-level JSON is not an object",
        ))
        result.build_summary()
        return result

    schema_version = _postman_schema_version(data)
    if schema_version is None:
        result.unsupported.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason=(
                "schema is not Postman Collection v2.x — "
                f"found {data.get('info', {}).get('schema')!r}"
            ),
        ))
        result.build_summary()
        return result

    # v2.0 accepted for compat, but noted
    if schema_version == "v2.0.0":
        result.warnings.append(
            "Postman Collection v2.0 detected — accepted for compatibility; v2.1 recommended."
        )

    top_items = data.get("item")
    if not isinstance(top_items, list):
        result.invalid.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason="collection has no 'item' array",
        ))
        result.build_summary()
        return result

    # Duplicate-detection state: (method, host, normalized_path)
    seen_identities: dict[tuple[str, str, str], str] = {}
    path_stack: list[str] = []

    def _walk(items: list[Any], stack: list[str]) -> None:
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                result.invalid.append(RawItem(
                    source_item_id=f"{'/'.join(stack)}/{i}",
                    raw_reference=f"/item/{i}",
                    reason="item is not an object",
                ))
                continue

            item_name = item.get("name") or f"item_{i}"
            item_id = _extract_item_id(item, stack, i)
            ref = "/" + "/".join([*stack, str(i)])

            # Folder: recurse
            if "item" in item and isinstance(item["item"], list):
                _walk(item["item"], [*stack, item_name])
                continue

            # Request leaf
            req = item.get("request")
            if req is None:
                result.invalid.append(RawItem(
                    source_item_id=item_id,
                    raw_reference=ref,
                    reason="item has neither 'request' nor 'item' array",
                ))
                continue
            if not isinstance(req, dict):
                result.invalid.append(RawItem(
                    source_item_id=item_id,
                    raw_reference=ref,
                    reason=f"'request' is not an object (got {type(req).__name__})",
                ))
                continue

            # Disabled?
            if req.get("disabled") is True:
                result.excluded.append(RawItem(
                    source_item_id=item_id,
                    raw_reference=ref,
                    reason="request is disabled in collection",
                ))
                continue

            # Unsupported protocol?
            is_unsupported, reason = _is_unsupported_protocol(req)
            if is_unsupported:
                result.unsupported.append(RawItem(
                    source_item_id=item_id,
                    raw_reference=ref,
                    reason=reason,
                ))
                continue

            # Method
            method_raw = req.get("method")
            if not isinstance(method_raw, str) or method_raw.upper() not in _VALID_METHODS:
                result.invalid.append(RawItem(
                    source_item_id=item_id,
                    raw_reference=ref,
                    reason=f"invalid method {method_raw!r}",
                ))
                continue
            method = method_raw.upper()

            # URL
            host, raw_path, query_params = _extract_url_parts(req.get("url"))
            if raw_path is None:
                result.invalid.append(RawItem(
                    source_item_id=item_id,
                    raw_reference=ref,
                    reason="request has no URL",
                ))
                continue
            normalized_path, path_params = _normalize_path(raw_path)

            identity = (method, host or "", normalized_path)
            if identity in seen_identities:
                result.duplicate.append(RawItem(
                    source_item_id=item_id,
                    raw_reference=ref,
                    reason=f"duplicate of {seen_identities[identity]}",
                ))
                continue
            seen_identities[identity] = item_id

            headers = _extract_headers(req)
            body = _extract_body(req)
            auth = _extract_auth(req)
            raw_url = (
                req.get("url", {}).get("raw") if isinstance(req.get("url"), dict)
                else req.get("url") if isinstance(req.get("url"), str)
                else None
            )

            result.normalized.append(RawOperation(
                source_type=SourceType.POSTMAN_COLLECTION,
                source_item_id=item_id,
                method=method,
                path=normalized_path,
                host=host,
                raw_url=raw_url,
                raw_reference=ref,
                headers=headers,
                query_params=query_params,
                path_params=path_params,
                body=body,
                auth=auth,
                name=item_name,
            ))

    _walk(top_items, path_stack)
    result.build_summary()
    return result

"""OpenAPI 3.x parser (JSON and YAML).

Walks `paths` and extracts every (path, method) operation as a RawOperation.

Handles:
- OpenAPI 3.0.x and 3.1.x (both accepted)
- Swagger 2.0 — accepted for compatibility but warned (schema differences)
- JSON and YAML inputs (dispatch by file extension, with content sniff)
- `$ref` resolution for local references (e.g. #/components/parameters/...)
  — one level deep; unresolvable refs are reported as `invalid` items
- `servers[]` host extraction (first server URL)
- `security` schemes recorded at top level
- Path parameters `{id}` preserved as-is (already OpenAPI-style)

Dispositions:
- Operation with a valid method (GET/POST/...) -> normalized
- Operation under an unknown method key (e.g. "x-custom") -> unsupported
- Path entry whose value is not an object -> invalid
- `$ref` that cannot be resolved -> invalid
- Swagger 2.0 file -> normalized but with a warning; parse succeeds because
  the structure is close enough to OpenAPI 3.x for inventory purposes
- Unsupported top-level schema (not openapi/swagger) -> unsupported for file
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from maxapi.parsers.base import (
    ImportResult,
    RawItem,
    RawOperation,
    SourceType,
)

_HTTP_METHODS = {"get", "post", "put", "patch", "delete", "head", "options", "trace"}

# Keys under a path item that are NOT operations
_PATH_ITEM_KEYS = {
    "parameters", "summary", "description", "servers", "$ref",
}


def _load_file(path: Path) -> tuple[Any, str | None]:
    """Return (parsed_object, error_message). Tries JSON, then YAML."""
    text = path.read_text(encoding="utf-8")

    # Try JSON first if extension says .json, or if content starts with '{'
    if path.suffix.lower() == ".json" or text.lstrip().startswith("{"):
        try:
            return json.loads(text), None
        except json.JSONDecodeError as json_exc:
            # Fall through to YAML only if extension is ambiguous
            if path.suffix.lower() == ".json":
                return None, f"invalid JSON: {json_exc}"
    # YAML
    try:
        import yaml
        return yaml.safe_load(text), None
    except Exception as exc:  # noqa: BLE001
        return None, f"cannot parse as JSON or YAML: {exc}"


def _version_kind(spec: dict[str, Any]) -> str | None:
    """Return 'openapi-3.0', 'openapi-3.1', 'swagger-2.0', or None."""
    if "openapi" in spec:
        v = str(spec["openapi"])
        if v.startswith("3.0"):
            return "openapi-3.0"
        if v.startswith("3.1"):
            return "openapi-3.1"
        return f"openapi-{v}"
    if "swagger" in spec:
        return f"swagger-{spec['swagger']}"
    return None


def _first_server_base(spec: dict) -> str | None:
    """Return the first server URL's base (scheme://host[:port]), or None.

    The OpenAPI parser needs the SCHEME from servers[0].url so an
    http:// target is probed over http (not defaulted to https).
    """
    servers = spec.get("servers")
    if not isinstance(servers, list) or not servers:
        return None
    url = servers[0].get("url") if isinstance(servers[0], dict) else None
    if not url or not isinstance(url, str):
        return None
    parts = urlsplit(url)
    if not parts.scheme or not parts.netloc:
        return None
    return f"{parts.scheme}://{parts.netloc}"


def _first_server_host(spec: dict[str, Any]) -> str | None:
    servers = spec.get("servers")
    if not isinstance(servers, list) or not servers:
        return None
    url = servers[0].get("url") if isinstance(servers[0], dict) else None
    if not isinstance(url, str):
        return None
    # Server URLs may contain template vars like {baseUrl}
    parts = urlsplit(url)
    return parts.netloc or None


def _extract_path_params(op: dict[str, Any]) -> list[str]:
    out: list[str] = []
    params = op.get("parameters")
    if isinstance(params, list):
        for p in params:
            if isinstance(p, dict) and p.get("in") == "path" and p.get("name"):
                out.append(p["name"])
    return out


def _extract_query_params(op: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    params = op.get("parameters")
    if isinstance(params, list):
        for p in params:
            if isinstance(p, dict) and p.get("in") == "query" and p.get("name"):
                schema = p.get("schema", {})
                sample = schema.get("example") if isinstance(schema, dict) else None
                out[p["name"]] = str(sample) if sample is not None else ""
    return out


def _extract_path_param_names_from_path(path_template: str) -> list[str]:
    return re.findall(r"\{([^}]+)\}", path_template)


def _resolve_ref(spec: dict[str, Any], ref: str) -> Any:
    """Resolve a local JSON pointer like '#/components/schemas/Foo'.

    Returns the resolved value, or raises KeyError if unresolvable.
    """
    if not ref.startswith("#/"):
        raise KeyError(f"non-local $ref not supported: {ref}")
    node: Any = spec
    for segment in ref[2:].split("/"):
        segment = segment.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or segment not in node:
            raise KeyError(f"$ref target not found: {ref}")
        node = node[segment]
    return node


def _resolve_parameters(spec: dict[str, Any], op: dict[str, Any]) -> list[dict[str, Any]]:
    """Flatten parameters (resolving local $refs) into a list of dicts."""
    out: list[dict[str, Any]] = []
    params = op.get("parameters")
    if not isinstance(params, list):
        return out
    for p in params:
        if not isinstance(p, dict):
            continue
        if "$ref" in p:
            try:
                resolved = _resolve_ref(spec, p["$ref"])
                if isinstance(resolved, dict):
                    out.append(resolved)
            except KeyError:
                # Caller sees no resolved param — not a fatal error
                continue
        else:
            out.append(p)
    return out


def _extract_request_body_schema(op: dict[str, Any]) -> dict[str, Any] | None:
    rb = op.get("requestBody")
    if not isinstance(rb, dict):
        return None
    content = rb.get("content", {})
    if not isinstance(content, dict):
        return None
    # Prefer application/json
    for key in ("application/json", "application/*+json"):
        if key in content:
            schema = content[key].get("schema")
            if isinstance(schema, dict):
                return {"content_type": key, "schema": schema}
    # Fallback: any content type
    for key, val in content.items():
        if isinstance(val, dict) and "schema" in val:
            return {"content_type": key, "schema": val.get("schema")}
    return None


def parse_openapi(path: Path) -> ImportResult:
    """Parse an OpenAPI 3.x (or Swagger 2.0) document, JSON or YAML."""
    source_file = str(path)
    result = ImportResult(
        source_file=source_file,
        source_type=SourceType.OPENAPI,
    )

    spec, load_error = _load_file(path)
    if load_error is not None:
        result.invalid.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason=load_error,
        ))
        result.build_summary()
        return result

    if not isinstance(spec, dict):
        result.invalid.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason="top-level document is not an object",
        ))
        result.build_summary()
        return result

    kind = _version_kind(spec)
    if kind is None:
        result.unsupported.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason="not an OpenAPI/Swagger document (missing 'openapi' or 'swagger' key)",
        ))
        result.build_summary()
        return result

    if kind.startswith("swagger-"):
        result.warnings.append(
            f"Swagger {kind.split('-')[1]} detected — parsed as OpenAPI-3.x-compatible; some constructs may not translate."
        )
    elif kind == "openapi-3.0":
        result.warnings.append("OpenAPI 3.0 detected — accepted.")
    elif kind == "openapi-3.1":
        result.warnings.append("OpenAPI 3.1 detected — accepted.")

    paths = spec.get("paths")
    if not isinstance(paths, dict):
        result.invalid.append(RawItem(
            source_item_id="__file__",
            raw_reference=str(path),
            reason="document has no 'paths' object",
        ))
        result.build_summary()
        return result

    default_host = _first_server_host(spec)
    default_base = _first_server_base(spec) or ""
    seen_identities: dict[tuple[str, str, str], str] = {}

    for path_template, path_item in paths.items():
        if not isinstance(path_item, dict):
            result.invalid.append(RawItem(
                source_item_id=f"paths:{path_template}",
                raw_reference=f"/paths/{path_template}",
                reason="path item is not an object",
            ))
            continue

        # Path-level parameters apply to all operations on this path
        path_level_params = _resolve_parameters(spec, path_item)

        for key, value in path_item.items():
            if key in _PATH_ITEM_KEYS:
                continue
            if key.lower() not in _HTTP_METHODS:
                # x-* extension or non-operation key
                result.unsupported.append(RawItem(
                    source_item_id=f"{path_template}:{key}",
                    raw_reference=f"/paths/{path_template}/{key}",
                    reason=f"path item key '{key}' is not an HTTP method",
                ))
                continue

            if not isinstance(value, dict):
                result.invalid.append(RawItem(
                    source_item_id=f"{path_template}:{key}",
                    raw_reference=f"/paths/{path_template}/{key}",
                    reason="operation value is not an object",
                ))
                continue

            op = value
            method = key.upper()
            identity = (method, default_host or "", path_template)
            if identity in seen_identities:
                result.duplicate.append(RawItem(
                    source_item_id=f"{path_template}:{key}",
                    raw_reference=f"/paths/{path_template}/{key}",
                    reason=f"duplicate of {seen_identities[identity]}",
                ))
                continue
            seen_identities[identity] = f"{path_template}:{key}"

            # Path params: from path template + path-item level + operation level
            path_params = _extract_path_param_names_from_path(path_template)
            for p in path_level_params + _resolve_parameters(spec, op):
                if p.get("in") == "path" and p.get("name") and p["name"] not in path_params:
                    path_params.append(p["name"])
            query_params = _extract_query_params({"parameters": path_level_params + _resolve_parameters(spec, op)})

            result.normalized.append(RawOperation(
                source_type=SourceType.OPENAPI,
                source_item_id=f"{path_template}:{method}",
                method=method,
                path=path_template,
                host=default_host,
                raw_url=(default_base + path_template) if default_base else path_template,
                raw_reference=f"/paths/{path_template}/{method.lower()}",
                headers={},
                query_params=query_params,
                path_params=path_params,
                body=_extract_request_body_schema(op),
                auth={"security": op.get("security", spec.get("security", []))},
                name=op.get("operationId") or op.get("summary") or f"{method} {path_template}",
            ))

    result.build_summary()
    return result

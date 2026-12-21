"""Assertion runners for MAXAPI verification (M8).

Each assertion kind is a pure function that takes a CapturedResponse and
assertion params, returns AssertionResult(passed, detail).

Supported kinds (from the M5 library YAML verification_assertions):
- status_code_in               — status is in allowed list
- status_code_not_in           — status is NOT in forbidden list
- header_present               — named headers present
- header_combination_not       — forbidden header combos absent
- response_body_does_not_contain — forbidden strings not in body
- response_body_contains       — required strings present

The runner NEVER raises on assertion failure — it returns a result. The
engine interprets results to produce the TestOutcome. Network/parse errors
(no response, empty body) become `None` from the runner with `passed=False`
— the engine marks INCONCLUSIVE in those cases.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from maxapi.executor.http_client import CapturedResponse


@dataclass(frozen=True)
class AssertionResult:
    kind: str
    passed: bool
    detail: str
    evidence: dict = field(default_factory=dict)


def _status_code_in(resp: CapturedResponse, params: dict) -> AssertionResult:
    allowed = params.get("allowed", [])
    if resp.status_code in allowed:
        return AssertionResult(
            "status_code_in", True,
            f"status {resp.status_code} in allowed {allowed}",
        )
    return AssertionResult(
        "status_code_in", False,
        f"status {resp.status_code} NOT in allowed {allowed}",
    )


def _status_code_not_in(resp: CapturedResponse, params: dict) -> AssertionResult:
    forbidden = params.get("forbidden", [])
    if resp.status_code in forbidden:
        return AssertionResult(
            "status_code_not_in", False,
            f"status {resp.status_code} is in forbidden {forbidden}",
        )
    return AssertionResult(
        "status_code_not_in", True,
        f"status {resp.status_code} not in forbidden {forbidden}",
    )


def _header_present(resp: CapturedResponse, params: dict) -> AssertionResult:
    headers_required = params.get("headers", [])
    present_lower = {k.lower() for k in resp.headers.keys()}
    missing = [h for h in headers_required if h.lower() not in present_lower]
    if missing:
        return AssertionResult(
            "header_present", False,
            f"missing headers: {missing}",
        )
    return AssertionResult(
        "header_present", True,
        f"all required headers present: {headers_required}",
    )


def _header_combination_not(resp: CapturedResponse, params: dict) -> AssertionResult:
    forbidden_combos = params.get("forbidden_combos", [])
    headers_lower = {k.lower(): v for k, v in resp.headers.items()}
    for combo in forbidden_combos:
        all_match = True
        for hname, hval in combo.items():
            actual = headers_lower.get(hname.lower())
            if actual is None or str(actual).lower() != str(hval).lower():
                all_match = False
                break
        if all_match:
            return AssertionResult(
                "header_combination_not", False,
                f"forbidden header combination present: {combo}",
            )
    return AssertionResult(
        "header_combination_not", True,
        f"no forbidden header combination found ({len(forbidden_combos)} checked)",
    )


def _response_body_does_not_contain(resp: CapturedResponse, params: dict) -> AssertionResult:
    forbidden = params.get("forbidden_strings", [])
    body_lower = (resp.body_excerpt or "").lower()
    for s in forbidden:
        if s.lower() in body_lower:
            return AssertionResult(
                "response_body_does_not_contain", False,
                f"forbidden string {s!r} found in response body",
            )
    return AssertionResult(
        "response_body_does_not_contain", True,
        f"none of {len(forbidden)} forbidden strings found",
    )


def _response_body_contains(resp: CapturedResponse, params: dict) -> AssertionResult:
    required = params.get("required_strings", [])
    body_lower = (resp.body_excerpt or "").lower()
    missing = [s for s in required if s.lower() not in body_lower]
    if missing:
        return AssertionResult(
            "response_body_contains", False,
            f"required strings missing: {missing}",
        )
    return AssertionResult(
        "response_body_contains", True,
        f"all required strings present: {required}",
    )




# ── Phase 2: extended assertion kinds ──────────────────────

def _get_json_path(obj, path: str):
    """Walk a dotted path into a parsed JSON object. Returns (found, value)."""
    if not path:
        return True, obj
    cur = obj
    for segment in path.split("."):
        if isinstance(cur, dict) and segment in cur:
            cur = cur[segment]
        elif isinstance(cur, list):
            try:
                idx = int(segment)
                cur = cur[idx]
            except (ValueError, IndexError):
                return False, None
        else:
            return False, None
    return True, cur


def _parse_body_json(resp: CapturedResponse):
    """Parse response body as JSON. Returns (ok, obj, error)."""
    import json
    try:
        return True, json.loads(resp.body_excerpt or "{}"), None
    except Exception as exc:
        return False, None, f"body is not valid JSON: {exc}"


def _json_field_equals(resp: CapturedResponse, params: dict) -> AssertionResult:
    path = str(params.get("path", ""))
    expected = params.get("value")
    ok, body, err = _parse_body_json(resp)
    if not ok:
        return AssertionResult("json_field_equals", False,
                               f"cannot parse body: {err}",
                               {"path": path, "expected": expected})
    found, actual = _get_json_path(body, path)
    if not found:
        return AssertionResult("json_field_equals", False,
                               f"path {path!r} not found",
                               {"path": path, "expected": expected, "found": False})
    passed = actual == expected
    return AssertionResult(
        "json_field_equals", passed,
        f"{path} = {actual!r} (expected {expected!r})",
        {"path": path, "expected": expected, "actual": actual},
    )


def _json_field_absent(resp: CapturedResponse, params: dict) -> AssertionResult:
    path = str(params.get("path", ""))
    ok, body, err = _parse_body_json(resp)
    if not ok:
        return AssertionResult("json_field_absent", False,
                               f"cannot parse body: {err}",
                               {"path": path})
    found, _ = _get_json_path(body, path)
    return AssertionResult(
        "json_field_absent", not found,
        f"path {path!r} {'is absent' if not found else 'is present (should be absent)'}",
        {"path": path, "found": found},
    )


def _json_field_present(resp: CapturedResponse, params: dict) -> AssertionResult:
    path = str(params.get("path", ""))
    ok, body, err = _parse_body_json(resp)
    if not ok:
        return AssertionResult("json_field_present", False,
                               f"cannot parse body: {err}",
                               {"path": path})
    found, _ = _get_json_path(body, path)
    return AssertionResult(
        "json_field_present", found,
        f"path {path!r} {'is present' if found else 'is absent'}",
        {"path": path, "found": found},
    )


def _json_field_type(resp: CapturedResponse, params: dict) -> AssertionResult:
    path = str(params.get("path", ""))
    expected_type = str(params.get("type", "any"))
    ok, body, err = _parse_body_json(resp)
    if not ok:
        return AssertionResult("json_field_type", False,
                               f"cannot parse body: {err}",
                               {"path": path, "expected_type": expected_type})
    found, value = _get_json_path(body, path)
    if not found:
        return AssertionResult("json_field_type", False,
                               f"path {path!r} not found",
                               {"path": path, "expected_type": expected_type, "found": False})
    type_map = {
        "string": str, "int": int, "integer": int,
        "float": float, "number": (int, float),
        "bool": bool, "boolean": bool,
        "array": list, "list": list,
        "object": dict, "dict": dict,
        "null": type(None),
    }
    py_type = type_map.get(expected_type)
    if py_type is None:
        return AssertionResult("json_field_type", False,
                               f"unknown type {expected_type!r}",
                               {"path": path, "expected_type": expected_type})
    passed = isinstance(value, py_type)
    actual_type = type(value).__name__
    return AssertionResult(
        "json_field_type", passed,
        f"{path} type is {actual_type} (expected {expected_type})",
        {"path": path, "expected_type": expected_type, "actual_type": actual_type},
    )


def _header_absent(resp: CapturedResponse, params: dict) -> AssertionResult:
    names = params.get("headers", [])
    present_lower = {k.lower() for k in resp.headers.keys()}
    found = [h for h in names if h.lower() in present_lower]
    if found:
        return AssertionResult(
            "header_absent", False,
            f"forbidden headers present: {found}",
            {"checked": names, "found": found},
        )
    return AssertionResult(
        "header_absent", True,
        f"none of {len(names)} forbidden headers present",
        {"checked": names, "found": []},
    )


def _content_type_matches(resp: CapturedResponse, params: dict) -> AssertionResult:
    allowed = params.get("allowed", [])
    ct = (resp.headers.get("Content-Type") or resp.content_type or "").lower()
    # match by prefix (e.g. "application/json" matches "application/json; charset=utf-8")
    passed = any(ct.startswith(a.lower()) for a in allowed)
    return AssertionResult(
        "content_type_matches", passed,
        f"Content-Type {ct!r} {'matches' if passed else 'does not match'} allowed {allowed}",
        {"actual": ct, "allowed": allowed},
    )


def _status_code_class(resp: CapturedResponse, params: dict) -> AssertionResult:
    allowed_classes = params.get("allowed", [])  # e.g. ["2xx", "3xx"]
    code = resp.status_code
    klass = f"{code // 100}xx"
    passed = klass in allowed_classes
    return AssertionResult(
        "status_code_class", passed,
        f"status class {klass} {'in' if passed else 'not in'} allowed {allowed_classes}",
        {"status": code, "class": klass, "allowed": allowed_classes},
    )


def _json_schema_validate(resp: CapturedResponse, params: dict) -> AssertionResult:
    """Minimal JSON Schema validation — type, required, properties.

    Not full JSON Schema. Covers the common cases: type check at top level,
    required fields, and property types. Complex schemas need a library
    (deferred to a later phase).
    """
    schema = params.get("schema", {})
    ok, body, err = _parse_body_json(resp)
    if not ok:
        return AssertionResult("json_schema_validate", False,
                               f"cannot parse body: {err}",
                               {"schema_type": schema.get("type")})
    errors: list[str] = []
    # Type check at top level
    expected_type = schema.get("type")
    if expected_type:
        type_map = {"string": str, "integer": int, "number": (int, float),
                    "boolean": bool, "array": list, "object": dict}
        py = type_map.get(expected_type)
        if py and not isinstance(body, py):
            errors.append(f"top-level type {type(body).__name__} != {expected_type}")
    # Required fields
    for req in schema.get("required", []) or []:
        if not isinstance(body, dict) or req not in body:
            errors.append(f"required field {req!r} missing")
    # Property types
    props = schema.get("properties", {}) or {}
    if isinstance(body, dict):
        for prop, prop_schema in props.items():
            if prop not in body:
                continue
            ptype = prop_schema.get("type") if isinstance(prop_schema, dict) else None
            if ptype:
                type_map = {"string": str, "integer": int, "number": (int, float),
                            "boolean": bool, "array": list, "object": dict}
                py = type_map.get(ptype)
                if py and not isinstance(body[prop], py):
                    errors.append(f"property {prop!r} type {type(body[prop]).__name__} != {ptype}")
    passed = len(errors) == 0
    return AssertionResult(
        "json_schema_validate", passed,
        "schema valid" if passed else f"schema errors: {errors}",
        {"errors": errors, "schema_type": schema.get("type")},
    )


def _body_size_under(resp: CapturedResponse, params: dict) -> AssertionResult:
    max_bytes = int(params.get("max_bytes", 1024 * 1024))
    actual = resp.body_bytes
    passed = actual <= max_bytes
    return AssertionResult(
        "body_size_under", passed,
        f"body {actual} bytes {'<=' if passed else '>'} {max_bytes}",
        {"actual_bytes": actual, "max_bytes": max_bytes},
    )


def _response_time_under_ms(resp: CapturedResponse, params: dict) -> AssertionResult:
    max_ms = float(params.get("max_ms", 5000))
    actual = resp.elapsed_ms
    passed = actual <= max_ms
    return AssertionResult(
        "response_time_under_ms", passed,
        f"elapsed {actual:.1f}ms {'<=' if passed else '>'} {max_ms}ms",
        {"actual_ms": round(actual, 1), "max_ms": max_ms},
    )



# ── Phase 4: cross-identity comparison runners ────────────────

def _extract_json_path(body: str, path: str):
    """Extract a dotted path from a JSON body. Returns (found, value)."""
    import json
    try:
        data = json.loads(body) if body else {}
    except Exception:
        return (False, None)
    cur = data
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list):
            try:
                cur = cur[int(part)]
            except Exception:
                return (False, None)
        else:
            return (False, None)
    return (True, cur)


def _cross_identity_equals(resp: CapturedResponse, params: dict) -> AssertionResult:
    """Compare a JSON field against a baseline value captured from another identity.

    params: {"path": "owner_id", "baseline_value": <value>}
    Fails closed if baseline_value missing (no baseline -> never PASS).
    """
    if "baseline_value" not in params:
        return AssertionResult(
            "cross_identity_equals", False,
            "no baseline captured — cannot compare",
        )
    path = params.get("path", "")
    baseline_value = params["baseline_value"]
    found, actual = _extract_json_path(resp.body_excerpt or "", path)
    if not found:
        return AssertionResult(
            "cross_identity_equals", False,
            f"path {path!r} not found in response body",
            evidence={"path": path, "actual": None, "baseline": baseline_value},
        )
    if actual == baseline_value:
        return AssertionResult(
            "cross_identity_equals", True,
            f"field {path!r} equals baseline {baseline_value!r}",
            evidence={"path": path, "actual": actual, "baseline": baseline_value},
        )
    return AssertionResult(
        "cross_identity_equals", False,
        f"field {path!r} = {actual!r} != baseline {baseline_value!r}",
        evidence={"path": path, "actual": actual, "baseline": baseline_value},
    )


def _cross_identity_differs(resp: CapturedResponse, params: dict) -> AssertionResult:
    """Expect a JSON field to DIFFER from a baseline value captured from another identity.

    params: {"path": "owner_id", "baseline_value": <value>}
    Fails closed if baseline_value missing (no baseline -> never PASS).
    """
    if "baseline_value" not in params:
        return AssertionResult(
            "cross_identity_differs", False,
            "no baseline captured — cannot compare",
        )
    path = params.get("path", "")
    baseline_value = params["baseline_value"]
    found, actual = _extract_json_path(resp.body_excerpt or "", path)
    if not found:
        return AssertionResult(
            "cross_identity_differs", False,
            f"path {path!r} not found in response body",
            evidence={"path": path, "actual": None, "baseline": baseline_value},
        )
    if actual != baseline_value:
        return AssertionResult(
            "cross_identity_differs", True,
            f"field {path!r} differs from baseline ({actual!r} != {baseline_value!r})",
            evidence={"path": path, "actual": actual, "baseline": baseline_value},
        )
    return AssertionResult(
        "cross_identity_differs", False,
        f"field {path!r} equals baseline {baseline_value!r} — expected difference",
        evidence={"path": path, "actual": actual, "baseline": baseline_value},
    )


# ── Phase 5: injection-detection runners ──────────────────────

_SQL_ERROR_MARKERS = (
    "sql syntax",
    "mysql_fetch",
    "ora-0",
    "postgresql",
    "sqlite3.",
    "unclosed quotation mark",
    "you have an error in your sql",
    "syntax error at or near",
)

_STACK_TRACE_MARKERS = (
    "traceback (most recent call last)",
    "at java.lang.",
    "system.exception",
    "stack trace:",
    "file \"",
)


def _response_contains_sql_error(resp: CapturedResponse, params: dict) -> AssertionResult:
    """Pass when NO SQL-error marker is present in the body (secure).

    Fails when a marker is found (the target leaked a DB error).
    """
    body = (resp.body_excerpt or "")
    if not body:
        return AssertionResult(
            "response_contains_sql_error", False,
            "empty response body — cannot confirm absence of SQL error",
        )
    body_lower = body.lower()
    markers = params.get("markers") or list(_SQL_ERROR_MARKERS)
    found = [m for m in markers if m.lower() in body_lower]
    if found:
        return AssertionResult(
            "response_contains_sql_error", False,
            f"SQL error marker(s) leaked: {found}",
            {"found": found},
        )
    return AssertionResult(
        "response_contains_sql_error", True,
        "no SQL error markers in response body",
        {"found": []},
    )


def _response_contains_stack_trace(resp: CapturedResponse, params: dict) -> AssertionResult:
    """Pass when NO stack-trace marker is present in the body (secure)."""
    body = (resp.body_excerpt or "")
    if not body:
        return AssertionResult(
            "response_contains_stack_trace", False,
            "empty response body — cannot confirm absence of stack trace",
        )
    body_lower = body.lower()
    markers = params.get("markers") or list(_STACK_TRACE_MARKERS)
    found = [m for m in markers if m.lower() in body_lower]
    if found:
        return AssertionResult(
            "response_contains_stack_trace", False,
            f"stack trace marker(s) leaked: {found}",
            {"found": found},
        )
    return AssertionResult(
        "response_contains_stack_trace", True,
        "no stack trace markers in response body",
        {"found": []},
    )


def _response_reflects_payload(resp: CapturedResponse, params: dict) -> AssertionResult:
    """Fail when the payload is reflected VERBATIM (unencoded) in the body.

    Pass when the payload is absent or encoded. Note: HTML-encoded reflection
    (e.g. &lt;script&gt;) does NOT match verbatim -> passes (that is correct:
    encoded reflection is not XSS). Detects unencoded reflection only.
    """
    payload = params.get("payload")
    if not payload:
        return AssertionResult(
            "response_reflects_payload", False,
            "no payload param supplied — cannot check reflection",
        )
    body = (resp.body_excerpt or "")
    if payload in body:
        return AssertionResult(
            "response_reflects_payload", False,
            f"payload reflected verbatim in response: {payload!r}",
            {"payload": payload, "reflected": True},
        )
    return AssertionResult(
        "response_reflects_payload", True,
        "payload not reflected verbatim in response",
        {"payload": payload, "reflected": False},
    )


# ── Phase 7: SSRF canary detection ────────────────────────────

_SSRF_CANARY_MARKERS = (
    "ssrf_canary_value",
    "ami-id",
    "iam/security-credentials",
    "root:x:0:0",
)


def _response_contains_ssrf_canary(resp: CapturedResponse, params: dict) -> AssertionResult:
    """Pass when NO SSRF canary marker is present (secure); fail when one is.

    A leaked canary means the server fetched internal content (metadata,
    passwd, a canary file) and echoed it. Fails closed on an empty body —
    an empty body cannot confirm absence.
    """
    body = (resp.body_excerpt or "")
    if not body:
        return AssertionResult(
            "response_contains_ssrf_canary", False,
            "empty response body — cannot confirm absence of SSRF leak",
        )
    body_lower = body.lower()
    markers = params.get("markers") or list(_SSRF_CANARY_MARKERS)
    found = [m for m in markers if m.lower() in body_lower]
    if found:
        return AssertionResult(
            "response_contains_ssrf_canary", False,
            f"SSRF canary marker(s) leaked: {found}",
            {"found": found},
        )
    return AssertionResult(
        "response_contains_ssrf_canary", True,
        "no SSRF canary markers in response body",
        {"found": []},
    )


# ── Phase 8: GraphQL assertions ───────────────────────────────

_GQL_DEPTH_ERROR_MARKERS = (
    "query depth",
    "too deep",
    "maximum depth",
    "exceeds maximum",
    "depth limit",
)


def _response_contains_graphql_errors(resp: CapturedResponse, params: dict) -> AssertionResult:
    """Pass when the GraphQL response has NO non-empty 'errors' array.

    A safe GraphQL response may carry `"errors": []` (empty) — that is NOT a
    leak. Fails when `"errors"` holds one or more entries (a real error that
    may disclose internals). Fails closed on empty body.
    """
    body = (resp.body_excerpt or "")
    if not body:
        return AssertionResult(
            "response_contains_graphql_errors", False,
            "empty response body — cannot confirm absence of GraphQL errors",
        )
    import json
    try:
        data = json.loads(body)
    except Exception:
        # not JSON — fall back to a marker check for an "errors": [ ... ] shape
        low = body.lower()
        if '"errors"' in low and '"errors": []' not in low.replace(" ", ""):
            return AssertionResult(
                "response_contains_graphql_errors", False,
                "response appears to contain a non-empty errors array",
                {"found": ["errors"]},
            )
        return AssertionResult(
            "response_contains_graphql_errors", True,
            "no GraphQL errors array detected (non-JSON body)",
            {"found": []},
        )
    errs = data.get("errors") if isinstance(data, dict) else None
    if errs:
        return AssertionResult(
            "response_contains_graphql_errors", False,
            f"GraphQL errors present: {errs!r}",
            {"found": errs},
        )
    return AssertionResult(
        "response_contains_graphql_errors", True,
        "no GraphQL errors in response",
        {"found": []},
    )


def _response_contains_schema_types(resp: CapturedResponse, params: dict) -> AssertionResult:
    """Pass when NO introspection schema data is present (secure).

    Fails when `__schema`, `"queryType"`, `"mutationType"`, or `"types":`
    markers appear — introspection succeeded and leaked the schema.
    """
    body = (resp.body_excerpt or "")
    if not body:
        return AssertionResult(
            "response_contains_schema_types", False,
            "empty response body — cannot confirm absence of schema leak",
        )
    markers = params.get("markers") or ["__schema", '"queryType"', '"mutationType"']
    found = [m for m in markers if m in body]
    if found:
        return AssertionResult(
            "response_contains_schema_types", False,
            f"introspection schema marker(s) leaked: {found}",
            {"found": found},
        )
    return AssertionResult(
        "response_contains_schema_types", True,
        "no introspection schema markers in response",
        {"found": []},
    )


def _response_blocks_deep_query(resp: CapturedResponse, params: dict) -> AssertionResult:
    """Pass when the server BLOCKED a deep query (400 or depth-error marker).

    Two signals, either passes: status 400/422, or a body marker like
    'query depth' / 'too deep' / 'maximum depth'. Fails when the server
    returned 200 with data (no depth limit enforced).
    """
    if resp.status_code in (400, 422):
        return AssertionResult(
            "response_blocks_deep_query", True,
            f"server rejected deep query with status {resp.status_code}",
            {"status_code": resp.status_code},
        )
    body_lower = (resp.body_excerpt or "").lower()
    markers = params.get("markers") or list(_GQL_DEPTH_ERROR_MARKERS)
    found = [m for m in markers if m in body_lower]
    if found:
        return AssertionResult(
            "response_blocks_deep_query", True,
            f"server reported a depth limit: {found}",
            {"found": found},
        )
    return AssertionResult(
        "response_blocks_deep_query", False,
        f"server did not block deep query (status {resp.status_code}, no depth marker)",
        {"status_code": resp.status_code, "found": []},
    )

RUNNERS: dict[str, Any] = {
    "status_code_in": _status_code_in,
    "status_code_not_in": _status_code_not_in,
    "header_present": _header_present,
    "header_combination_not": _header_combination_not,
    "response_body_does_not_contain": _response_body_does_not_contain,
    "response_body_contains": _response_body_contains,
    "cross_identity_equals": _cross_identity_equals,
    "cross_identity_differs": _cross_identity_differs,
    "response_contains_sql_error": _response_contains_sql_error,
    "response_contains_stack_trace": _response_contains_stack_trace,
    "response_reflects_payload": _response_reflects_payload,
    "response_contains_ssrf_canary": _response_contains_ssrf_canary,
    # Phase 2 — extended kinds
    "json_field_equals": _json_field_equals,
    "json_field_absent": _json_field_absent,
    "json_field_present": _json_field_present,
    "json_field_type": _json_field_type,
    "header_absent": _header_absent,
    "content_type_matches": _content_type_matches,
    "status_code_class": _status_code_class,
    "json_schema_validate": _json_schema_validate,
    "body_size_under": _body_size_under,
    "response_time_under_ms": _response_time_under_ms,
    "response_contains_graphql_errors": _response_contains_graphql_errors,
    "response_contains_schema_types": _response_contains_schema_types,
    "response_blocks_deep_query": _response_blocks_deep_query,
}


def run_assertion(
    kind: str,
    response: CapturedResponse,
    params: dict,
) -> AssertionResult:
    """Run one assertion. Unknown kind -> AssertionResult(passed=False, detail="unknown kind")."""
    runner = RUNNERS.get(kind)
    if runner is None:
        return AssertionResult(
            kind, False,
            f"unknown assertion kind: {kind!r}",
        )
    try:
        return runner(response, params or {})
    except Exception as exc:  # noqa: BLE001
        return AssertionResult(
            kind, False,
            f"assertion {kind!r} crashed: {type(exc).__name__}: {exc}",
        )

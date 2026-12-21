"""Applicability rules for MAXAPI test cases.

Each test_id has a Python predicate that decides whether it applies to a
given operation. Predicates are DETERMINISTIC — same operation, same answer,
every time. They never raise; missing data returns `undecided`.

ApplicabilityResult(applicable, reason):
- applicable=True  -> the test SHOULD run on this operation
- applicable=False -> the test does not apply (reason explains why)
- applicable=None  -> undecided (a precondition is missing; reason says which)

The M6 planner calls these rules. M5 tests verify the rules in isolation.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from maxapi.test_library.schemas import TestCaseDefinition


@dataclass(frozen=True)
class ApplicabilityResult:
    applicable: bool | None
    reason: str


@dataclass
class OperationContext:
    """Minimal view of an operation needed for applicability rules.

    Kept separate from RawOperation/Operation so the rules are trivially
    testable and don't depend on the storage layer.
    """
    method: str
    path: str
    host: str | None = None
    path_params: list[str] | None = None
    query_params: dict | None = None
    auth: dict | None = None  # e.g. {"security": [{"bearerAuth": []}]}
    has_role_matrix: bool = False  # M4 provides this when a role matrix exists
    has_ownership_map: bool = False  # M4/M6 provides this when ownership is declared


# ── Predicates (one per test_id) ─────────────────────────────

def _bola_001(op: OperationContext) -> ApplicabilityResult:
    """AUTHZ-BOLA-001: requires a path parameter and auth requirements."""
    has_path_param = bool(op.path_params) or ("{" in op.path and "}" in op.path)
    if not has_path_param:
        return ApplicabilityResult(False, "no path parameter — BOLA cannot be tested here")
    auth = op.auth or {}
    has_auth = bool(auth.get("security")) or bool(auth.get("type"))
    if not has_auth:
        return ApplicabilityResult(False, "operation has no auth requirements declared")
    if not op.has_ownership_map:
        return ApplicabilityResult(
            None,
            "precondition missing: ownership map (two identities + owned object IDs)",
        )
    return ApplicabilityResult(True, "path param + auth + ownership map present")


def _token_001(op: OperationContext) -> ApplicabilityResult:
    """AUTH-TOKEN-001: applicable iff operation declares auth requirements."""
    auth = op.auth or {}
    has_auth = bool(auth.get("security")) or bool(auth.get("type"))
    if has_auth:
        return ApplicabilityResult(True, "operation declares auth requirements")
    return ApplicabilityResult(False, "no auth declared — public endpoint")


def _token_002(op: OperationContext) -> ApplicabilityResult:
    """AUTH-TOKEN-002: applicable on bearer/JWT-auth operations."""
    auth = op.auth or {}
    security = auth.get("security") or []
    # Look for a scheme name containing bearer/jwt/oauth (case-insensitive)
    if isinstance(security, list):
        for item in security:
            if isinstance(item, dict):
                for scheme in item.keys():
                    if any(tok in scheme.lower() for tok in ("bearer", "jwt", "oauth")):
                        return ApplicabilityResult(True, f"bearer/JWT scheme {scheme!r} declared")
    return ApplicabilityResult(False, "no bearer/JWT auth scheme declared")


def _bfal_001(op: OperationContext) -> ApplicabilityResult:
    """AUTHZ-BFLA-001: requires a role matrix declaring a deny for some role."""
    if not op.has_role_matrix:
        return ApplicabilityResult(
            None, "precondition missing: role matrix (M4 build_role_matrix output)",
        )
    return ApplicabilityResult(True, "role matrix present — can test deny expectations")


def _headers_001(op: OperationContext) -> ApplicabilityResult:
    """MISCONF-HEADERS-001: applicable to all operations."""
    return ApplicabilityResult(True, "security header check applies to all operations")


def _cors_001(op: OperationContext) -> ApplicabilityResult:
    """MISCONF-CORS-001: applicable on OPTIONS or any GET (heuristic).

    A more precise rule would check for CORS headers on a baseline response,
    but that requires execution (M7). M5 uses the method heuristic — the
    executor refines at runtime.
    """
    if op.method.upper() in ("OPTIONS", "GET", "POST", "PUT", "PATCH", "DELETE"):
        return ApplicabilityResult(True, "method can expose CORS configuration")
    return ApplicabilityResult(False, "unlikely CORS endpoint")




# ── Phase 3: 6 new applicability predicates ────────────────

def _bopla_001(op: OperationContext) -> ApplicabilityResult:
    """BOPLA-001: applicable on GET operations with an ownership map declared.

    BOPLA (property-level authorization) is cross-identity by nature — without
    an ownership map there is no baseline identity to compare against, so we
    return undecided (None) rather than True/False. The planner marks these
    UNPLANNED, never PASS.
    """
    if op.method.upper() != "GET":
        return ApplicabilityResult(False, "not a GET operation")
    if not op.has_ownership_map:
        return ApplicabilityResult(
            None,
            "precondition missing: ownership map (two identities + owned object IDs)",
        )
    return ApplicabilityResult(True, "GET endpoint — response body may expose properties")


def _resource_001(op: OperationContext) -> ApplicabilityResult:
    """RESOURCE-001: applicable on GET operations with a pagination query param."""
    q = op.query_params or {}
    has_page = any(k.lower() in ("page_size", "limit", "per_page", "size") for k in q)
    if op.method.upper() == "GET" and has_page:
        return ApplicabilityResult(True, "GET with pagination param — can test boundary")
    return ApplicabilityResult(False, "no pagination query param")


def _flow_001(op: OperationContext) -> ApplicabilityResult:
    """FLOW-001: applicable on POST endpoints with business-flow paths."""
    if op.method.upper() != "POST":
        return ApplicabilityResult(False, "not a POST — business flow tests are POST")
    path = (op.path or "").lower()
    keywords = ("payment", "checkout", "order", "signup", "register")
    if any(k in path for k in keywords):
        return ApplicabilityResult(True, f"POST with business-flow keyword in path")
    return ApplicabilityResult(False, "no business-flow keyword in path")


def _ssrf_001(op: OperationContext) -> ApplicabilityResult:
    """SSRF-001: applicable on operations with a URL-accepting parameter."""
    q = op.query_params or {}
    path_params = op.path_params or []
    all_params = set(q.keys()) | set(path_params)
    url_params = ("url", "uri", "callback", "webhook", "target")
    if any(p.lower() in url_params for p in all_params):
        return ApplicabilityResult(True, "operation has a URL-accepting parameter")
    return ApplicabilityResult(False, "no URL-accepting parameter in path or query")


def _inventory_001(op: OperationContext) -> ApplicabilityResult:
    """INVENTORY-001: applicable on operations with a version segment in path."""
    import re
    if re.search(r"/v[0-9]+(/|$)", op.path or ""):
        return ApplicabilityResult(True, "path has a version segment (e.g. /v1/)")
    return ApplicabilityResult(False, "no version segment in path")


def _unsafe_consume_001(op: OperationContext) -> ApplicabilityResult:
    """UNSAFE-CONSUME-001: applicable on POST/PUT/PATCH with a JSON body."""
    if op.method.upper() in ("POST", "PUT", "PATCH"):
        return ApplicabilityResult(True, "state-changing method — can test content-type")
    return ApplicabilityResult(False, "not a state-changing method")



# ── Phase 5: injection applicability ──────────────────────────
# Note: OperationContext has NO body_params field, so a "body surface"
# is inferred from the HTTP method (POST/PUT/PATCH). Query surface comes
# from op.query_params. Both are honest proxies, documented as such.

_BODY_METHODS = frozenset({"POST", "PUT", "PATCH"})


def _has_query_surface(op: OperationContext) -> bool:
    return bool(op.query_params) or "?" in (op.path or "")


def _has_body_surface(op: OperationContext) -> bool:
    return op.method.upper() in _BODY_METHODS


def _has_path_surface(op: OperationContext) -> bool:
    return bool(op.path_params) or ("{" in (op.path or "") and "}" in (op.path or ""))


def _inject_sql_001(op: OperationContext) -> ApplicabilityResult:
    """INJECT-SQL-001: needs a query or body surface to carry a payload."""
    if _has_query_surface(op) or _has_body_surface(op):
        return ApplicabilityResult(True, "query or body surface present — can inject")
    return ApplicabilityResult(False, "no query or body surface to inject into")


def _inject_xss_001(op: OperationContext) -> ApplicabilityResult:
    """INJECT-XSS-001: needs a query or body surface."""
    if _has_query_surface(op) or _has_body_surface(op):
        return ApplicabilityResult(True, "query or body surface present — can inject")
    return ApplicabilityResult(False, "no query or body surface to inject into")


def _inject_path_001(op: OperationContext) -> ApplicabilityResult:
    """INJECT-PATH-001: needs a path parameter to traverse."""
    if _has_path_surface(op):
        return ApplicabilityResult(True, "path parameter present — can inject traversal")
    return ApplicabilityResult(False, "no path parameter to inject into")


def _inject_nosql_001(op: OperationContext) -> ApplicabilityResult:
    """INJECT-NOSQL-001: needs a body surface (operator goes in the body)."""
    if _has_body_surface(op):
        return ApplicabilityResult(True, "body surface present — can inject operator")
    return ApplicabilityResult(False, "no body surface to inject operator into")


# ── Phase 8: GraphQL applicability ────────────────────────────
# Operation has no protocol column, so the GraphQL marker is the path
# containing "graphql" (convention). Documented as a known limitation.

def _looks_graphql(op: OperationContext) -> bool:
    return "graphql" in (op.path or "").lower()


def _graphql_introspection_001(op: OperationContext) -> ApplicabilityResult:
    if _looks_graphql(op):
        return ApplicabilityResult(True, "path looks like a GraphQL endpoint")
    return ApplicabilityResult(False, "path does not contain 'graphql'")


def _graphql_depth_001(op: OperationContext) -> ApplicabilityResult:
    if _looks_graphql(op):
        return ApplicabilityResult(True, "path looks like a GraphQL endpoint")
    return ApplicabilityResult(False, "path does not contain 'graphql'")


def _graphql_alias_001(op: OperationContext) -> ApplicabilityResult:
    if _looks_graphql(op):
        return ApplicabilityResult(True, "path looks like a GraphQL endpoint")
    return ApplicabilityResult(False, "path does not contain 'graphql'")

PREDICATES: dict[str, Callable[[OperationContext], ApplicabilityResult]] = {
    "AUTHZ-BOLA-001": _bola_001,
    "AUTH-TOKEN-001": _token_001,
    "AUTH-TOKEN-002": _token_002,
    "AUTHZ-BFLA-001": _bfal_001,
    "MISCONF-HEADERS-001": _headers_001,
    "MISCONF-CORS-001": _cors_001,
    # Phase 3
    "BOPLA-001": _bopla_001,
    "RESOURCE-001": _resource_001,
    "FLOW-001": _flow_001,
    "SSRF-001": _ssrf_001,
    "INVENTORY-001": _inventory_001,
    "UNSAFE-CONSUME-001": _unsafe_consume_001,
    # Phase 5
    "INJECT-SQL-001": _inject_sql_001,
    "INJECT-XSS-001": _inject_xss_001,
    "INJECT-PATH-001": _inject_path_001,
    "INJECT-NOSQL-001": _inject_nosql_001,
    # Phase 8
    "GRAPHQL-INTROSPECTION-001": _graphql_introspection_001,
    "GRAPHQL-DEPTH-001": _graphql_depth_001,
    "GRAPHQL-ALIAS-001": _graphql_alias_001,
}


def is_applicable(test_id: str, op: OperationContext) -> ApplicabilityResult:
    """Run the applicability predicate for `test_id` against `op`.

    Returns `ApplicabilityResult(None, ...)` for unknown test_ids — a test
    without an applicability rule must not be marked applicable.
    """
    pred = PREDICATES.get(test_id)
    if pred is None:
        return ApplicabilityResult(None, f"no applicability rule registered for {test_id}")
    return pred(op)

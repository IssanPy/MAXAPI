"""Phase 8 — GraphQL YAMLs, applicability, and fixture end-to-end."""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from maxapi.executor.http_client import (
    CapturedExchange, CapturedRequest, CapturedResponse,
)
from maxapi.test_library.applicability import PREDICATES, OperationContext, is_applicable
from maxapi.test_library.registry import build_registry
from maxapi.test_library.schemas import TestOutcome
from maxapi.verification.engine import verify_exchange
from tests.fixtures.phase8.mock_api_server import start_server


@pytest.fixture(scope="module")
def api():
    server, host, port = start_server(0)
    base = f"http://{host}:{port}"
    yield base
    server.shutdown()


def _reg():
    return build_registry(Path("library/test_cases"))


def _resp(status: int, body: str) -> CapturedResponse:
    return CapturedResponse(
        status_code=status, headers={"Content-Type": "application/json"},
        body_excerpt=body, body_bytes=len(body.encode("utf-8")),
        content_type="application/json", elapsed_ms=1.0,
    )


def _ex(resp: CapturedResponse) -> CapturedExchange:
    return CapturedExchange(
        request=CapturedRequest(method="POST", url="http://x/graphql", headers={}),
        response=resp, error=None, baseline=None,
    )


# ── registry ──────────────────────────────────────────────────

def test_registry_has_19_definitions():
    assert len(_reg().list_all()) == 19


def test_three_graphql_yamls_load():
    reg = _reg()
    for tid in ("GRAPHQL-INTROSPECTION-001", "GRAPHQL-DEPTH-001", "GRAPHQL-ALIAS-001"):
        assert reg.get(tid) is not None, f"{tid} missing"


def test_graphql_yamls_use_right_probe_mutations():
    reg = _reg()
    assert reg.get("GRAPHQL-INTROSPECTION-001").definition.request_mutations[0].kind == "graphql_introspection"
    assert reg.get("GRAPHQL-DEPTH-001").definition.request_mutations[0].kind == "graphql_deep_query"
    assert reg.get("GRAPHQL-ALIAS-001").definition.request_mutations[0].kind == "graphql_alias_overload"


def test_graphql_yamls_use_right_assertions():
    reg = _reg()
    assert "response_contains_schema_types" in {
        a.kind for a in reg.get("GRAPHQL-INTROSPECTION-001").definition.verification_assertions}
    assert "response_blocks_deep_query" in {
        a.kind for a in reg.get("GRAPHQL-DEPTH-001").definition.verification_assertions}
    assert "status_code_not_in" in {
        a.kind for a in reg.get("GRAPHQL-ALIAS-001").definition.verification_assertions}


# ── applicability ─────────────────────────────────────────────

def test_graphql_predicates_registered():
    for tid in ("GRAPHQL-INTROSPECTION-001", "GRAPHQL-DEPTH-001", "GRAPHQL-ALIAS-001"):
        assert tid in PREDICATES


def test_applicable_on_graphql_path():
    op = OperationContext(method="POST", path="/graphql")
    for tid in ("GRAPHQL-INTROSPECTION-001", "GRAPHQL-DEPTH-001", "GRAPHQL-ALIAS-001"):
        assert is_applicable(tid, op).applicable is True


def test_not_applicable_on_non_graphql_path():
    op = OperationContext(method="GET", path="/users/{id}")
    for tid in ("GRAPHQL-INTROSPECTION-001", "GRAPHQL-DEPTH-001", "GRAPHQL-ALIAS-001"):
        assert is_applicable(tid, op).applicable is False


# ── end-to-end against the fixture ────────────────────────────

def _post(url: str, body: dict, probe: str) -> CapturedResponse:
    req = urllib.request.Request(
        url, data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json",
                 "X-MAXAPI-GraphQL-Probe": probe},
    )
    try:
        with urllib.request.urlopen(req) as r:
            return _resp(r.status, r.read().decode())
    except urllib.error.HTTPError as e:
        return _resp(e.code, e.read().decode())


def _defn(reg, tid):
    return reg.get(tid).definition


def test_e2e_introspection_vuln_flags(api):
    reg = _reg()
    resp = _post(f"{api}/vuln/graphql", {"query": "{__schema{types{name}}}"}, "graphql_introspection")
    r = verify_exchange(_ex(resp), _defn(reg, "GRAPHQL-INTROSPECTION-001"))
    assert r.outcome == TestOutcome.POTENTIAL


def test_e2e_introspection_secure_passes(api):
    reg = _reg()
    resp = _post(f"{api}/secure/graphql", {"query": "{__schema{types{name}}}"}, "graphql_introspection")
    r = verify_exchange(_ex(resp), _defn(reg, "GRAPHQL-INTROSPECTION-001"))
    assert r.outcome == TestOutcome.PASSED


def test_e2e_depth_vuln_flags(api):
    reg = _reg()
    resp = _post(f"{api}/vuln/graphql", {"query": "query { a { a { a { a { a { __typename } } } } } }"}, "graphql_deep_query")
    r = verify_exchange(_ex(resp), _defn(reg, "GRAPHQL-DEPTH-001"))
    assert r.outcome == TestOutcome.POTENTIAL


def test_e2e_depth_secure_passes(api):
    reg = _reg()
    resp = _post(f"{api}/secure/graphql", {"query": "query { a { a { a { a { a { __typename } } } } } }"}, "graphql_deep_query")
    r = verify_exchange(_ex(resp), _defn(reg, "GRAPHQL-DEPTH-001"))
    assert r.outcome == TestOutcome.PASSED


def test_e2e_alias_vuln_flags(api):
    reg = _reg()
    resp = _post(f"{api}/vuln/graphql", {"query": "{ a1: __typename a2: __typename }"}, "graphql_alias_overload")
    r = verify_exchange(_ex(resp), _defn(reg, "GRAPHQL-ALIAS-001"))
    assert r.outcome == TestOutcome.POTENTIAL


def test_e2e_alias_secure_passes(api):
    reg = _reg()
    resp = _post(f"{api}/secure/graphql", {"query": "{ a1: __typename a2: __typename }"}, "graphql_alias_overload")
    r = verify_exchange(_ex(resp), _defn(reg, "GRAPHQL-ALIAS-001"))
    assert r.outcome == TestOutcome.PASSED

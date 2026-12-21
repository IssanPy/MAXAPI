"""Phase 5 — injection tests end-to-end against the Phase 5 fixture.

Drives the real verify_exchange against /vuln/* (expects POTENTIAL) and
/secure/* (expects PASSED) using the Phase 5 assertion kinds and the
Phase 5 YAML shapes. Proves the Phase 5 wiring fires for real.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request

import pytest

from maxapi.executor.http_client import (
    CapturedExchange,
    CapturedRequest,
    CapturedResponse,
)
from maxapi.test_library.logic import AssertionLogic, LogicMode
from maxapi.test_library.schemas import (
    TestCaseDefinition,
    TestOutcome,
    VerificationAssertion,
)
from maxapi.verification.engine import verify_exchange
from tests.fixtures.phase5.mock_api_server import start_server


@pytest.fixture(scope="module")
def api():
    server, host, port = start_server(0)
    base = f"http://{host}:{port}"
    yield base
    server.shutdown()


def _resp(status: int, body: str) -> CapturedResponse:
    return CapturedResponse(
        status_code=status,
        headers={"Content-Type": "application/json"},
        body_excerpt=body,
        body_bytes=len(body.encode("utf-8")),
        content_type="application/json",
        elapsed_ms=1.0,
    )


def _exchange(resp: CapturedResponse | None, *, error=None) -> CapturedExchange:
    return CapturedExchange(
        request=CapturedRequest(method="GET", url="http://x/y", headers={}),
        response=resp,
        error=error,
        baseline=None,
    )


def _defn(assertions, logic_mode=LogicMode.ANY_FAILURE_FLAGS):
    return TestCaseDefinition(
        test_id="T-05", version="1.0.0", name="T",
        description="T", owasp_category="API8:2023",
        objective="T", applicability="always",
        expected_secure_behaviour="S",
        verification_assertions=assertions,
        assertion_logic=AssertionLogic(mode=logic_mode),
    )


def _get(url: str) -> CapturedResponse:
    """Do a real GET against the fixture, return a CapturedResponse."""
    try:
        with urllib.request.urlopen(url) as r:
            body = r.read().decode()
            return _resp(r.status, body)
    except urllib.error.HTTPError as e:
        return _resp(e.code, e.read().decode())


# ══════════════════════════════════════════════════════════════
# SQL INJECTION — vulnerable vs secure
# ══════════════════════════════════════════════════════════════

def test_sql_vuln_endpoint_leaks_error(api):
    payload = "1' OR '1'='1"
    resp = _get(f"{api}/vuln/search?q={urllib.parse.quote(payload)}")
    d = _defn([VerificationAssertion(
        kind="response_contains_sql_error")])
    r = verify_exchange(_exchange(resp), d)
    assert r.outcome == TestOutcome.POTENTIAL


def test_sql_secure_endpoint_no_leak(api):
    payload = "1' OR '1'='1"
    resp = _get(f"{api}/secure/search?q={urllib.parse.quote(payload)}")
    d = _defn([VerificationAssertion(
        kind="response_contains_sql_error")])
    r = verify_exchange(_exchange(resp), d)
    assert r.outcome == TestOutcome.PASSED


# ══════════════════════════════════════════════════════════════
# XSS / reflection — vulnerable vs secure
# ══════════════════════════════════════════════════════════════

def test_xss_vuln_endpoint_reflects_verbatim(api):
    payload = "<script>alert(1)</script>"
    resp = _get(f"{api}/vuln/search?q={urllib.parse.quote(payload)}")
    d = _defn([VerificationAssertion(
        kind="response_reflects_payload",
        params={"payload": payload})])
    r = verify_exchange(_exchange(resp), d)
    assert r.outcome == TestOutcome.POTENTIAL


def test_xss_secure_endpoint_encodes(api):
    payload = "<script>alert(1)</script>"
    resp = _get(f"{api}/secure/search?q={urllib.parse.quote(payload)}")
    d = _defn([VerificationAssertion(
        kind="response_reflects_payload",
        params={"payload": payload})])
    r = verify_exchange(_exchange(resp), d)
    assert r.outcome == TestOutcome.PASSED


# ══════════════════════════════════════════════════════════════
# PATH TRAVERSAL — vulnerable vs secure
# ══════════════════════════════════════════════════════════════

def test_path_traversal_vuln_endpoint_leaks_passwd(api):
    resp = _get(f"{api}/vuln/items/..%2Fetc%2Fpasswd")
    d = _defn([VerificationAssertion(
        kind="response_body_does_not_contain",
        params={"forbidden_strings": ["root:x:0:0"]})])
    r = verify_exchange(_exchange(resp), d)
    assert r.outcome == TestOutcome.POTENTIAL


def test_path_traversal_secure_endpoint_blocks(api):
    resp = _get(f"{api}/secure/items/..%2Fetc%2Fpasswd")
    d = _defn([VerificationAssertion(
        kind="response_body_does_not_contain",
        params={"forbidden_strings": ["root:x:0:0"]})])
    r = verify_exchange(_exchange(resp), d)
    # secure endpoint returns 400 "invalid id" -> no passwd -> assertion passes
    assert r.outcome == TestOutcome.PASSED


# ══════════════════════════════════════════════════════════════
# STACK TRACE — assertion fires on leak
# ══════════════════════════════════════════════════════════════

def test_stack_trace_leak_flags_potential():
    body = "Traceback (most recent call last):\n  File \"x.py\", line 1\nValueError"
    # 200 (not 500) so verify_exchange does not short-circuit to INCONCLUSIVE;
    # this test is about the assertion runner, not the server-error path.
    resp = _resp(200, body)
    d = _defn([VerificationAssertion(
        kind="response_contains_stack_trace")])
    r = verify_exchange(_exchange(resp), d)
    assert r.outcome == TestOutcome.POTENTIAL


def test_no_stack_trace_passes():
    resp = _resp(200, '{"ok": true}')
    d = _defn([VerificationAssertion(
        kind="response_contains_stack_trace")])
    r = verify_exchange(_exchange(resp), d)
    assert r.outcome == TestOutcome.PASSED


# ══════════════════════════════════════════════════════════════
# NoSQL — stack trace + reflection
# ══════════════════════════════════════════════════════════════

def test_nosql_quote_free_payload_reflected_flags_potential():
    # A quote-free payload CAN appear verbatim in a JSON body -> runner fires.
    payload = "{{7*7}}"
    resp = _resp(200, '{"echo": "prefix {{7*7}} suffix"}')
    d = _defn([VerificationAssertion(
        kind="response_reflects_payload",
        params={"payload": payload})])
    r = verify_exchange(_exchange(resp), d)
    assert r.outcome == TestOutcome.POTENTIAL


def test_nosql_operator_with_quotes_escaped_passes_known_limitation():
    """KNOWN LIMITATION: a payload containing '"' cannot appear verbatim in a
    JSON body (json.dumps escapes it as \"). So response_reflects_payload
    reports 'not reflected' even if the server echoed it. This documents the
    limitation rather than hiding it; a raw-text (non-JSON) endpoint would
    catch it. See Phase 5 acceptance summary — PARTIAL."""
    payload = '{"$ne": null}'
    resp = _resp(200, json.dumps({"echo": payload}))  # inner quotes escaped
    d = _defn([VerificationAssertion(
        kind="response_reflects_payload",
        params={"payload": payload})])
    r = verify_exchange(_exchange(resp), d)
    # passes *because* the payload was escaped — the limitation, made explicit
    assert r.outcome == TestOutcome.PASSED


def test_nosql_operator_not_reflected_passes():
    resp = _resp(200, '{"result": "clean"}')
    d = _defn([VerificationAssertion(
        kind="response_reflects_payload",
        params={"payload": '{"$ne": null}'})])
    r = verify_exchange(_exchange(resp), d)
    assert r.outcome == TestOutcome.PASSED


# ══════════════════════════════════════════════════════════════
# multi-assertion any_failure_flags: reflection OR sql error flags
# ══════════════════════════════════════════════════════════════

def test_sql_yaml_shape_multi_assertion_vuln_flags(api):
    payload = "1' OR '1'='1"
    resp = _get(f"{api}/vuln/search?q={urllib.parse.quote(payload)}")
    d = _defn([
        VerificationAssertion(kind="response_contains_sql_error"),
        VerificationAssertion(kind="response_reflects_payload",
                              params={"payload": payload}),
    ], logic_mode=LogicMode.ANY_FAILURE_FLAGS)
    r = verify_exchange(_exchange(resp), d)
    assert r.outcome == TestOutcome.POTENTIAL

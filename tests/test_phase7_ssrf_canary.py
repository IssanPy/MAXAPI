"""Phase 7 — SSRF canary assertion + fixture end-to-end."""
from __future__ import annotations

from pathlib import Path

import json
import urllib.error
import urllib.parse
import urllib.request

import pytest

from maxapi.executor.http_client import (
    CapturedExchange, CapturedRequest, CapturedResponse,
)
from maxapi.test_library.logic import AssertionLogic, LogicMode
from maxapi.test_library.registry import build_registry
from maxapi.test_library.schemas import (
    TestCaseDefinition, TestOutcome, VerificationAssertion,
)
from maxapi.verification.assertions import RUNNERS, run_assertion
from maxapi.verification.engine import verify_exchange
from tests.fixtures.phase7.mock_api_server import start_server


@pytest.fixture(scope="module")
def api():
    server, host, port = start_server(0)
    base = f"http://{host}:{port}"
    yield base
    server.shutdown()


def _resp(status: int, body: str) -> CapturedResponse:
    return CapturedResponse(
        status_code=status, headers={"Content-Type": "application/json"},
        body_excerpt=body, body_bytes=len(body.encode("utf-8")),
        content_type="application/json", elapsed_ms=1.0,
    )


def _ex(resp: CapturedResponse | None) -> CapturedExchange:
    return CapturedExchange(
        request=CapturedRequest(method="GET", url="http://x/fetch", headers={}),
        response=resp, error=None, baseline=None,
    )


def _defn(assertions, mode=LogicMode.ANY_FAILURE_FLAGS) -> TestCaseDefinition:
    return TestCaseDefinition(
        test_id="T-07", version="1.0.0", name="t", description="t",
        owasp_category="API7:2023", objective="t", applicability="always",
        expected_secure_behaviour="s", verification_assertions=assertions,
        assertion_logic=AssertionLogic(mode=mode),
    )


def test_runners_now_25():
    assert len(RUNNERS) == 25


def test_ssrf_canary_kind_registered():
    assert "response_contains_ssrf_canary" in RUNNERS


def test_canary_absent_passes():
    r = run_assertion("response_contains_ssrf_canary",
                      _resp(200, '{"fetched": "ok"}'), {})
    assert r.passed


def test_canary_present_fails():
    r = run_assertion("response_contains_ssrf_canary",
                      _resp(200, '{"fetched": "SSRF_CANARY_VALUE"}'), {})
    assert not r.passed
    assert any("ssrf_canary_value" in f.lower() for f in r.evidence["found"])


def test_canary_metadata_marker_fails():
    r = run_assertion("response_contains_ssrf_canary",
                      _resp(200, "ami-id: ami-123456"), {})
    assert not r.passed


def test_canary_empty_body_fails_closed():
    r = run_assertion("response_contains_ssrf_canary", _resp(200, ""), {})
    assert not r.passed
    assert "empty response body" in r.detail.lower()


def test_canary_custom_markers():
    r = run_assertion("response_contains_ssrf_canary",
                      _resp(200, "custom-leak-XYZ"),
                      {"markers": ["custom-leak-xyz"]})
    assert not r.passed


def test_ssrf_001_loads_with_canary_assertion():
    reg = build_registry(Path("library/test_cases"))
    ssrf = reg.get("SSRF-001")
    assert ssrf is not None
    kinds = {a.kind for a in ssrf.definition.verification_assertions}
    assert "response_contains_ssrf_canary" in kinds
    assert ssrf.definition.request_mutations[0].kind == "ssrf_url"


# ── end-to-end against the Phase 7 fixture ────────────────────

def _get(url: str) -> CapturedResponse:
    try:
        with urllib.request.urlopen(url) as r:
            return _resp(r.status, r.read().decode())
    except urllib.error.HTTPError as e:
        return _resp(e.code, e.read().decode())


def test_e2e_vuln_endpoint_flags_canary(api):
    resp = _get(f"{api}/vuln/fetch?url={urllib.parse.quote('http://127.0.0.1/')}")
    d = _defn([VerificationAssertion(kind="response_contains_ssrf_canary")])
    r = verify_exchange(_ex(resp), d)
    assert r.outcome == TestOutcome.POTENTIAL


def test_e2e_secure_endpoint_no_canary(api):
    resp = _get(f"{api}/secure/fetch?url={urllib.parse.quote('http://127.0.0.1/')}")
    d = _defn([VerificationAssertion(kind="response_contains_ssrf_canary")])
    r = verify_exchange(_ex(resp), d)
    assert r.outcome == TestOutcome.PASSED


def test_e2e_secure_endpoint_rejects_file_scheme(api):
    resp = _get(f"{api}/secure/fetch?url={urllib.parse.quote('file:///etc/hostname')}")
    assert resp.status_code == 400

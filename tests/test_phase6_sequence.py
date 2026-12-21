"""Phase 6 — request_sequence + verify_sequence + end-to-end idempotency."""
from __future__ import annotations

from pathlib import Path

import json
import urllib.error
import urllib.request

import pytest

from maxapi.executor.http_client import (
    CapturedExchange, CapturedRequest, CapturedResponse,
)
from maxapi.test_library.registry import build_registry
from maxapi.test_library.schemas import (
    TestCaseDefinition, TestOutcome, VerificationAssertion,
)
from maxapi.verification.engine import verify_sequence
from tests.fixtures.phase6.mock_api_server import start_server


LIBRARY = Path("library/test_cases")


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


def _ex(status: int, body: str) -> CapturedExchange:
    return CapturedExchange(
        request=CapturedRequest(method="POST", url="http://x/y", headers={}),
        response=_resp(status, body), error=None, baseline=None,
    )


def _defn(assertions, logic_mode=None) -> TestCaseDefinition:
    from maxapi.test_library.logic import AssertionLogic, LogicMode
    logic = AssertionLogic(mode=logic_mode or LogicMode.ANY_FAILURE_FLAGS)
    return TestCaseDefinition(
        test_id="T-06", version="1.0.0", name="t", description="t",
        owasp_category="API6:2023", objective="t", applicability="always",
        expected_secure_behaviour="s", verification_assertions=assertions,
        assertion_logic=logic,
    )


def test_flow_001_has_request_sequence_of_two():
    reg = build_registry(LIBRARY)
    flow = reg.get("FLOW-001")
    assert flow is not None
    assert len(flow.definition.request_sequence) == 2
    for step in flow.definition.request_sequence:
        kinds = {m.kind for m in step}
        assert "header_override" in kinds
        assert "body_field" in kinds  # Phase 6: benign body setter (not body_inject)


def test_verify_sequence_uses_last_exchange_passed():
    # 200 fresh, then 409 replay -> status_code_not_in [200,201] on last -> PASSED
    d = _defn([VerificationAssertion(kind="status_code_not_in",
                                     params={"forbidden": [200, 201]})])
    r = verify_sequence([_ex(200, "{}"), _ex(409, '{"error":"conflict"}')], d)
    assert r.outcome == TestOutcome.PASSED
    assert "verified last" in r.reason


def test_verify_sequence_uses_last_exchange_potential():
    # 200 fresh, then 200 replay -> assertion fails -> POTENTIAL
    d = _defn([VerificationAssertion(kind="status_code_not_in",
                                     params={"forbidden": [200, 201]})])
    r = verify_sequence([_ex(200, "{}"), _ex(200, "{}")], d)
    assert r.outcome == TestOutcome.POTENTIAL


def test_verify_sequence_empty_is_error():
    d = _defn([VerificationAssertion(kind="status_code_not_in",
                                     params={"forbidden": [200]})])
    r = verify_sequence([], d)
    assert r.outcome == TestOutcome.ERROR


def test_verify_sequence_single_is_verify_exchange_equivalent():
    d = _defn([VerificationAssertion(kind="status_code_not_in",
                                     params={"forbidden": [200, 201]})])
    r = verify_sequence([_ex(409, "{}")], d)
    assert r.outcome == TestOutcome.PASSED


# ── end-to-end against the Phase 6 fixture ────────────────────

def _post(url: str, body: str, key: str) -> int:
    req = urllib.request.Request(
        url, data=body.encode(), method="POST",
        headers={"Content-Type": "application/json",
                 "Idempotency-Key": key},
    )
    try:
        with urllib.request.urlopen(req) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def test_e2e_idempotent_endpoint_409_on_replay(api):
    key = "fixed-k1"
    s1 = _post(f"{api}/payments/idempotent", '{"idem":"fixed-k1"}', key)
    s2 = _post(f"{api}/payments/idempotent", '{"idem":"fixed-k1"}', key)
    d = _defn([VerificationAssertion(kind="status_code_not_in",
                                     params={"forbidden": [200, 201]})])
    r = verify_sequence([_ex(s1, "{}"), _ex(s2, "{}")], d)
    assert r.outcome == TestOutcome.PASSED


def test_e2e_non_idempotent_endpoint_flags(api):
    s1 = _post(f"{api}/payments/checkout", '{"amount":1}', "k")
    s2 = _post(f"{api}/payments/checkout", '{"amount":1}', "k")
    d = _defn([VerificationAssertion(kind="status_code_not_in",
                                     params={"forbidden": [200, 201]})])
    r = verify_sequence([_ex(s1, "{}"), _ex(s2, "{}")], d)
    assert r.outcome == TestOutcome.POTENTIAL

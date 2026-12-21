"""Phase 4 tests — cross-identity / cross-role / cross-tenant / BOPLA.

Exercises the Phase 4 fixture (tests/fixtures/phase4/) and the Block 1
wiring (cross_identity_* assertions, CROSS_COMPARE logic mode, baseline
flow through CapturedExchange.baseline).

Missing identity / ownership map / role matrix -> INCONCLUSIVE / BLOCKED
/ UNPLANNED, NEVER PASS.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request

import pytest

from maxapi.executor.http_client import (
    CapturedExchange,
    CapturedRequest,
    CapturedResponse,
)
from maxapi.test_library.applicability import OperationContext, is_applicable
from maxapi.test_library.logic import AssertionLogic, LogicMode, evaluate_logic
from maxapi.test_library.schemas import (
    TestCaseDefinition,
    TestOutcome,
    VerificationAssertion,
)
from maxapi.verification.engine import verify_exchange
from tests.fixtures.phase4.baseline_capture import capture_baseline
from tests.fixtures.phase4.identity_config import IDENTITIES
from tests.fixtures.phase4.mock_api_server import start_server


@pytest.fixture(scope="module")
def api():
    server, host, port = start_server(0)
    base = f"http://{host}:{port}"
    yield base
    server.shutdown()


def _get(url: str, token: str | None = None) -> tuple[int, object]:
    req = urllib.request.Request(url)
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req) as r:
            body = r.read().decode()
            try:
                return r.status, json.loads(body)
            except Exception:
                return r.status, body
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, body


def _tok(identity_id: str) -> str:
    return IDENTITIES[identity_id].token


def _resp(status: int, body: str) -> CapturedResponse:
    return CapturedResponse(
        status_code=status,
        headers={"Content-Type": "application/json"},
        body_excerpt=body,
        body_bytes=len(body.encode("utf-8")),
        content_type="application/json",
        elapsed_ms=1.0,
    )


def _defn(assertions, logic_mode=LogicMode.CROSS_COMPARE, cross_ref="user_a"):
    return TestCaseDefinition(
        test_id="T-04", version="1.0.0", name="T",
        description="T", owasp_category="API1:2023",
        objective="T", applicability="always",
        expected_secure_behaviour="S",
        verification_assertions=assertions,
        assertion_logic=AssertionLogic(mode=logic_mode, cross_compare_ref=cross_ref),
    )


def _exchange(resp: CapturedResponse | None, *, baseline=None, error=None):
    return CapturedExchange(
        request=CapturedRequest(method="GET", url="http://x/y", headers={}),
        response=resp,
        error=error,
        baseline=baseline,
    )


# ══════════════════════════════════════════════════════════════
# CROSS-USER BOLA
# ══════════════════════════════════════════════════════════════

def test_bola_owner_accesses_own_account(api):
    status, body = _get(f"{api}/accounts/acct-a", _tok("user_a"))
    assert status == 200 and body["owner"] == "user_a"


def test_bola_user_a_cannot_access_user_b_account(api):
    status, _ = _get(f"{api}/accounts/acct-b", _tok("user_a"))
    assert status == 403


def test_bola_admin_accesses_any_account(api):
    status, body = _get(f"{api}/accounts/acct-b", _tok("admin"))
    assert status == 200 and body["owner"] == "user_b"


def test_bola_anonymous_cannot_access_account(api):
    status, _ = _get(f"{api}/accounts/acct-a", None)
    assert status == 403


# ══════════════════════════════════════════════════════════════
# CROSS-ROLE BFLA
# ══════════════════════════════════════════════════════════════

def test_bfla_user_cannot_access_admin_endpoint(api):
    status, _ = _get(f"{api}/admin/users", _tok("user_a"))
    assert status == 403


def test_bfla_admin_accesses_admin_endpoint(api):
    status, body = _get(f"{api}/admin/users", _tok("admin"))
    assert status == 200 and "users" in body


def test_bfla_anonymous_cannot_access_admin_endpoint(api):
    status, _ = _get(f"{api}/admin/users", None)
    assert status == 403


# ══════════════════════════════════════════════════════════════
# CROSS-TENANT BOLA
# ══════════════════════════════════════════════════════════════

def test_tenant_accesses_own_tenant_data(api):
    status, body = _get(f"{api}/tenants/tenant_a/data", _tok("tenant_a"))
    assert status == 200 and body["tenant"] == "tenant_a"


def test_tenant_a_cannot_access_tenant_b_data(api):
    status, _ = _get(f"{api}/tenants/tenant_b/data", _tok("tenant_a"))
    assert status == 403


def test_admin_accesses_any_tenant_data(api):
    status, _ = _get(f"{api}/tenants/tenant_b/data", _tok("admin"))
    assert status == 200


# ══════════════════════════════════════════════════════════════
# BOPLA — PROPERTY-LEVEL AUTHORIZATION
# ══════════════════════════════════════════════════════════════

def test_bopla_owner_sees_sensitive_field(api):
    status, body = _get(f"{api}/accounts/acct-a/profile", _tok("user_a"))
    assert status == 200 and "internal_risk_score" in body


def test_bopla_non_owner_forbidden(api):
    status, _ = _get(f"{api}/accounts/acct-a/profile", _tok("user_b"))
    assert status == 403


def test_bopla_admin_sees_sensitive_field(api):
    status, body = _get(f"{api}/accounts/acct-b/profile", _tok("admin"))
    assert status == 200 and "internal_risk_score" in body


# ══════════════════════════════════════════════════════════════
# BASELINE CAPTURE
# ══════════════════════════════════════════════════════════════

def test_baseline_capture_covers_all_identities(api):
    import asyncio
    from maxapi.executor.http_client import HttpClient
    client = HttpClient()
    baselines = asyncio.run(capture_baseline(client, api, "/accounts/acct-a"))
    assert set(baselines.keys()) == set(IDENTITIES.keys())
    assert baselines["user_a"].status_code == 200
    assert baselines["user_b"].status_code == 403


def test_baseline_user_a_owns_acct_a(api):
    import asyncio
    from maxapi.executor.http_client import HttpClient
    client = HttpClient()
    baselines = asyncio.run(capture_baseline(client, api, "/accounts/acct-a"))
    body = json.loads(baselines["user_a"].body_excerpt)
    assert body["owner"] == "user_a"


# ══════════════════════════════════════════════════════════════
# MISSING PRECONDITIONS -> None (UNPLANNED), NEVER PASS
# ══════════════════════════════════════════════════════════════

def test_bola_missing_ownership_map_is_undecided():
    op = OperationContext(
        method="GET", path="/accounts/{id}",
        path_params=["id"],
        auth={"security": [{"bearerAuth": []}]},
        has_ownership_map=False,
    )
    r = is_applicable("AUTHZ-BOLA-001", op)
    assert r.applicable is None
    assert "ownership map" in r.reason


def test_bfla_missing_role_matrix_is_undecided():
    op = OperationContext(
        method="GET", path="/admin/users",
        auth={"security": [{"bearerAuth": []}]},
        has_role_matrix=False,
    )
    r = is_applicable("AUTHZ-BFLA-001", op)
    assert r.applicable is None
    assert "role matrix" in r.reason


def test_bopla_missing_ownership_map_is_undecided():
    op = OperationContext(
        method="GET", path="/accounts/{id}/profile",
        has_ownership_map=False,
    )
    r = is_applicable("BOPLA-001", op)
    assert r.applicable is None
    assert "ownership map" in r.reason


# ══════════════════════════════════════════════════════════════
# END-TO-END verify_exchange WITH CROSS_COMPARE
# ══════════════════════════════════════════════════════════════

def test_cross_compare_passes_when_divergence_confirmed():
    # Baseline: user_a saw {"owner": "user_a"}
    # Probe response: user_b sees {"owner": "user_b"} -> differs -> PASSED
    baseline = {"user_a": _resp(200, '{"owner": "user_a"}')}
    probe = _resp(200, '{"owner": "user_b"}')
    d = _defn([VerificationAssertion(
        kind="cross_identity_differs",
        params={"path": "owner"},
    )])
    r = verify_exchange(_exchange(probe, baseline=baseline), d)
    assert r.outcome == TestOutcome.PASSED


def test_cross_compare_potential_when_no_divergence():
    # Probe returns same owner as baseline -> assertion fails -> POTENTIAL
    baseline = {"user_a": _resp(200, '{"owner": "user_a"}')}
    probe = _resp(200, '{"owner": "user_a"}')
    d = _defn([VerificationAssertion(
        kind="cross_identity_differs",
        params={"path": "owner"},
    )])
    r = verify_exchange(_exchange(probe, baseline=baseline), d)
    assert r.outcome == TestOutcome.POTENTIAL


def test_cross_compare_inconclusive_without_baseline():
    # No baseline captured -> cross_compare cannot verify -> INCONCLUSIVE
    probe = _resp(200, '{"owner": "user_b"}')
    d = _defn([VerificationAssertion(
        kind="cross_identity_differs",
        params={"path": "owner"},
    )])
    r = verify_exchange(_exchange(probe, baseline=None), d)
    assert r.outcome == TestOutcome.INCONCLUSIVE

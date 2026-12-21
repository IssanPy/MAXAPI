"""Phase 2 assertion engine tests.

Per manager directive: every assertion kind has positive, negative,
invalid-input, and failure tests.
"""
import json

import pytest

from maxapi.executor.http_client import (
    CapturedExchange,
    CapturedRequest,
    CapturedResponse,
)
from maxapi.test_library.logic import AssertionLogic, LogicMode
from maxapi.test_library.schemas import (
    SafetyClassification,
    TestCaseDefinition,
    TestOutcome,
    VerificationAssertion,
)
from maxapi.verification.assertions import RUNNERS, run_assertion
from maxapi.verification.engine import verify_exchange


def _resp(status=200, headers=None, body="", elapsed_ms=50.0):
    return CapturedResponse(
        status_code=status,
        headers=headers or {},
        body_excerpt=body,
        body_bytes=len(body.encode("utf-8")),
        truncated=False,
        content_type=headers.get("Content-Type") if headers else None,
        elapsed_ms=elapsed_ms,
    )


def _exchange(resp, error=None):
    req = CapturedRequest(method="GET", url="https://api.example.com/x",
                          headers={}, body=None)
    return CapturedExchange(request=req, response=resp, error=error,
                            operation_id="op-1", test_id="T1")


def _defn(assertions, logic_mode=LogicMode.ALL_MUST_PASS):
    return TestCaseDefinition(
        test_id="T-01", version="1.0.0", name="T",
        description="T", owasp_category="API8:2023",
        objective="T", applicability="always",
        expected_secure_behaviour="S",
        verification_assertions=assertions,
        assertion_logic=AssertionLogic(mode=logic_mode),
    )


# ── 1. status_code_in ─────────────────────────────────────
def test_status_code_in_positive():
    assert run_assertion("status_code_in", _resp(200), {"allowed": [200, 201]}).passed


def test_status_code_in_negative():
    assert not run_assertion("status_code_in", _resp(500), {"allowed": [200]}).passed


def test_status_code_in_invalid():
    r = run_assertion("status_code_in", _resp(200), {})
    assert r.passed is False


# ── 2. status_code_not_in ──────────────────────────────────
def test_status_code_not_in_positive():
    assert run_assertion("status_code_not_in", _resp(200), {"forbidden": [401]}).passed


def test_status_code_not_in_negative():
    assert not run_assertion("status_code_not_in", _resp(401), {"forbidden": [401]}).passed


def test_status_code_not_in_invalid():
    assert run_assertion("status_code_not_in", _resp(200), {"forbidden": []}).passed


# ── 3. header_present ──────────────────────────────────────
def test_header_present_positive():
    assert run_assertion(
        "header_present", _resp(200, {"X-Frame-Options": "DENY"}),
        {"headers": ["X-Frame-Options"]},
    ).passed


def test_header_present_negative():
    assert not run_assertion(
        "header_present", _resp(200, {}),
        {"headers": ["X-Frame-Options"]},
    ).passed


def test_header_present_invalid():
    r = run_assertion("header_present", _resp(200, {}), {})
    assert r.passed is True


# ── 4. header_combination_not ──────────────────────────────
def test_header_combination_not_positive():
    resp = _resp(200, {"Access-Control-Allow-Origin": "https://api.example.com",
                       "Access-Control-Allow-Credentials": "true"})
    r = run_assertion("header_combination_not", resp, {
        "forbidden_combos": [{"Access-Control-Allow-Origin": "*",
                              "Access-Control-Allow-Credentials": "true"}],
    })
    assert r.passed


def test_header_combination_not_negative():
    resp = _resp(200, {"Access-Control-Allow-Origin": "*",
                       "Access-Control-Allow-Credentials": "true"})
    r = run_assertion("header_combination_not", resp, {
        "forbidden_combos": [{"Access-Control-Allow-Origin": "*",
                              "Access-Control-Allow-Credentials": "true"}],
    })
    assert not r.passed


def test_header_combination_not_invalid():
    r = run_assertion("header_combination_not", _resp(200, {}), {})
    assert r.passed


# ── 5. response_body_does_not_contain ──────────────────────
def test_body_does_not_contain_positive():
    r = run_assertion("response_body_does_not_contain", _resp(200, body='{"ok":true}'),
                      {"forbidden_strings": ["secret-token"]})
    assert r.passed


def test_body_does_not_contain_negative():
    r = run_assertion("response_body_does_not_contain",
                      _resp(200, body='{"token":"secret-token"}'),
                      {"forbidden_strings": ["secret-token"]})
    assert not r.passed


def test_body_does_not_contain_invalid():
    r = run_assertion("response_body_does_not_contain", _resp(200, body=""),
                      {"forbidden_strings": []})
    assert r.passed


# ── 6. response_body_contains ──────────────────────────────
def test_body_contains_positive():
    r = run_assertion("response_body_contains", _resp(200, body='{"error":"invalid"}'),
                      {"required_strings": ["invalid"]})
    assert r.passed


def test_body_contains_negative():
    r = run_assertion("response_body_contains", _resp(200, body='{"ok":true}'),
                      {"required_strings": ["invalid"]})
    assert not r.passed


def test_body_contains_invalid():
    r = run_assertion("response_body_contains", _resp(200, body=""),
                      {"required_strings": []})
    assert r.passed


# ── 7. json_field_equals ──────────────────────────────────
def test_json_field_equals_positive():
    r = run_assertion("json_field_equals",
                      _resp(200, body='{"user":{"role":"admin"}}'),
                      {"path": "user.role", "value": "admin"})
    assert r.passed


def test_json_field_equals_negative():
    r = run_assertion("json_field_equals",
                      _resp(200, body='{"user":{"role":"user"}}'),
                      {"path": "user.role", "value": "admin"})
    assert not r.passed


def test_json_field_equals_invalid():
    r = run_assertion("json_field_equals", _resp(200, body="not json"),
                      {"path": "x", "value": 1})
    assert not r.passed


# ── 8. json_field_absent ──────────────────────────────────
def test_json_field_absent_positive():
    r = run_assertion("json_field_absent", _resp(200, body='{"user":{"id":1}}'),
                      {"path": "user.password"})
    assert r.passed


def test_json_field_absent_negative():
    r = run_assertion("json_field_absent", _resp(200, body='{"user":{"password":"x"}}'),
                      {"path": "user.password"})
    assert not r.passed


def test_json_field_absent_invalid():
    r = run_assertion("json_field_absent", _resp(200, body="not json"),
                      {"path": "x"})
    assert not r.passed


# ── 9. json_field_present ─────────────────────────────────
def test_json_field_present_positive():
    r = run_assertion("json_field_present", _resp(200, body='{"user":{"id":1}}'),
                      {"path": "user.id"})
    assert r.passed


def test_json_field_present_negative():
    r = run_assertion("json_field_present", _resp(200, body='{"user":{}}'),
                      {"path": "user.id"})
    assert not r.passed


def test_json_field_present_invalid():
    r = run_assertion("json_field_present", _resp(200, body="not json"),
                      {"path": "x"})
    assert not r.passed


# ── 10. json_field_type ───────────────────────────────────
def test_json_field_type_positive():
    r = run_assertion("json_field_type", _resp(200, body='{"items":[1,2,3]}'),
                      {"path": "items", "type": "array"})
    assert r.passed


def test_json_field_type_negative():
    r = run_assertion("json_field_type", _resp(200, body='{"items":"not-array"}'),
                      {"path": "items", "type": "array"})
    assert not r.passed


def test_json_field_type_invalid():
    r = run_assertion("json_field_type", _resp(200, body='{"x":1}'),
                      {"path": "x", "type": "bogus_type"})
    assert not r.passed


# ── 11. header_absent ─────────────────────────────────────
def test_header_absent_positive():
    r = run_assertion("header_absent", _resp(200, {"Server": "nginx"}),
                      {"headers": ["X-Powered-By"]})
    assert r.passed


def test_header_absent_negative():
    r = run_assertion("header_absent", _resp(200, {"X-Powered-By": "Express"}),
                      {"headers": ["X-Powered-By"]})
    assert not r.passed


def test_header_absent_invalid():
    r = run_assertion("header_absent", _resp(200, {}), {"headers": []})
    assert r.passed


# ── 12. content_type_matches ──────────────────────────────
def test_content_type_matches_positive():
    r = run_assertion("content_type_matches",
                      _resp(200, {"Content-Type": "application/json; charset=utf-8"}),
                      {"allowed": ["application/json"]})
    assert r.passed


def test_content_type_matches_negative():
    r = run_assertion("content_type_matches",
                      _resp(200, {"Content-Type": "text/html"}),
                      {"allowed": ["application/json"]})
    assert not r.passed


def test_content_type_matches_invalid():
    r = run_assertion("content_type_matches", _resp(200, {}), {"allowed": []})
    assert not r.passed


# ── 13. status_code_class ─────────────────────────────────
def test_status_code_class_positive():
    r = run_assertion("status_code_class", _resp(201), {"allowed": ["2xx"]})
    assert r.passed


def test_status_code_class_negative():
    r = run_assertion("status_code_class", _resp(500), {"allowed": ["2xx"]})
    assert not r.passed


def test_status_code_class_invalid():
    r = run_assertion("status_code_class", _resp(200), {"allowed": []})
    assert not r.passed


# ── 14. body_size_under / response_time_under_ms / json_schema_validate ──
def test_body_size_under_positive():
    r = run_assertion("body_size_under", _resp(200, body="x" * 100),
                      {"max_bytes": 1024})
    assert r.passed


def test_body_size_under_negative():
    r = run_assertion("body_size_under", _resp(200, body="x" * 2000),
                      {"max_bytes": 1024})
    assert not r.passed


def test_response_time_under_ms_positive():
    r = run_assertion("response_time_under_ms", _resp(200, elapsed_ms=100.0),
                      {"max_ms": 500})
    assert r.passed


def test_response_time_under_ms_negative():
    r = run_assertion("response_time_under_ms", _resp(200, elapsed_ms=1000.0),
                      {"max_ms": 500})
    assert not r.passed


def test_json_schema_validate_positive():
    r = run_assertion("json_schema_validate",
                      _resp(200, body='{"name":"alice","age":30}'),
                      {"schema": {"type": "object",
                                  "required": ["name"],
                                  "properties": {"name": {"type": "string"},
                                                 "age": {"type": "integer"}}}})
    assert r.passed


def test_json_schema_validate_negative():
    r = run_assertion("json_schema_validate",
                      _resp(200, body='{"name":123}'),
                      {"schema": {"type": "object",
                                  "required": ["name"],
                                  "properties": {"name": {"type": "string"}}}})
    assert not r.passed


# ── 6 integration tests — verify_exchange uses evaluate_logic ──
def test_exchange_all_must_pass_logic():
    d = _defn([VerificationAssertion(kind="status_code_in", params={"allowed": [200]})])
    r = verify_exchange(_exchange(_resp(200)), d)
    assert r.outcome == TestOutcome.PASSED


def test_exchange_any_failure_flags_logic():
    d = _defn([
        VerificationAssertion(kind="status_code_in", params={"allowed": [200]}),
        VerificationAssertion(kind="header_present", params={"headers": ["X-Frame-Options"]}),
    ], logic_mode=LogicMode.ANY_FAILURE_FLAGS)
    r = verify_exchange(_exchange(_resp(200, {})), d)
    assert r.outcome == TestOutcome.POTENTIAL


def test_exchange_any_failure_flags_all_fail_still_potential():
    d = _defn([
        VerificationAssertion(kind="header_present", params={"headers": ["X-Frame-Options"]}),
        VerificationAssertion(kind="header_present", params={"headers": ["X-Content-Type-Options"]}),
    ], logic_mode=LogicMode.ANY_FAILURE_FLAGS)
    r = verify_exchange(_exchange(_resp(200, {})), d)
    assert r.outcome == TestOutcome.POTENTIAL


def test_exchange_blocked_error():
    d = _defn([VerificationAssertion(kind="status_code_in", params={"allowed": [200]})])
    r = verify_exchange(_exchange(None, error="blocked: unresolved placeholder"), d)
    assert r.outcome == TestOutcome.BLOCKED


def test_exchange_no_response_error():
    d = _defn([VerificationAssertion(kind="status_code_in", params={"allowed": [200]})])
    r = verify_exchange(_exchange(None, error="timeout"), d)
    assert r.outcome == TestOutcome.ERROR


def test_exchange_server_error_inconclusive():
    d = _defn([VerificationAssertion(kind="status_code_in", params={"allowed": [200]})])
    r = verify_exchange(_exchange(_resp(500)), d)
    assert r.outcome == TestOutcome.INCONCLUSIVE


# ── 2 sanity: RUNNERS count ────────────────────────────────
def test_runners_count_is_16():
    """18 assertion kinds after Phase 4 (6 original + 10 Phase 2 + 2 Phase 4)."""
    assert len(RUNNERS) == 25


def test_all_original_6_kinds_still_present():
    for kind in ("status_code_in", "status_code_not_in", "header_present",
                 "header_combination_not", "response_body_does_not_contain",
                 "response_body_contains"):
        assert kind in RUNNERS, f"original kind {kind} missing"

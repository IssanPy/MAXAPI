"""Phase 8 — GraphQL assertion runners."""
from __future__ import annotations

import json

from maxapi.executor.http_client import CapturedResponse
from maxapi.verification.assertions import RUNNERS, run_assertion


def _resp(status: int, body: str) -> CapturedResponse:
    return CapturedResponse(
        status_code=status, headers={"Content-Type": "application/json"},
        body_excerpt=body, body_bytes=len(body.encode("utf-8")),
        content_type="application/json", elapsed_ms=1.0,
    )


# ── registry ──────────────────────────────────────────────────

def test_runners_now_25():
    assert len(RUNNERS) == 25


def test_graphql_kinds_registered():
    for k in ("response_contains_graphql_errors",
              "response_contains_schema_types",
              "response_blocks_deep_query"):
        assert k in RUNNERS


# ── response_contains_graphql_errors ──────────────────────────

def test_graphql_errors_absent_passes():
    r = run_assertion("response_contains_graphql_errors",
                      _resp(200, '{"data": {"user": {"id": 1}}}'), {})
    assert r.passed


def test_graphql_errors_empty_array_passes():
    r = run_assertion("response_contains_graphql_errors",
                      _resp(200, '{"data": null, "errors": []}'), {})
    assert r.passed


def test_graphql_errors_present_fails():
    r = run_assertion("response_contains_graphql_errors",
                      _resp(200, '{"errors": [{"message": "Cannot query field"}]}'), {})
    assert not r.passed


def test_graphql_errors_empty_body_fails_closed():
    r = run_assertion("response_contains_graphql_errors", _resp(200, ""), {})
    assert not r.passed


# ── response_contains_schema_types ────────────────────────────

def test_schema_types_absent_passes():
    r = run_assertion("response_contains_schema_types",
                      _resp(200, '{"data": {"__typename": "Query"}}'), {})
    assert r.passed


def test_schema_types_present_fails():
    r = run_assertion("response_contains_schema_types",
                      _resp(200, '{"__schema": {"types": []}}'), {})
    assert not r.passed
    assert "__schema" in r.evidence["found"]


def test_schema_types_empty_body_fails_closed():
    r = run_assertion("response_contains_schema_types", _resp(200, ""), {})
    assert not r.passed


# ── response_blocks_deep_query ────────────────────────────────

def test_deep_query_blocked_by_400_passes():
    r = run_assertion("response_blocks_deep_query", _resp(400, '{"error":"bad"}'), {})
    assert r.passed


def test_deep_query_blocked_by_depth_marker_passes():
    r = run_assertion("response_blocks_deep_query",
                      _resp(200, '{"errors":[{"message":"Query depth exceeds maximum"}]}'), {})
    assert r.passed


def test_deep_query_not_blocked_fails():
    r = run_assertion("response_blocks_deep_query",
                      _resp(200, '{"data":{"a":{"a":{"__typename":"X"}}}}'), {})
    assert not r.passed

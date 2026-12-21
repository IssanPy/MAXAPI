"""Phase 5 — injection-detection assertion runners."""
from __future__ import annotations

from maxapi.executor.http_client import CapturedResponse
from maxapi.verification.assertions import RUNNERS, run_assertion


def _resp(body: str, status: int = 200) -> CapturedResponse:
    return CapturedResponse(
        status_code=status,
        headers={"Content-Type": "application/json"},
        body_excerpt=body,
        body_bytes=len(body.encode("utf-8")),
        content_type="application/json",
        elapsed_ms=1.0,
    )


# ── registry ──────────────────────────────────────────────────

def test_runners_now_25():
    assert len(RUNNERS) == 25


def test_new_kinds_registered():
    for k in ("response_contains_sql_error",
              "response_contains_stack_trace",
              "response_reflects_payload"):
        assert k in RUNNERS


# ── response_contains_sql_error ───────────────────────────────

def test_sql_error_absent_passes():
    r = run_assertion("response_contains_sql_error",
                      _resp('{"items": []}'), {})
    assert r.passed


def test_sql_error_marker_fails():
    r = run_assertion("response_contains_sql_error",
                      _resp("You have an error in your SQL syntax near '1'"), {})
    assert not r.passed
    assert "sql syntax" in r.detail.lower()


def test_sql_error_empty_body_fails_closed():
    r = run_assertion("response_contains_sql_error", _resp(""), {})
    assert not r.passed
    assert "empty response body" in r.detail.lower()


def test_sql_error_custom_markers():
    r = run_assertion("response_contains_sql_error",
                      _resp("custom leak XYZ123"),
                      {"markers": ["xyz123"]})
    assert not r.passed


# ── response_contains_stack_trace ─────────────────────────────

def test_stack_trace_absent_passes():
    r = run_assertion("response_contains_stack_trace",
                      _resp('{"ok": true}'), {})
    assert r.passed


def test_stack_trace_present_fails():
    r = run_assertion("response_contains_stack_trace",
                      _resp("Traceback (most recent call last): ..."), {})
    assert not r.passed


def test_stack_trace_empty_body_fails_closed():
    r = run_assertion("response_contains_stack_trace", _resp(""), {})
    assert not r.passed


# ── response_reflects_payload ─────────────────────────────────

def test_reflects_payload_verbatim_fails():
    r = run_assertion("response_reflects_payload",
                      _resp("<html><script>alert(1)</script></html>"),
                      {"payload": "<script>alert(1)</script>"})
    assert not r.passed
    assert r.evidence["reflected"] is True


def test_reflects_payload_encoded_passes():
    # HTML-encoded reflection -> not verbatim -> passes (correct: encoded != XSS)
    r = run_assertion("response_reflects_payload",
                      _resp("<html>&lt;script&gt;alert(1)&lt;/script&gt;</html>"),
                      {"payload": "<script>alert(1)</script>"})
    assert r.passed
    assert r.evidence["reflected"] is False


def test_reflects_payload_missing_param_fails_closed():
    r = run_assertion("response_reflects_payload", _resp("<html></html>"), {})
    assert not r.passed
    assert "no payload" in r.detail.lower()


def test_reflects_payload_absent_passes():
    r = run_assertion("response_reflects_payload",
                      _resp('{"result": "clean"}'),
                      {"payload": "1' OR '1'='1"})
    assert r.passed

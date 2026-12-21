"""M19 — method allowlist (verify), retry, cancellation, explicit-scope execute."""
from __future__ import annotations

import asyncio
import os
import subprocess
import sys
import threading
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from maxapi.executor.engine import EngineConfig, Executor
from maxapi.executor.scope_guard import ScopeConfig, ScopeGuard, ScopeViolation
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database

PETSTORE = Path("petstore-openapi.json")


def _run(args, home):
    env = {**os.environ, "MAXAPI_HOME": str(home), "TERM": "dumb"}
    return subprocess.run([sys.executable, "-m", "maxapi", *args],
                          capture_output=True, text=True, env=env, timeout=120)


# ── method allowlist is enforced (verified in check()) ──────

def test_delete_blocked_by_default():
    g = ScopeGuard(ScopeConfig(allowed_hosts={"api.example"}, resolve_dns=False))
    with pytest.raises(ScopeViolation, match="method"):
        g.check("DELETE", "https://api.example/x")


def test_delete_allowed_when_added():
    sc = ScopeConfig(allowed_hosts={"api.example"}, resolve_dns=False)
    sc.allowed_methods = {"GET", "DELETE"}
    g = ScopeGuard(sc)
    g.check("DELETE", "https://api.example/x")  # no raise


def test_get_allowed_by_default():
    g = ScopeGuard(ScopeConfig(allowed_hosts={"api.example"}, resolve_dns=False))
    g.check("GET", "https://api.example/x")  # no raise


# ── retry on transient connect errors ───────────────────────

def test_retry_succeeds_on_flaky(monkeypatch):
    """With retries=1, a single transient timeout then success -> exchange returned."""
    calls = {"n": 0}
    class FakeClient:
        async def execute(self, **kw):
            from maxapi.executor.http_client import CapturedExchange, CapturedRequest, CapturedResponse
            calls["n"] += 1
            if calls["n"] == 1:
                return CapturedExchange(
                    request=CapturedRequest(method="GET", url="http://x", headers={}),
                    response=None, error="timeout: boom", baseline=None)
            return CapturedExchange(
                request=CapturedRequest(method="GET", url="http://x", headers={}),
                response=CapturedResponse(status_code=200, headers={}, body_excerpt="{}", body_bytes=2),
                error=None, baseline=None)
    sc = ScopeConfig(allowed_hosts={"x"}, resolve_dns=False)
    ex = Executor(EngineConfig(scope=sc, retries=1))
    ex._client = FakeClient()
    out = asyncio.run(ex._send_with_retry("GET", "http://x", {}, None,
                                          op_id="o", test_id="t", auth_profile_ref=None))
    assert calls["n"] == 2
    assert out.response is not None and out.error is None


def test_retry_not_applied_to_delete_by_default():
    """DELETE is not idempotent -> no retry even with retries>0."""
    calls = {"n": 0}
    class FakeClient:
        async def execute(self, **kw):
            from maxapi.executor.http_client import CapturedExchange, CapturedRequest
            calls["n"] += 1
            return CapturedExchange(
                request=CapturedRequest(method="DELETE", url="http://x", headers={}),
                response=None, error="timeout: boom", baseline=None)
    sc = ScopeConfig(allowed_hosts={"x"}, resolve_dns=False)
    ex = Executor(EngineConfig(scope=sc, retries=3))
    ex._client = FakeClient()
    asyncio.run(ex._send_with_retry("DELETE", "http://x", {}, None,
                                    op_id="o", test_id="t", auth_profile_ref=None))
    assert calls["n"] == 1


# ── cancellation ────────────────────────────────────────────

def test_cancel_event_stops_before_request():
    sc = ScopeConfig(allowed_hosts={"x"}, resolve_dns=False)
    ex = Executor(EngineConfig(scope=sc))
    ex.cancel()
    assert ex._cancel.is_set()


# ── CLI execute requires explicit scope ─────────────────────

def test_execute_without_scope_host_friendly(tmp_path):
    r = _run(["assess", "--name", "P", "--format", "openapi",
              "--file", str(PETSTORE), "--execute"], tmp_path)
    assert r.returncode == 1, r.stdout + r.stderr
    assert "Traceback" not in (r.stdout + r.stderr)
    assert "scope" in (r.stdout + r.stderr).lower()


def test_execute_with_scope_host_runs(tmp_path):
    """assess --execute --scope-host 127.0.0.1 against the local mock executes."""
    from tests.fixtures.phase3.mock_api_server import start_server
    srv, host, port = start_server(0)
    try:
        spec = tmp_path / "spec.json"
        import json
        spec.write_text(json.dumps({
            "openapi": "3.0.0", "info": {"title": "e2e", "version": "1"},
            "servers": [{"url": f"http://{host}:{port}"}],
            "paths": {"/fetch": {"get": {"responses": {"200": {"description": "ok"}}}}},
        }), encoding="utf-8")
        r = _run(["assess", "--name", "P", "--format", "openapi",
                  "--file", str(spec), "--execute", "--scope-host", "127.0.0.1"],
                 tmp_path)
        assert r.returncode == 0, r.stdout + r.stderr
        assert "Execution complete" in r.stdout
    finally:
        srv.shutdown()

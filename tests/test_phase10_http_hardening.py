"""Phase 10 — HTTP client hardening guards + redirect behaviour."""
from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from maxapi.executor.http_client import HttpClient
from tests.fixtures.phase10.mock_api_server import start_server


def test_source_has_verify_true():
    src = Path("maxapi/executor/http_client.py").read_text(encoding="utf-8")
    assert "verify=True" in src
    assert "verify=False" not in src


def test_source_has_trust_env_false():
    src = Path("maxapi/executor/http_client.py").read_text(encoding="utf-8")
    assert "trust_env=False" in src


def test_source_has_follow_redirects_false():
    src = Path("maxapi/executor/http_client.py").read_text(encoding="utf-8")
    assert "follow_redirects=False" in src


def test_redirect_not_followed():
    """A 302 is returned as-is (status 302), not followed to the Location."""
    srv, host, port = start_server(0)
    try:
        client = HttpClient()
        ex = asyncio.run(client.execute(
            method="GET", url=f"http://{host}:{port}/redirect"))
        assert ex.response is not None
        assert ex.response.status_code == 302
        assert ex.error is None
    finally:
        srv.shutdown()

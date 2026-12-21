"""Phase 7 — SSRF URL mutation kind + allowlist."""
from __future__ import annotations

import json

import pytest

from maxapi.test_library.mutations import (
    ALLOWED_MUTATION_KINDS,
    SSRF_PAYLOADS,
    RequestMutation,
    apply_mutations,
)


def test_ssrf_url_kind_allowlisted():
    assert "ssrf_url" in ALLOWED_MUTATION_KINDS


@pytest.mark.parametrize("url", sorted(SSRF_PAYLOADS))
def test_safe_ssrf_url_accepted(url):
    m = RequestMutation(kind="ssrf_url", params={"url": url})
    assert m.params["url"] == url


@pytest.mark.parametrize("url", [
    "http://internal.company.local/admin",
    "http://10.0.0.1/",
    "gopher://127.0.0.1:6379/_FLUSHALL",   # destructive — must be rejected
    "http://169.254.169.254/latest/user-data",  # not in allowlist
    "",
    None,
])
def test_unknown_ssrf_url_rejected(url):
    with pytest.raises(ValueError, match="allowlist"):
        RequestMutation(kind="ssrf_url", params={"url": url})


def test_ssrf_url_empty_params_rejected():
    with pytest.raises(ValueError, match="ssrf_url requires"):
        RequestMutation(kind="ssrf_url", params={})


def test_ssrf_url_applies_to_query_when_no_body():
    m = RequestMutation(kind="ssrf_url", params={"url": "http://127.0.0.1/"})
    r = apply_mutations(
        base_method="GET", base_url="http://api.example/fetch",
        base_headers={}, base_body=None, mutations=[m],
    )
    assert r.blocked_reason is None
    assert "url=http://127.0.0.1/" in r.url


def test_ssrf_url_applies_to_json_body_when_present():
    m = RequestMutation(kind="ssrf_url", params={"callback": "file:///etc/hostname"})
    r = apply_mutations(
        base_method="POST", base_url="http://api.example/hook",
        base_headers={"Content-Type": "application/json"},
        base_body='{"event": "ping"}',
        mutations=[m],
    )
    assert r.blocked_reason is None
    data = json.loads(r.body)
    assert data["callback"] == "file:///etc/hostname"
    assert data["event"] == "ping"

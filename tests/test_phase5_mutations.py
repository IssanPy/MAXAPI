"""Phase 5 — injection mutation kinds + payload allowlist."""
from __future__ import annotations

import json

import pytest

from maxapi.test_library.mutations import (
    ALLOWED_MUTATION_KINDS,
    INJECTION_PAYLOADS,
    MutatedRequest,
    RequestMutation,
    apply_mutations,
)


def _base():
    return dict(
        base_method="GET",
        base_url="http://x/items?limit=10",
        base_headers={"Accept": "*/*"},
        base_body=None,
    )


def test_allowed_kinds_includes_three_inject_kinds():
    for k in ("query_inject", "path_inject", "body_inject"):
        assert k in ALLOWED_MUTATION_KINDS


@pytest.mark.parametrize("payload", sorted(INJECTION_PAYLOADS))
def test_safe_payload_accepted(payload):
    m = RequestMutation(kind="query_inject",
                        params={"field": "q", "payload": payload})
    assert m.params["payload"] == payload


@pytest.mark.parametrize("payload", [
    "DROP TABLE users",
    "; rm -rf /",
    "<script>document.cookie</script>",
    "",
    None,
])
def test_unknown_payload_rejected(payload):
    with pytest.raises(ValueError, match="payload"):
        RequestMutation(kind="query_inject",
                        params={"field": "q", "payload": payload})


def test_query_inject_applies_to_url():
    m = RequestMutation(kind="query_inject",
                        params={"field": "q", "payload": "1' OR '1'='1"})
    r = apply_mutations(**_base(), mutations=[m])
    assert r.blocked_reason is None
    assert "q=" in r.url
    # payload is percent-encoded in the query string
    assert "%27" in r.url


def test_path_inject_replaces_segment():
    m = RequestMutation(kind="path_inject",
                        params={"payload": "../etc/passwd"})
    r = apply_mutations(
        base_method="GET",
        base_url="http://x/items/{id}",
        base_headers={},
        base_body=None,
        mutations=[m],
    )
    assert r.blocked_reason is None
    assert r.url == "http://x/items/../etc/passwd"


def test_body_inject_sets_json_field():
    m = RequestMutation(kind="body_inject",
                        params={"field": "name", "payload": "<script>alert(1)</script>"})
    r = apply_mutations(
        base_method="POST",
        base_url="http://x/items",
        base_headers={"Content-Type": "application/json"},
        base_body='{"name": "ok"}',
        mutations=[m],
    )
    assert r.blocked_reason is None
    data = json.loads(r.body)
    assert data["name"] == "<script>alert(1)</script>"


def test_inject_with_placeholder_is_blocked():
    # {OTHER} is not in INJECTION_PAYLOADS -> rejected at construction
    with pytest.raises(ValueError, match="not in the safe allowlist"):
        RequestMutation(kind="body_inject",
                        params={"field": "name", "payload": "{OTHER}"})

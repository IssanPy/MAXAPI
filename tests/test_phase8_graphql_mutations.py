"""Phase 8 — GraphQL probe mutations + fixed probe documents."""
from __future__ import annotations

import json

import pytest

from maxapi.test_library.mutations import (
    ALLOWED_MUTATION_KINDS,
    GRAPHQL_PROBES,
    RequestMutation,
    apply_mutations,
)


@pytest.mark.parametrize("kind", [
    "graphql_introspection",
    "graphql_deep_query",
    "graphql_alias_overload",
])
def test_graphql_kind_allowlisted(kind):
    assert kind in ALLOWED_MUTATION_KINDS
    assert kind in GRAPHQL_PROBES


@pytest.mark.parametrize("kind", sorted(GRAPHQL_PROBES))
def test_graphql_probe_sets_json_body(kind):
    m = RequestMutation(kind=kind, params={})
    r = apply_mutations(
        base_method="POST", base_url="http://api.example/graphql",
        base_headers={}, base_body=None, mutations=[m],
    )
    assert r.blocked_reason is None
    data = json.loads(r.body)
    assert data["query"] == GRAPHQL_PROBES[kind]
    assert data["variables"] == {}
    assert r.headers["Content-Type"] == "application/json"
    assert r.headers["X-MAXAPI-GraphQL-Probe"] == kind


def test_introspection_probe_contains_schema():
    assert "__schema" in GRAPHQL_PROBES["graphql_introspection"]


def test_deep_query_probe_is_deep():
    # depth-10 nest: "a " should appear 10 times
    assert GRAPHQL_PROBES["graphql_deep_query"].count("a {") == 10


def test_alias_overload_probe_has_50_aliases():
    assert GRAPHQL_PROBES["graphql_alias_overload"].count("__typename") == 50


def test_unknown_graphql_kind_rejected():
    # e.g. a made-up kind not in the allowlist -> ValueError at construction
    with pytest.raises(ValueError, match="allowlisted"):
        RequestMutation(kind="graphql_drop_database", params={})

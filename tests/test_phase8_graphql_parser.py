"""Phase 8 — GraphQL document parser."""
from __future__ import annotations

from pathlib import Path

import pytest

from maxapi.parsers.base import SourceType
from maxapi.parsers.graphql import parse_graphql


def _write(tmp_path: Path, text: str, name: str = "doc.graphql") -> Path:
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


SAMPLE = """
query GetUser($id: ID!) {
  user(id: $id) { id name }
}

mutation UpdateUser($id: ID!, $name: String!) {
  updateUser(id: $id, name: $name) { id name }
}
"""


def test_source_type_graphql_exists():
    assert SourceType.GRAPHQL.value == "graphql"


def test_two_operations_parsed(tmp_path):
    p = _write(tmp_path, SAMPLE)
    r = parse_graphql(p)
    assert len(r.normalized) == 2
    names = {op.name for op in r.normalized}
    assert names == {"GetUser", "UpdateUser"}


def test_operations_are_post_to_graphql(tmp_path):
    p = _write(tmp_path, SAMPLE)
    r = parse_graphql(p)
    for op in r.normalized:
        assert op.method == "POST"
        assert op.path == "/graphql"
        assert op.source_type == SourceType.GRAPHQL


def test_request_body_carries_query_text(tmp_path):
    p = _write(tmp_path, SAMPLE)
    r = parse_graphql(p)
    for op in r.normalized:
        assert op.body is not None
        assert "query" in op.body
        assert "variables" in op.body
        assert op.name in op.body["query"]


def test_anonymous_document_yields_one_operation(tmp_path):
    p = _write(tmp_path, "{ __typename }")
    r = parse_graphql(p)
    assert len(r.normalized) == 1
    assert r.normalized[0].name == "anonymous"


def test_empty_document_is_invalid_not_silent(tmp_path):
    p = _write(tmp_path, "   \n")
    r = parse_graphql(p)
    assert len(r.normalized) == 0
    assert len(r.invalid) == 1
    assert "empty" in r.invalid[0].reason.lower()


def test_missing_file_is_invalid(tmp_path):
    r = parse_graphql(tmp_path / "does-not-exist.graphql")
    assert len(r.normalized) == 0
    assert len(r.invalid) == 1


def test_reconciliation_contract_holds(tmp_path):
    """normalized + invalid == total_source_items (hard contract)."""
    p = _write(tmp_path, SAMPLE)
    r = parse_graphql(p)
    total = r.summary.total_source_items
    assert (r.summary.normalized + r.summary.duplicate + r.summary.excluded
            + r.summary.unsupported + r.summary.invalid) == total

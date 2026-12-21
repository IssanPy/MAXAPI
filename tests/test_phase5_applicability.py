"""Phase 5 — injection applicability predicates."""
from __future__ import annotations

from maxapi.test_library.applicability import (
    PREDICATES,
    OperationContext,
    is_applicable,
)


def test_all_4_inject_predicates_registered():
    for tid in ("INJECT-SQL-001", "INJECT-XSS-001",
                "INJECT-PATH-001", "INJECT-NOSQL-001"):
        assert tid in PREDICATES


def test_sql_applicable_with_query_surface():
    op = OperationContext(method="GET", path="/items",
                          query_params={"q": ""})
    assert is_applicable("INJECT-SQL-001", op).applicable is True


def test_sql_not_applicable_without_surface():
    op = OperationContext(method="GET", path="/health")
    assert is_applicable("INJECT-SQL-001", op).applicable is False


def test_xss_applicable_with_body_surface():
    op = OperationContext(method="POST", path="/comments")
    assert is_applicable("INJECT-XSS-001", op).applicable is True


def test_path_applicable_with_path_param():
    op = OperationContext(method="GET", path="/items/{id}",
                          path_params=["id"])
    assert is_applicable("INJECT-PATH-001", op).applicable is True


def test_path_not_applicable_without_path_param():
    op = OperationContext(method="GET", path="/items")
    assert is_applicable("INJECT-PATH-001", op).applicable is False


def test_nosql_applicable_with_body_surface():
    op = OperationContext(method="POST", path="/search")
    assert is_applicable("INJECT-NOSQL-001", op).applicable is True


def test_nosql_not_applicable_without_body_surface():
    op = OperationContext(method="GET", path="/search")
    assert is_applicable("INJECT-NOSQL-001", op).applicable is False

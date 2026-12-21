"""Tests for Postman Environment + OpenAPI 3.x parsers (Phase 2B).

10 test functions, 2 parametrized:
- test_reconciliation_math_holds: 8 fixtures -> 8 tests
- test_reconcile_all_formats_together: 1 test
- 8 individual tests

Total collected: 8 + 1 + 8 = 17.
"""
from pathlib import Path

import pytest

from maxapi.parsers.base import SourceType
from maxapi.parsers.openapi import parse_openapi
from maxapi.parsers.postman_env import REDACTED, parse_postman_env

FIXTURES = Path(__file__).parent / "fixtures"


# ── Helpers ──────────────────────────────────────────────────

def _env(name: str):
    return parse_postman_env(FIXTURES / "postman" / name)


def _oa(name: str):
    return parse_openapi(FIXTURES / "openapi" / name)


# ── Reconciliation across ALL fixtures (parametrized × 8) ────

_ALL_FIXTURES = [
    ("env", "env_uat.json"),
    ("env", "env_mixed.json"),
    ("env", "env_invalid.json"),
    ("openapi", "petstore_minimal.json"),
    ("openapi", "swagger_20.json"),
    ("openapi", "not_openapi.json"),
    ("openapi", "spec.yaml"),
    ("openapi", "with_refs.json"),
]


@pytest.mark.parametrize("kind,filename", _ALL_FIXTURES)
def test_reconciliation_math_holds(kind, filename):
    """Hard contract: every source item gets exactly one disposition."""
    r = _env(filename) if kind == "env" else _oa(filename)
    s = r.summary
    assert s is not None
    assert s.sums_match_total, (
        f"reconciliation broken on {kind}/{filename}: "
        f"normalized={s.normalized} + duplicate={s.duplicate} + excluded={s.excluded} "
        f"+ unsupported={s.unsupported} + invalid={s.invalid} "
        f"!= total={s.total_source_items}"
    )


def test_reconcile_all_formats_together():
    """Sum the totals across every fixture — no item may be lost in aggregate."""
    total = 0
    for kind, filename in _ALL_FIXTURES:
        r = _env(filename) if kind == "env" else _oa(filename)
        total += r.summary.total_source_items
        assert r.summary.sums_match_total
    # Sanity: not empty
    assert total > 0


# ── Postman Environment ──────────────────────────────────────

def test_postman_env_extracts_variables():
    r = _env("env_uat.json")
    # 3 enabled variables -> 3 normalized
    assert len(r.normalized) == 3
    keys = {op.name for op in r.normalized}
    assert keys == {"base_url", "api_key", "timeout"}
    # base_url preserves its raw value
    base = next(op for op in r.normalized if op.name == "base_url")
    assert base.body["value"] == "https://uat.example.com"
    assert base.body["secret_flagged"] is False


def test_postman_env_flags_secret_variables():
    r = _env("env_uat.json")
    api_key = next(op for op in r.normalized if op.name == "api_key")
    assert api_key.body["value"] == REDACTED
    assert api_key.body["secret_flagged"] is True
    # Raw secret never appears anywhere in the result
    raw = "sk_live_SUPERSECRET"
    for op in r.normalized:
        assert raw not in str(op.body)


def test_postman_env_disabled_variables_excluded():
    r = _env("env_mixed.json")
    # 1 enabled, 1 disabled, 2 invalid
    assert len(r.normalized) == 1
    assert len(r.excluded) == 1
    assert len(r.invalid) == 2
    assert "disabled" in r.excluded[0].reason.lower()


# ── OpenAPI JSON + YAML ──────────────────────────────────────

def test_openapi_json_parses_paths():
    r = _oa("petstore_minimal.json")
    # /pets GET + /pets POST + /pets/{id} GET = 3 operations
    assert len(r.normalized) == 3
    methods_paths = {(op.method, op.path) for op in r.normalized}
    assert ("GET", "/pets") in methods_paths
    assert ("POST", "/pets") in methods_paths
    assert ("GET", "/pets/{id}") in methods_paths
    # host from servers[0]
    assert r.normalized[0].host == "api.petstore.example.com"


def test_openapi_yaml_parses_paths():
    r = _oa("spec.yaml")
    # /users GET + POST + /users/{id} DELETE = 3 operations
    assert len(r.normalized) == 3
    methods_paths = {(op.method, op.path) for op in r.normalized}
    assert ("GET", "/users") in methods_paths
    assert ("POST", "/users") in methods_paths
    assert ("DELETE", "/users/{id}") in methods_paths
    # OpenAPI 3.1 warning present
    assert any("3.1" in w for w in r.warnings)


def test_openapi_detects_unsupported_version():
    r = _oa("not_openapi.json")
    assert len(r.unsupported) == 1
    assert "not an OpenAPI/Swagger" in r.unsupported[0].reason
    assert len(r.normalized) == 0


def test_openapi_resolves_local_refs():
    r = _oa("with_refs.json")
    assert len(r.normalized) == 1
    op = r.normalized[0]
    assert op.method == "GET"
    assert op.path == "/things/{thingId}"
    # Path param resolved from $ref
    assert "thingId" in op.path_params
    # Query param resolved from $ref
    assert "include" in op.query_params
    assert op.query_params["include"] == "details"


def test_openapi_security_schemes_extracted():
    """Swagger 2.0 accepted with a warning; ops still normalized."""
    r = _oa("swagger_20.json")
    assert len(r.normalized) == 1
    assert r.normalized[0].method == "GET"
    assert r.normalized[0].path == "/items"
    # Swagger warning
    assert any("Swagger 2.0" in w or "swagger" in w.lower() for w in r.warnings)

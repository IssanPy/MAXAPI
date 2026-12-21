"""Test-case library tests (M5).

17 collected tests:
- 4 schema/registry basics
- 6 applicability rules (one per test case)
- 4 planner-side honesty (unimplemented categories, manual plan)
- 3 loader/registry error handling
"""
from pathlib import Path

import pytest

from maxapi.test_library.applicability import (
    ApplicabilityResult,
    OperationContext,
    is_applicable,
)
from maxapi.test_library.registry import (
    OWASP_CATEGORIES,
    build_registry,
    manual_test_plan_section,
)
from maxapi.test_library.schemas import SafetyClassification

# The repo's library dir is ~/MAXAPI/library/test_cases when installed editable.
# Resolve relative to this test file: tests/ -> ../library/test_cases
LIBRARY_DIR = Path(__file__).parent.parent / "library" / "test_cases"


# ── Schema / registry (4) ────────────────────────────────────

def test_yaml_schema_valid():
    """All 12 YAML files validate against TestCaseDefinition (Phase 3 — 12 total)."""
    reg = build_registry(LIBRARY_DIR)
    # Phase 3 added 6 new YAML definitions — now 12 total.
    assert len(reg.list_all()) == 19


def test_loader_loads_all_six():
    """All 16 YAML definitions load (Phase 5: +4 injection tests)."""
    reg = build_registry(LIBRARY_DIR)
    ids = {c.test_id for c in reg.list_all()}
    assert ids == {
        "AUTHZ-BOLA-001",
        "AUTH-TOKEN-001",
        "AUTH-TOKEN-002",
        "BOPLA-001",
        "RESOURCE-001",
        "AUTHZ-BFLA-001",
        "FLOW-001",
        "SSRF-001",
        "MISCONF-HEADERS-001",
        "MISCONF-CORS-001",
        "INVENTORY-001",
        "UNSAFE-CONSUME-001",
        "INJECT-SQL-001",
        "INJECT-XSS-001",
        "INJECT-PATH-001",
        "INJECT-NOSQL-001",
        "GRAPHQL-INTROSPECTION-001",
        "GRAPHQL-DEPTH-001",
        "GRAPHQL-ALIAS-001",
    }


def test_registry_get_by_test_id():
    reg = build_registry(LIBRARY_DIR)
    bola = reg.get("AUTHZ-BOLA-001")
    assert bola is not None
    assert bola.definition.name.startswith("Cross-user")


def test_registry_list_by_owasp():
    reg = build_registry(LIBRARY_DIR)
    api1 = reg.list_by_owasp("API1:2023")
    assert len(api1) == 1
    assert api1[0].test_id == "AUTHZ-BOLA-001"


# ── Applicability rules (6) ──────────────────────────────────

def test_applicability_bola001_requires_path_param():
    """AUTHZ-BOLA-001 needs a path param + auth + ownership map."""
    # Without path param -> not applicable
    op = OperationContext(method="GET", path="/users",
                          auth={"security": [{"bearerAuth": []}]},
                          has_ownership_map=True)
    r = is_applicable("AUTHZ-BOLA-001", op)
    assert r.applicable is False
    assert "path parameter" in r.reason

    # With path param + auth + ownership map -> applicable
    op2 = OperationContext(method="GET", path="/users/{id}",
                           path_params=["id"],
                           auth={"security": [{"bearerAuth": []}]},
                           has_ownership_map=True)
    r2 = is_applicable("AUTHZ-BOLA-001", op2)
    assert r2.applicable is True


def test_applicability_token001_always_for_authed_ops():
    """AUTH-TOKEN-001 applicable iff operation declares auth requirements."""
    authed = OperationContext(method="GET", path="/me",
                              auth={"security": [{"bearerAuth": []}]})
    r = is_applicable("AUTH-TOKEN-001", authed)
    assert r.applicable is True

    public = OperationContext(method="GET", path="/health", auth={})
    r2 = is_applicable("AUTH-TOKEN-001", public)
    assert r2.applicable is False


def test_applicability_token002_requires_auth_scheme():
    """AUTH-TOKEN-002 applicable on bearer/JWT/oauth schemes."""
    bearer = OperationContext(method="GET", path="/me",
                              auth={"security": [{"bearerAuth": []}]})
    r = is_applicable("AUTH-TOKEN-002", bearer)
    assert r.applicable is True

    api_key = OperationContext(method="GET", path="/me",
                               auth={"security": [{"apiKeyHeader": []}]})
    r2 = is_applicable("AUTH-TOKEN-002", api_key)
    assert r2.applicable is False


def test_applicability_bfal001_requires_role_matrix():
    """AUTHZ-BFLA-001 needs the role matrix to be built (M4 output)."""
    no_matrix = OperationContext(method="POST", path="/admin/users")
    r = is_applicable("AUTHZ-BFLA-001", no_matrix)
    assert r.applicable is None
    assert "role matrix" in r.reason

    with_matrix = OperationContext(method="POST", path="/admin/users",
                                   has_role_matrix=True)
    r2 = is_applicable("AUTHZ-BFLA-001", with_matrix)
    assert r2.applicable is True


def test_applicability_headers001_always():
    """MISCONF-HEADERS-001 applicable to every operation."""
    for method in ("GET", "POST", "DELETE", "OPTIONS"):
        op = OperationContext(method=method, path="/anything")
        r = is_applicable("MISCONF-HEADERS-001", op)
        assert r.applicable is True


def test_applicability_cors001_on_cors_operations():
    """MISCONF-CORS-001: heuristic — applicable to common methods."""
    get_op = OperationContext(method="GET", path="/api/data")
    assert is_applicable("MISCONF-CORS-001", get_op).applicable is True
    options_op = OperationContext(method="OPTIONS", path="/api/data")
    assert is_applicable("MISCONF-CORS-001", options_op).applicable is True


# ── Planner-side honesty (4) ─────────────────────────────────

def test_not_implemented_categories_are_marked():
    """Phase 3: all 10 OWASP categories are implemented — none NOT_IMPLEMENTED."""
    reg = build_registry(LIBRARY_DIR)
    not_impl = reg.not_implemented_categories()
    assert not_impl == [], f"Expected no NOT_IMPLEMENTED categories, got: {not_impl}"


def test_manual_plan_includes_unimplemented_categories():
    """Phase 3: all 10 implemented → manual_test_plan_section returns the
    ALL_IMPLEMENTED positive entry (not 6 NOT_IMPLEMENTED entries)."""
    entries = manual_test_plan_section()
    assert len(entries) == 1
    assert entries[0]["status"] == "ALL_IMPLEMENTED"
    assert entries[0]["category"] == "NONE"
    assert entries[0]["recommendation"]


def test_applicability_missing_precondition_returns_undecided():
    """Missing precondition -> applicable=None, not False."""
    # Ownership map missing -> AUTHZ-BOLA-001 undecided
    op = OperationContext(method="GET", path="/users/{id}",
                          path_params=["id"],
                          auth={"security": [{"bearerAuth": []}]},
                          has_ownership_map=False)
    r = is_applicable("AUTHZ-BOLA-001", op)
    assert r.applicable is None
    assert "precondition missing" in r.reason


def test_safety_classification_all_safe_or_caution():
    """v1.0 library must not contain any 'dangerous' test."""
    reg = build_registry(LIBRARY_DIR)
    for case in reg.list_all():
        assert case.definition.safety_classification in (
            SafetyClassification.SAFE, SafetyClassification.CAUTION
        ), f"{case.test_id} has dangerous safety classification"


# ── Loader / registry error handling (3) ─────────────────────

def test_registry_handles_invalid_yaml_gracefully(tmp_path):
    """A malformed YAML is skipped, not fatal."""
    bad = tmp_path / "bad.yaml"
    bad.write_text("not: valid: yaml: : :", encoding="utf-8")
    reg = build_registry(tmp_path)
    # No crash, zero valid entries from this dir
    assert len(reg.list_all()) == 0


def test_registry_handles_missing_test_id(tmp_path):
    """A YAML missing required fields is skipped with a warning."""
    bad = tmp_path / "no_id.yaml"
    bad.write_text("name: only a name\n", encoding="utf-8")
    reg = build_registry(tmp_path)
    assert len(reg.list_all()) == 0


def test_test_version_recorded():
    """Each loaded test case carries its version from YAML."""
    reg = build_registry(LIBRARY_DIR)
    for case in reg.list_all():
        assert case.version == "1.0.0"
        assert case.definition.version == "1.0.0"

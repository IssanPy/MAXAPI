"""Phase 1 schema tests — extended TestCaseDefinition, mutations, logic.

22 tests:
- 4 backward compat
- 10 mutation kinds (+ 1 allowlist rejection)
- 5 assertion logic modes
- 2 integration (mutations against Operation, logic against real assertions)
"""
from pathlib import Path

import pytest
from pydantic import ValidationError

from maxapi.test_library.logic import AssertionLogic, LogicMode, evaluate_logic
from maxapi.test_library.mutations import (
    ALLOWED_MUTATION_KINDS,
    RequestMutation,
    apply_mutations,
)
from maxapi.test_library.registry import build_registry
from maxapi.test_library.schemas import (
    FixtureRef,
    RiskLevel,
    SafetyClassification,
    TestCaseDefinition,
    TestOutcome,
)


def _valid_definition_dict(**overrides):
    d = {
        "test_id": "TEST-001",
        "version": "1.0.0",
        "name": "Test",
        "description": "Test",
        "owasp_category": "API8:2023",
        "objective": "Test",
        "applicability": "always",
        "expected_secure_behaviour": "Secure",
    }
    d.update(overrides)
    return d


# ── 4 backward-compat tests ─────────────────────────────────

def test_existing_six_yaml_still_load():
    reg = build_registry(Path("library/test_cases"))
    loaded = reg.list_all()
    assert len(loaded) == 19  # Phase 3: 12 total
    ids = {c.test_id for c in loaded}
    assert ids == {
        "AUTHZ-BOLA-001", "AUTH-TOKEN-001", "AUTH-TOKEN-002",
        "BOPLA-001", "RESOURCE-001", "AUTHZ-BFLA-001",
        "FLOW-001", "SSRF-001", "MISCONF-HEADERS-001",
        "MISCONF-CORS-001", "INVENTORY-001", "UNSAFE-CONSUME-001",
        "INJECT-SQL-001", "INJECT-XSS-001", "INJECT-PATH-001",
        "INJECT-NOSQL-001",
        "GRAPHQL-INTROSPECTION-001", "GRAPHQL-DEPTH-001", "GRAPHQL-ALIAS-001",
    }


def test_new_fields_have_defaults():
    d = TestCaseDefinition(**_valid_definition_dict())
    assert d.request_mutations == []
    assert d.assertion_logic.mode == LogicMode.ALL_MUST_PASS
    assert d.risk_level == RiskLevel.SAFE
    assert d.positive_fixture is None
    assert d.negative_fixture is None
    assert d.remediation is None
    assert d.manual_validation_steps == []
    assert d.references == []


def test_extra_forbid_still_works():
    with pytest.raises(ValidationError):
        TestCaseDefinition(**_valid_definition_dict(typo_field="x"))


def test_old_18_fields_unchanged():
    d = TestCaseDefinition(**_valid_definition_dict(
        safety_classification=SafetyClassification.CAUTION,
        manual_review_required=True,
        known_limitations=["lim1"],
        required_roles=["user"],
        preconditions=["pre1"],
    ))
    assert d.test_id == "TEST-001"
    assert d.safety_classification == SafetyClassification.CAUTION
    assert d.known_limitations == ["lim1"]


# ── 10 mutation kinds + 1 allowlist rejection ──────────────

def test_mutation_http_method():
    m = RequestMutation(kind="http_method", params={"value": "OPTIONS"})
    r = apply_mutations(
        base_method="GET", base_url="https://api.example.com/users",
        base_headers={}, base_body=None, mutations=[m],
    )
    assert r.method == "OPTIONS"
    assert r.blocked_reason is None


def test_mutation_header_override():
    m = RequestMutation(kind="header_override",
                        params={"Authorization": "Bearer {EXPIRED}"})
    r = apply_mutations(
        base_method="GET", base_url="https://api.example.com/users",
        base_headers={}, base_body=None, mutations=[m],
        placeholders={"EXPIRED": "eyJ.expired.token"},
    )
    assert r.headers["Authorization"] == "Bearer eyJ.expired.token"


def test_mutation_header_remove():
    m = RequestMutation(kind="header_remove", params={"names": ["Authorization"]})
    r = apply_mutations(
        base_method="GET", base_url="https://api.example.com/users",
        base_headers={"Authorization": "Bearer x", "Accept": "application/json"},
        base_body=None, mutations=[m],
    )
    assert "Authorization" not in r.headers
    assert r.headers["Accept"] == "application/json"


def test_mutation_query_append():
    m = RequestMutation(kind="query_append", params={"_probe": "1"})
    r = apply_mutations(
        base_method="GET", base_url="https://api.example.com/users",
        base_headers={}, base_body=None, mutations=[m],
    )
    assert "_probe=1" in r.url


def test_mutation_query_remove():
    m = RequestMutation(kind="query_remove", params={"names": ["page"]})
    r = apply_mutations(
        base_method="GET",
        base_url="https://api.example.com/users?page=1&limit=20",
        base_headers={}, base_body=None, mutations=[m],
    )
    assert "page=" not in r.url
    assert "limit=20" in r.url


def test_mutation_path_suffix():
    m = RequestMutation(kind="path_suffix", params={"value": "/%2e%2e/"})
    r = apply_mutations(
        base_method="GET", base_url="https://api.example.com/users",
        base_headers={}, base_body=None, mutations=[m],
    )
    assert r.url.endswith("/%2e%2e/")


def test_mutation_body_field():
    m = RequestMutation(kind="body_field", params={"role": "admin"})
    r = apply_mutations(
        base_method="POST", base_url="https://api.example.com/users",
        base_headers={"Content-Type": "application/json"},
        base_body='{"name": "alice"}',
        mutations=[m],
    )
    import json
    parsed = json.loads(r.body)
    assert parsed["role"] == "admin"
    assert parsed["name"] == "alice"


def test_mutation_body_raw():
    m = RequestMutation(kind="body_raw", params={"value": "' OR '1'='1"})
    r = apply_mutations(
        base_method="POST", base_url="https://api.example.com/users",
        base_headers={}, base_body=None, mutations=[m],
    )
    assert r.body == "' OR '1'='1"


def test_mutation_origin_header():
    m = RequestMutation(kind="origin_header",
                        params={"value": "https://evil.example"})
    r = apply_mutations(
        base_method="GET", base_url="https://api.example.com/users",
        base_headers={}, base_body=None, mutations=[m],
    )
    assert r.headers["Origin"] == "https://evil.example"


def test_mutation_content_type():
    m = RequestMutation(kind="content_type", params={"value": "application/xml"})
    r = apply_mutations(
        base_method="POST", base_url="https://api.example.com/users",
        base_headers={}, base_body=None, mutations=[m],
    )
    assert r.headers["Content-Type"] == "application/xml"


def test_mutation_allowlist_rejects_unknown_kind():
    """Unknown mutation kind → ValidationError (allowlist enforced)."""
    with pytest.raises(ValidationError):
        RequestMutation(kind="eval_python_code", params={})


# ── 5 assertion logic modes ─────────────────────────────────

def test_logic_all_must_pass_all_pass():
    d = evaluate_logic(
        logic=AssertionLogic(mode=LogicMode.ALL_MUST_PASS),
        passed_count=2, failed_count=0, total=2,
        has_response=True, has_server_error=False,
    )
    assert d.outcome == TestOutcome.PASSED


def test_logic_all_must_pass_mixed():
    d = evaluate_logic(
        logic=AssertionLogic(mode=LogicMode.ALL_MUST_PASS),
        passed_count=1, failed_count=1, total=2,
        has_response=True, has_server_error=False,
    )
    assert d.outcome == TestOutcome.POTENTIAL


def test_logic_all_must_pass_all_fail():
    d = evaluate_logic(
        logic=AssertionLogic(mode=LogicMode.ALL_MUST_PASS),
        passed_count=0, failed_count=2, total=2,
        has_response=True, has_server_error=False,
    )
    assert d.outcome == TestOutcome.INCONCLUSIVE


def test_logic_any_failure_flags_single_failure():
    """Even 1 failure → POTENTIAL (header tests — each missing header is a finding)."""
    d = evaluate_logic(
        logic=AssertionLogic(mode=LogicMode.ANY_FAILURE_FLAGS),
        passed_count=1, failed_count=1, total=2,
        has_response=True, has_server_error=False,
    )
    assert d.outcome == TestOutcome.POTENTIAL


def test_logic_no_response_gives_error():
    d = evaluate_logic(
        logic=AssertionLogic(mode=LogicMode.ALL_MUST_PASS),
        passed_count=0, failed_count=0, total=0,
        has_response=False, has_server_error=False,
    )
    assert d.outcome == TestOutcome.ERROR

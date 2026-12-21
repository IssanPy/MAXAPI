"""Phase 3 tests — 12 OWASP tests, 6 new categories, mutation wiring.

20 tests:
- 12 tests: one per OWASP test definition (loads + validates + planner-relevant)
- 6 tests: mutation wiring (http_method OPTIONS for CORS, query_append for SSRF/RESOURCE,
                            content_type for UNSAFE-CONSUME, etc.)
- 2 tests: registry — all 10 OWASP categories now implemented
"""
import asyncio
import json
import threading
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from maxapi.executor.engine import EngineConfig, Executor, _build_request_for_test
from maxapi.executor.scope_guard import ScopeConfig
from maxapi.intelligence.planner import build_plan
from maxapi.intelligence.profiles import ScanProfile
from maxapi.inventory.reconciliation import persist_import_result, query_operations
from maxapi.parsers.postman_collection import parse_postman_collection
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment, Operation
from maxapi.test_library.applicability import OperationContext, is_applicable
from maxapi.test_library.mutations import RequestMutation, apply_mutations
from maxapi.test_library.registry import OWASP_CATEGORIES, build_registry

LIBRARY_DIR = Path(__file__).parent.parent / "library" / "test_cases"


def _registry():
    return build_registry(LIBRARY_DIR)


# ── 12 tests: one per OWASP definition loads + validates ──

def test_all_12_definitions_load():
    reg = _registry()
    loaded = reg.list_all()
    assert len(loaded) == 19


def test_all_10_owasp_categories_have_at_least_one_test():
    """Phase 3 deliverable — 10/10 OWASP categories covered."""
    reg = _registry()
    cats = {c.owasp_category for c in reg.list_all()}
    for cat in OWASP_CATEGORIES:
        assert cat in cats, f"OWASP category {cat} has no test"


def test_bopla_001_loads():
    reg = _registry()
    c = reg.get("BOPLA-001")
    assert c is not None
    assert c.owasp_category == "API3:2023"
    assert c.definition.assertion_logic.mode.value == "cross_compare"


def test_resource_001_loads_with_query_mutation():
    reg = _registry()
    c = reg.get("RESOURCE-001")
    assert c is not None
    assert c.owasp_category == "API4:2023"
    muts = c.definition.request_mutations
    assert len(muts) == 1
    assert muts[0].kind == "query_append"


def test_flow_001_loads():
    reg = _registry()
    c = reg.get("FLOW-001")
    assert c is not None
    assert c.owasp_category == "API6:2023"
    assert c.definition.risk_level.value == "elevated"


def test_ssrf_001_loads_with_url_mutation():
    reg = _registry()
    c = reg.get("SSRF-001")
    assert c is not None
    assert c.owasp_category == "API7:2023"
    muts = c.definition.request_mutations
    assert any(m.kind == "ssrf_url" for m in muts)


def test_inventory_001_loads_passive():
    reg = _registry()
    c = reg.get("INVENTORY-001")
    assert c is not None
    assert c.owasp_category == "API9:2023"
    # Passive — max_requests_per_operation 0
    assert c.definition.execution_limitations.get("max_requests_per_operation", 1) == 0


def test_unsafe_consume_001_loads_with_content_type_mutation():
    reg = _registry()
    c = reg.get("UNSAFE-CONSUME-001")
    assert c is not None
    assert c.owasp_category == "API10:2023"
    muts = c.definition.request_mutations
    assert any(m.kind == "content_type" for m in muts)


def test_misconf_headers_001_has_any_failure_flags():
    """Phase 3: header test uses any_failure_flags (not all_must_pass)."""
    reg = _registry()
    c = reg.get("MISCONF-HEADERS-001")
    assert c is not None
    assert c.definition.assertion_logic.mode.value == "any_failure_flags"


def test_misconf_cors_001_has_options_mutation():
    """Phase 3: CORS test sends OPTIONS (was sending GET before)."""
    reg = _registry()
    c = reg.get("MISCONF-CORS-001")
    assert c is not None
    muts = c.definition.request_mutations
    assert any(m.kind == "http_method" and m.params.get("value") == "OPTIONS"
               for m in muts)


def test_16_definitions_have_applicability_rules():
    """Every test has a predicate registered."""
    from maxapi.test_library.applicability import PREDICATES
    reg = _registry()
    for c in reg.list_all():
        assert c.test_id in PREDICATES, f"{c.test_id} missing applicability predicate"


def test_16_definitions_have_evidence_requirements():
    """Every test declares evidence requirements."""
    reg = _registry()
    for c in reg.list_all():
        assert c.definition.evidence_requirements, f"{c.test_id} no evidence_requirements"


# ── 6 tests: mutation wiring ───────────────────────────────

def test_http_method_mutation_options_for_cors():
    """MISCONF-CORS-001 mutation → OPTIONS method."""
    reg = _registry()
    cors = reg.get("MISCONF-CORS-001").definition
    muts = cors.request_mutations
    assert len(muts) >= 1
    assert muts[0].kind == "http_method"
    assert muts[0].params["value"] == "OPTIONS"


def test_ssrf_url_mutation_for_ssrf():
    """SSRF-001 mutation → url=file:///etc/hostname via ssrf_url (Phase 7)."""
    reg = _registry()
    ssrf = reg.get("SSRF-001").definition
    qmuts = [m for m in ssrf.request_mutations if m.kind == "ssrf_url"]
    assert len(qmuts) == 1
    assert "url" in qmuts[0].params
    assert "file://" in qmuts[0].params["url"]


def test_content_type_mutation_for_unsafe_consume():
    """UNSAFE-CONSUME-001 → Content-Type: text/plain."""
    reg = _registry()
    uc = reg.get("UNSAFE-CONSUME-001").definition
    ctmuts = [m for m in uc.request_mutations if m.kind == "content_type"]
    assert len(ctmuts) == 1
    assert ctmuts[0].params["value"] == "text/plain"


def test_build_request_for_test_applies_cors_mutation():
    """Executor's _build_request_for_test honors the OPTIONS mutation."""
    from maxapi.storage.models import Operation
    op = Operation(
        assessment_id="a1", method="GET", normalized_path="/graphql",
        host="127.0.0.1",
        original_url_template="http://127.0.0.1:8080/graphql",
        auth_requirements={}, parameters={}, object_references=[],
        sensitive_properties=[], metadata_={},
    )
    reg = _registry()
    cors_def = reg.get("MISCONF-CORS-001").definition
    method, url, headers, body = _build_request_for_test(
        op, "MISCONF-CORS-001", None, test_definition=cors_def,
    )
    assert method == "OPTIONS"
    assert "/graphql" in url


def test_build_request_for_test_no_mutation_preserves_method():
    """Without a test_definition, the base operation.method is preserved."""
    from maxapi.storage.models import Operation
    op = Operation(
        assessment_id="a1", method="POST", normalized_path="/users",
        host="127.0.0.1",
        original_url_template="http://127.0.0.1:8080/users",
        auth_requirements={}, parameters={}, object_references=[],
        sensitive_properties=[], metadata_={},
    )
    method, url, headers, body = _build_request_for_test(op, "TEST-1", None)
    assert method == "POST"


def test_executor_accepts_registry_kwarg():
    """Executor.execute_plan can be called with a registry kwarg (Phase 3)."""
    import inspect
    sig = inspect.signature(Executor.execute_plan)
    assert "registry" in sig.parameters


# ── 2 tests: registry count ───────────────────────────────

def test_owasp_categories_all_implemented():
    """All 10 OWASP categories are implemented now."""
    assert all(impl for _, impl in OWASP_CATEGORIES.values())


def test_owasp_categories_count_is_10():
    assert len(OWASP_CATEGORIES) == 10

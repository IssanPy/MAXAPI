"""Inventory + operation identity tests (Phase M3).

15 collected tests proving:
- Deterministic operation ID (same triple -> same ID)
- Cross-source deduplication (Postman + OpenAPI for GET /users -> 1 op)
- Idempotent re-import (no new rows)
- Non-dedup cases (different method/path/host)
- Staged -> active promotion
- Metadata preservation across dedup
"""
from pathlib import Path

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from maxapi.inventory.identity import operation_identity
from maxapi.inventory.reconciliation import (
    persist_import_result,
    query_ledger,
    query_operations,
)
from maxapi.parsers.openapi import parse_openapi
from maxapi.parsers.postman_collection import parse_postman_collection
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment, Operation, SourceRecord

FIXTURES = Path(__file__).parent / "fixtures"


def _engine(tmp_path):
    engine = open_engine(tmp_path / "inv.db")
    init_database(engine)
    return engine


def _assessment(session: Session, name: str = "inv-test") -> Assessment:
    a = Assessment(name=name, profile="L1")
    session.add(a)
    session.commit()
    return a


# ── 1-4. Identity determinism ────────────────────────────────

def test_operation_identity_is_deterministic():
    a = operation_identity("assess-1", "GET", "api.example.com", "/users")
    b = operation_identity("assess-1", "GET", "api.example.com", "/users")
    assert a == b
    assert len(a) == 32
    assert len(b) == 32


def test_operation_identity_case_insensitive_method():
    a = operation_identity("a", "get", "api.example.com", "/users")
    b = operation_identity("a", "GET", "api.example.com", "/users")
    assert a == b


def test_operation_identity_case_insensitive_host():
    a = operation_identity("a", "GET", "API.EXAMPLE.COM", "/users")
    b = operation_identity("a", "GET", "api.example.com", "/users")
    assert a == b


def test_operation_identity_different_assessment_different_id():
    a = operation_identity("assess-1", "GET", "api.example.com", "/users")
    b = operation_identity("assess-2", "GET", "api.example.com", "/users")
    assert a != b


# ── 5. New operations get status=active ──────────────────────

def test_persist_creates_operations_with_active_status(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        r = parse_postman_collection(FIXTURES / "postman" / "minimal.json")
        persist_import_result(s, a.id, r)
        ops = s.execute(
            select(Operation).where(Operation.assessment_id == a.id)
        ).scalars().all()
        assert len(ops) == 1
        assert ops[0].status == "active"


# ── 6. Cross-source dedup (the big one) ──────────────────────

def test_persist_dedups_same_operation_across_sources(tmp_path):
    """Postman + OpenAPI both declare GET /users on api.example.com -> 1 Operation,
    2 SourceRecord links."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)

        # Postman mixed.json has GET /users on api.example.com (one normalized)
        r_postman = parse_postman_collection(FIXTURES / "postman" / "mixed.json")
        persist_import_result(s, a.id, r_postman)

        # OpenAPI petstore has GET /pets on api.petstore.example.com — different.
        # We need an OpenAPI doc with GET /users on api.example.com.
        # Construct one inline for the test.
        import json, tempfile
        spec = {
            "openapi": "3.0.0",
            "info": {"title": "test", "version": "1.0"},
            "servers": [{"url": "https://api.example.com"}],
            "paths": {
                "/users": {"get": {"operationId": "listUsers"}}
            }
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(spec, f)
            spec_path = Path(f.name)
        try:
            r_openapi = parse_openapi(spec_path)
            persist_import_result(s, a.id, r_openapi)
        finally:
            spec_path.unlink()

        # Both sources declared GET /users on api.example.com -> 1 canonical Operation
        ops = s.execute(
            select(Operation)
            .where(Operation.assessment_id == a.id)
            .where(Operation.method == "GET")
            .where(Operation.normalized_path == "/users")
        ).scalars().all()
        assert len(ops) == 1
        op = ops[0]

        # Both SourceRecords link to the same operation
        records = s.execute(
            select(SourceRecord)
            .where(SourceRecord.operation_id == op.id)
            .where(SourceRecord.disposition == "normalized")
        ).scalars().all()
        assert len(records) == 2

        # metadata_["sources"] has both entries
        sources = op.metadata_.get("sources", [])
        source_types = {src["source_type"] for src in sources}
        assert "postman_collection" in source_types
        assert "openapi" in source_types


# ── 7. Same-source re-import ─────────────────────────────────

def test_persist_dedups_same_operation_same_source_twice(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        r = parse_postman_collection(FIXTURES / "postman" / "minimal.json")
        persist_import_result(s, a.id, r)
        persist_import_result(s, a.id, r)  # idempotent re-import
        ops = s.execute(
            select(Operation).where(Operation.assessment_id == a.id)
        ).scalars().all()
        assert len(ops) == 1


# ── 8-10. Non-dedup cases ────────────────────────────────────

def test_persist_does_not_dedup_different_methods(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        import json, tempfile
        spec = {
            "openapi": "3.0.0",
            "info": {"title": "t", "version": "1"},
            "servers": [{"url": "https://api.example.com"}],
            "paths": {"/users": {"get": {}, "post": {}}},
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(spec, f); p = Path(f.name)
        try:
            persist_import_result(s, a.id, parse_openapi(p))
        finally:
            p.unlink()
        ops = s.execute(
            select(Operation).where(Operation.assessment_id == a.id)
        ).scalars().all()
        assert len(ops) == 2  # GET + POST


def test_persist_does_not_dedup_different_paths(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        import json, tempfile
        spec = {
            "openapi": "3.0.0",
            "info": {"title": "t", "version": "1"},
            "servers": [{"url": "https://api.example.com"}],
            "paths": {
                "/users": {"get": {}},
                "/users/{id}": {"get": {}},
            },
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(spec, f); p = Path(f.name)
        try:
            persist_import_result(s, a.id, parse_openapi(p))
        finally:
            p.unlink()
        ops = s.execute(
            select(Operation).where(Operation.assessment_id == a.id)
        ).scalars().all()
        assert len(ops) == 2


def test_persist_does_not_dedup_different_hosts(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        import json, tempfile
        specs = [
            {"openapi": "3.0.0", "info": {"title": "t", "version": "1"},
             "servers": [{"url": "https://api.example.com"}],
             "paths": {"/users": {"get": {}}}},
            {"openapi": "3.0.0", "info": {"title": "t", "version": "1"},
             "servers": [{"url": "https://api-staging.example.com"}],
             "paths": {"/users": {"get": {}}}},
        ]
        for spec in specs:
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                json.dump(spec, f); p = Path(f.name)
            try:
                persist_import_result(s, a.id, parse_openapi(p))
            finally:
                p.unlink()
        ops = s.execute(
            select(Operation).where(Operation.assessment_id == a.id)
        ).scalars().all()
        assert len(ops) == 2  # different hosts


# ── 11. Idempotent re-import, zero new rows ──────────────────

def test_persist_idempotent_reimport_no_new_rows(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        r = parse_postman_collection(FIXTURES / "postman" / "mixed.json")
        persist_import_result(s, a.id, r)
        ops_before = len(s.execute(
            select(Operation).where(Operation.assessment_id == a.id)
        ).scalars().all())
        rec_before = len(s.execute(
            select(SourceRecord).where(SourceRecord.assessment_id == a.id)
        ).scalars().all())

        persist_import_result(s, a.id, r)

        ops_after = len(s.execute(
            select(Operation).where(Operation.assessment_id == a.id)
        ).scalars().all())
        rec_after = len(s.execute(
            select(SourceRecord).where(SourceRecord.assessment_id == a.id)
        ).scalars().all())

        assert ops_after == ops_before
        assert rec_after == rec_before


# ── 12. Ledger math holds with dedup ─────────────────────────

def test_recount_ledger_with_dedup(tmp_path):
    """After cross-source dedup, per-file ledger math still holds."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        r = parse_postman_collection(FIXTURES / "postman" / "mixed.json")
        persist_import_result(s, a.id, r)
        ledgers = query_ledger(s, a.id)
        assert len(ledgers) == 1
        l = ledgers[0]
        assert l.total == r.summary.total_source_items
        assert l.normalized == r.summary.normalized


# ── 13. Staged -> active promotion ───────────────────────────

def test_staged_operations_migrated_to_active_on_reimport(tmp_path):
    """If a pre-M3 staged row exists, M3 promotes it to 'active' on next import."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        # Manually insert a staged row (simulating 2C-era data)
        op_id = operation_identity(a.id, "GET", "api.example.com", "/users")
        s.add(Operation(
            id=op_id, assessment_id=a.id,
            method="GET", normalized_path="/users",
            host="api.example.com", status="staged",
            parameters={}, metadata_={},
            auth_requirements={}, object_references=[],
            sensitive_properties=[],
        ))
        s.commit()

        # Now import the Postman file which declares GET /users
        r = parse_postman_collection(FIXTURES / "postman" / "mixed.json")
        persist_import_result(s, a.id, r)

        # The staged row was promoted to active
        op = s.get(Operation, op_id)
        assert op.status == "active"


# ── 14. Metadata preserved across dedup ──────────────────────

def test_operation_metadata_preserved_across_dedup(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        import json, tempfile
        # First source: query params page, limit
        spec1 = {
            "openapi": "3.0.0", "info": {"title": "t", "version": "1"},
            "servers": [{"url": "https://api.example.com"}],
            "paths": {"/users": {"get": {"parameters": [
                {"name": "page", "in": "query", "schema": {"example": 1}},
                {"name": "limit", "in": "query", "schema": {"example": 20}},
            ]}}},
        }
        # Second source: adds filter param
        spec2 = {
            "openapi": "3.0.0", "info": {"title": "t", "version": "1"},
            "servers": [{"url": "https://api.example.com"}],
            "paths": {"/users": {"get": {"parameters": [
                {"name": "filter", "in": "query", "schema": {"example": "active"}},
            ]}}},
        }
        for spec in (spec1, spec2):
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                json.dump(spec, f); p = Path(f.name)
            try:
                persist_import_result(s, a.id, parse_openapi(p))
            finally:
                p.unlink()

        # The merged operation has all 3 query params
        ops = s.execute(
            select(Operation)
            .where(Operation.assessment_id == a.id)
            .where(Operation.normalized_path == "/users")
        ).scalars().all()
        assert len(ops) == 1
        q = ops[0].parameters.get("query", {})
        assert "page" in q
        assert "limit" in q
        assert "filter" in q
        # metadata sources has 2 entries
        assert len(ops[0].metadata_.get("sources", [])) == 2


# ── 15. query_operations helper ──────────────────────────────

def test_query_operations_helper(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        r = parse_postman_collection(FIXTURES / "postman" / "mixed.json")
        persist_import_result(s, a.id, r)
        ops = query_operations(s, a.id)
        assert len(ops) == 1
        assert ops[0].method == "GET"
        assert ops[0].normalized_path == "/users"

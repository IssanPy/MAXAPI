"""Reconciliation ledger persistence tests (Phase 2C).

Proves the hard contract:
- Every source item in an ImportResult -> exactly one SourceRecord row.
- Normalized items also get a staging Operation row (status="staged").
- After commit, re-read from DB and assert sum-by-disposition == summary.
- Idempotent re-import: no duplicate rows.
- A synthetic mismatch in the summary rolls back the transaction.

17 collected tests:
- 11 non-parametrized
- 1 parametrized × 6 formats
"""
from pathlib import Path

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from maxapi.core.exceptions import StorageError
from maxapi.inventory.reconciliation import (
    _recount_ledger,
    persist_import_result,
    query_ledger,
)
from maxapi.parsers.base import (
    Disposition,
    ImportResult,
    ImportSummary,
    SourceType,
)
from maxapi.parsers.openapi import parse_openapi
from maxapi.parsers.postman_collection import parse_postman_collection
from maxapi.parsers.postman_env import parse_postman_env
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment, Operation, SourceRecord

FIXTURES = Path(__file__).parent / "fixtures"


# ── Helpers ──────────────────────────────────────────────────

def _engine(tmp_path):
    engine = open_engine(tmp_path / "recon.db")
    init_database(engine)
    return engine


def _assessment(session: Session) -> Assessment:
    a = Assessment(name="recon-test", profile="L1")
    session.add(a)
    session.commit()
    return a


def _postman_mixed():
    return parse_postman_collection(FIXTURES / "postman" / "mixed.json")


def _postman_env_uat():
    return parse_postman_env(FIXTURES / "postman" / "env_uat.json")


def _openapi_petstore():
    return parse_openapi(FIXTURES / "openapi" / "petstore_minimal.json")


def _openapi_yaml():
    return parse_openapi(FIXTURES / "openapi" / "spec.yaml")


# ── 1. Basic persistence ────────────────────────────────────

def test_persist_single_postman_collection(tmp_path):
    """One file persisted -> ledger + staging operations both created."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        result = _postman_mixed()
        ledger = persist_import_result(s, a.id, result)

        # Ledger math
        assert ledger.total == result.summary.total_source_items
        assert ledger.normalized == 1
        assert ledger.duplicate == 1
        assert ledger.excluded == 1
        assert ledger.invalid == 2
        assert ledger.unsupported == 1

        # Staging operation exists
        ops = s.execute(select(Operation).where(Operation.assessment_id == a.id)).scalars().all()
        assert len(ops) == 1
        assert ops[0].status == "active"  # M3: no more staging
        assert ops[0].method == "GET"
        assert ops[0].normalized_path == "/users"


# ── 2. Secret redaction in ledger ───────────────────────────

def test_persist_postman_env_redacts_secrets_in_ledger(tmp_path):
    """Raw secret from Postman env must not appear anywhere in the DB."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        result = _postman_env_uat()
        persist_import_result(s, a.id, result)

        # Look at every SourceRecord for this assessment — no secret must appear
        records = s.execute(
            select(SourceRecord).where(SourceRecord.assessment_id == a.id)
        ).scalars().all()
        for r in records:
            blob = " ".join([
                str(r.source_item_id or ""),
                str(r.reason or ""),
                str(r.raw_reference or ""),
            ])
            assert "sk_live_SUPERSECRET" not in blob, f"secret leaked in {r.source_item_id}"

        # The staging Operation for api_key should carry REDACTED
        api_key_ops = [
            op for op in s.execute(select(Operation)).scalars().all()
            if op.metadata_.get("source_item_name") == "api_key"
        ]
        assert len(api_key_ops) == 1
        assert api_key_ops[0].request_body["value"] == "***REDACTED***"


# ── 3. OpenAPI JSON + YAML both persist ─────────────────────

def test_persist_openapi_json_and_yaml(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        rj = _openapi_petstore()
        ry = _openapi_yaml()
        lj = persist_import_result(s, a.id, rj)
        ly = persist_import_result(s, a.id, ry)
        assert lj.total == 3
        assert ly.total == 3
        assert lj.normalized == 3
        assert ly.normalized == 3


# ── 4. Idempotent re-import ─────────────────────────────────

def test_persist_idempotent_rerun(tmp_path):
    """Same file imported twice -> ledger is the same, no duplicate rows."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        result = _postman_mixed()
        l1 = persist_import_result(s, a.id, result)
        n1 = s.execute(
            select(SourceRecord).where(SourceRecord.assessment_id == a.id)
        ).scalars().all()
        count1 = len(n1)

        l2 = persist_import_result(s, a.id, result)
        n2 = s.execute(
            select(SourceRecord).where(SourceRecord.assessment_id == a.id)
        ).scalars().all()
        count2 = len(n2)

        assert count1 == count2 == l1.total == l2.total
        assert l1.normalized == l2.normalized


# ── 5. Hard assertion rolls back on synthetic mismatch ──────

def test_hard_assertion_rolls_back_on_mismatch(tmp_path, monkeypatch):
    """If the summary lies about a count, the transaction is rolled back.

    We monkeypatch `_recount_ledger` to return a wrong count, then call
    `persist_import_result` and expect StorageError + no persisted rows.
    """
    engine = _engine(tmp_path)
    import maxapi.inventory.reconciliation as recon

    original = recon._recount_ledger

    def _lying_recount(session, assessment_id, source_file):
        # Call the real one and shave 1 off normalized
        real = original(session, assessment_id, source_file)
        return recon.LedgerSummary(
            assessment_id=real.assessment_id,
            source_file=real.source_file,
            normalized=real.normalized - 1,
            duplicate=real.duplicate,
            excluded=real.excluded,
            unsupported=real.unsupported,
            invalid=real.invalid,
        )

    monkeypatch.setattr(recon, "_recount_ledger", _lying_recount)

    with Session(engine) as s:
        a = _assessment(s)
        result = _postman_mixed()
        with pytest.raises(StorageError) as exc_info:
            persist_import_result(s, a.id, result)
        assert "rolling back" in str(exc_info.value)

        # Nothing was committed
        persisted = s.execute(
            select(SourceRecord).where(SourceRecord.assessment_id == a.id)
        ).scalars().all()
        assert len(persisted) == 0


# ── 6. Staged operations status ─────────────────────────────

def test_new_operations_have_active_status_after_m3(tmp_path):
    """M3: newly created operations are status='active' (no longer 'staged').

    The 'staged' status was 2C's temporary flag before M3 assigned canonical
    identity. After M3, first creation -> 'active' immediately.
    """
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        persist_import_result(s, a.id, _postman_mixed())
        ops = s.execute(
            select(Operation).where(Operation.assessment_id == a.id)
        ).scalars().all()
        assert len(ops) == 1
        assert all(op.status == "active" for op in ops)


# ── 7. Ledger counts match summary ──────────────────────────

def test_ledger_counts_match_summary(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        r = _postman_mixed()
        persist_import_result(s, a.id, r)
        recount = _recount_ledger(s, a.id, r.source_file)
        assert recount.normalized == r.summary.normalized
        assert recount.duplicate == r.summary.duplicate
        assert recount.excluded == r.summary.excluded
        assert recount.unsupported == r.summary.unsupported
        assert recount.invalid == r.summary.invalid
        assert recount.total == r.summary.total_source_items


# ── 8. All formats in one assessment (parametrized × 6) ─────

_FILES = [
    ("postman_mixed", "postman", "mixed.json"),
    ("postman_minimal", "postman", "minimal.json"),
    ("env_uat", "postman", "env_uat.json"),
    ("openapi_petstore", "openapi", "petstore_minimal.json"),
    ("openapi_yaml", "openapi", "spec.yaml"),
    ("openapi_refs", "openapi", "with_refs.json"),
]


@pytest.mark.parametrize("label,kind,filename", _FILES)
def test_reconcile_all_formats_in_one_assessment(tmp_path, label, kind, filename):
    """Each format persisted independently -> ledger math holds for that file."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        if kind == "postman":
            result = parse_postman_collection(FIXTURES / "postman" / filename)
        elif kind == "env":
            result = parse_postman_env(FIXTURES / "postman" / filename)
        else:
            result = parse_openapi(FIXTURES / "openapi" / filename)
        ledger = persist_import_result(s, a.id, result)
        assert ledger.total == result.summary.total_source_items
        assert ledger.normalized == result.summary.normalized


# ── 9. Unique constraint enforces idempotency ────────────────

def test_source_record_unique_constraint_enforced(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        persist_import_result(s, a.id, _postman_mixed())
        # A second call for the same file must not duplicate rows
        n_before = len(
            s.execute(
                select(SourceRecord).where(SourceRecord.assessment_id == a.id)
            ).scalars().all()
        )
        persist_import_result(s, a.id, _postman_mixed())
        n_after = len(
            s.execute(
                select(SourceRecord).where(SourceRecord.assessment_id == a.id)
            ).scalars().all()
        )
        assert n_before == n_after


# ── 10. Disposition values valid ─────────────────────────────

def test_disposition_values_valid(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        persist_import_result(s, a.id, _postman_mixed())
        records = s.execute(select(SourceRecord)).scalars().all()
        allowed = {d.value for d in Disposition}
        for r in records:
            assert r.disposition in allowed, f"invalid disposition: {r.disposition}"


# ── 11. Query helper returns per-file ledger ────────────────

def test_query_ledger_by_disposition(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        persist_import_result(s, a.id, _postman_mixed())
        persist_import_result(s, a.id, _openapi_petstore())
        ledgers = query_ledger(s, a.id)
        assert len(ledgers) == 2
        totals = sorted(l.total for l in ledgers)
        # mixed.json has 6, petstore has 3
        assert totals == [3, 6]


# ── 12. Empty collection is valid ────────────────────────────

def test_persist_empty_collection_is_valid(tmp_path):
    """0-item ImportResult -> ledger empty, no crash."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        empty = ImportResult(
            source_file="empty.json",
            source_type=SourceType.POSTMAN_COLLECTION,
        )
        empty.build_summary()
        assert empty.summary.total_source_items == 0
        ledger = persist_import_result(s, a.id, empty)
        assert ledger.total == 0

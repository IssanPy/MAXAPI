"""Storage tests: migrations, constraints, FK enforcement, timezone handling.

Covers the M1 review's database-layer blocker list. Notably:
- Migration *upgrade* (not just create_all) is proven with a synthetic v2.
- FK enforcement is proven by inserting an orphan row and expecting IntegrityError,
  not by checking the PRAGMA value.
- Timezone-aware timestamps round-trip through UTCDateTime.
"""
from datetime import datetime, timezone

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from maxapi.core.exceptions import MigrationError
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import CURRENT_SCHEMA_VERSION, init_database
from maxapi.storage.models import (
    Assessment,
    Environment,
    Operation,
    Role,
    RolePermission,
    SourceRecord,
)


def _engine(tmp_path):
    return open_engine(tmp_path / "test.db")


def _assess(session, name="a"):
    a = Assessment(name=name, profile="L1")
    session.add(a)
    session.flush()
    return a


def _env(session, assessment):
    e = Environment(
        assessment_id=assessment.id, name="UAT",
        base_url="https://uat.example.com",
    )
    session.add(e)
    session.flush()
    return e


def _op(session, assessment):
    o = Operation(
        assessment_id=assessment.id,
        method="GET", normalized_path="/users/{id}",
    )
    session.add(o)
    session.flush()
    return o


# ── Migration tests ──────────────────────────────────────────

def test_init_migration_is_idempotent(tmp_path):
    """Running init_database twice leaves exactly one row per applied version.

    The ledger holds ALL applied migrations (1..CURRENT_SCHEMA_VERSION), not
    just the latest. The idempotency invariant is: no duplicate versions.
    """
    engine = _engine(tmp_path)
    v1 = init_database(engine)
    v2 = init_database(engine)
    assert v1 == v2 == CURRENT_SCHEMA_VERSION
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT version FROM schema_migrations ORDER BY version"
        )).fetchall()
    versions = [r[0] for r in rows]
    # No duplicates — running twice must not add rows
    assert len(versions) == len(set(versions))
    # All versions from 1 to CURRENT are recorded
    assert versions == list(range(1, CURRENT_SCHEMA_VERSION + 1))


def test_future_schema_version_rejected(tmp_path):
    """A DB whose schema_migrations records a version > CURRENT must fail."""
    engine = _engine(tmp_path)
    init_database(engine)
    # Simulate a future version written by a newer maxapi.
    future_version = CURRENT_SCHEMA_VERSION + 99
    with engine.begin() as conn:
        conn.execute(
            text("INSERT INTO schema_migrations (version, name) VALUES (:v, :n)"),
            {"v": future_version, "n": "from_the_future"},
        )
    with pytest.raises(MigrationError) as exc_info:
        init_database(engine)
    assert "newer than code schema" in str(exc_info.value)


def test_migration_upgrade_applies_new_version(tmp_path, monkeypatch):
    """A synthetic migration at (CURRENT+1) must be applied to the current DB.

    Proves the runner applies new migrations. Uses version CURRENT+1 so it
    cannot collide with real migrations already in the list.
    """
    import maxapi.storage.migrations as mig

    engine = _engine(tmp_path)
    # Apply all real migrations up to current
    init_database(engine)

    next_version = mig.CURRENT_SCHEMA_VERSION + 1
    sentinel_table = f"sentinel_v{next_version}"

    def _migrate_next(conn):
        conn.execute(text(f"CREATE TABLE {sentinel_table} (id INTEGER PRIMARY KEY)"))

    original = list(mig.MIGRATIONS)
    original_current = mig.CURRENT_SCHEMA_VERSION
    try:
        mig.MIGRATIONS.append((next_version, f"sentinel_{next_version}", _migrate_next))
        mig.CURRENT_SCHEMA_VERSION = next_version
        v = init_database(engine)
        assert v == next_version
        with engine.connect() as conn:
            tables = {r[0] for r in conn.execute(text(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ))}
        assert sentinel_table in tables
    finally:
        mig.MIGRATIONS[:] = original
        mig.CURRENT_SCHEMA_VERSION = original_current


def test_wal_mode_is_enabled(tmp_path):
    """open_engine sets journal_mode=WAL on the DB file once."""
    engine = _engine(tmp_path)
    init_database(engine)
    with engine.connect() as conn:
        mode = conn.execute(text("PRAGMA journal_mode")).scalar()
    assert str(mode).lower() == "wal"


def test_foreign_key_enforced_on_orphan_insert(tmp_path):
    """Insert a RolePermission whose role_id does not exist -> IntegrityError.

    The M1 review correctly flagged that checking `PRAGMA foreign_keys == 1`
    does not prove FK enforcement. This test inserts a real orphan row.
    """
    from sqlalchemy.orm import Session
    engine = _engine(tmp_path)
    init_database(engine)

    with Session(engine) as s:
        assessment = _assess(s)
        op = _op(s, assessment)
        s.commit()

        orphan = RolePermission(
            role_id="nonexistent-role-id",
            operation_id=op.id,
            expected_access="allow",
        )
        s.add(orphan)
        with pytest.raises(IntegrityError):
            s.commit()
        s.rollback()


# ── Unique constraints ───────────────────────────────────────

def test_role_permission_unique_constraint(tmp_path):
    """Two RolePermission rows for the same (role, operation) must fail."""
    from sqlalchemy.orm import Session
    engine = _engine(tmp_path)
    init_database(engine)

    with Session(engine) as s:
        assessment = _assess(s)
        op = _op(s, assessment)
        role = Role(assessment_id=assessment.id, name="admin")
        s.add(role)
        s.flush()
        s.add(RolePermission(role_id=role.id, operation_id=op.id,
                             expected_access="allow"))
        s.commit()

        # Second row with the same (role_id, operation_id) must fail.
        s.add(RolePermission(role_id=role.id, operation_id=op.id,
                             expected_access="deny"))
        with pytest.raises(IntegrityError):
            s.commit()
        s.rollback()


def test_source_record_unique_constraint(tmp_path):
    """Two SourceRecord rows for the same (assessment, source_file, source_item_id)
    must fail."""
    from sqlalchemy.orm import Session
    engine = _engine(tmp_path)
    init_database(engine)

    with Session(engine) as s:
        assessment = _assess(s)
        s.add(SourceRecord(
            assessment_id=assessment.id,
            source_file="collection.json",
            source_type="postman_collection",
            source_item_id="item-1",
            disposition="normalized",
        ))
        s.commit()

        s.add(SourceRecord(
            assessment_id=assessment.id,
            source_file="collection.json",
            source_type="postman_collection",
            source_item_id="item-1",
            disposition="duplicate",
        ))
        with pytest.raises(IntegrityError):
            s.commit()
        s.rollback()


def test_source_record_disposition_check(tmp_path):
    """A disposition outside the allowed set must fail the CHECK constraint."""
    from sqlalchemy.orm import Session
    engine = _engine(tmp_path)
    init_database(engine)

    with Session(engine) as s:
        assessment = _assess(s)
        s.add(SourceRecord(
            assessment_id=assessment.id,
            source_file="x.json",
            source_type="postman_collection",
            source_item_id="i-1",
            disposition="bogus_disposition",  # not in the allowed set
        ))
        with pytest.raises(IntegrityError):
            s.commit()
        s.rollback()


# ── Timezone-aware round-trip ────────────────────────────────

def test_timezone_aware_timestamp_roundtrip(tmp_path):
    """Assessment.created_at must round-trip as a tz-aware UTC datetime."""
    from sqlalchemy.orm import Session
    engine = _engine(tmp_path)
    init_database(engine)

    aware = datetime(2025, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
    with Session(engine) as s:
        a = Assessment(name="tz-test", profile="L1", created_at=aware)
        s.add(a)
        s.commit()
        s.refresh(a)
        assert a.created_at.tzinfo is not None
        assert a.created_at.utcoffset().total_seconds() == 0
        assert a.created_at == aware

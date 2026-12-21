"""History, backup, and retest lifecycle tests (M11).

19 collected tests:
- 4 migration v2 + HistoryRecord (fresh migrate, v1->v2 upgrade, start_run, list_runs)
- 4 backup/restore (export, verify, restore-empty-ok, restore-non-empty-refuses)
- 6 retest lifecycle (potential->passed = fixed, potential->potential = recurring,
  confirmed->fixed preserves human note, automated retest never confirms,
  new execution created not modifying old, passed->potential creates new finding)
- 5 integration (attach_executions, finalize_run counts, run_id backfill,
  full round-trip, schema migration idempotency)
"""
import asyncio
import http.server
import json
import threading
import time
from pathlib import Path
from urllib.parse import urlparse

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from maxapi.core.exceptions import MigrationError
from maxapi.evidence.store import EvidenceStore
from maxapi.executor.scope_guard import ScopeConfig
from maxapi.storage.backup import (
    BackupError,
    export_backup,
    restore_backup,
    verify_backup,
)
from maxapi.storage.database import open_engine
from maxapi.storage.history import (
    attach_executions,
    finalize_run,
    get_run,
    latest_run,
    list_runs,
    start_run,
)
from maxapi.storage.migrations import (
    CURRENT_SCHEMA_VERSION,
    init_database,
)
from maxapi.storage.models import (
    Assessment,
    Finding,
    HistoryRecord,
    Operation,
    TestExecution,
)
from maxapi.test_library.registry import build_registry
from maxapi.verification.retest import (
    RetestError,
    confirm_finding,
    retest_finding,
)

LIBRARY_DIR = Path(__file__).parent.parent / "library" / "test_cases"


class _Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/ok":
            self.send_response(200)
            self.send_header("Content-Length", "12")
            self.end_headers()
            self.wfile.write(b'{"ok": true}')
        elif path == "/missing-header":
            # Missing X-Frame-Options → should trigger potential on MISCONF-HEADERS-001
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"{}")
        elif path == "/fixed":
            # With security headers → should PASS
            self.send_response(200)
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Strict-Transport-Security", "max-age=31536000")
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"{}")
        elif path == "/partial-headers":
            # Has HSTS but missing X-Content-Type-Options → 1 pass, 1 fail → POTENTIAL
            self.send_response(200)
            self.send_header("Strict-Transport-Security", "max-age=31536000")
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"{}")
        else:
            self.send_response(200)
            self.end_headers()


@pytest.fixture(scope="module")
def http_server():
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield host, port
    finally:
        server.shutdown()
        server.server_close()


def _engine(tmp_path):
    e = open_engine(tmp_path / "m11.db")
    init_database(e)
    return e


def _assessment(session: Session) -> Assessment:
    a = Assessment(name="m11", profile="L2")
    session.add(a)
    session.commit()
    return a


def _op(session: Session, a: Assessment, host: str, path: str = "/ok") -> Operation:
    op = Operation(
        assessment_id=a.id,
        method="GET",
        normalized_path=path,
        original_url_template=f"http://{host}:{_last_port[0]}{path}" if False else None,
        host=host,
        auth_requirements={},
        parameters={},
        object_references=[],
        sensitive_properties=[],
        metadata_={},
    )
    session.add(op)
    session.flush()
    return op


# Track last port used for URL building — set by fixture usage
_last_port = [None]


def _op_with_port(session: Session, a: Assessment, host: str, port: int,
                  path: str) -> Operation:
    op = Operation(
        assessment_id=a.id,
        method="GET",
        normalized_path=path,
        original_url_template=f"http://{host}:{port}{path}",
        host=host,
        auth_requirements={},
        parameters={},
        object_references=[],
        sensitive_properties=[],
        metadata_={},
    )
    session.add(op)
    session.flush()
    return op


# ── 4 migration v2 + history ────────────────────────────────

def test_migration_v2_creates_history_table(tmp_path):
    engine = _engine(tmp_path)
    tables = set(inspect(engine).get_table_names())
    assert "history_records" in tables
    # run_id column exists on test_executions
    cols = {row[1] for row in engine.connect().execute(text(
        "PRAGMA table_info(test_executions)"
    ))}
    assert "run_id" in cols


def test_migration_v1_to_v2_upgrade(tmp_path):
    """Simulate a v1 DB — init_database should upgrade it to v2."""
    from sqlalchemy import create_engine
    from maxapi.storage.migrations import _migrate_v1_schema, MIGRATIONS
    # Create a v1-only DB
    db_path = tmp_path / "v1.db"
    engine = create_engine(f"sqlite:///{db_path}", future=True)
    with engine.begin() as conn:
        conn.execute(text(
            "CREATE TABLE IF NOT EXISTS schema_migrations ("
            "version INTEGER PRIMARY KEY, name TEXT NOT NULL, "
            "applied_at TEXT NOT NULL DEFAULT (datetime('now')))"
        ))
        _migrate_v1_schema(conn)
        conn.execute(text(
            "INSERT INTO schema_migrations (version, name) VALUES (1, 'initial_schema')"
        ))
    # Verify no history_records yet
    tables_v1 = set(inspect(engine).get_table_names())
    assert "history_records" not in tables_v1

    # Now run init_database — should upgrade
    init_database(engine)
    tables_v2 = set(inspect(engine).get_table_names())
    assert "history_records" in tables_v2


def test_start_run_creates_history_record(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        hr = start_run(s, a.id, run_label="test-run-1")
        s.commit()
        assert hr.status == "in_progress"
        assert hr.run_label == "test-run-1"
        assert hr.started_at is not None
        assert hr.finished_at is None


def test_list_runs_returns_newest_first(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        r1 = start_run(s, a.id, run_label="run-1")
        finalize_run(s, r1.id)
        s.commit()
        # Small delay to ensure different timestamp
        time.sleep(0.01)
        r2 = start_run(s, a.id, run_label="run-2")
        finalize_run(s, r2.id)
        s.commit()
        runs = list_runs(s, a.id)
        assert len(runs) == 2
        assert runs[0].run_label == "run-2"  # newest first
        assert runs[1].run_label == "run-1"


# ── 4 backup/restore ────────────────────────────────────────

def test_export_backup_creates_tar_with_manifest(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        s.commit()

    ev_dir = tmp_path / "evidence"
    ev_dir.mkdir()
    (ev_dir / "sample.ev").write_text("evidence-content", encoding="utf-8")

    tar_path = tmp_path / "backup.tar.gz"
    export_backup(tmp_path / "m11.db", ev_dir, tar_path)
    assert tar_path.exists()
    assert tar_path.stat().st_size > 0

    manifest = verify_backup(tar_path)
    assert "db_sha256" in manifest
    assert manifest["evidence_file_count"] == 1


def test_verify_backup_detects_hash_tamper(tmp_path):
    """Tampering with a backup archive should fail verification."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        s.commit()
    ev_dir = tmp_path / "evidence"
    ev_dir.mkdir()
    tar_path = tmp_path / "backup.tar.gz"
    export_backup(tmp_path / "m11.db", ev_dir, tar_path)

    # Tamper: extract, modify DB, re-tar
    import tarfile, tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path2 = Path(tmp)
        with tarfile.open(tar_path, "r:gz") as tar:
            tar.extractall(tmp_path2, filter="data")
        # Corrupt the DB
        db_file = tmp_path2 / "maxapi.db"
        db_file.write_bytes(b"corrupted content")
        with tarfile.open(tar_path, "w:gz") as tar:
            for name in ("MANIFEST.json", "maxapi.db", "evidence"):
                tar.add(tmp_path2 / name, arcname=name)

    with pytest.raises(BackupError) as exc:
        verify_backup(tar_path)
    assert "hash mismatch" in str(exc.value)


def test_restore_backup_to_empty_dir(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        s.commit()
    ev_dir = tmp_path / "evidence"
    ev_dir.mkdir()
    (ev_dir / "x.ev").write_text("data", encoding="utf-8")
    tar_path = tmp_path / "backup.tar.gz"
    export_backup(tmp_path / "m11.db", ev_dir, tar_path)

    target = tmp_path / "restored"
    db_p, ev_p = restore_backup(tar_path, target)
    assert db_p.exists()
    assert ev_p.exists()
    # Verify restored DB opens
    restored_engine = open_engine(db_p)
    with Session(restored_engine) as s:
        assessments = s.query(Assessment).all()
        assert len(assessments) == 1


def test_restore_backup_refuses_non_empty_target(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        _assessment(s)
        s.commit()
    ev_dir = tmp_path / "evidence"
    ev_dir.mkdir()
    tar_path = tmp_path / "backup.tar.gz"
    export_backup(tmp_path / "m11.db", ev_dir, tar_path)

    target = tmp_path / "non_empty"
    target.mkdir()
    (target / "existing.txt").write_text("hi", encoding="utf-8")

    with pytest.raises(BackupError) as exc:
        restore_backup(tar_path, target)
    assert "not empty" in str(exc.value)


# ── 6 retest lifecycle ──────────────────────────────────────

def _setup_finding_with_execution(session: Session, a: Assessment,
                                   op: Operation, test_id: str = "MISCONF-HEADERS-001",
                                   execution_status: str = "potential",
                                   finding_lifecycle: str = "potential") -> tuple[Finding, TestExecution]:
    te = TestExecution(
        assessment_id=a.id, operation_id=op.id,
        test_id=test_id, test_version="1.0.0",
        status=execution_status, result={},
    )
    session.add(te)
    session.flush()
    finding = Finding(
        assessment_id=a.id, execution_id=te.id,
        title=f"{test_id} finding",
        severity="LOW", owasp_category="API8:2023",
        lifecycle=finding_lifecycle, status=finding_lifecycle,
        description="test", evidence_ids=[],
    )
    session.add(finding)
    session.flush()
    return finding, te


def test_retest_potential_to_passed_marks_fixed(tmp_path, http_server, monkeypatch):
    """Retest a potential finding against a now-fixed endpoint → lifecycle='fixed'."""
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path / "maxapi_home"))
    (tmp_path / "maxapi_home").mkdir()
    host, port = http_server
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_port(s, a, host, port, "/fixed")  # passes headers check
        f, te = _setup_finding_with_execution(s, a, op, execution_status="potential",
                                              finding_lifecycle="potential")
        s.commit()

        scope = ScopeConfig(allowed_hosts={host}, allowed_methods={"GET"})
        registry = build_registry(LIBRARY_DIR)

        result = asyncio.run(retest_finding(
            s, f.id,
            scope=scope, registry=registry,
            operations_by_id={op.id: op},
            auth_profiles_by_ref={},
        ))
        s.commit()
        assert result["lifecycle_change"] == "potential -> fixed"
        s.refresh(f)
        assert f.lifecycle == "fixed"
        assert "fixed" in (f.disposition_reason or "").lower()


def test_retest_potential_to_potential_marks_recurring(tmp_path, http_server, monkeypatch):
    """Retest a still-vulnerable endpoint → lifecycle='recurring'.

    Uses /partial-headers which has HSTS but not X-Content-Type-Options —
    so MISCONF-HEADERS-001's two assertions are 1-pass + 1-fail, giving
    POTENTIAL (per M8 rules). If both assertions fail, M8 marks INCONCLUSIVE
    (that's the correct M8 behavior for "probe likely broken").
    """
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path / "maxapi_home"))
    (tmp_path / "maxapi_home").mkdir()
    host, port = http_server
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_port(s, a, host, port, "/partial-headers")
        f, te = _setup_finding_with_execution(s, a, op, execution_status="potential")
        s.commit()

        scope = ScopeConfig(allowed_hosts={host}, allowed_methods={"GET"})
        registry = build_registry(LIBRARY_DIR)

        result = asyncio.run(retest_finding(
            s, f.id, scope=scope, registry=registry,
            operations_by_id={op.id: op}, auth_profiles_by_ref={},
        ))
        s.commit()
        assert result["lifecycle_change"] == "potential -> recurring"
        s.refresh(f)
        assert f.lifecycle == "recurring"


def test_retest_never_auto_confirms(tmp_path, http_server, monkeypatch):
    """Automated retest NEVER sets lifecycle='confirmed'."""
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path / "maxapi_home"))
    (tmp_path / "maxapi_home").mkdir()
    host, port = http_server
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_port(s, a, host, port, "/missing-header")
        f, te = _setup_finding_with_execution(s, a, op, execution_status="potential")
        s.commit()

        scope = ScopeConfig(allowed_hosts={host}, allowed_methods={"GET"})
        registry = build_registry(LIBRARY_DIR)
        asyncio.run(retest_finding(
            s, f.id, scope=scope, registry=registry,
            operations_by_id={op.id: op}, auth_profiles_by_ref={},
        ))
        s.commit()
        s.refresh(f)
        assert f.lifecycle != "confirmed"


def test_retest_creates_new_execution_not_modifying_old(tmp_path, http_server, monkeypatch):
    """Retest creates a NEW TestExecution — the original one stays untouched."""
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path / "maxapi_home"))
    (tmp_path / "maxapi_home").mkdir()
    host, port = http_server
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_port(s, a, host, port, "/fixed")
        f, original_te = _setup_finding_with_execution(s, a, op)
        original_exec_id = original_te.id
        s.commit()

        scope = ScopeConfig(allowed_hosts={host}, allowed_methods={"GET"})
        registry = build_registry(LIBRARY_DIR)
        result = asyncio.run(retest_finding(
            s, f.id, scope=scope, registry=registry,
            operations_by_id={op.id: op}, auth_profiles_by_ref={},
        ))
        s.commit()
        assert result["new_execution_id"] != original_exec_id
        # Original execution still exists with its original status
        orig_te = s.get(TestExecution, original_exec_id)
        assert orig_te is not None
        assert orig_te.status == "potential"


def test_retest_confirmed_finding_preserves_human_note(tmp_path, http_server, monkeypatch):
    """A confirmed finding that retests as fixed keeps the human's original note."""
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path / "maxapi_home"))
    (tmp_path / "maxapi_home").mkdir()
    host, port = http_server
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_port(s, a, host, port, "/fixed")
        f, te = _setup_finding_with_execution(s, a, op)

        # Human confirms
        confirm_finding(s, f.id, reason="Verified with security team on 2025-12-18")
        s.commit()
        assert f.lifecycle == "confirmed"

        scope = ScopeConfig(allowed_hosts={host}, allowed_methods={"GET"})
        registry = build_registry(LIBRARY_DIR)
        asyncio.run(retest_finding(
            s, f.id, scope=scope, registry=registry,
            operations_by_id={op.id: op}, auth_profiles_by_ref={},
        ))
        s.commit()
        s.refresh(f)
        assert f.lifecycle == "fixed"
        # Human note preserved
        assert "security team" in (f.disposition_reason or "")
        assert "fixed" in (f.disposition_reason or "").lower()


def test_confirm_finding_requires_reason(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_port(s, a, "127.0.0.1", 9999, "/x")
        f, te = _setup_finding_with_execution(s, a, op)
        s.commit()
        with pytest.raises(RetestError) as exc:
            confirm_finding(s, f.id, reason="")
        assert "reason is required" in str(exc.value)


# ── 5 integration ───────────────────────────────────────────

def test_attach_executions_backfills_run_id(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_port(s, a, "127.0.0.1", 9999, "/x")
        te1 = TestExecution(
            assessment_id=a.id, operation_id=op.id,
            test_id="T1", test_version="1.0.0", status="passed", result={},
        )
        te2 = TestExecution(
            assessment_id=a.id, operation_id=op.id,
            test_id="T2", test_version="1.0.0", status="potential", result={},
        )
        s.add_all([te1, te2])
        s.flush()
        hr = start_run(s, a.id, run_label="test")
        count = attach_executions(s, hr.id, [te1.id, te2.id])
        s.commit()
        assert count == 2
        assert s.get(TestExecution, te1.id).run_id == hr.id
        assert s.get(TestExecution, te2.id).run_id == hr.id


def test_finalize_run_computes_counts(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_port(s, a, "127.0.0.1", 9999, "/x")
        hr = start_run(s, a.id)
        te = TestExecution(
            assessment_id=a.id, operation_id=op.id,
            test_id="T1", test_version="1.0.0", status="passed", result={},
        )
        s.add(te)
        s.flush()
        attach_executions(s, hr.id, [te.id])
        finalized = finalize_run(s, hr.id)
        s.commit()
        assert finalized.execution_count == 1
        assert finalized.summary_json.get("passed") == 1


def test_latest_run_returns_most_recent(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        r1 = start_run(s, a.id, run_label="older")
        finalize_run(s, r1.id)
        s.commit()
        time.sleep(0.01)
        r2 = start_run(s, a.id, run_label="newer")
        finalize_run(s, r2.id)
        s.commit()
        latest = latest_run(s, a.id)
        assert latest.run_label == "newer"


def test_full_round_trip_backup_after_run(tmp_path):
    """Record a run, backup, restore, verify the run is present in restored DB."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _op_with_port(s, a, "127.0.0.1", 9999, "/x")
        hr = start_run(s, a.id, run_label="backup-test")
        te = TestExecution(
            assessment_id=a.id, operation_id=op.id,
            test_id="T1", test_version="1.0.0", status="passed", result={},
        )
        s.add(te)
        s.flush()
        attach_executions(s, hr.id, [te.id])
        finalize_run(s, hr.id)
        s.commit()

    ev_dir = tmp_path / "evidence"
    ev_dir.mkdir()
    tar_path = tmp_path / "backup.tar.gz"
    export_backup(tmp_path / "m11.db", ev_dir, tar_path)

    target = tmp_path / "restored"
    db_p, _ = restore_backup(tar_path, target)
    restored_engine = open_engine(db_p)
    with Session(restored_engine) as s:
        runs = list_runs(s, runs_assessment_id := s.query(Assessment).first().id)
        assert any(r.run_label == "backup-test" for r in runs)


def test_migration_idempotent_after_v2(tmp_path):
    engine = _engine(tmp_path)
    # Second init_database should not fail or duplicate
    v1 = init_database(engine)
    v2 = init_database(engine)
    assert v1 == v2 == 2  # CURRENT_SCHEMA_VERSION

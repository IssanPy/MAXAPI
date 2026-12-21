"""Readiness checks: healthy path, failure paths, real DB and library checks."""
from pathlib import Path

from maxapi.core.config import AppConfig, ensure_dirs
from maxapi.core.readiness import (
    ReadinessStatus,
    _check_db,
    _check_dependencies,
    _check_dirs,
    _check_library,
    run_readiness_checks,
)
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database


def _cfg(monkeypatch, tmp_path: Path) -> AppConfig:
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path))
    return AppConfig.from_env()


def test_healthy_environment_all_ready(monkeypatch, tmp_path):
    cfg = _cfg(monkeypatch, tmp_path)
    report = run_readiness_checks(cfg)
    by_name = {c.name: c for c in report.checks}
    assert by_name["python"].status == ReadinessStatus.READY
    assert by_name["dependencies"].status == ReadinessStatus.READY
    assert by_name["directories"].status == ReadinessStatus.READY
    assert by_name["disk"].status == ReadinessStatus.READY
    # The test library is now populated with 6 valid YAML definitions.
    # After Phase 0's _resolve_library_dir fallback, the readiness check
    # finds the repo library → READY (not DEGRADED).
    assert by_name["test_library"].status == ReadinessStatus.READY
    assert report.ok


def test_report_never_raises_on_bad_home(monkeypatch, tmp_path):
    cfg_home = tmp_path / "blocked"
    cfg_home.write_text("blocker", encoding="utf-8")
    monkeypatch.setenv("MAXAPI_HOME", str(cfg_home))
    cfg = AppConfig.from_env()
    report = run_readiness_checks(cfg)
    assert report is not None
    assert any(c.status == ReadinessStatus.FAILED for c in report.checks)


def test_dependency_check_reports_missing():
    import maxapi.core.readiness as r
    original = r._REQUIRED_DEPS
    try:
        r._REQUIRED_DEPS = ("a_module_that_does_not_exist_xyz",)
        check = _check_dependencies()
        assert check.status == ReadinessStatus.FAILED
        assert "not installed" in check.detail
    finally:
        r._REQUIRED_DEPS = original


def test_dependency_check_distinguishes_import_error(monkeypatch):
    import maxapi.core.readiness as r

    def _fake_import(name):
        raise ImportError("simulated version conflict")

    monkeypatch.setattr(r.importlib, "import_module", _fake_import)
    check = r._check_dependencies()
    assert check.status == ReadinessStatus.FAILED
    assert "ImportError" in check.detail


def test_dirs_check_ready(monkeypatch, tmp_path):
    cfg = _cfg(monkeypatch, tmp_path / "fresh")
    check = _check_dirs(cfg)
    assert check.status == ReadinessStatus.READY


def test_dirs_check_failure_is_structured(monkeypatch, tmp_path):
    blocked = tmp_path / "blocked"
    blocked.write_text("x", encoding="utf-8")
    monkeypatch.setenv("MAXAPI_HOME", str(blocked))
    cfg = AppConfig.from_env()
    check = _check_dirs(cfg)
    assert check.status == ReadinessStatus.FAILED
    assert str(blocked) in check.detail


# ── DB check ─────────────────────────────────────────────────

def test_db_check_missing_file_is_ready_pending_migrate(monkeypatch, tmp_path):
    cfg = _cfg(monkeypatch, tmp_path)
    check = _check_db(cfg, expected_schema_version=None)
    assert check.status == ReadinessStatus.READY
    assert "will be created" in check.detail


def test_db_check_healthy_after_migrate(monkeypatch, tmp_path):
    from maxapi.storage.migrations import CURRENT_SCHEMA_VERSION
    cfg = _cfg(monkeypatch, tmp_path)
    ensure_dirs(cfg)
    engine = open_engine(cfg.db_path)
    init_database(engine)
    engine.dispose()
    check = _check_db(cfg, expected_schema_version=CURRENT_SCHEMA_VERSION)
    assert check.status == ReadinessStatus.READY
    assert "integrity ok" in check.detail
    assert "WAL" in check.detail
    assert f"schema v{CURRENT_SCHEMA_VERSION}" in check.detail


def test_db_check_wrong_schema_version_fails(monkeypatch, tmp_path):
    cfg = _cfg(monkeypatch, tmp_path)
    ensure_dirs(cfg)
    engine = open_engine(cfg.db_path)
    init_database(engine)
    engine.dispose()
    check = _check_db(cfg, expected_schema_version=99)
    assert check.status == ReadinessStatus.FAILED
    assert "99" in check.detail


def test_db_check_corrupt_file_fails(monkeypatch, tmp_path):
    cfg = _cfg(monkeypatch, tmp_path)
    ensure_dirs(cfg)
    cfg.db_path.write_bytes(b"not a sqlite file at all")
    check = _check_db(cfg, expected_schema_version=None)
    assert check.status == ReadinessStatus.FAILED


# ── Library check ────────────────────────────────────────────

def test_library_check_empty_is_degraded(monkeypatch, tmp_path):
    """When the library_dir is empty AND has no YAML/JSON, the check is DEGRADED.

    We pass library_dir explicitly to bypass the repo-library fallback — the
    test is verifying the empty-directory code path in isolation.
    """
    cfg = _cfg(monkeypatch, tmp_path)
    ensure_dirs(cfg)
    # Force the empty directory (bypass the repo-library fallback)
    check = _check_library(cfg, library_dir=cfg.library_dir)
    assert check.status == ReadinessStatus.DEGRADED
    assert "empty" in check.detail


def test_library_check_valid_json_is_ready(monkeypatch, tmp_path):
    cfg = _cfg(monkeypatch, tmp_path)
    ensure_dirs(cfg)
    (cfg.library_dir / "AUTHZ-BOLA-001.json").write_text(
        '{"test_id": "AUTHZ-BOLA-001", "owasp": "API1:2023"}',
        encoding="utf-8",
    )
    check = _check_library(cfg, library_dir=cfg.library_dir)
    assert check.status == ReadinessStatus.READY
    assert "1 valid" in check.detail


def test_library_check_corrupt_file_is_degraded(monkeypatch, tmp_path):
    cfg = _cfg(monkeypatch, tmp_path)
    ensure_dirs(cfg)
    (cfg.library_dir / "broken.json").write_text("{not json", encoding="utf-8")
    check = _check_library(cfg)
    assert check.status == ReadinessStatus.DEGRADED
    assert "broken.json" in check.detail


def test_library_check_missing_test_id_is_degraded(monkeypatch, tmp_path):
    cfg = _cfg(monkeypatch, tmp_path)
    ensure_dirs(cfg)
    (cfg.library_dir / "no_id.json").write_text('{"name": "no id"}', encoding="utf-8")
    check = _check_library(cfg)
    assert check.status == ReadinessStatus.DEGRADED
    assert "missing test_id" in check.detail

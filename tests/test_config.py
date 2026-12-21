"""Config path resolution and directory-creation behaviour."""
from pathlib import Path

from maxapi.core.config import AppConfig, ensure_dirs


def test_paths_from_env(monkeypatch, tmp_path):
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path))
    cfg = AppConfig.from_env()
    assert cfg.home == tmp_path.resolve()
    assert cfg.db_path == cfg.home / "maxapi.db"
    assert cfg.evidence_dir == cfg.home / "evidence"
    assert cfg.log_dir == cfg.home / "logs"
    # library_dir is the runtime home path — the readiness check falls back
    # to the repo library when this dir is empty (see _resolve_library_dir).
    assert cfg.library_dir == cfg.home / "library" / "test_cases"
    assert cfg.config_dir == cfg.home / "config"


def test_default_home_is_dot_maxapi(monkeypatch):
    monkeypatch.delenv("MAXAPI_HOME", raising=False)
    cfg = AppConfig.from_env()
    assert cfg.home == (Path.home() / ".maxapi").resolve()


def test_ensure_dirs_creates_all(monkeypatch, tmp_path):
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path / "nested"))
    cfg = AppConfig.from_env()
    result = ensure_dirs(cfg)
    assert result.ok
    for d in cfg.all_dirs():
        assert d.exists()


def test_ensure_dirs_reports_failure_without_raising(monkeypatch, tmp_path):
    """A non-writable home must produce a structured failure, not a traceback.

    We simulate the failure by creating a *file* where a *directory* is needed
    (portable, no chmod required, works as non-root and root).
    """
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path / "blocked"))
    cfg = AppConfig.from_env()
    # Pre-create the home path as a regular file — mkdir for subdirs will fail.
    cfg.home.parent.mkdir(parents=True, exist_ok=True)
    cfg.home.write_text("blocker", encoding="utf-8")

    result = ensure_dirs(cfg)
    assert not result.ok
    assert len(result.failures) >= 1
    # Every failure carries a path and an error string.
    for f in result.failures:
        assert isinstance(f.path, Path)
        assert f.error

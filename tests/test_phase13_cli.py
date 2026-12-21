"""Phase 13 — read-only CLI commands (inventory / coverage / history).

Uses the same subprocess pattern as tests/test_cli.py: python -m maxapi
with MAXAPI_HOME pointed at a tmp dir, so exit codes + output are proven
end-to-end.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy.orm import Session

from maxapi.core.config import AppConfig
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment


def _run(args: list[str], home: Path) -> subprocess.CompletedProcess:
    env = {**os.environ, "MAXAPI_HOME": str(home), "TERM": "dumb"}
    return subprocess.run(
        [sys.executable, "-m", "maxapi", *args],
        capture_output=True, text=True, env=env, timeout=60,
    )


def _seeded(home: Path) -> str:
    """Create + migrate the DB at the home's db_path, seed one assessment."""
    os.environ["MAXAPI_HOME"] = str(home)
    cfg = AppConfig.from_env()
    cfg.db_path.parent.mkdir(parents=True, exist_ok=True)
    e = open_engine(cfg.db_path)
    init_database(e)
    with Session(e) as s:
        a = Assessment(name="t", profile="L2")
        s.add(a); s.commit()
        aid = a.id
    e.dispose()
    return aid


def test_cli_help_lists_new_commands(tmp_path):
    r = _run(["--help"], tmp_path)
    for cmd in ("inventory", "coverage", "history"):
        assert cmd in r.stdout, f"{cmd} missing from --help: {r.stdout}"


def test_inventory_empty_assessment(tmp_path):
    aid = _seeded(tmp_path)
    r = _run(["inventory", aid], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "operation" in r.stdout.lower() or "no operations" in r.stdout.lower()


def test_coverage_empty_assessment(tmp_path):
    aid = _seeded(tmp_path)
    r = _run(["coverage", aid], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "score" in r.stdout.lower()


def test_coverage_prints_disclaimer(tmp_path):
    aid = _seeded(tmp_path)
    r = _run(["coverage", aid], tmp_path)
    assert "Endpoint coverage does not equal vulnerability coverage" in r.stdout


def test_history_empty_assessment(tmp_path):
    aid = _seeded(tmp_path)
    r = _run(["history", aid], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "no runs" in r.stdout.lower()


def test_menu_message_mentions_read_only_commands():
    src = Path("maxapi/ui/menu.py").read_text(encoding="utf-8")
    assert "maxapi inventory|coverage|history" in src

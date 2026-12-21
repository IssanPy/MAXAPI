"""M21 — standalone plan + report CLI commands."""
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

PETSTORE = Path("petstore-openapi.json")


def _run(args, home):
    env = {**os.environ, "MAXAPI_HOME": str(home), "TERM": "dumb"}
    return subprocess.run([sys.executable, "-m", "maxapi", *args],
                          capture_output=True, text=True, env=env, timeout=120)


def _assess(tmp_path) -> str:
    r = _run(["assess", "--name", "P", "--format", "openapi", "--file", str(PETSTORE)], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    os.environ["MAXAPI_HOME"] = str(tmp_path)
    cfg = AppConfig.from_env()
    e = open_engine(cfg.db_path)
    with Session(e) as s:
        aid = s.query(Assessment).one().id
    e.dispose()
    return aid


def test_cli_help_lists_plan_and_report(tmp_path):
    r = _run(["--help"], tmp_path)
    assert "plan" in r.stdout and "report" in r.stdout


def test_plan_command_runs(tmp_path):
    aid = _assess(tmp_path)
    r = _run(["plan", aid], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Plan" in r.stdout
    assert "planned" in r.stdout.lower()


def test_report_command_writes_html(tmp_path):
    aid = _assess(tmp_path)
    out = tmp_path / "r.html"
    r = _run(["report", aid, "--output", str(out)], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert out.exists() and out.read_text(encoding="utf-8").strip()
    assert "<html" in out.read_text(encoding="utf-8").lower()


def test_plan_missing_assessment_friendly(tmp_path):
    r = _run(["plan", "nope"], tmp_path)
    # empty DB → no ops → a plan with 0 entries still exits 0 (honest empty state)
    # OR a friendly error. Assert no traceback either way.
    assert "Traceback" not in r.stdout + r.stderr

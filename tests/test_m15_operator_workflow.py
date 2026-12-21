"""M15 — operator New Assessment workflow end-to-end (petstore spec)."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy.orm import Session

from maxapi.core.config import AppConfig
from maxapi.parsers.openapi import parse_openapi
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment, Operation

PETSTORE = Path("petstore-openapi.json")


def _run(args, home, input_text=None):
    env = {**os.environ, "MAXAPI_HOME": str(home), "TERM": "dumb"}
    return subprocess.run(
        [sys.executable, "-m", "maxapi", *args],
        input=input_text, capture_output=True, text=True, env=env, timeout=120,
    )


def _db(home):
    os.environ["MAXAPI_HOME"] = str(home)
    cfg = AppConfig.from_env()
    cfg.db_path.parent.mkdir(parents=True, exist_ok=True)
    e = open_engine(cfg.db_path)
    init_database(e)
    return e, cfg


def test_assess_pipeline_import_plan_report(tmp_path):
    assert PETSTORE.exists(), "petstore-openapi.json fixture missing"
    expected = len(parse_openapi(PETSTORE).normalized)  # NOT hardcoded
    assert expected > 0

    r = _run(["assess", "--name", "Petstore", "--format", "openapi",
              "--file", str(PETSTORE), "--report"], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Assessment created" in r.stdout
    assert "Plan" in r.stdout

    e, cfg = _db(tmp_path)
    with Session(e) as s:
        a = s.query(Assessment).one()
        assert a.status == "imported"
        ops = s.query(Operation).filter(Operation.assessment_id == a.id).all()
        assert len(ops) == expected, f"DB ops {len(ops)} != parser {expected}"
        # report written
        rep = cfg.home / "reports" / f"{a.id}.html"
        assert rep.exists() and rep.read_text(encoding="utf-8").strip()
    e.dispose()


def test_assess_missing_file_friendly(tmp_path):
    r = _run(["assess", "--name", "x", "--format", "openapi",
              "--file", "does-not-exist.json"], tmp_path)
    assert r.returncode == 1
    assert "Traceback" not in r.stdout + r.stderr
    assert "not found" in (r.stdout + r.stderr).lower()


def test_assess_unknown_format_friendly(tmp_path):
    r = _run(["assess", "--name", "x", "--format", "bogus",
              "--file", str(PETSTORE)], tmp_path)
    assert r.returncode == 1
    assert "Traceback" not in r.stdout + r.stderr
    assert "format" in (r.stdout + r.stderr).lower()


def test_inventory_and_coverage_after_assess(tmp_path):
    r = _run(["assess", "--name", "P", "--format", "openapi",
              "--file", str(PETSTORE)], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    e, _ = _db(tmp_path)
    with Session(e) as s:
        aid = s.query(Assessment).one().id
    e.dispose()
    r2 = _run(["inventory", aid], tmp_path)
    assert r2.returncode == 0 and "operation" in r2.stdout.lower()
    r3 = _run(["coverage", aid], tmp_path)
    assert r3.returncode == 0 and "score" in r3.stdout.lower()


def test_menu_01_new_assessment_real(tmp_path):
    """Menu 01 runs the real assess pipeline (name/format/file prompts)."""
    inp = f"01\nMenuPetstore\nopenapi\n{PETSTORE}\nL2\nn\nq\n"
    r = _run([], tmp_path, input_text=inp)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Assessment created" in r.stdout or "ready" in r.stdout.lower()
    e, _ = _db(tmp_path)
    with Session(e) as s:
        a = s.query(Assessment).one()
        assert a.name == "MenuPetstore"
        assert s.query(Operation).filter(Operation.assessment_id == a.id).count() > 0
    e.dispose()


def test_menu_02_inventory_real(tmp_path):
    # first create via CLI, then drive menu 02 with the id
    r = _run(["assess", "--name", "P", "--format", "openapi", "--file", str(PETSTORE)], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    e, _ = _db(tmp_path)
    with Session(e) as s:
        aid = s.query(Assessment).one().id
    e.dispose()
    r2 = _run([], tmp_path, input_text=f"02\n{aid}\nq\n")
    assert r2.returncode == 0, r2.stdout + r2.stderr
    assert "operation" in r2.stdout.lower()

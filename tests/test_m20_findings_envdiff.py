"""M20 — findings CLI, human confirm/dismiss, env-diff CLI."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy.orm import Session

from maxapi.core.config import AppConfig
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment, Finding


def _run(args, home):
    env = {**os.environ, "MAXAPI_HOME": str(home), "TERM": "dumb"}
    return subprocess.run([sys.executable, "-m", "maxapi", *args],
                          capture_output=True, text=True, env=env, timeout=60)


def _seed(tmp_path):
    os.environ["MAXAPI_HOME"] = str(tmp_path)
    cfg = AppConfig.from_env(); cfg.db_path.parent.mkdir(parents=True, exist_ok=True)
    e = open_engine(cfg.db_path); init_database(e)
    with Session(e) as s:
        a = Assessment(name="m20", profile="L2"); s.add(a); s.flush()
        f = Finding(assessment_id=a.id, title="potential x", severity="MEDIUM",
                    lifecycle="potential", status="potential", evidence_ids=[])
        s.add(f); s.commit()
        return a.id, f.id, e


def test_findings_lists_seeded(tmp_path):
    aid, fid, e = _seed(tmp_path); e.dispose()
    r = _run(["findings", aid], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert fid[:8] in r.stdout


def test_findings_severity_filter(tmp_path):
    aid, fid, e = _seed(tmp_path); e.dispose()
    r = _run(["findings", aid, "--severity", "HIGH"], tmp_path)
    assert r.returncode == 0
    assert fid[:8] not in r.stdout  # the finding is MEDIUM


def test_confirm_sets_lifecycle(tmp_path):
    aid, fid, e = _seed(tmp_path); e.dispose()
    r = _run(["confirm", fid, "--reason", "verified by human"], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    e2 = open_engine(AppConfig.from_env().db_path)
    with Session(e2) as s:
        f = s.get(Finding, fid)
        assert f.lifecycle == "confirmed"
    e2.dispose()


def test_dismiss_sets_false_positive(tmp_path):
    aid, fid, e = _seed(tmp_path); e.dispose()
    r = _run(["dismiss", fid, "--reason", "not exploitable"], tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    e2 = open_engine(AppConfig.from_env().db_path)
    with Session(e2) as s:
        f = s.get(Finding, fid)
        assert f.lifecycle == "false_positive"
    e2.dispose()


def test_confirm_requires_reason(tmp_path):
    aid, fid, e = _seed(tmp_path); e.dispose()
    r = _run(["confirm", fid], tmp_path)
    assert r.returncode != 0


def test_env_diff_missing_file_friendly(tmp_path):
    r = _run(["env-diff", "nope1.json", "nope2.json"], tmp_path)
    assert r.returncode == 1
    assert "Traceback" not in r.stdout + r.stderr

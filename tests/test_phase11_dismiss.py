"""Phase 11 — dismiss_finding (human false-positive path)."""
from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment, Finding
from maxapi.verification.retest import RetestError, confirm_finding, dismiss_finding


def _engine(tmp_path):
    e = open_engine(tmp_path / "d.db")
    init_database(e)
    return e


def _finding(session: Session) -> Finding:
    a = Assessment(name="a", profile="L1")
    session.add(a); session.flush()
    f = Finding(assessment_id=a.id, title="t", lifecycle="potential",
                status="potential", evidence_ids=[])
    session.add(f); session.flush()
    return f


def test_dismiss_sets_false_positive(tmp_path):
    with Session(_engine(tmp_path)) as s:
        f = _finding(s)
        dismiss_finding(s, f.id, reason="tested manually — not exploitable")
        assert f.lifecycle == "false_positive"
        assert f.status == "false_positive"
        assert "not exploitable" in (f.disposition_reason or "")


def test_dismiss_requires_reason(tmp_path):
    with Session(_engine(tmp_path)) as s:
        f = _finding(s)
        with pytest.raises(RetestError, match="reason"):
            dismiss_finding(s, f.id, reason="   ")


def test_dismiss_missing_finding_raises(tmp_path):
    with Session(_engine(tmp_path)) as s:
        with pytest.raises(RetestError, match="does not exist"):
            dismiss_finding(s, "nope", reason="x")


def test_dismiss_appends_on_repeat(tmp_path):
    with Session(_engine(tmp_path)) as s:
        f = _finding(s)
        dismiss_finding(s, f.id, reason="first")
        dismiss_finding(s, f.id, reason="second")
        assert "first" in f.disposition_reason and "second" in f.disposition_reason


def test_cannot_dismiss_confirmed_finding(tmp_path):
    with Session(_engine(tmp_path)) as s:
        f = _finding(s)
        confirm_finding(s, f.id, reason="human confirmed")
        with pytest.raises(RetestError, match="CONFIRMED"):
            dismiss_finding(s, f.id, reason="trying to flip")


def test_dismissed_then_confirm_is_allowed(tmp_path):
    # A human may change their mind: false_positive -> confirmed.
    with Session(_engine(tmp_path)) as s:
        f = _finding(s)
        dismiss_finding(s, f.id, reason="looked false")
        confirm_finding(s, f.id, reason="actually confirmed on review")
        assert f.lifecycle == "confirmed"

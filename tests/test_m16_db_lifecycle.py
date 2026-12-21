"""M16 — DB audit additions + assessment lifecycle transitions."""
from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from maxapi.storage.database import open_engine
from maxapi.storage.lifecycle import (
    ALLOWED_TRANSITIONS, ASSESSMENT_STATES, LifecycleError,
    can_transition, set_assessment_status,
)
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment, Operation, SourceRecord


def _db(tmp_path):
    e = open_engine(tmp_path / "t.db"); init_database(e); return e


def _assessment(s, name="a"):
    a = Assessment(name=name, profile="L2")
    s.add(a); s.flush(); return a


# ── DB audit ─────────────────────────────────────────────────

def test_ops_isolated_per_assessment(tmp_path):
    with Session(_db(tmp_path)) as s:
        a1 = _assessment(s, "a1"); a2 = _assessment(s, "a2")
        for a in (a1, a2):
            s.add(Operation(assessment_id=a.id, method="GET", normalized_path="/x"))
        s.commit()
        from maxapi.inventory.reconciliation import query_operations
        assert len(query_operations(s, a1.id)) == 1
        assert len(query_operations(s, a2.id)) == 1


def test_delete_assessment_cascades_to_operations(tmp_path):
    with Session(_db(tmp_path)) as s:
        a = _assessment(s)
        op = Operation(assessment_id=a.id, method="GET", normalized_path="/x")
        s.add(op); s.commit()
        op_id = op.id
        s.delete(a); s.commit()
        assert s.get(Operation, op_id) is None


def test_source_record_unique_rejects_duplicate(tmp_path):
    with Session(_db(tmp_path)) as s:
        a = _assessment(s)
        s.add(SourceRecord(assessment_id=a.id, source_file="f", source_type="openapi",
                           source_item_id="GET /x", disposition="normalized"))
        s.commit()
        s.add(SourceRecord(assessment_id=a.id, source_file="f", source_type="openapi",
                           source_item_id="GET /x", disposition="normalized"))
        with pytest.raises(Exception):
            s.commit()


# ── lifecycle ────────────────────────────────────────────────

def test_states_include_created_and_imported():
    assert "created" in ASSESSMENT_STATES
    assert "imported" in ASSESSMENT_STATES


def test_legal_forward_transitions():
    for cur, nxt in [("created","importing"),("importing","imported"),
                     ("imported","planned"),("planned","executing"),
                     ("executing","executed"),("executed","reported")]:
        assert can_transition(cur, nxt), f"{cur}->{nxt} should be legal"


def test_illegal_skip_transition_rejected():
    assert not can_transition("imported", "executed")
    assert not can_transition("created", "reported")


def test_failed_reachable_from_any():
    for st in ASSESSMENT_STATES:
        if st != "failed":
            assert can_transition(st, "failed"), f"{st}->failed should be legal"


def test_set_status_legal_path(tmp_path):
    with Session(_db(tmp_path)) as s:
        a = _assessment(s)
        set_assessment_status(s, a.id, "importing")
        set_assessment_status(s, a.id, "imported")
        assert s.get(Assessment, a.id).status == "imported"


def test_set_status_illegal_raises(tmp_path):
    with Session(_db(tmp_path)) as s:
        a = _assessment(s)
        # walk the legal path first: created -> importing -> imported
        set_assessment_status(s, a.id, "importing")
        set_assessment_status(s, a.id, "imported")
        # then the illegal skip: imported -> executed (skips planned)
        with pytest.raises(LifecycleError, match="illegal assessment transition"):
            set_assessment_status(s, a.id, "executed")


def test_set_status_unknown_raises(tmp_path):
    with Session(_db(tmp_path)) as s:
        a = _assessment(s)
        with pytest.raises(LifecycleError, match="unknown assessment status"):
            set_assessment_status(s, a.id, "bogus")


def test_set_status_noop_when_same(tmp_path):
    with Session(_db(tmp_path)) as s:
        a = _assessment(s)
        set_assessment_status(s, a.id, "created")  # already created
        assert s.get(Assessment, a.id).status == "created"


def test_set_status_missing_assessment_raises(tmp_path):
    with Session(_db(tmp_path)) as s:
        with pytest.raises(LifecycleError, match="does not exist"):
            set_assessment_status(s, "nope", "importing")

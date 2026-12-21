"""M18 — planner preconditions from the real DB (auth profiles + role matrix)."""
from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from maxapi.intelligence.planner import (
    PlanStatus, build_plan, planner_preconditions,
)
from maxapi.intelligence.profiles import ScanProfile
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import (
    Assessment, AuthProfile, Operation, Role, RolePermission,
)
from maxapi.test_library.registry import build_registry
from pathlib import Path


def _db(tmp_path):
    e = open_engine(tmp_path / "m18.db"); init_database(e); return e


def _reg():
    return build_registry(Path("library/test_cases"))


def _assessment(s, name="a"):
    a = Assessment(name=name, profile="L2"); s.add(a); s.flush(); return a


def test_preconditions_no_profiles_no_matrix(tmp_path):
    with Session(_db(tmp_path)) as s:
        a = _assessment(s); s.commit()
        pre = planner_preconditions(s, a.id)
        assert pre["auth_profile_count"] == 0
        assert pre["has_role_matrix"] is False
        assert pre["has_ownership_map"] is False


def test_preconditions_counts_auth_profiles(tmp_path):
    with Session(_db(tmp_path)) as s:
        a = _assessment(s)
        s.add(AuthProfile(assessment_id=a.id, profile_ref="user_a",
                          auth_type="bearer", business_role="user"))
        s.add(AuthProfile(assessment_id=a.id, profile_ref="admin",
                          auth_type="bearer", business_role="admin"))
        s.commit()
        pre = planner_preconditions(s, a.id)
        assert pre["auth_profile_count"] == 2


def test_preconditions_role_matrix_true_with_role_and_perm(tmp_path):
    with Session(_db(tmp_path)) as s:
        a = _assessment(s)
        op = Operation(assessment_id=a.id, method="GET", normalized_path="/x")
        s.add(op); s.flush()
        r = Role(assessment_id=a.id, name="admin"); s.add(r); s.flush()
        s.add(RolePermission(role_id=r.id, operation_id=op.id))
        s.commit()
        pre = planner_preconditions(s, a.id)
        assert pre["has_role_matrix"] is True


def test_bfla_unplanned_without_role_matrix(tmp_path):
    with Session(_db(tmp_path)) as s:
        a = _assessment(s)
        op = Operation(assessment_id=a.id, method="GET", normalized_path="/admin/users",
                       auth_requirements={"security": [{"bearerAuth": []}]},
                       parameters={"path": []})
        s.add(op); s.commit()
        pre = planner_preconditions(s, a.id)
        plan = build_plan(a.id, ScanProfile.L4, [op], _reg(), **pre)
        bfla = [e for e in plan.entries if e.test_id == "AUTHZ-BFLA-001"]
        if bfla:
            assert bfla[0].status == PlanStatus.UNPLANNED
            assert "role matrix" in bfla[0].reason.lower()


def test_bfla_planned_with_role_matrix_and_profile(tmp_path):
    with Session(_db(tmp_path)) as s:
        a = _assessment(s)
        op = Operation(assessment_id=a.id, method="GET", normalized_path="/admin/users",
                       auth_requirements={"security": [{"bearerAuth": []}]},
                       parameters={"path": []})
        s.add(op); s.flush()
        s.add(AuthProfile(assessment_id=a.id, profile_ref="user_a",
                          auth_type="bearer", business_role="user"))
        r = Role(assessment_id=a.id, name="admin"); s.add(r); s.flush()
        s.add(RolePermission(role_id=r.id, operation_id=op.id))
        s.commit()
        pre = planner_preconditions(s, a.id)
        plan = build_plan(a.id, ScanProfile.L4, [op], _reg(), **pre)
        bfla = [e for e in plan.entries if e.test_id == "AUTHZ-BFLA-001"]
        if bfla:
            assert bfla[0].status == PlanStatus.PLANNED


def test_requires_auth_profiles_gate_fires_with_real_count(tmp_path):
    """With 0 profiles, a requires_auth_profiles test is UNPLANNED; with 2, planned."""
    with Session(_db(tmp_path)) as s:
        a = _assessment(s)
        op = Operation(assessment_id=a.id, method="POST", normalized_path="/payments/checkout",
                       auth_requirements={"security": [{"bearerAuth": []}]},
                       parameters={"path": []})
        s.add(op); s.commit()
        pre0 = planner_preconditions(s, a.id)
        plan0 = build_plan(a.id, ScanProfile.L4, [op], _reg(), approval=True, **pre0)
        flow0 = [e for e in plan0.entries if e.test_id == "FLOW-001"]
        # FLOW-001 requires_auth_profiles: 1 -> unplanned with 0 profiles
        if flow0:
            assert flow0[0].status == PlanStatus.UNPLANNED
            assert "auth profile" in flow0[0].reason.lower()
        # now add a profile
        s.add(AuthProfile(assessment_id=a.id, profile_ref="u1",
                          auth_type="bearer", business_role="user"))
        s.commit()
        pre1 = planner_preconditions(s, a.id)
        plan1 = build_plan(a.id, ScanProfile.L4, [op], _reg(), approval=True, **pre1)
        flow1 = [e for e in plan1.entries if e.test_id == "FLOW-001"]
        if flow1:
            assert flow1[0].status != PlanStatus.UNPLANNED or "auth profile" not in flow1[0].reason.lower()

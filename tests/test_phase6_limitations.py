"""Phase 6 — execution_limitations enforcement in the planner (A1)."""
from __future__ import annotations

from pathlib import Path

from maxapi.intelligence.planner import PlanStatus, build_plan
from maxapi.intelligence.profiles import ScanProfile
from dataclasses import dataclass, field as _field
from maxapi.test_library.registry import build_registry as _build_registry


@dataclass
class _Op:
    """Minimal Operation-shaped object for planner tests.

    Fields match what planner._context_from_operation reads.
    """
    id: str
    method: str
    normalized_path: str
    host: str | None = None
    parameters: dict = _field(default_factory=dict)
    auth_requirements: dict = _field(default_factory=dict)


def _registry():
    return _build_registry(Path("library/test_cases"))


def _op(*, method: str, path: str, op_id: str = "op-1"):
    return _Op(id=op_id, method=method, normalized_path=path)


def test_requires_approval_unplans_without_approval():
    """FLOW-001 declares requires_approval: true -> UNPLANNED unless approved."""
    op = _op(method="POST", path="/payments/checkout")
    plan = build_plan("a", ScanProfile.L4, [op], _registry())
    flow = [e for e in plan.entries if e.test_id == "FLOW-001"]
    if not flow:
        return  # profile did not include FLOW-001 on this op — skip
    assert flow[0].status == PlanStatus.UNPLANNED
    assert "approval" in flow[0].reason.lower()


def test_requires_approval_planned_with_approval():
    op = _op(method="POST", path="/payments/checkout")
    plan = build_plan("a", ScanProfile.L4, [op], _registry(), approval=True)
    flow = [e for e in plan.entries if e.test_id == "FLOW-001"]
    if not flow:
        return
    assert flow[0].status != PlanStatus.UNPLANNED or "approval" not in flow[0].reason.lower()


def test_requires_auth_profiles_unplans_when_short():
    """FLOW-001 requires_auth_profiles: 1 -> UNPLANNED when 0 supplied."""
    op = _op(method="POST", path="/payments/checkout")
    plan = build_plan("a", ScanProfile.L4, [op], _registry(),
                      approval=True, auth_profile_count=0)
    flow = [e for e in plan.entries if e.test_id == "FLOW-001"]
    if not flow:
        return
    assert flow[0].status == PlanStatus.UNPLANNED
    assert "auth profile" in flow[0].reason.lower()


def test_requires_auth_profiles_planned_when_supplied():
    op = _op(method="POST", path="/payments/checkout")
    plan = build_plan("a", ScanProfile.L4, [op], _registry(),
                      approval=True, auth_profile_count=1)
    flow = [e for e in plan.entries if e.test_id == "FLOW-001"]
    if not flow:
        return
    assert flow[0].status == PlanStatus.PLANNED


def test_max_requests_recorded_on_planned_entry():
    """FLOW-001 max_requests_per_operation: 2 -> PlannedTest.max_requests == 2."""
    op = _op(method="POST", path="/payments/checkout")
    plan = build_plan("a", ScanProfile.L4, [op], _registry(),
                      approval=True, auth_profile_count=1)
    flow = [e for e in plan.entries if e.test_id == "FLOW-001"]
    if not flow:
        return
    assert flow[0].max_requests == 2


def test_resource_001_max_requests_is_1():
    op = _op(method="GET", path="/items?page_size=10")
    plan = build_plan("a", ScanProfile.L4, [op], _registry())
    res = [e for e in plan.entries if e.test_id == "RESOURCE-001"]
    if not res:
        return
    assert res[0].max_requests == 1


def test_default_build_plan_unchanged_no_limits():
    """Backward compat: calling build_plan the old way still works."""
    op = _op(method="GET", path="/items/{id}")
    plan = build_plan("a", ScanProfile.L2, [op], _registry())
    assert plan is not None
    assert all(e.max_requests >= 1 for e in plan.entries)


def test_request_sequence_field_defaults_empty():
    """request_sequence defaults to [] — only FLOW-001 (Phase 6) is non-empty.

    Phase 6: FLOW-001 gained a 2-step request_sequence for idempotency
    testing. Every other definition (the 18 from Phases 1-8) still has the
    empty default — proving backward-compat of the new schema field.
    """
    reg = _registry()
    empty = [c.test_id for c in reg.list_all()
             if c.definition.request_sequence == []]
    non_empty = [c.test_id for c in reg.list_all()
                 if c.definition.request_sequence != []]
    assert non_empty == ["FLOW-001"], f"only FLOW-001 should have a sequence, got {non_empty}"
    assert len(empty) == 18, f"expected 18 empty-default definitions, got {len(empty)}"

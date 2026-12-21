"""Test-plan, execution, role, environment, and per-operation coverage.

Five independent views over the same underlying data:

1. Test-plan coverage — from M6's TestPlan (or computed on the fly):
   planned / unplanned / not-applicable counts per operation
2. Execution coverage — from `test_executions` (M7/M8 rows):
   executed / passed / potential / inconclusive / blocked / error
3. Role coverage — per business role from `test_executions.business_role`
4. Environment coverage — per environment from `test_executions.environment_id`
5. Per-operation detail — the M1 §18 view:
   each operation's full set of test states

Honesty rules baked in:
- Skipped/blocked/error are NOT counted as executed
- Potential/passed/inconclusive are the only "executed" outcomes
- A test that ran but produced ERROR is not counted as passed
- Roles/environments with zero tests are surfaced as "no coverage"
"""
from __future__ import annotations

from dataclasses import dataclass, field

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from maxapi.intelligence.planner import PlanStatus, TestPlan
from maxapi.storage.models import (
    Operation,
    TestExecution,
)


# Outcome values used by M8 verification (see TestExecution.status)
_EXECUTED_STATUSES = {"passed", "potential", "inconclusive"}
_NOT_EXECUTED_STATUSES = {"skipped", "blocked", "error", "not_applicable"}


@dataclass
class ExecutionCoverage:
    assessment_id: str
    executed: int = 0        # passed + potential + inconclusive
    passed: int = 0
    potential: int = 0
    inconclusive: int = 0
    blocked: int = 0
    error: int = 0
    skipped: int = 0
    not_applicable: int = 0
    total: int = 0

    @property
    def executed_rate(self) -> float:
        """Fraction of tests attempted that actually ran and produced a result."""
        if self.total == 0:
            return 0.0
        return round(self.executed / self.total, 4)


@dataclass
class PlanCoverage:
    assessment_id: str
    planned: int = 0
    unplanned: int = 0
    not_applicable: int = 0
    total: int = 0

    @property
    def planned_rate(self) -> float:
        if self.total == 0:
            return 0.0
        return round(self.planned / self.total, 4)


@dataclass
class RoleCoverage:
    business_role: str
    executed: int = 0
    passed: int = 0
    potential: int = 0


@dataclass
class EnvironmentCoverage:
    environment_id: str | None
    executed: int = 0
    passed: int = 0
    potential: int = 0


@dataclass
class OperationDetail:
    operation_id: str
    method: str
    path: str
    host: str | None
    planned: int = 0
    executed: int = 0
    passed: int = 0
    potential: int = 0
    inconclusive: int = 0
    blocked: int = 0
    error: int = 0
    skipped: int = 0


def compute_plan_coverage(plan: TestPlan) -> PlanCoverage:
    """Plan coverage from a TestPlan."""
    cov = PlanCoverage(assessment_id=plan.assessment_id)
    for e in plan.entries:
        cov.total += 1
        if e.status == PlanStatus.PLANNED:
            cov.planned += 1
        elif e.status == PlanStatus.UNPLANNED:
            cov.unplanned += 1
        elif e.status == PlanStatus.NOT_APPLICABLE:
            cov.not_applicable += 1
    return cov


def compute_execution_coverage(session: Session, assessment_id: str) -> ExecutionCoverage:
    """Aggregate test execution outcomes for one assessment.

    Phase 2 — DEDUP BY LATEST: for each (operation_id, test_id) pair only the
    most recent execution (by started_at, id tiebreak) counts. Re-running an
    assessment therefore no longer double-counts (e.g. 54 + 54 = 108 was the
    old behaviour; now it stays 54).
    """
    all_rows = session.execute(
        select(TestExecution)
        .where(TestExecution.assessment_id == assessment_id)
        .order_by(
            TestExecution.operation_id,
            TestExecution.test_id,
            TestExecution.started_at.desc(),
            TestExecution.id.desc(),
        )
    ).scalars().all()

    seen: set[tuple[str, str]] = set()
    status_counts: dict[str, int] = {}
    for te in all_rows:
        k = (te.operation_id, te.test_id)
        if k in seen:
            continue
        seen.add(k)
        status_counts[te.status] = status_counts.get(te.status, 0) + 1
    rows = list(status_counts.items())

    cov = ExecutionCoverage(assessment_id=assessment_id)
    for status_val, cnt in rows:
        cov.total += cnt
        if status_val == "passed":
            cov.passed += cnt
            cov.executed += cnt
        elif status_val == "potential":
            cov.potential += cnt
            cov.executed += cnt
        elif status_val == "inconclusive":
            cov.inconclusive += cnt
            cov.executed += cnt
        elif status_val == "blocked":
            cov.blocked += cnt
        elif status_val == "error":
            cov.error += cnt
        elif status_val == "skipped":
            cov.skipped += cnt
        elif status_val == "not_applicable":
            cov.not_applicable += cnt
        else:
            # "completed" from M7 before M8 refined it, or unknown
            cov.error += cnt
    return cov


def compute_role_coverage(session: Session, assessment_id: str) -> list[RoleCoverage]:
    """Per-business-role coverage. Roles with zero tests are NOT included
    (the coverage center surfaces them as 'no coverage' separately)."""
    rows = session.execute(
        select(
            TestExecution.business_role,
            TestExecution.status,
            func.count(TestExecution.id),
        )
        .where(TestExecution.assessment_id == assessment_id)
        .where(TestExecution.business_role.isnot(None))
        .group_by(TestExecution.business_role, TestExecution.status)
    ).all()

    by_role: dict[str, RoleCoverage] = {}
    for role, status_val, cnt in rows:
        rc = by_role.setdefault(role, RoleCoverage(business_role=role))
        if status_val in _EXECUTED_STATUSES:
            rc.executed += cnt
        if status_val == "passed":
            rc.passed += cnt
        elif status_val == "potential":
            rc.potential += cnt
    return sorted(by_role.values(), key=lambda r: r.business_role)


def compute_environment_coverage(
    session: Session, assessment_id: str
) -> list[EnvironmentCoverage]:
    """Per-environment coverage."""
    rows = session.execute(
        select(
            TestExecution.environment_id,
            TestExecution.status,
            func.count(TestExecution.id),
        )
        .where(TestExecution.assessment_id == assessment_id)
        .group_by(TestExecution.environment_id, TestExecution.status)
    ).all()

    by_env: dict[str | None, EnvironmentCoverage] = {}
    for env_id, status_val, cnt in rows:
        ec = by_env.setdefault(env_id, EnvironmentCoverage(environment_id=env_id))
        if status_val in _EXECUTED_STATUSES:
            ec.executed += cnt
        if status_val == "passed":
            ec.passed += cnt
        elif status_val == "potential":
            ec.potential += cnt
    return list(by_env.values())


def compute_operation_details(session: Session, assessment_id: str) -> list[OperationDetail]:
    """Per-operation view — the M1 §18 'for each operation show' table.

    Combines `operations` rows with their `test_executions` grouped by
    outcome. Operations with zero executions appear with all-zero counts.
    """
    ops = session.execute(
        select(Operation)
        .where(Operation.assessment_id == assessment_id)
        .order_by(Operation.method, Operation.normalized_path)
    ).scalars().all()

    details: list[OperationDetail] = []
    for op in ops:
        d = OperationDetail(
            operation_id=op.id,
            method=op.method,
            path=op.normalized_path,
            host=op.host,
        )
        rows = session.execute(
            select(TestExecution.status, func.count(TestExecution.id))
            .where(TestExecution.operation_id == op.id)
            .group_by(TestExecution.status)
        ).all()
        for status_val, cnt in rows:
            if status_val == "passed":
                d.passed += cnt
            elif status_val == "potential":
                d.potential += cnt
            elif status_val == "inconclusive":
                d.inconclusive += cnt
            elif status_val == "blocked":
                d.blocked += cnt
            elif status_val == "error":
                d.error += cnt
            elif status_val == "skipped":
                d.skipped += cnt
            # "completed" (M7 pre-M8) is not counted as executed
        d.executed = d.passed + d.potential + d.inconclusive
        details.append(d)
    return details


def compute_all_coverage(
    session: Session,
    assessment_id: str,
    plan: TestPlan | None = None,
) -> dict:
    """Convenience rollup — returns a dict with all coverage dimensions."""
    from maxapi.coverage.ledger import compute_inventory_coverage
    return {
        "inventory": compute_inventory_coverage(session, assessment_id),
        "plan": compute_plan_coverage(plan) if plan is not None else None,
        "execution": compute_execution_coverage(session, assessment_id),
        "role": compute_role_coverage(session, assessment_id),
        "environment": compute_environment_coverage(session, assessment_id),
        "operations": compute_operation_details(session, assessment_id),
    }

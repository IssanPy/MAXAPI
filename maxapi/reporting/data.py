"""Report model assembly for MAXAPI (M12).

Every report format (HTML, PDF, CSV, JSON, MD) renders from ONE canonical
`ReportModel` built here from DB data. The model is the single source of
truth — if a value isn't in the model, it can't be in the report.

Per M1 §28: "Reports must match stored assessment data."
The model assembly is deterministic (ordered lists) so HTML/JSON/CSV
contain the same data in the same order.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from maxapi.coverage.ledger import InventoryCoverage, compute_inventory_coverage
from maxapi.coverage.intelligence import (
    CoverageGaps,
    CoverageScore,
    Recommendation,
    compute_coverage_gaps,
    compute_coverage_score,
    recommend_coverage_improvements,
)
from maxapi.coverage.matrix import (
    ExecutionCoverage,
    OperationDetail,
    compute_execution_coverage,
    compute_operation_details,
    compute_role_coverage,
    compute_environment_coverage,
)
from maxapi.storage.models import (
    Assessment,
    AuthProfile,
    Finding,
    Operation,
    Role,
)
from maxapi.test_library.registry import (
    Registry,
    manual_test_plan_section,
)


@dataclass
class ReportFinding:
    """One finding, flattened for the report."""
    id: str
    title: str
    severity: str
    owasp_category: str | None
    lifecycle: str
    status: str
    description: str | None
    impact: str | None
    remediation: str | None
    disposition_reason: str | None
    evidence_ids: list[str]
    operation_id: str | None
    test_id: str | None
    tested_identity: str | None
    business_role: str | None
    auth_profile_ref: str | None
    environment_id: str | None
    created_at: str | None


@dataclass
class ReportAuthProfile:
    profile_ref: str
    auth_type: str
    business_role: str | None
    environment_id: str | None
    secret_ref_present: bool  # True if secret_ref exists, but never the VALUE


@dataclass
class ReportData:
    # Assessment metadata
    assessment_id: str
    assessment_name: str
    profile: str
    status: str
    description: str | None
    created_at: str
    generated_at: str
    maxapi_version: str

    # Counts
    operation_count: int
    source_item_count: int
    finding_count: int
    execution_count: int

    # Findings by lifecycle — CONFIDENTIAL vs POTENTIAL clearly separated
    findings_confirmed: list[ReportFinding]
    findings_potential: list[ReportFinding]
    findings_fixed: list[ReportFinding]
    findings_other: list[ReportFinding]

    # Coverage dimensions (M9)
    inventory_coverage: InventoryCoverage
    execution_coverage: ExecutionCoverage
    operation_details: list[OperationDetail]

    # Auth profiles (references only — never values)
    auth_profiles: list[ReportAuthProfile]

    # OWASP honesty (M5)
    manual_test_plan_sections: list[dict]

    # Limitations
    limitations: list[str]

    # Phase 9 — coverage intelligence (gap analysis, score, recommendations)
    coverage_gaps: CoverageGaps | None = None
    coverage_score: CoverageScore | None = None
    coverage_recommendations: list[Recommendation] = field(default_factory=list)

    def all_findings(self) -> list[ReportFinding]:
        return (
            self.findings_confirmed
            + self.findings_potential
            + self.findings_fixed
            + self.findings_other
        )


def _flatten_finding(session: Session, f: Finding) -> ReportFinding:
    """Flatten a Finding ORM row + linked TestExecution fields for reporting."""
    test_id = None
    business_role = None
    auth_profile_ref = None
    environment_id = None
    operation_id = None
    if f.execution_id:
        from maxapi.storage.models import TestExecution
        te = session.get(TestExecution, f.execution_id)
        if te:
            test_id = te.test_id
            business_role = te.business_role
            auth_profile_ref = te.auth_profile_ref
            environment_id = te.environment_id
            operation_id = te.operation_id

    return ReportFinding(
        id=f.id,
        title=f.title,
        severity=f.severity or "INFO",
        owasp_category=f.owasp_category,
        lifecycle=f.lifecycle or "potential",
        status=f.status or "potential",
        description=f.description,
        impact=f.impact,
        remediation=f.remediation,
        disposition_reason=f.disposition_reason,
        evidence_ids=list(f.evidence_ids or []),
        operation_id=operation_id,
        test_id=test_id,
        tested_identity=auth_profile_ref,  # the auth profile ref is the "identity" proxy
        business_role=business_role,
        auth_profile_ref=auth_profile_ref,
        environment_id=environment_id,
        created_at=f.created_at.isoformat() if f.created_at else None,
    )


def build_report_model(
    session: Session,
    assessment_id: str,
    *,
    registry: Registry | None = None,
    plan=None,  # optional TestPlan — enables the unplanned-reason rollup
) -> ReportData:
    """Build the canonical ReportModel for an assessment."""
    from maxapi import __version__
    from maxapi.storage.models import SourceRecord, TestExecution

    a = session.get(Assessment, assessment_id)
    if a is None:
        raise ValueError(f"assessment {assessment_id} does not exist")

    # Counts
    op_count = session.execute(
        select(Operation).where(Operation.assessment_id == assessment_id)
    ).scalars().all()
    src_count = session.execute(
        select(SourceRecord).where(SourceRecord.assessment_id == assessment_id)
    ).scalars().all()
    findings_rows = session.execute(
        select(Finding).where(Finding.assessment_id == assessment_id)
        .order_by(Finding.severity.desc(), Finding.id)
    ).scalars().all()
    exec_count = session.execute(
        select(TestExecution).where(TestExecution.assessment_id == assessment_id)
    ).scalars().all()

    # Flatten + classify findings by lifecycle
    confirmed = []
    potential = []
    fixed = []
    other = []
    for f in findings_rows:
        rf = _flatten_finding(session, f)
        lc = (rf.lifecycle or "").lower()
        if lc == "confirmed":
            confirmed.append(rf)
        elif lc == "potential":
            potential.append(rf)
        elif lc == "fixed":
            fixed.append(rf)
        else:
            other.append(rf)

    # Coverage
    inv_cov = compute_inventory_coverage(session, assessment_id)
    exec_cov = compute_execution_coverage(session, assessment_id)
    op_details = compute_operation_details(session, assessment_id)

    # Auth profiles — references only (NEVER the raw secret value)
    auth_rows = session.execute(
        select(AuthProfile).where(AuthProfile.assessment_id == assessment_id)
        .order_by(AuthProfile.profile_ref)
    ).scalars().all()
    auth_profiles = [
        ReportAuthProfile(
            profile_ref=p.profile_ref,
            auth_type=p.auth_type,
            business_role=p.business_role,
            environment_id=p.environment_id,
            secret_ref_present=bool(p.secret_ref),  # just a bool, never the value
        )
        for p in auth_rows
    ]

    # Manual test plan from M5 registry
    manual_sections = manual_test_plan_section()

    # Limitations — the honest list
    limitations = [
        "MAXAPI never auto-confirms vulnerabilities. CONFIRMED findings come from "
        "human review — automated verification emits POTENTIAL at most.",
        "All 10 OWASP API Security Top 10:2023 categories have automated tests "
        "(implemented across Phases 3-8); additional security testing beyond the "
        "OWASP Top 10 is still recommended.",
        "Coverage depends on the scan profile chosen and target responsiveness. "
        "Endpoint coverage does not equal vulnerability coverage.",
        "DNS rebinding protection: host allowlist primary control + resolved-IP "
        "range check + IP pinning for the request; a check-to-connect TOCTOU "
        "window remains for a re-resolving attacker.",
        "Reports are generated from the persisted DB — re-run reports without "
        "re-scanning if data has changed.",
    ]

    # Phase 9 — coverage intelligence. Gaps work without a plan
    # (op-level + manual-only); reason rollup and score need a plan.
    from maxapi.coverage.intelligence import (
        compute_coverage_gaps,
        compute_coverage_score,
        recommend_coverage_improvements,
    )
    gaps = compute_coverage_gaps(session, assessment_id, plan=plan)
    score = (
        compute_coverage_score(session, assessment_id, plan)
        if plan is not None else None
    )
    recs = recommend_coverage_improvements(gaps)

    return ReportData(
        assessment_id=a.id,
        assessment_name=a.name,
        profile=a.profile or "L1",
        status=a.status or "unknown",
        description=a.description,
        created_at=a.created_at.isoformat() if a.created_at else "",
        generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        maxapi_version=__version__,
        operation_count=len(op_count),
        source_item_count=len(src_count),
        finding_count=len(findings_rows),
        execution_count=len(exec_count),
        findings_confirmed=confirmed,
        findings_potential=potential,
        findings_fixed=fixed,
        findings_other=other,
        inventory_coverage=inv_cov,
        execution_coverage=exec_cov,
        operation_details=op_details,
        auth_profiles=auth_profiles,
        manual_test_plan_sections=manual_sections,
        limitations=limitations,
        coverage_gaps=gaps,
        coverage_score=score,
        coverage_recommendations=recs,
    )


def plan_for_report(session, assessment_id: str):
    """Build a TestPlan for a report (uses the assessment's profile + real
    preconditions from the DB). Returns None if the assessment has no ops or
    the library is empty. Used so the report's Coverage Intelligence section
    has the score / unplanned reasons / recommendations — not "unavailable"."""
    try:
        from maxapi.inventory.reconciliation import query_operations
        from maxapi.intelligence.planner import build_plan, planner_preconditions
        from maxapi.intelligence.profiles import ScanProfile
        from maxapi.test_library.registry import build_registry_with_fallback
        from maxapi.storage.models import Assessment
        a = session.get(Assessment, assessment_id)
        if a is None:
            return None
        ops = query_operations(session, assessment_id)
        if not ops:
            return None
        reg = build_registry_with_fallback()
        if not reg.list_all():
            return None
        prof = ScanProfile[a.profile.upper()] if a.profile in ("L1","L2","L3","L4") else ScanProfile.L2
        pre = planner_preconditions(session, assessment_id)
        return build_plan(assessment_id, prof, ops, reg, **pre)
    except Exception:
        return None

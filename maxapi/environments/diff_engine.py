"""Environment diff engine for MAXAPI (M10).

Compares two assessments (or two environments within one assessment) and
produces a structured diff.

Matching strategy (Option D from the M10 design):
1. EXACT — match by (method, normalized_path). Applies first; strongest.
2. USER MAPPING — apply user-declared prefix mappings (e.g.
   "/api/v2" ↔ "/v2") to unmatched operations, then re-match.
3. POSSIBLY PAIRED — remaining unmatched operations are reported with a
   path-similarity score. The engine NEVER auto-merges these. The user
   reviews; confirmed pairs can be persisted as mappings for next time.

Never compares secret values — only `secret_ref` strings (which are
references, not values). Uses `resolve_secret` never.

Produces:
- added: list[Operation]        (in B, not in A)
- removed: list[Operation]      (in A, not in B)
- changed: list[OperationDiff]  (matched with differences)
- possibly_paired: list[PairSuggestion]  (unmatched, similarity > threshold)
- findings: FindingsDiff (new/resolved/recurring)
- unmatched_exact_a: list[Operation]  (in A, couldn't match)
- unmatched_exact_b: list[Operation]  (in B, couldn't match)
"""
from __future__ import annotations

import difflib
from dataclasses import dataclass, field
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from maxapi.storage.models import (
    Assessment,
    Finding,
    Operation,
    TestExecution,
)


@dataclass(frozen=True)
class PrefixMapping:
    """User-declared prefix mapping between two environments.

    from_prefix applies to the LEFT (assessment A) path; to_prefix applies
    to the RIGHT (assessment B) path. After mapping, the two paths are
    compared for exact equality.

    Example:
        PrefixMapping(from_prefix="/api/v2", to_prefix="/v2")
        A: /api/v2/users/{id}  ->  /users/{id}
        B: /v2/users/{id}      ->  /users/{id}
        Match: YES
    """
    from_prefix: str
    to_prefix: str


@dataclass
class OperationDiff:
    operation_id_a: str
    operation_id_b: str
    method: str
    path_a: str
    path_b: str
    matched_via: str  # "exact" | "prefix_mapping"
    parameter_changes: list[str] = field(default_factory=list)
    auth_changes: list[str] = field(default_factory=list)
    request_body_changed: bool = False
    response_schema_changed: bool = False

    @property
    def has_any_change(self) -> bool:
        return bool(
            self.parameter_changes
            or self.auth_changes
            or self.request_body_changed
            or self.response_schema_changed
        )


@dataclass
class PairSuggestion:
    """An unmatched operation from one side with a similarity suggestion.

    NOT auto-matched. The user reviews and decides whether it's the
    same logical endpoint.
    """
    side: str  # "a" or "b"
    operation_id: str
    method: str
    path: str
    closest_counterpart_id: str | None
    closest_counterpart_path: str | None
    similarity: float  # 0.0–1.0


@dataclass
class FindingsDiff:
    new_findings: list[Finding] = field(default_factory=list)      # in B, not in A
    resolved_findings: list[Finding] = field(default_factory=list)  # in A, not in B
    recurring_findings: list[Finding] = field(default_factory=list) # in both


@dataclass
class DiffReport:
    assessment_a_id: str
    assessment_b_id: str
    assessment_a_name: str
    assessment_b_name: str
    generated_at: str
    added: list[Operation] = field(default_factory=list)
    removed: list[Operation] = field(default_factory=list)
    changed: list[OperationDiff] = field(default_factory=list)
    possibly_paired: list[PairSuggestion] = field(default_factory=list)
    unmatched_a: list[Operation] = field(default_factory=list)
    unmatched_b: list[Operation] = field(default_factory=list)
    findings: FindingsDiff = field(default_factory=FindingsDiff)

    @property
    def summary(self) -> dict:
        return {
            "added": len(self.added),
            "removed": len(self.removed),
            "changed": len(self.changed),
            "possibly_paired": len(self.possibly_paired),
            "new_findings": len(self.findings.new_findings),
            "resolved_findings": len(self.findings.resolved_findings),
            "recurring_findings": len(self.findings.recurring_findings),
        }


def _apply_prefix(path: str, mapping: PrefixMapping, *, side: str) -> str:
    """Apply a PrefixMapping to a path on the given side."""
    if side == "a":
        if path.startswith(mapping.from_prefix):
            return path[len(mapping.from_prefix):]
    else:
        if path.startswith(mapping.to_prefix):
            return path[len(mapping.to_prefix):]
    return path


def _exact_key(op: Operation) -> tuple[str, str]:
    return (op.method.upper(), op.normalized_path)


def _mapped_key(op: Operation, mappings: list[PrefixMapping],
                side: str) -> tuple[str, str]:
    """Apply prefix mappings to produce a comparison key.

    For side "a", apply from_prefix -> to_prefix (normalize A to B's form).
    For side "b", the key is the raw path (mappings only apply to A? No —
    we apply to both sides so symmetric mappings work).
    """
    path = op.normalized_path
    for m in mappings:
        path = _apply_prefix(path, m, side=side)
    return (op.method.upper(), path)


def _diff_parameters(op_a: Operation, op_b: Operation) -> list[str]:
    """Compare parameters: query + path param names."""
    changes: list[str] = []
    pa = op_a.parameters or {}
    pb = op_b.parameters or {}

    qa = pa.get("query", {}) or {}
    qb = pb.get("query", {}) or {}
    added_q = set(qb) - set(qa)
    removed_q = set(qa) - set(qb)
    for k in sorted(added_q):
        changes.append(f"query param added: {k}")
    for k in sorted(removed_q):
        changes.append(f"query param removed: {k}")

    patha = set(pa.get("path", []) or [])
    pathb = set(pb.get("path", []) or [])
    for k in sorted(pathb - patha):
        changes.append(f"path param added: {k}")
    for k in sorted(patha - pathb):
        changes.append(f"path param removed: {k}")
    return changes


def _diff_auth(op_a: Operation, op_b: Operation) -> list[str]:
    """Compare auth requirements. Never touches secret values."""
    changes: list[str] = []
    aa = op_a.auth_requirements or {}
    ab = op_b.auth_requirements or {}

    seca = aa.get("security") or []
    secb = ab.get("security") or []

    # Normalize: extract scheme names from list of {scheme: []} dicts
    def schemes(sec):
        out = set()
        if isinstance(sec, list):
            for item in sec:
                if isinstance(item, dict):
                    out.update(item.keys())
        return out

    sa = schemes(seca)
    sb = schemes(secb)
    for s in sorted(sb - sa):
        changes.append(f"auth scheme added: {s}")
    for s in sorted(sa - sb):
        changes.append(f"auth scheme removed: {s}")
    if not changes and aa != ab:
        changes.append("auth requirements differ in shape")
    return changes


def _compare_operation_pair(op_a: Operation, op_b: Operation,
                            matched_via: str) -> OperationDiff:
    """Build an OperationDiff for a matched pair."""
    return OperationDiff(
        operation_id_a=op_a.id,
        operation_id_b=op_b.id,
        method=op_a.method,
        path_a=op_a.normalized_path,
        path_b=op_b.normalized_path,
        matched_via=matched_via,
        parameter_changes=_diff_parameters(op_a, op_b),
        auth_changes=_diff_auth(op_a, op_b),
        request_body_changed=(op_a.request_body or {}) != (op_b.request_body or {}),
        response_schema_changed=(op_a.response_schema or {}) != (op_b.response_schema or {}),
    )


def _path_similarity(path_a: str, path_b: str) -> float:
    """Similarity 0.0–1.0 between two normalized paths."""
    return difflib.SequenceMatcher(None, path_a.lower(), path_b.lower()).ratio()


def _diff_findings(session: Session, assessment_a_id: str,
                   assessment_b_id: str) -> FindingsDiff:
    """Compare findings by (title, owasp_category, execution-linked operation_id).

    A finding is "recurring" if both sides have a finding with the same
    (owasp_category, operation_path) — heuristic, since IDs differ. The
    authoritative record is the Finding row; this is a set-based diff.
    """
    a_findings = list(session.execute(
        select(Finding).where(Finding.assessment_id == assessment_a_id)
    ).scalars().all())
    b_findings = list(session.execute(
        select(Finding).where(Finding.assessment_id == assessment_b_id)
    ).scalars().all())

    def key(f: Finding) -> tuple:
        # We don't have a stable cross-assessment operation identity, so use
        # (owasp_category, title-prefix). The title includes the test name
        # and operation_id which differ across assessments; use the owasp +
        # execution's test_id if available.
        return (f.owasp_category or "", f.severity or "")

    # Actually — match by execution -> test_id + assessment-local operation path
    # For a clean diff, use (test_id via execution, owasp). Simpler: use
    # (owasp_category, execution.test_id) if execution exists.
    def key2(session: Session, f: Finding) -> tuple:
        test_id = ""
        if f.execution_id:
            te = session.get(TestExecution, f.execution_id)
            if te:
                test_id = te.test_id
        return (f.owasp_category or "", test_id)

    a_keys = {key2(session, f): f for f in a_findings}
    b_keys = {key2(session, f): f for f in b_findings}

    new = [b_keys[k] for k in b_keys if k not in a_keys]
    resolved = [a_keys[k] for k in a_keys if k not in b_keys]
    recurring = [b_keys[k] for k in a_keys if k in b_keys]
    return FindingsDiff(
        new_findings=new, resolved_findings=resolved, recurring_findings=recurring,
    )


def diff_assessments(
    session: Session,
    assessment_a_id: str,
    assessment_b_id: str,
    *,
    mappings: list[PrefixMapping] | None = None,
    similarity_threshold: float = 0.7,
) -> DiffReport:
    """Compare two assessments and return a DiffReport.

    A is the "before" (e.g. UAT), B is the "after" (e.g. PROD).
    `mappings` are user-declared prefix mappings applied after exact matching.
    """
    a = session.get(Assessment, assessment_a_id)
    b = session.get(Assessment, assessment_b_id)
    if a is None or b is None:
        raise ValueError("both assessments must exist")

    ops_a = list(session.execute(
        select(Operation).where(Operation.assessment_id == assessment_a_id)
    ).scalars().all())
    ops_b = list(session.execute(
        select(Operation).where(Operation.assessment_id == assessment_b_id)
    ).scalars().all())

    report = DiffReport(
        assessment_a_id=assessment_a_id,
        assessment_b_id=assessment_b_id,
        assessment_a_name=a.name,
        assessment_b_name=b.name,
        generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )

    # Phase 1 — EXACT match
    a_by_key = {_exact_key(o): o for o in ops_a}
    b_by_key = {_exact_key(o): o for o in ops_b}

    matched_a_ids: set[str] = set()
    matched_b_ids: set[str] = set()

    for key, op_a in a_by_key.items():
        if key in b_by_key:
            op_b = b_by_key[key]
            diff = _compare_operation_pair(op_a, op_b, matched_via="exact")
            report.changed.append(diff)
            matched_a_ids.add(op_a.id)
            matched_b_ids.add(op_b.id)

    # Phase 2 — USER PREFIX MAPPINGS
    if mappings:
        remaining_a = [o for o in ops_a if o.id not in matched_a_ids]
        remaining_b = [o for o in ops_b if o.id not in matched_b_ids]
        a_by_mapped: dict[tuple[str, str], Operation] = {}
        for op in remaining_a:
            k = _mapped_key(op, mappings, side="a")
            a_by_mapped.setdefault(k, op)
        b_by_mapped: dict[tuple[str, str], Operation] = {}
        for op in remaining_b:
            k = _mapped_key(op, mappings, side="b")
            b_by_mapped.setdefault(k, op)
        for key, op_a in a_by_mapped.items():
            if key in b_by_mapped and op_a.id not in matched_a_ids:
                op_b = b_by_mapped[key]
                if op_b.id in matched_b_ids:
                    continue
                diff = _compare_operation_pair(op_a, op_b, matched_via="prefix_mapping")
                report.changed.append(diff)
                matched_a_ids.add(op_a.id)
                matched_b_ids.add(op_b.id)

    # Phase 3 — UNMATCHED
    unmatched_a = [o for o in ops_a if o.id not in matched_a_ids]
    unmatched_b = [o for o in ops_b if o.id not in matched_b_ids]

    # Similarity suggestions (never auto-matched)
    for op in unmatched_a:
        best_b = None
        best_score = 0.0
        for ob in unmatched_b:
            if ob.method.upper() != op.method.upper():
                continue
            score = _path_similarity(op.normalized_path, ob.normalized_path)
            if score > best_score:
                best_score = score
                best_b = ob
        if best_b is not None and best_score >= similarity_threshold:
            report.possibly_paired.append(PairSuggestion(
                side="a",
                operation_id=op.id, method=op.method, path=op.normalized_path,
                closest_counterpart_id=best_b.id,
                closest_counterpart_path=best_b.normalized_path,
                similarity=round(best_score, 3),
            ))
        else:
            report.removed.append(op)

    for op in unmatched_b:
        best_a = None
        best_score = 0.0
        for oa in unmatched_a:
            if oa.method.upper() != op.method.upper():
                continue
            score = _path_similarity(oa.normalized_path, op.normalized_path)
            if score > best_score:
                best_score = score
                best_a = oa
        if best_a is not None and best_score >= similarity_threshold:
            report.possibly_paired.append(PairSuggestion(
                side="b",
                operation_id=op.id, method=op.method, path=op.normalized_path,
                closest_counterpart_id=best_a.id,
                closest_counterpart_path=best_a.normalized_path,
                similarity=round(best_score, 3),
            ))
        else:
            report.added.append(op)

    report.unmatched_a = unmatched_a
    report.unmatched_b = unmatched_b
    report.findings = _diff_findings(session, assessment_a_id, assessment_b_id)
    return report

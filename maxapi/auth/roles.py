"""Role and role-permission management for MAXAPI.

Roles are named business roles within an assessment (e.g. "Customer",
"Manager", "Admin"). RolePermissions record the *declared* expected access
for (role, operation) — `allow`, `deny`, or `unknown`.

Design: the expected access is TESTER-DECLARED, not inferred from HTTP
status codes (manager's M1 blocker: "Do not infer expected access purely
from HTTP status codes"). The default is `unknown` — the tool never claims
a role *should* have access until the tester says so.
"""
from __future__ import annotations

from enum import Enum

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from maxapi.core.exceptions import StorageError
from maxapi.storage.models import Operation, Role, RolePermission


class ExpectedAccess(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    UNKNOWN = "unknown"


def _validate_access(value: str) -> ExpectedAccess:
    try:
        return ExpectedAccess(value.lower())
    except ValueError:
        allowed = ", ".join(e.value for e in ExpectedAccess)
        raise StorageError(f"invalid expected_access {value!r}; allowed: {allowed}")


def create_role(session: Session, assessment_id: str, name: str,
                description: str | None = None) -> Role:
    if not name or not name.strip():
        raise StorageError("role name is required")
    role = Role(assessment_id=assessment_id, name=name.strip(),
                description=description)
    session.add(role)
    try:
        session.flush()
    except IntegrityError:
        session.rollback()
        raise StorageError(
            f"role {name!r} already exists in this assessment",
            hint="Use a unique role name.",
        )
    return role


def get_role(session: Session, assessment_id: str, name: str) -> Role | None:
    return session.execute(
        select(Role).where(
            Role.assessment_id == assessment_id,
            Role.name == name,
        )
    ).scalar_one_or_none()


def set_role_permission(
    session: Session,
    role: Role,
    operation: Operation,
    expected_access: str = "unknown",
) -> RolePermission:
    """Create or update the RolePermission for (role, operation).

    `expected_access` must be one of allow/deny/unknown.
    """
    access = _validate_access(expected_access)
    existing = session.execute(
        select(RolePermission).where(
            RolePermission.role_id == role.id,
            RolePermission.operation_id == operation.id,
        )
    ).scalar_one_or_none()
    if existing is not None:
        existing.expected_access = access.value
        return existing
    perm = RolePermission(
        role_id=role.id,
        operation_id=operation.id,
        expected_access=access.value,
    )
    session.add(perm)
    try:
        session.flush()
    except IntegrityError:
        session.rollback()
        raise StorageError("role-permission unique constraint violation")
    return perm


def build_role_matrix(session: Session, assessment_id: str) -> dict[str, dict[str, str]]:
    """Return {role_name: {operation_id: expected_access}}.

    Roles with no permissions at all are omitted (the M9 coverage UI reports
    "role has no coverage" from a separate query). Operations not explicitly
    set for a role are NOT included in that role's dict — callers default them
    to "unknown" in display.
    """
    roles = session.execute(
        select(Role).where(Role.assessment_id == assessment_id)
    ).scalars().all()
    matrix: dict[str, dict[str, str]] = {}
    for role in roles:
        perms = session.execute(
            select(RolePermission).where(RolePermission.role_id == role.id)
        ).scalars().all()
        if not perms:
            continue
        matrix[role.name] = {p.operation_id: p.expected_access for p in perms}
    return matrix

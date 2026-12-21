"""Auth profiles, roles, matrix, and credential resolution tests (M4).

17 collected tests:
- 7 profiles
- 5 roles
- 3 matrix
- 2 credentials
"""
import os
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from maxapi.auth.credentials import mask_for_display, resolve_secret
from maxapi.auth.profiles import (
    AuthType,
    create_auth_profile,
    get_profile,
    list_profiles,
)
from maxapi.auth.roles import (
    ExpectedAccess,
    build_role_matrix,
    create_role,
    get_role,
    set_role_permission,
)
from maxapi.core.exceptions import StorageError
from maxapi.inventory.reconciliation import persist_import_result
from maxapi.parsers.postman_collection import parse_postman_collection
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment, Operation, Role, RolePermission

FIXTURES = Path(__file__).parent / "fixtures"


def _engine(tmp_path):
    engine = open_engine(tmp_path / "auth.db")
    init_database(engine)
    return engine


def _assessment(session: Session, name: str = "auth-test") -> Assessment:
    a = Assessment(name=name, profile="L1")
    session.add(a)
    session.commit()
    return a


def _operation(session: Session, assessment: Assessment) -> Operation:
    """Import a minimal Postman file to get one operation."""
    r = parse_postman_collection(FIXTURES / "postman" / "minimal.json")
    persist_import_result(session, assessment.id, r)
    return session.query(Operation).first()


# ── Profiles (7 tests) ───────────────────────────────────────

def test_create_auth_profile_basic(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        p = create_auth_profile(s, a.id, "AUTH-USER-01", "bearer",
                                business_role="Customer",
                                secret_ref="env:MAXAPI_TOKEN")
        s.commit()
        assert p.profile_ref == "AUTH-USER-01"
        assert p.auth_type == "bearer"
        assert p.business_role == "Customer"
        assert p.secret_ref == "env:MAXAPI_TOKEN"


def test_profile_ref_unique_per_assessment(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        create_auth_profile(s, a.id, "AUTH-USER-01", "bearer",
                            secret_ref="env:T")
        s.commit()
        with pytest.raises(StorageError) as exc:
            create_auth_profile(s, a.id, "AUTH-USER-01", "bearer",
                                secret_ref="env:T")
        assert "already exists" in str(exc.value)


def test_same_profile_ref_different_assessment_allowed(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a1 = _assessment(s, "a1")
        a2 = _assessment(s, "a2")
        p1 = create_auth_profile(s, a1.id, "AUTH-USER-01", "bearer",
                                 secret_ref="env:T")
        p2 = create_auth_profile(s, a2.id, "AUTH-USER-01", "bearer",
                                 secret_ref="env:T")
        s.commit()
        assert p1.id != p2.id


def test_auth_type_validated_against_enum(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        with pytest.raises(StorageError) as exc:
            create_auth_profile(s, a.id, "AUTH-X", "not_a_real_type")
        assert "unknown auth_type" in str(exc.value)


def test_secret_ref_must_be_a_reference_not_raw_token(tmp_path):
    """Raw tokens are rejected — must be env:/keyring:/file: reference."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        with pytest.raises(StorageError) as exc:
            create_auth_profile(s, a.id, "AUTH-X", "bearer",
                                secret_ref="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.raw")
        assert "not a valid reference" in str(exc.value)


def test_secret_ref_env_prefix_accepted(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        p = create_auth_profile(s, a.id, "AUTH-USER-01", "bearer",
                                secret_ref="env:MAXAPI_TOKEN")
        s.commit()
        assert p.secret_ref == "env:MAXAPI_TOKEN"


def test_profile_linkable_to_environment_and_role(tmp_path):
    engine = _engine(tmp_path)
    from maxapi.storage.models import Environment
    with Session(engine) as s:
        a = _assessment(s)
        env = Environment(assessment_id=a.id, name="UAT",
                          base_url="https://uat.example.com")
        s.add(env)
        s.flush()
        p = create_auth_profile(s, a.id, "AUTH-USER-01", "bearer",
                                business_role="Customer",
                                environment_id=env.id,
                                secret_ref="env:T")
        s.commit()
        assert p.environment_id == env.id
        assert p.business_role == "Customer"


# ── Roles (5 tests) ──────────────────────────────────────────

def test_create_role(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        r = create_role(s, a.id, "Admin", description="Administrator")
        s.commit()
        assert r.name == "Admin"
        assert r.description == "Administrator"


def test_role_name_unique_per_assessment(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        create_role(s, a.id, "Admin")
        s.commit()
        with pytest.raises(StorageError) as exc:
            create_role(s, a.id, "Admin")
        assert "already exists" in str(exc.value)


def test_set_role_permission(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _operation(s, a)
        r = create_role(s, a.id, "Admin")
        s.flush()
        p = set_role_permission(s, r, op, "allow")
        s.commit()
        assert p.role_id == r.id
        assert p.operation_id == op.id
        assert p.expected_access == "allow"


def test_set_role_permission_rejects_invalid_access_value(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _operation(s, a)
        r = create_role(s, a.id, "Admin")
        s.flush()
        with pytest.raises(StorageError) as exc:
            set_role_permission(s, r, op, "maybe")
        assert "invalid expected_access" in str(exc.value)


def test_role_permission_unique_constraint_via_service(tmp_path):
    """Setting the same (role, operation) twice updates rather than duplicates."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _operation(s, a)
        r = create_role(s, a.id, "Admin")
        s.flush()
        p1 = set_role_permission(s, r, op, "allow")
        s.commit()
        p2 = set_role_permission(s, r, op, "deny")
        s.commit()
        # Same row updated, not a new one
        assert p1.id == p2.id
        assert p2.expected_access == "deny"
        # Only one row in DB
        count = s.query(RolePermission).filter(
            RolePermission.role_id == r.id,
            RolePermission.operation_id == op.id,
        ).count()
        assert count == 1


# ── Matrix (3 tests) ─────────────────────────────────────────

def test_build_role_matrix_shape(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _operation(s, a)
        r = create_role(s, a.id, "Admin")
        s.flush()
        set_role_permission(s, r, op, "allow")
        s.commit()
        matrix = build_role_matrix(s, a.id)
        assert "Admin" in matrix
        assert op.id in matrix["Admin"]
        assert matrix["Admin"][op.id] == "allow"


def test_build_role_matrix_defaults_unknown_for_unset_ops(tmp_path):
    """Operations not explicitly set for a role are NOT in the matrix dict —
    callers default to 'unknown' in display."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _operation(s, a)
        r = create_role(s, a.id, "Customer")
        s.flush()
        # Customer has NO permissions set
        s.commit()
        matrix = build_role_matrix(s, a.id)
        # Role without perms is omitted entirely
        assert "Customer" not in matrix


def test_build_role_matrix_omits_roles_without_permissions(tmp_path):
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _operation(s, a)
        r1 = create_role(s, a.id, "HasPerms")
        r2 = create_role(s, a.id, "NoPerms")
        s.flush()
        set_role_permission(s, r1, op, "allow")
        s.commit()
        matrix = build_role_matrix(s, a.id)
        assert "HasPerms" in matrix
        assert "NoPerms" not in matrix


# ── Credentials (2 tests) ────────────────────────────────────

def test_resolve_secret_env_prefix(monkeypatch):
    monkeypatch.setenv("MAXAPI_TEST_TOKEN", "secret-value-xyz")
    value = resolve_secret("env:MAXAPI_TEST_TOKEN")
    assert value == "secret-value-xyz"


def test_resolve_secret_missing_returns_none_and_warns(caplog):
    with caplog.at_level("WARNING"):
        value = resolve_secret("env:MAXAPI_DOES_NOT_EXIST_999")
    assert value is None
    assert any("not set" in r.message for r in caplog.records)

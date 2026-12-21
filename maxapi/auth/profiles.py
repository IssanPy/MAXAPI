"""Auth profile management for MAXAPI.

An AuthProfile describes HOW a test identity authenticates — never the
credential VALUE itself. The `secret_ref` column holds a *reference* like
`env:MAXAPI_UAT_TOKEN` or `keyring:maxapi/uat-user`, resolved at runtime
by `auth.credentials.resolve_secret` (M4) inside the M7 executor.

Contract enforced here:
- `profile_ref` is unique per assessment (e.g. AUTH-USER-01).
- `auth_type` must be one of the enum values.
- `secret_ref` must match `^(env|keyring|file):.+` — a raw token (looks
  like a bearer token, JWT, API key) is REJECTED with StorageError.
- `business_role` is optional (anonymous profiles have no role).
- `environment_id` is optional (profile can be env-agnostic until M4 wiring
  in the executor).
"""
from __future__ import annotations

import re
from enum import Enum

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from maxapi.core.exceptions import StorageError
from maxapi.storage.models import AuthProfile


class AuthType(str, Enum):
    ANONYMOUS = "anonymous"
    BEARER = "bearer"
    BASIC = "basic"
    API_KEY = "api_key"
    OAUTH2 = "oauth2"
    JWT = "jwt"
    COOKIE = "cookie"
    CUSTOM = "custom"


# A secret_ref is a reference, not a value. Three namespaces:
#   env:VAR_NAME          -> read from os.environ
#   keyring:svc/account   -> read from OS keyring (M14 integration)
#   file:/path/to/secret  -> read from a file (with 0600 perms)
# Anything else is rejected — a raw token cannot slip in.
_SECRET_REF_RE = re.compile(r"^(env|keyring|file):.+")


def _validate_secret_ref(secret_ref: str | None) -> None:
    if secret_ref is None:
        return
    if not isinstance(secret_ref, str) or not _SECRET_REF_RE.match(secret_ref):
        raise StorageError(
            f"secret_ref {secret_ref!r} is not a valid reference. "
            f"Must start with env:, keyring:, or file:. "
            f"Raw credentials are never stored in the DB — pass a reference instead.",
            hint="Set an environment variable and reference it as 'env:VAR_NAME'.",
        )


def _validate_auth_type(auth_type: str) -> AuthType:
    try:
        return AuthType(auth_type.lower())
    except ValueError:
        allowed = ", ".join(a.value for a in AuthType)
        raise StorageError(
            f"unknown auth_type {auth_type!r}; allowed: {allowed}"
        )


def create_auth_profile(
    session: Session,
    assessment_id: str,
    profile_ref: str,
    auth_type: str,
    *,
    business_role: str | None = None,
    environment_id: str | None = None,
    secret_ref: str | None = None,
    config: dict | None = None,
) -> AuthProfile:
    """Create an AuthProfile. Raises StorageError on validation failure.

    `profile_ref` must be unique per assessment (e.g. AUTH-USER-01).
    `secret_ref` must be a reference — raw tokens are rejected.
    """
    if not profile_ref or not profile_ref.strip():
        raise StorageError("profile_ref is required")
    profile_ref = profile_ref.strip()

    auth_type_enum = _validate_auth_type(auth_type)
    _validate_secret_ref(secret_ref)

    # Anonymous profiles must not carry a secret_ref
    if auth_type_enum == AuthType.ANONYMOUS and secret_ref is not None:
        raise StorageError(
            "anonymous auth profile must not have a secret_ref",
            hint="Omit secret_ref for AUTH-ANON profiles.",
        )

    # Non-anonymous profiles usually need a secret_ref, but some custom
    # auth flows (e.g. IP-based) don't. Allow None with a warning in metadata.
    profile = AuthProfile(
        assessment_id=assessment_id,
        profile_ref=profile_ref,
        auth_type=auth_type_enum.value,
        business_role=business_role,
        environment_id=environment_id,
        secret_ref=secret_ref,
        config=config or {},
    )
    session.add(profile)
    try:
        session.flush()
    except IntegrityError:
        session.rollback()
        raise StorageError(
            f"profile_ref {profile_ref!r} already exists in this assessment",
            hint="Use a unique profile_ref (e.g. AUTH-USER-02).",
        )
    return profile


def get_profile(session: Session, assessment_id: str,
                profile_ref: str) -> AuthProfile | None:
    return session.execute(
        select(AuthProfile).where(
            AuthProfile.assessment_id == assessment_id,
            AuthProfile.profile_ref == profile_ref,
        )
    ).scalar_one_or_none()


def list_profiles(session: Session, assessment_id: str) -> list[AuthProfile]:
    return list(session.execute(
        select(AuthProfile)
        .where(AuthProfile.assessment_id == assessment_id)
        .order_by(AuthProfile.profile_ref)
    ).scalars().all())

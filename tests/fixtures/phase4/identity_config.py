"""Identity registry for Phase 4 fixtures.

Defines the identities the mock API understands, their tokens, roles,
ownership maps, and tenant memberships. Tests import this to know which
token maps to which identity.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Identity:
    identity_id: str          # "user_a", "user_b", "admin", "tenant_a", "tenant_b", "anonymous"
    token: str                # Bearer token value (or "" for anonymous)
    role: str                 # "admin" | "manager" | "user" | "anonymous"
    tenant: str               # "tenant_a" | "tenant_b" | "public"
    owns_accounts: list[str] = field(default_factory=list)


# Ownership map: account A -> user_a, account B -> user_b.
# Role map: admin=admin, user_a/user_b=user, anonymous=anonymous.
# Tenant map: user_a/tenant_a=tenant_a, user_b/tenant_b=tenant_b.
IDENTITIES: dict[str, Identity] = {
    "user_a": Identity("user_a", "tok-user-a", "user", "tenant_a", ["acct-a"]),
    "user_b": Identity("user_b", "tok-user-b", "user", "tenant_b", ["acct-b"]),
    "admin":  Identity("admin",  "tok-admin",  "admin", "tenant_a", ["acct-a", "acct-b"]),
    "tenant_a": Identity("tenant_a", "tok-tenant-a", "user", "tenant_a", ["acct-a"]),
    "tenant_b": Identity("tenant_b", "tok-tenant-b", "user", "tenant_b", ["acct-b"]),
    "anonymous": Identity("anonymous", "", "anonymous", "public", []),
}

# Reverse token -> identity lookup
TOKEN_TO_IDENTITY: dict[str, Identity] = {
    i.token: i for i in IDENTITIES.values() if i.token
}


def identity_for_token(token: str) -> Identity | None:
    return TOKEN_TO_IDENTITY.get(token)


def identity_for_id(identity_id: str) -> Identity | None:
    return IDENTITIES.get(identity_id)

"""Runtime credential resolution for MAXAPI.

This is the ONLY module that reads the raw secret value at runtime. Every
other consumer (reports, evidence, coverage, findings) must read the
`secret_ref` string only — never the resolved value.

Namespaces:
- env:VAR_NAME       -> os.environ.get("VAR_NAME")
- keyring:svc/account -> returns None in M4 (keyring integration in M14);
                          logs a warning so the tester knows to configure it
- file:/path/to/secret -> reads the first line, strips trailing newline
                          (used for CI/CD-style secret files)

Contract:
- resolve_secret never raises on missing — returns None with a warning
- The raw value is never logged. The mask function only shows length +
  first/last 2 chars, and only when explicitly called.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path

_LOG = logging.getLogger("maxapi.auth.credentials")


def resolve_secret(secret_ref: str | None) -> str | None:
    """Resolve a secret_ref to its raw value at runtime.

    Returns None if the ref is malformed, the source is unavailable, or
    the value cannot be read. Never raises for missing sources — callers
    must handle None.
    """
    if not secret_ref or not isinstance(secret_ref, str):
        return None
    if ":" not in secret_ref:
        _LOG.warning("secret_ref %r has no namespace prefix", secret_ref)
        return None
    namespace, _, target = secret_ref.partition(":")

    if namespace == "env":
        value = os.environ.get(target)
        if value is None:
            _LOG.warning("env var %s is not set", target)
            return None
        return value

    if namespace == "keyring":
        # M4: keyring integration is deferred to M14. We recognize the
        # namespace so a profile using it doesn't crash, but return None
        # with a warning so the tester knows to configure it.
        _LOG.warning(
            "keyring lookup for %s not implemented in v0.1 — "
            "use env:VAR_NAME instead for now", target
        )
        return None

    if namespace == "file":
        p = Path(target).expanduser()
        if not p.exists():
            _LOG.warning("secret file %s does not exist", target)
            return None
        try:
            return p.read_text(encoding="utf-8").splitlines()[0]
        except Exception as exc:  # noqa: BLE001
            _LOG.warning("cannot read secret file %s: %s", target, exc)
            return None

    _LOG.warning("unknown secret_ref namespace %r", namespace)
    return None


def mask_for_display(secret: str | None) -> str:
    """Return a masked representation for display. Never returns the raw value.

    - None or empty -> "***"
    - short (<8 chars) -> "***"
    - long -> first 2 + "..." + last 2 + " (len=N)"
    """
    if not secret:
        return "***"
    if len(secret) < 8:
        return "***"
    return f"{secret[:2]}...{secret[-2:]} (len={len(secret)})"

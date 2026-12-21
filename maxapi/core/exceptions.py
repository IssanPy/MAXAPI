"""MAXAPI exception hierarchy.

Every exception carries a stable `code` for scripted handling and an optional
`hint` with a repair instruction for the operator. Readiness and CLI code
catch `MaxApiError` specifically — anything else is a bug.
"""
from __future__ import annotations


class MaxApiError(Exception):
    """Base class for all MAXAPI errors."""

    code: str = "MAXAPI_ERROR"

    def __init__(self, message: str, *, hint: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.hint = hint

    def __str__(self) -> str:  # pragma: no cover - trivial
        if self.hint:
            return f"{self.message} (hint: {self.hint})"
        return self.message


class ConfigurationError(MaxApiError):
    code = "CONFIG_ERROR"


class ReadinessError(MaxApiError):
    code = "READINESS_ERROR"


class StorageError(MaxApiError):
    code = "STORAGE_ERROR"


class MigrationError(StorageError):
    code = "MIGRATION_ERROR"

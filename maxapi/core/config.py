"""Runtime configuration for MAXAPI.

Contains paths only. No secrets, ever. Secret material is handled by the
`auth` package (M4) via environment variables or an OS keyring.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from pydantic import BaseModel, Field

DEFAULT_HOME_DIRNAME = ".maxapi"


class AppConfig(BaseModel):
    """Resolved runtime paths for one MAXAPI installation."""

    home: Path = Field(..., description="MAXAPI home directory")
    db_path: Path
    evidence_dir: Path
    log_dir: Path
    library_dir: Path
    config_dir: Path

    @classmethod
    def from_env(cls) -> "AppConfig":
        raw_home = os.environ.get("MAXAPI_HOME") or str(
            Path.home() / DEFAULT_HOME_DIRNAME
        )
        home = Path(raw_home).expanduser().resolve()

        return cls(
            home=home,
            db_path=home / "maxapi.db",
            evidence_dir=home / "evidence",
            log_dir=home / "logs",
            library_dir=home / "library" / "test_cases",
            config_dir=home / "config",
        )

    def all_dirs(self) -> list[Path]:
        return [
            self.home,
            self.evidence_dir,
            self.log_dir,
            self.library_dir,
            self.config_dir,
            self.db_path.parent,
        ]


@dataclass(frozen=True)
class DirCreateFailure:
    """A single directory that could not be created."""

    path: Path
    error: str


@dataclass
class DirCreateResult:
    """Outcome of `ensure_dirs`.

    Never raises. Callers inspect `failures` and decide how to surface them
    — readiness turns them into `ReadinessCheck(FAILED)` entries.
    """

    created: list[Path] = field(default_factory=list)
    failures: list[DirCreateFailure] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.failures


def ensure_dirs(config: AppConfig) -> DirCreateResult:
    """Create all runtime directories, capturing per-directory failures.

    Never raises. A read-only home, a disk-full condition, or a permission
    denial becomes a structured `DirCreateFailure` the caller can surface.
    """
    result = DirCreateResult()
    for d in config.all_dirs():
        try:
            d.mkdir(parents=True, exist_ok=True)
            result.created.append(d)
        except OSError as exc:
            result.failures.append(DirCreateFailure(path=d, error=str(exc)))
    return result

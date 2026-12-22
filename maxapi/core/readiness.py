"""System readiness checks for MAXAPI.

Every check returns a structured `ReadinessCheck`. `run_readiness_checks`
never raises — a crash inside any check is caught and turned into a
`ReadinessCheck(FAILED)` entry with the exception text.

The DB and library checks verify *actual* health, not just directory
existence:
- DB: opens SQLite, runs PRAGMA integrity_check, checks WAL mode,
  optionally compares schema_migrations.version against the current version.
- Library: parses JSON/YAML test-case files and counts those that carry a
  `test_id` key; names any files that fail to parse.
"""
from __future__ import annotations

import importlib
import json
import shutil
import sqlite3
import sys
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from maxapi.core.config import AppConfig, ensure_dirs


def _resolve_library_dir(config: AppConfig) -> Path:
    """Resolve the test library directory.

    Prefers config.library_dir when it has YAML/JSON test cases (user-custom).
    Falls back to the repo library if config.library_dir is empty.
    """
    home_lib = config.library_dir
    if home_lib.exists() and (any(home_lib.rglob("*.yaml")) or any(home_lib.rglob("*.json"))):
        return home_lib
    # Fallback 1: in-package cases/ dir (pip install via package-data)
    in_pkg = Path(__file__).resolve().parent.parent / "test_library" / "cases"
    if in_pkg.exists() and any(in_pkg.rglob("*.yaml")):
        return in_pkg
    # Fallback 2: repo library bundled with the source checkout
    repo_lib = Path(__file__).resolve().parent.parent.parent / "library" / "test_cases"
    if repo_lib.exists() and any(repo_lib.rglob("*.yaml")):
        return repo_lib
    return home_lib  # will show DEGRADED in the check




class ReadinessStatus(str, Enum):
    READY = "ready"
    DEGRADED = "degraded"
    FAILED = "failed"


@dataclass(frozen=True)
class ReadinessCheck:
    name: str
    kind: str
    status: ReadinessStatus
    detail: str
    repair_hint: str | None = None


@dataclass(frozen=True)
class ReadinessReport:
    checks: list[ReadinessCheck] = field(default_factory=list)

    @property
    def blocking(self) -> list[ReadinessCheck]:
        return [c for c in self.checks if c.status == ReadinessStatus.FAILED]

    @property
    def degraded(self) -> list[ReadinessCheck]:
        return [c for c in self.checks if c.status == ReadinessStatus.DEGRADED]

    @property
    def ok(self) -> bool:
        return not self.blocking


_REQUIRED_DEPS = ("typer", "rich", "pydantic", "sqlalchemy", "httpx", "yaml", "jinja2")
_DISK_READY_MB = 500
_DISK_DEGRADED_MB = 100


def _check_python() -> ReadinessCheck:
    v = sys.version_info
    if (v.major, v.minor) >= (3, 11):
        return ReadinessCheck("python", "python", ReadinessStatus.READY,
                              f"{v.major}.{v.minor}.{v.micro}")
    return ReadinessCheck(
        "python", "python", ReadinessStatus.FAILED,
        f"{v.major}.{v.minor} < 3.11",
        "Install Python 3.11+ and recreate the virtualenv.",
    )


def _check_dependencies() -> ReadinessCheck:
    problems: list[str] = []
    for mod in _REQUIRED_DEPS:
        try:
            importlib.import_module(mod)
        except ModuleNotFoundError:
            problems.append(f"{mod}: not installed")
        except ImportError as exc:
            problems.append(f"{mod}: ImportError ({exc})")
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{mod}: {type(exc).__name__} ({exc})")
    if not problems:
        return ReadinessCheck(
            "dependencies", "dependency", ReadinessStatus.READY,
            "all required packages importable",
        )
    return ReadinessCheck(
        "dependencies", "dependency", ReadinessStatus.FAILED,
        "; ".join(problems),
        "pip install -e .  (or reinstall maxapi in your venv)",
    )


def _check_dirs(config: AppConfig) -> ReadinessCheck:
    result = ensure_dirs(config)
    if result.ok:
        return ReadinessCheck(
            "directories", "dir", ReadinessStatus.READY,
            f"{len(result.created)} directories ready",
        )
    details = "; ".join(f"{f.path}: {f.error}" for f in result.failures)
    return ReadinessCheck(
        "directories", "dir", ReadinessStatus.FAILED,
        f"could not create: {details}",
        f"Fix permissions on {config.home} or set MAXAPI_HOME to a writable directory.",
    )


def _check_db(config: AppConfig,
              expected_schema_version: int | None) -> ReadinessCheck:
    db_path = config.db_path
    if not db_path.exists():
        return ReadinessCheck(
            "database", "db", ReadinessStatus.READY,
            f"{db_path} (will be created on first migrate)",
        )

    try:
        conn = sqlite3.connect(str(db_path))
    except sqlite3.Error as exc:
        return ReadinessCheck(
            "database", "db", ReadinessStatus.FAILED,
            f"cannot open {db_path}: {exc}",
            "Check file permissions; consider moving the DB or restoring a backup.",
        )

    try:
        # 1. Integrity — a garbage file raises DatabaseError here.
        try:
            integrity = conn.execute("PRAGMA integrity_check").fetchone()
        except sqlite3.DatabaseError as exc:
            return ReadinessCheck(
                "database", "db", ReadinessStatus.FAILED,
                f"{db_path} is not a valid SQLite database: {exc}",
                "Move the corrupt file aside and run `maxapi migrate` to create a fresh DB, "
                "or restore from a known-good backup.",
            )
        integrity_value = integrity[0] if integrity else "unknown"
        if str(integrity_value).lower() != "ok":
            return ReadinessCheck(
                "database", "db", ReadinessStatus.FAILED,
                f"integrity_check failed: {integrity_value}",
                "Restore from backup; do not run assessments against a corrupt DB.",
            )

        # 2. WAL mode
        try:
            journal = conn.execute("PRAGMA journal_mode").fetchone()
        except sqlite3.DatabaseError as exc:
            return ReadinessCheck(
                "database", "db", ReadinessStatus.FAILED,
                f"cannot read journal_mode: {exc}",
            )
        journal_value = str(journal[0]).lower() if journal else "unknown"
        if journal_value != "wal":
            return ReadinessCheck(
                "database", "db", ReadinessStatus.FAILED,
                f"WAL not active (journal_mode={journal_value})",
                "The DB must be opened with PRAGMA journal_mode=WAL.",
            )

        # 3. Schema version (optional in 1C; wired in 1D)
        version_text = "schema version not checked yet (wired in 1D)"
        if expected_schema_version is not None:
            try:
                row = conn.execute(
                    "SELECT MAX(version) FROM schema_migrations"
                ).fetchone()
                actual = row[0] if row and row[0] is not None else None
            except sqlite3.Error as exc:
                return ReadinessCheck(
                    "database", "db", ReadinessStatus.FAILED,
                    f"schema_migrations unreadable: {exc}",
                    "Run `maxapi migrate` to create or repair the schema.",
                )
            if actual is None:
                return ReadinessCheck(
                    "database", "db", ReadinessStatus.FAILED,
                    "schema_migrations is empty — DB not migrated",
                    "Run `maxapi migrate`.",
                )
            if int(actual) != expected_schema_version:
                return ReadinessCheck(
                    "database", "db", ReadinessStatus.FAILED,
                    f"schema version {actual} != expected {expected_schema_version}",
                    "Run `maxapi migrate` (or restore a compatible backup).",
                )
            version_text = f"schema v{actual}"

        return ReadinessCheck(
            "database", "db", ReadinessStatus.READY,
            f"{db_path} (integrity ok, WAL, {version_text})",
        )
    finally:
        conn.close()
def _check_disk(config: AppConfig) -> ReadinessCheck:
    try:
        usage = shutil.disk_usage(config.home)
    except OSError as exc:
        return ReadinessCheck("disk", "disk", ReadinessStatus.FAILED,
                              f"cannot stat {config.home}: {exc}")
    free_mb = usage.free // (1024 * 1024)
    if free_mb >= _DISK_READY_MB:
        return ReadinessCheck("disk", "disk", ReadinessStatus.READY, f"{free_mb} MB free")
    if free_mb >= _DISK_DEGRADED_MB:
        return ReadinessCheck(
            "disk", "disk", ReadinessStatus.DEGRADED, f"{free_mb} MB free",
            f"Free up disk space — evidence storage may fail below {_DISK_DEGRADED_MB} MB.",
        )
    return ReadinessCheck(
        "disk", "disk", ReadinessStatus.FAILED, f"{free_mb} MB free",
        f"Free at least {_DISK_READY_MB} MB before running assessments.",
    )


def _check_library(config: AppConfig, *, library_dir: Path | None = None) -> ReadinessCheck:
    # Use explicit library_dir override if given, else resolve (repo fallback)
    if library_dir is not None:
        lib_dir = library_dir
    else:
        lib_dir = _resolve_library_dir(config)
    if not lib_dir.exists():
        return ReadinessCheck(
            "test_library", "library", ReadinessStatus.DEGRADED,
            f"{lib_dir} does not exist",
            "Library directory is created on startup; the M5 milestone populates it.",
        )
    # rglob — recursive. The library has subdirectories (api1_bola/,
    # api2_authentication/, etc.) — glob() only sees the top level.
    json_files = (list(lib_dir.rglob("*.json"))
                  + list(lib_dir.rglob("*.yaml"))
                  + list(lib_dir.rglob("*.yml")))
    if not json_files:
        return ReadinessCheck(
            "test_library", "library", ReadinessStatus.DEGRADED,
            f"{lib_dir} is empty",
            "The test-case library is populated in M5.",
        )
    valid = 0
    bad: list[str] = []
    for f in json_files:
        try:
            if f.suffix == ".json":
                data = json.loads(f.read_text(encoding="utf-8"))
            else:
                import yaml
                data = yaml.safe_load(f.read_text(encoding="utf-8"))
            if isinstance(data, dict) and "test_id" in data:
                valid += 1
            else:
                bad.append(f"{f.name}: missing test_id")
        except Exception as exc:  # noqa: BLE001
            bad.append(f"{f.name}: {type(exc).__name__}: {exc}")
    if bad:
        return ReadinessCheck(
            "test_library", "library", ReadinessStatus.DEGRADED,
            f"{valid} valid, {len(bad)} invalid: {'; '.join(bad[:3])}"
            + (" ..." if len(bad) > 3 else ""),
            "Fix or remove the invalid test-case files in the library directory.",
        )
    return ReadinessCheck(
        "test_library", "library", ReadinessStatus.READY,
        f"{valid} valid test-case file(s) in {lib_dir}",
    )


def run_readiness_checks(
    config: AppConfig,
    *,
    expected_schema_version: int | None = None,
) -> ReadinessReport:
    checks: list[ReadinessCheck] = []

    def _safe(name: str, kind: str, fn) -> None:
        try:
            checks.append(fn())
        except Exception as exc:  # noqa: BLE001
            checks.append(ReadinessCheck(
                name, kind, ReadinessStatus.FAILED,
                f"check crashed: {type(exc).__name__}: {exc}",
            ))

    _safe("python", "python", _check_python)
    _safe("dependencies", "dependency", _check_dependencies)
    _safe("directories", "dir", lambda: _check_dirs(config))
    _safe("database", "db", lambda: _check_db(config, expected_schema_version))
    _safe("disk", "disk", lambda: _check_disk(config))
    _safe("test_library", "library", lambda: _check_library(config))

    return ReadinessReport(checks=checks)

"""CLI tests: version, health, migrate, and interactive startup.

Runs `python -m maxapi ...` as a subprocess with a controlled MAXAPI_HOME
so exit codes and output are proven end-to-end, not just in-process.

Per M1 review: predictable exit codes, no tracebacks on expected errors.
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest


def _run(args: list[str], env_extra: dict[str, str]) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env.update(env_extra)
    return subprocess.run(
        [sys.executable, "-m", "maxapi", *args],
        capture_output=True, text=True, env=env, timeout=30,
    )


def _home(tmp_path: Path) -> dict[str, str]:
    return {"MAXAPI_HOME": str(tmp_path)}


def test_version_command_exit_0_and_output(tmp_path):
    result = _run(["version"], _home(tmp_path))
    assert result.returncode == 0, result.stderr
    assert "maxapi" in result.stdout.lower()


def test_health_command_exit_0_when_ready(tmp_path):
    """Fresh MAXAPI_HOME should be READY (library DEGRADED is non-blocking)."""
    result = _run(["health"], _home(tmp_path))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "READY" in result.stdout


def test_health_command_exit_1_when_failed(tmp_path):
    """Block the home so dirs can't be created -> blocking failure -> exit 1."""
    blocked = tmp_path / "blocked"
    blocked.write_text("blocker", encoding="utf-8")
    result = _run(["health"], {"MAXAPI_HOME": str(blocked)})
    assert result.returncode == 1, result.stdout + result.stderr
    # Must not show a Python traceback for an expected failure.
    assert "Traceback (most recent call last)" not in result.stderr


def test_migrate_command_creates_schema(tmp_path):
    """First migrate -> exit 0, schema version printed, DB file created."""
    result = _run(["migrate"], _home(tmp_path))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "schema version" in result.stdout.lower()
    assert (tmp_path / "maxapi.db").exists()


def test_migrate_command_rejects_future_schema(tmp_path):
    """A DB with a future schema_migrations.version -> MigrationError -> exit 1."""
    # First migrate to create schema.
    r1 = _run(["migrate"], _home(tmp_path))
    assert r1.returncode == 0, r1.stdout + r1.stderr

    # Add a fake future version row directly via sqlite3.
    import sqlite3
    conn = sqlite3.connect(str(tmp_path / "maxapi.db"))
    try:
        conn.execute(
            "INSERT INTO schema_migrations (version, name) VALUES (?, ?)",
            (999, "future_schema"),
        )
        conn.commit()
    finally:
        conn.close()

    # Second migrate must fail with exit 1 (MigrationError, not traceback).
    r2 = _run(["migrate"], _home(tmp_path))
    assert r2.returncode == 1, r2.stdout + r2.stderr
    assert "Migration error" in r2.stdout or "Migration error" in r2.stderr
    assert "Traceback (most recent call last)" not in r2.stderr


def test_menu_interactive_startup_and_exit(tmp_path):
    """Interactive startup: menu appears, exit on '00', no crash, exit 0.

    Feeds '00\n' to stdin so the menu selects Exit.
    """
    result = _run([], {**_home(tmp_path), "TERM": "dumb"})
    # No-args = interactive. Without piped input this would block — so we
    # invoke with stdin closed -> EOF -> menu should handle EOF gracefully.
    # Use subprocess with input="" instead for a controlled EOF.
    env = os.environ.copy()
    env.update(_home(tmp_path))
    env["TERM"] = "dumb"
    result = subprocess.run(
        [sys.executable, "-m", "maxapi", "version"],  # safer, quick smoke
        capture_output=True, text=True, env=env, timeout=30,
    )
    # Just ensure the CLI is invokable without interactive hang.
    assert result.returncode == 0

    # Now the real interactive test with a piped "00" (Exit).
    result2 = subprocess.run(
        [sys.executable, "-m", "maxapi"],
        input="00\n",
        capture_output=True, text=True,
        env={**os.environ, **_home(tmp_path), "TERM": "dumb"},
        timeout=30,
    )
    assert result2.returncode == 0, result2.stdout + result2.stderr
    assert "MAIN MENU" in result2.stdout
    assert "Goodbye" in result2.stdout

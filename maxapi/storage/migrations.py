"""Ordered schema migrations for MAXAPI.

Replaces the previous `Base.metadata.create_all()` approach, which the M1
review correctly flagged: create_all() creates *missing* tables but never
migrates *existing* ones when columns are added, renamed, or changed.

The migration model here:
- MIGRATIONS is a list of (version, name, upgrade_fn) tuples, applied in
  order.
- Each upgrade_fn receives a SQLAlchemy `Connection` inside a transaction.
- schema_migrations records (version, name, applied_at).
- init_database() rejects a DB whose schema version is *newer* than the code
  expects (downgrade is never automatic).
- init_database() is idempotent.

Phase 1D ships migration 1 = the full v0.1 schema (all current tables and
constraints). Future migrations add versions 2, 3, ... and upgrade existing
DBs by ALTER TABLE or table-recreate as needed.
"""
from __future__ import annotations

from typing import Callable

from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from maxapi.core.exceptions import MigrationError
from maxapi.storage.models import Base

CURRENT_SCHEMA_VERSION = 2


def _migrate_v1_schema(conn: Connection) -> None:
    """Create the v1.0 schema — FROZEN as of M1.

    Uses explicit DDL, NOT Base.metadata.create_all(). The reason:
    create_all() retroactively creates any model added to Base later
    (e.g. M11's HistoryRecord). A v1 migration must create exactly v1's
    tables regardless of what the current model looks like.

    To change the v1 schema, DO NOT edit this — add a new migration instead.
    """
    ddl = [
        # assessments
        """
        CREATE TABLE IF NOT EXISTS assessments (
            id VARCHAR(36) NOT NULL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            profile VARCHAR(16) NOT NULL,
            status VARCHAR(32) NOT NULL,
            description TEXT,
            created_at DATETIME,
            updated_at DATETIME,
            config JSON
        )
        """,
        # environments
        """
        CREATE TABLE IF NOT EXISTS environments (
            id VARCHAR(36) NOT NULL PRIMARY KEY,
            assessment_id VARCHAR(36) NOT NULL,
            name VARCHAR(64) NOT NULL,
            base_url VARCHAR(2048) NOT NULL,
            kind VARCHAR(16),
            config JSON,
            CONSTRAINT uq_env_name UNIQUE (assessment_id, name),
            FOREIGN KEY(assessment_id) REFERENCES assessments(id) ON DELETE CASCADE
        )
        """,
        "CREATE INDEX IF NOT EXISTS ix_environments_assessment_id ON environments (assessment_id)",
        # operations
        """
        CREATE TABLE IF NOT EXISTS operations (
            id VARCHAR(36) NOT NULL PRIMARY KEY,
            assessment_id VARCHAR(36) NOT NULL,
            method VARCHAR(10) NOT NULL,
            normalized_path VARCHAR(2048) NOT NULL,
            original_url_template TEXT,
            host VARCHAR(255),
            environment VARCHAR(64),
            auth_requirements JSON,
            parameters JSON,
            request_body JSON,
            response_schema JSON,
            object_references JSON,
            sensitive_properties JSON,
            status VARCHAR(32),
            metadata JSON,
            FOREIGN KEY(assessment_id) REFERENCES assessments(id) ON DELETE CASCADE
        )
        """,
        "CREATE INDEX IF NOT EXISTS ix_operations_assessment_id ON operations (assessment_id)",
        # source_records
        """
        CREATE TABLE IF NOT EXISTS source_records (
            id VARCHAR(36) NOT NULL PRIMARY KEY,
            assessment_id VARCHAR(36) NOT NULL,
            source_file VARCHAR(1024) NOT NULL,
            source_type VARCHAR(32) NOT NULL,
            source_item_id VARCHAR(512) NOT NULL,
            disposition VARCHAR(32) NOT NULL,
            operation_id VARCHAR(36),
            reason TEXT,
            raw_reference TEXT,
            CONSTRAINT uq_source_item UNIQUE (assessment_id, source_file, source_item_id),
            CONSTRAINT ck_source_disposition CHECK (disposition IN ('normalized','duplicate','excluded','unsupported','invalid')),
            FOREIGN KEY(assessment_id) REFERENCES assessments(id) ON DELETE CASCADE,
            FOREIGN KEY(operation_id) REFERENCES operations(id) ON DELETE SET NULL
        )
        """,
        "CREATE INDEX IF NOT EXISTS ix_source_records_assessment_id ON source_records (assessment_id)",
        # auth_profiles
        """
        CREATE TABLE IF NOT EXISTS auth_profiles (
            id VARCHAR(36) NOT NULL PRIMARY KEY,
            assessment_id VARCHAR(36) NOT NULL,
            profile_ref VARCHAR(64) NOT NULL,
            auth_type VARCHAR(32) NOT NULL,
            business_role VARCHAR(64),
            environment_id VARCHAR(36),
            secret_ref VARCHAR(512),
            config JSON,
            CONSTRAINT uq_auth_profile_ref UNIQUE (assessment_id, profile_ref),
            FOREIGN KEY(assessment_id) REFERENCES assessments(id) ON DELETE CASCADE,
            FOREIGN KEY(environment_id) REFERENCES environments(id) ON DELETE SET NULL
        )
        """,
        "CREATE INDEX IF NOT EXISTS ix_auth_profiles_assessment_id ON auth_profiles (assessment_id)",
        # roles
        """
        CREATE TABLE IF NOT EXISTS roles (
            id VARCHAR(36) NOT NULL PRIMARY KEY,
            assessment_id VARCHAR(36) NOT NULL,
            name VARCHAR(64) NOT NULL,
            description TEXT,
            CONSTRAINT uq_role_name UNIQUE (assessment_id, name),
            FOREIGN KEY(assessment_id) REFERENCES assessments(id) ON DELETE CASCADE
        )
        """,
        "CREATE INDEX IF NOT EXISTS ix_roles_assessment_id ON roles (assessment_id)",
        # role_permissions
        """
        CREATE TABLE IF NOT EXISTS role_permissions (
            id VARCHAR(36) NOT NULL PRIMARY KEY,
            role_id VARCHAR(36) NOT NULL,
            operation_id VARCHAR(36) NOT NULL,
            expected_access VARCHAR(16),
            CONSTRAINT uq_role_operation UNIQUE (role_id, operation_id),
            FOREIGN KEY(role_id) REFERENCES roles(id) ON DELETE CASCADE,
            FOREIGN KEY(operation_id) REFERENCES operations(id) ON DELETE CASCADE
        )
        """,
        "CREATE INDEX IF NOT EXISTS ix_role_permissions_role_id ON role_permissions (role_id)",
        "CREATE INDEX IF NOT EXISTS ix_role_permissions_operation_id ON role_permissions (operation_id)",
        # test_executions (v1 — NO run_id column)
        """
        CREATE TABLE IF NOT EXISTS test_executions (
            id VARCHAR(36) NOT NULL PRIMARY KEY,
            assessment_id VARCHAR(36) NOT NULL,
            operation_id VARCHAR(36) NOT NULL,
            environment_id VARCHAR(36),
            test_id VARCHAR(64) NOT NULL,
            test_version VARCHAR(32) NOT NULL,
            status VARCHAR(16) NOT NULL,
            auth_profile_ref VARCHAR(64),
            business_role VARCHAR(64),
            started_at DATETIME,
            finished_at DATETIME,
            result JSON,
            FOREIGN KEY(assessment_id) REFERENCES assessments(id) ON DELETE CASCADE,
            FOREIGN KEY(operation_id) REFERENCES operations(id) ON DELETE CASCADE,
            FOREIGN KEY(environment_id) REFERENCES environments(id) ON DELETE SET NULL
        )
        """,
        "CREATE INDEX IF NOT EXISTS ix_test_executions_assessment_id ON test_executions (assessment_id)",
        "CREATE INDEX IF NOT EXISTS ix_test_executions_operation_id ON test_executions (operation_id)",
        # findings
        """
        CREATE TABLE IF NOT EXISTS findings (
            id VARCHAR(36) NOT NULL PRIMARY KEY,
            assessment_id VARCHAR(36) NOT NULL,
            execution_id VARCHAR(36),
            title VARCHAR(512) NOT NULL,
            severity VARCHAR(16),
            owasp_category VARCHAR(32),
            lifecycle VARCHAR(32),
            status VARCHAR(32),
            description TEXT,
            impact TEXT,
            remediation TEXT,
            evidence_ids JSON,
            disposition_reason TEXT,
            created_at DATETIME,
            FOREIGN KEY(assessment_id) REFERENCES assessments(id) ON DELETE CASCADE,
            FOREIGN KEY(execution_id) REFERENCES test_executions(id) ON DELETE SET NULL
        )
        """,
        "CREATE INDEX IF NOT EXISTS ix_findings_assessment_id ON findings (assessment_id)",
        # evidence
        """
        CREATE TABLE IF NOT EXISTS evidence (
            id VARCHAR(36) NOT NULL PRIMARY KEY,
            execution_id VARCHAR(36),
            path VARCHAR(1024) NOT NULL,
            sha256 VARCHAR(64) NOT NULL,
            content_type VARCHAR(64),
            size INTEGER,
            created_at DATETIME,
            FOREIGN KEY(execution_id) REFERENCES test_executions(id) ON DELETE SET NULL
        )
        """,
    ]
    for stmt in ddl:
        conn.execute(text(stmt.strip()))


# Silence the "Base imported but unused" — Base is still imported for tests
_ = Base


# (version, name, upgrade_fn). Order matters. Append only.
def _migrate_v2_history_and_runs(conn: Connection) -> None:
    """v2: add HistoryRecord table + run_id column on test_executions."""
    # Create the new history_records table
    conn.execute(text(
        "CREATE TABLE IF NOT EXISTS history_records ("
        "id TEXT PRIMARY KEY, "
        "assessment_id TEXT NOT NULL, "
        "run_label TEXT, "
        "started_at TEXT NOT NULL, "
        "finished_at TEXT, "
        "status TEXT NOT NULL DEFAULT 'in_progress', "
        "execution_count INTEGER NOT NULL DEFAULT 0, "
        "finding_count INTEGER NOT NULL DEFAULT 0, "
        "summary_json TEXT NOT NULL DEFAULT '{}', "
        "FOREIGN KEY(assessment_id) REFERENCES assessments(id) ON DELETE CASCADE"
        ")"
    ))
    conn.execute(text(
        "CREATE INDEX IF NOT EXISTS ix_history_records_assessment_id "
        "ON history_records(assessment_id)"
    ))
    # Add run_id to test_executions if missing (ALTER TABLE is idempotent
    # when we check the column list first)
    cols = {row[1] for row in conn.execute(text("PRAGMA table_info(test_executions)"))}
    if "run_id" not in cols:
        conn.execute(text("ALTER TABLE test_executions ADD COLUMN run_id TEXT"))
        conn.execute(text(
            "CREATE INDEX IF NOT EXISTS ix_test_executions_run_id "
            "ON test_executions(run_id)"
        ))


MIGRATIONS: list[tuple[int, str, Callable[[Connection], None]]] = [
    (1, "initial_schema", _migrate_v1_schema),
    (2, "history_and_runs", _migrate_v2_history_and_runs),
]


def _ensure_migrations_table(conn: Connection) -> None:
    conn.execute(text(
        "CREATE TABLE IF NOT EXISTS schema_migrations ("
        "version INTEGER PRIMARY KEY, "
        "name TEXT NOT NULL, "
        "applied_at TEXT NOT NULL DEFAULT (datetime('now'))"
        ")"
    ))


def _applied_versions(conn: Connection) -> set[int]:
    return {
        int(row[0])
        for row in conn.execute(text("SELECT version FROM schema_migrations"))
    }


def init_database(engine: Engine) -> int:
    """Apply all pending migrations. Returns the final schema version.

    Raises MigrationError if the DB's schema is *newer* than the code
    supports (downgrade is never automatic — the user must roll back the
    code or restore a backup).
    """
    with engine.begin() as conn:
        _ensure_migrations_table(conn)
        applied = _applied_versions(conn)
        highest_applied = max(applied) if applied else 0

        if highest_applied > CURRENT_SCHEMA_VERSION:
            raise MigrationError(
                f"database schema v{highest_applied} is newer than "
                f"code schema v{CURRENT_SCHEMA_VERSION}",
                hint="Upgrade maxapi, or restore a compatible database backup.",
            )

        for version, name, fn in MIGRATIONS:
            if version in applied:
                continue
            fn(conn)
            conn.execute(
                text("INSERT INTO schema_migrations (version, name) VALUES (:v, :n)"),
                {"v": version, "n": name},
            )

    return CURRENT_SCHEMA_VERSION

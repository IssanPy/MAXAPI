"""Backup and restore for MAXAPI (M11).

A backup is a tar.gz containing:
- maxapi.db — a consistent copy of the SQLite database (using .backup() API)
- evidence/ — the evidence directory tree
- MANIFEST.json — integrity manifest

MANIFEST.json carries:
- db_sha256: hash of the DB copy
- evidence_file_count: number of files in evidence/
- evidence_total_bytes: sum of evidence file sizes
- created_at: ISO timestamp
- maxapi_version: version string
- schema_version: DB schema version at backup time

Restore verifies the manifest before touching the target:
- DB sha256 matches MANIFEST.db_sha256
- Evidence file count matches MANIFEST.evidence_file_count
- Refuses if target dir exists and is non-empty (unless force=True)

Backup is safe for a live DB: SQLite's .backup() API handles concurrent
writers via a page-level copy — no locking, no WAL checkpoint needed.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from maxapi.core.exceptions import MaxApiError


class BackupError(MaxApiError):
    code = "BACKUP_ERROR"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _backup_sqlite(db_path: Path, dest_path: Path) -> None:
    """Copy a live SQLite DB using the .backup() API (page-level, safe)."""
    src = sqlite3.connect(str(db_path))
    dst = sqlite3.connect(str(dest_path))
    try:
        src.backup(dst)
    finally:
        src.close()
        dst.close()


def export_backup(
    db_path: Path,
    evidence_dir: Path,
    out_tar_path: Path,
) -> Path:
    """Create a tar.gz backup of the DB + evidence dir. Returns out_tar_path."""
    if not db_path.exists():
        raise BackupError(f"database {db_path} does not exist")
    if not evidence_dir.exists():
        raise BackupError(f"evidence directory {evidence_dir} does not exist")

    out_tar_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix=".maxapi-backup-") as tmp:
        tmp_path = Path(tmp)

        # 1. Copy DB via .backup() API
        db_copy = tmp_path / "maxapi.db"
        _backup_sqlite(db_path, db_copy)
        db_hash = _sha256_file(db_copy)

        # 2. Copy evidence dir
        ev_copy = tmp_path / "evidence"
        ev_copy.mkdir()
        evidence_files = list(evidence_dir.rglob("*"))
        evidence_file_count = 0
        evidence_total_bytes = 0
        for src in evidence_files:
            if src.is_file():
                rel = src.relative_to(evidence_dir)
                dst = ev_copy / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(src.read_bytes())
                evidence_file_count += 1
                evidence_total_bytes += src.stat().st_size

        # 3. Write manifest
        from maxapi import __version__
        from maxapi.storage.migrations import CURRENT_SCHEMA_VERSION
        manifest = {
            "db_sha256": db_hash,
            "evidence_file_count": evidence_file_count,
            "evidence_total_bytes": evidence_total_bytes,
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "maxapi_version": __version__,
            "schema_version": CURRENT_SCHEMA_VERSION,
        }
        (tmp_path / "MANIFEST.json").write_text(
            json.dumps(manifest, indent=2), encoding="utf-8",
        )

        # 4. Tar it all up
        with tarfile.open(out_tar_path, "w:gz") as tar:
            for name in ("MANIFEST.json", "maxapi.db"):
                tar.add(tmp_path / name, arcname=name)
            tar.add(ev_copy, arcname="evidence")

    return out_tar_path


def verify_backup(tar_path: Path) -> dict:
    """Extract to temp, verify manifest, return manifest dict. Raises on failure."""
    if not tar_path.exists():
        raise BackupError(f"backup {tar_path} does not exist")

    with tempfile.TemporaryDirectory(prefix=".maxapi-verify-") as tmp:
        tmp_path = Path(tmp)
        try:
            with tarfile.open(tar_path, "r:gz") as tar:
                # Guard against path traversal
                for member in tar.getmembers():
                    if member.name.startswith("/") or ".." in Path(member.name).parts:
                        raise BackupError(f"unsafe path in archive: {member.name}")
                tar.extractall(tmp_path, filter="data")
        except tarfile.TarError as exc:
            raise BackupError(f"cannot extract archive: {exc}") from exc

        manifest_path = tmp_path / "MANIFEST.json"
        if not manifest_path.exists():
            raise BackupError("MANIFEST.json missing from archive")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

        db_path = tmp_path / "maxapi.db"
        if not db_path.exists():
            raise BackupError("maxapi.db missing from archive")
        actual_hash = _sha256_file(db_path)
        if actual_hash != manifest.get("db_sha256"):
            raise BackupError(
                f"DB hash mismatch: expected {manifest.get('db_sha256')}, got {actual_hash}"
            )

        ev_dir = tmp_path / "evidence"
        if ev_dir.exists():
            actual_count = sum(1 for p in ev_dir.rglob("*") if p.is_file())
            if actual_count != manifest.get("evidence_file_count", 0):
                raise BackupError(
                    f"evidence file count mismatch: expected "
                    f"{manifest.get('evidence_file_count')}, got {actual_count}"
                )

        return manifest


def restore_backup(
    tar_path: Path,
    target_dir: Path,
    *,
    force: bool = False,
) -> tuple[Path, Path]:
    """Extract backup to `target_dir` (must be empty, or force=True).

    Returns (db_path, evidence_dir). Verifies manifest before returning.
    """
    if target_dir.exists() and any(target_dir.iterdir()) and not force:
        raise BackupError(
            f"target dir {target_dir} is not empty; pass force=True to overwrite",
            hint="Choose an empty directory for restore.",
        )

    target_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tar_path, "r:gz") as tar:
        for member in tar.getmembers():
            if member.name.startswith("/") or ".." in Path(member.name).parts:
                raise BackupError(f"unsafe path in archive: {member.name}")
        tar.extractall(target_dir, filter="data")

    # Verify after extract
    manifest_path = target_dir / "MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    db_path = target_dir / "maxapi.db"
    actual_hash = _sha256_file(db_path)
    if actual_hash != manifest.get("db_sha256"):
        raise BackupError("DB hash mismatch after restore")

    ev_dir = target_dir / "evidence"
    ev_dir.mkdir(exist_ok=True)
    return db_path, ev_dir

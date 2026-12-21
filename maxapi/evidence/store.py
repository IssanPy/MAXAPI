"""Evidence store for MAXAPI.

Content-addressed, integrity-checked, redaction-respecting evidence files.

Layout:
  <evidence_dir>/<assessment_id>/<exchange_id>.json
  <evidence_dir>/<assessment_id>/<exchange_id>.sha256

`exchange_id` = sha256 of the canonical JSON of the exchange's
(request + response). Two identical exchanges produce the same file — no
duplicates on disk.

Contract:
- The exchange passed in MUST already have redacted headers (http_client.py
  does this at capture time — the store does NOT trust raw input)
- `save()` writes atomically (tmp file + rename)
- `verify()` recomputes the hash and raises `EvidenceIntegrityError` on
  mismatch — tamper detection
- Disk-full / permission errors raise `EvidenceStorageError`
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import tempfile
from dataclasses import asdict
from pathlib import Path

from maxapi.core.config import AppConfig
from maxapi.core.exceptions import MaxApiError

_LOG = logging.getLogger("maxapi.evidence.store")


class EvidenceIntegrityError(MaxApiError):
    code = "EVIDENCE_INTEGRITY_ERROR"


class EvidenceStorageError(MaxApiError):
    code = "EVIDENCE_STORAGE_ERROR"


def _canonical_exchange_json(exchange_dict: dict) -> str:
    """Deterministic JSON for hashing — sorted keys, no whitespace noise."""
    return json.dumps(exchange_dict, sort_keys=True, separators=(",", ":"))


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class EvidenceStore:
    def __init__(self, evidence_root: Path | None = None) -> None:
        if evidence_root is None:
            evidence_root = AppConfig.from_env().evidence_dir
        self._root = evidence_root
        self._root.mkdir(parents=True, exist_ok=True)

    def _assessment_dir(self, assessment_id: str) -> Path:
        """Return the per-assessment evidence directory, validating containment.

        Guards against:
        - Path traversal: assessment_id containing ".." segments
        - Absolute paths: assessment_id like "/etc/evil" would discard the root
        - Symlink escape: resolved path must be inside self._root

        Raises EvidenceStorageError on any violation.
        """
        if not isinstance(assessment_id, str) or not assessment_id:
            raise EvidenceStorageError("assessment_id must be a non-empty string")

        # Reject absolute paths explicitly (Path / "/x" discards the left side)
        if assessment_id.startswith("/") or assessment_id.startswith("\\"):
            raise EvidenceStorageError(
                f"assessment_id {assessment_id!r} must not be an absolute path"
            )

        # Reject path separators and traversal segments
        if ".." in assessment_id or "/" in assessment_id or "\\" in assessment_id:
            raise EvidenceStorageError(
                f"assessment_id {assessment_id!r} contains forbidden path characters"
            )

        d = self._root / assessment_id

        # Resolve and verify containment (also catches symlink escape)
        try:
            root_resolved = self._root.resolve()
            target_resolved = d.resolve()
        except OSError as exc:
            raise EvidenceStorageError(f"cannot resolve evidence path: {exc}") from exc

        if target_resolved != root_resolved and root_resolved not in target_resolved.parents:
            raise EvidenceStorageError(
                f"assessment_id {assessment_id!r} escapes evidence root"
            )

        d.mkdir(parents=True, exist_ok=True)
        return d

    def save(self, assessment_id: str, exchange_dict: dict) -> tuple[str, Path]:
        """Persist one CapturedExchange (as dict) content-addressed.

        Returns (evidence_id, path). If the same exchange already exists
        (same content hash), returns the existing path without rewriting.
        """
        canonical = _canonical_exchange_json(exchange_dict)
        evidence_id = _sha256(canonical)
        d = self._assessment_dir(assessment_id)
        ev_path = d / f"{evidence_id}.json"
        hash_path = d / f"{evidence_id}.sha256"

        if ev_path.exists() and hash_path.exists():
            # Verify existing integrity
            self.verify(ev_path)
            return evidence_id, ev_path

        # Write atomically: tmp -> rename
        try:
            fd, tmp = tempfile.mkstemp(prefix=".ev-", suffix=".json", dir=str(d))
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(exchange_dict, f, indent=2, sort_keys=True)
            os.replace(tmp, ev_path)
        except OSError as exc:
            raise EvidenceStorageError(
                f"cannot write evidence file {ev_path}: {exc}",
                hint="Check disk space and permissions on the evidence directory.",
            ) from exc

        try:
            hash_path.write_text(f"{evidence_id}  {ev_path.name}\n", encoding="utf-8")
        except OSError as exc:
            raise EvidenceStorageError(
                f"cannot write evidence hash {hash_path}: {exc}"
            ) from exc

        return evidence_id, ev_path

    def verify(self, ev_path: Path) -> str:
        """Recompute the hash of `ev_path` and verify against the stored sha256.

        Raises EvidenceIntegrityError on mismatch.
        Returns the verified evidence_id on success.
        """
        hash_path = ev_path.with_suffix(".sha256")
        if not hash_path.exists():
            raise EvidenceIntegrityError(f"no hash file for {ev_path}")

        expected_id = hash_path.read_text(encoding="utf-8").split()[0]
        try:
            content = json.loads(ev_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise EvidenceIntegrityError(f"evidence file is corrupt JSON: {exc}")

        actual_id = _sha256(_canonical_exchange_json(content))
        if actual_id != expected_id:
            raise EvidenceIntegrityError(
                f"evidence integrity mismatch: expected {expected_id}, got {actual_id}"
            )
        return actual_id

    def list_for_assessment(self, assessment_id: str) -> list[Path]:
        d = self._root / assessment_id
        if not d.exists():
            return []
        return sorted(d.glob("*.json"))

    # ── Phase 11 — read-back + verify-all ────────────────────────

    def load(self, assessment_id: str, evidence_id: str) -> dict:
        """Load and integrity-verify one evidence record by id."""
        d = self._assessment_dir(assessment_id)
        ev_path = d / f"{evidence_id}.json"
        if not ev_path.exists():
            raise EvidenceStorageError(
                f"evidence {evidence_id!r} not found for assessment {assessment_id!r}"
            )
        self.verify(ev_path)
        try:
            return json.loads(ev_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise EvidenceIntegrityError(f"evidence file is corrupt JSON: {exc}")

    def verify_all_for_assessment(self, assessment_id: str) -> dict:
        """Verify every evidence record for an assessment.

        Returns {"checked": int, "ok": int, "corrupt": list[str]}.
        """
        d = self._root / assessment_id
        checked = 0
        ok = 0
        corrupt: list[str] = []
        if not d.exists():
            return {"checked": 0, "ok": 0, "corrupt": []}
        for ev_path in sorted(d.glob("*.json")):
            checked += 1
            try:
                self.verify(ev_path)
                ok += 1
            except EvidenceIntegrityError:
                corrupt.append(ev_path.stem)
        return {"checked": checked, "ok": ok, "corrupt": corrupt}

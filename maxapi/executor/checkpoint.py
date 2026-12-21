"""Checkpoint persistence for MAXAPI execution resumability.

A checkpoint is a JSON file (atomic write: tmp -> rename) recording:
- assessment_id, plan fingerprint, started_at
- completed: set of (operation_id, test_id) tuples already executed
- failed: set of (operation_id, test_id) tuples that errored
- evidence_ids: dict[(op_id, test_id)] -> list of evidence_id

The executor calls `record_completed()` after each test. If the process is
killed mid-run, the next run reads the checkpoint and skips completed tests.

Atomic write:
- Serialize JSON to a temp file in the same directory
- os.replace() to the target — atomic on POSIX

Corruption tolerance:
- If the checkpoint file is corrupt JSON, the loader returns a fresh empty
  checkpoint with a warning. The executor then re-runs everything — no silent
  incorrect resume.
"""
from __future__ import annotations

import json
import logging
import os
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

_LOG = logging.getLogger("maxapi.executor.checkpoint")


@dataclass
class Checkpoint:
    assessment_id: str
    plan_fingerprint: str
    completed: set[tuple[str, str]] = field(default_factory=set)
    failed: set[tuple[str, str]] = field(default_factory=set)
    evidence_ids: dict[str, list[str]] = field(default_factory=dict)  # "op|test" -> [ev_id]
    started_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    )
    updated_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    )

    def _key(self, op_id: str, test_id: str) -> str:
        return f"{op_id}|{test_id}"

    def is_completed(self, op_id: str, test_id: str) -> bool:
        return (op_id, test_id) in self.completed

    def record_completed(self, op_id: str, test_id: str,
                         evidence_ids: list[str] | None = None) -> None:
        self.completed.add((op_id, test_id))
        self.updated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if evidence_ids:
            k = self._key(op_id, test_id)
            self.evidence_ids.setdefault(k, []).extend(evidence_ids)

    def record_failed(self, op_id: str, test_id: str) -> None:
        self.failed.add((op_id, test_id))
        self.updated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    def to_dict(self) -> dict:
        return {
            "assessment_id": self.assessment_id,
            "plan_fingerprint": self.plan_fingerprint,
            "completed": [list(p) for p in self.completed],
            "failed": [list(p) for p in self.failed],
            "evidence_ids": self.evidence_ids,
            "started_at": self.started_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Checkpoint":
        cp = cls(
            assessment_id=d["assessment_id"],
            plan_fingerprint=d["plan_fingerprint"],
            started_at=d.get("started_at", ""),
            updated_at=d.get("updated_at", ""),
        )
        cp.completed = {tuple(p) for p in d.get("completed", [])}
        cp.failed = {tuple(p) for p in d.get("failed", [])}
        cp.evidence_ids = dict(d.get("evidence_ids", {}))
        return cp

    def save_atomic(self, path: Path) -> None:
        """Atomic JSON write: tmp file in same dir -> os.replace."""
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=".cp-", suffix=".json", dir=str(path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(self.to_dict(), f, indent=2)
            os.replace(tmp_name, path)
        except Exception:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise

    @classmethod
    def load_or_fresh(cls, path: Path, assessment_id: str,
                      plan_fingerprint: str) -> "Checkpoint":
        """Load checkpoint from disk. Fresh if missing/corrupt/fingerprint mismatch."""
        if not path.exists():
            return cls(assessment_id=assessment_id, plan_fingerprint=plan_fingerprint)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            cp = cls.from_dict(data)
            if cp.plan_fingerprint != plan_fingerprint:
                _LOG.warning(
                    "checkpoint fingerprint mismatch — starting fresh "
                    "(stored=%s, current=%s)", cp.plan_fingerprint, plan_fingerprint
                )
                return cls(assessment_id=assessment_id, plan_fingerprint=plan_fingerprint)
            return cp
        except Exception as exc:  # noqa: BLE001
            _LOG.warning("corrupt checkpoint at %s: %s — starting fresh", path, exc)
            return cls(assessment_id=assessment_id, plan_fingerprint=plan_fingerprint)

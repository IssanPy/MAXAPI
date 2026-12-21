"""Test-case library loader.

Reads every `.yaml` file under `<library_dir>/**/` and validates it against
TestCaseDefinition. Invalid YAML or schema violations are logged and
skipped — never crashes.

Library dir resolution: AppConfig.library_dir (from core.config). Tests
can override by passing an explicit `library_dir` argument.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Iterable

import yaml
from pydantic import ValidationError

from maxapi.core.config import AppConfig
from maxapi.test_library.schemas import TestCaseDefinition

_LOG = logging.getLogger("maxapi.test_library.loader")


class LoadedTestCase:
    """A test case + the file it came from (for audit)."""

    def __init__(self, definition: TestCaseDefinition, source_file: Path):
        self.definition = definition
        self.source_file = source_file

    @property
    def test_id(self) -> str:
        return self.definition.test_id

    @property
    def version(self) -> str:
        return self.definition.version

    @property
    def owasp_category(self) -> str:
        return self.definition.owasp_category


def load_library(library_dir: Path | None = None) -> list[LoadedTestCase]:
    """Load all valid test case YAML files from `library_dir`.

    Returns a list. Malformed files are skipped with a warning.
    Raises nothing — caller gets whatever could be loaded.
    """
    if library_dir is None:
        library_dir = AppConfig.from_env().library_dir

    if not library_dir.exists():
        _LOG.warning("library_dir %s does not exist", library_dir)
        return []

    loaded: list[LoadedTestCase] = []
    seen_ids: set[str] = set()

    for path in sorted(library_dir.rglob("*.yaml")) + sorted(library_dir.rglob("*.yml")):
        try:
            raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            _LOG.warning("skipping %s: yaml parse error: %s", path.name, exc)
            continue
        if not isinstance(raw, dict):
            _LOG.warning("skipping %s: top-level YAML is not a mapping", path.name)
            continue
        try:
            defn = TestCaseDefinition(**raw)
        except ValidationError as exc:
            _LOG.warning("skipping %s: schema validation failed: %s", path.name, exc)
            continue
        if defn.test_id in seen_ids:
            _LOG.warning(
                "skipping %s: duplicate test_id %s (already loaded)", path.name, defn.test_id
            )
            continue
        seen_ids.add(defn.test_id)
        loaded.append(LoadedTestCase(defn, path))

    return loaded

"""Final release smoke tests (M14)."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

from maxapi.test_library.registry import build_registry


REPO_ROOT = Path(__file__).parent.parent
LIBRARY_DIR = REPO_ROOT / "library" / "test_cases"


def test_all_module_packages_importable():
    packages = [
        "maxapi", "maxapi.core", "maxapi.cli", "maxapi.parsers",
        "maxapi.inventory", "maxapi.auth", "maxapi.intelligence",
        "maxapi.test_library", "maxapi.executor", "maxapi.verification",
        "maxapi.coverage", "maxapi.environments", "maxapi.evidence",
        "maxapi.reporting", "maxapi.storage", "maxapi.ui",
    ]
    for pkg in packages:
        try:
            __import__(pkg)
        except Exception as exc:
            pytest.fail(f"cannot import {pkg}: {type(exc).__name__}: {exc}")


def test_cli_version_health_migrate(tmp_path):
    env = os.environ.copy()
    env["MAXAPI_HOME"] = str(tmp_path / "maxapi_home")
    (tmp_path / "maxapi_home").mkdir()

    for cmd, check in [
        ("version", "maxapi"),
        ("health", ""),
        ("migrate", "schema version"),
    ]:
        r = subprocess.run(
            [sys.executable, "-m", "maxapi", cmd],
            capture_output=True, text=True, env=env, timeout=30,
        )
        assert r.returncode == 0, f"{cmd} failed: {r.stdout + r.stderr}"
        if check:
            assert check in r.stdout.lower(), f"{cmd}: expected {check!r} in output"


def test_all_four_implemented_owasp_categories_present():
    """Phase 3: all 10 OWASP categories now have at least one test case."""
    reg = build_registry(LIBRARY_DIR)
    all_ten = {
        "API1:2023", "API2:2023", "API3:2023", "API4:2023",
        "API5:2023", "API6:2023", "API7:2023", "API8:2023",
        "API9:2023", "API10:2023",
    }
    found = {c.owasp_category for c in reg.list_all()}
    for cat in all_ten:
        assert cat in found, f"category {cat} has no test case"


def test_pyproject_toml_valid():
    import tomllib
    pyproject = REPO_ROOT / "pyproject.toml"
    assert pyproject.exists()
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    proj = data["project"]
    assert proj["name"] == "maxapi"
    assert proj["version"]
    assert proj["requires-python"].startswith(">=")
    joined = " ".join(proj["dependencies"])
    for required in ("typer", "rich", "pydantic", "sqlalchemy",
                     "httpx", "pyyaml", "jinja2", "weasyprint", "pydyf"):
        assert required in joined, f"{required} missing from pyproject.toml"
    assert "maxapi" in proj["scripts"]


def test_release_docs_exist():
    docs = ["README.md", "CHANGELOG.md", "SECURITY.md",
            "THIRD_PARTY_NOTICES.md", "LICENSE"]
    for name in docs:
        p = REPO_ROOT / name
        assert p.exists(), f"{name} missing"
        assert p.stat().st_size > 100, f"{name} is too small"

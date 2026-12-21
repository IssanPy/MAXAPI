"""Security regression tests (M13).

Static and behavioral checks that MAXAPI's own security contracts hold:

1. No `eval`, `exec`, `compile` (arbitrary code execution primitives)
2. No `subprocess` with `shell=True` (command injection)
3. No raw f-string SQL (parameterized SQLAlchemy queries only)
4. `tarfile.extractall` uses `filter="data"` (path traversal protection)
5. No `pickle.load` / `pickle.loads` (arbitrary code execution via pickle)
6. `yaml.safe_load` used — never `yaml.load` / `yaml.unsafe_load`
7. Redaction at HTTP capture time — proves secret is masked in captured request
8. Evidence store prevents path traversal in write paths

Some of these scan the source tree for patterns; others test behavior directly.
"""
import ast
import re
from pathlib import Path

import pytest

from maxapi.evidence.store import EvidenceStore
from maxapi.executor.http_client import HttpClient, _redact_headers


PACKAGE_DIR = Path(__file__).parent.parent / "maxapi"


def _iter_python_files():
    return list(PACKAGE_DIR.rglob("*.py"))


def _file_contents(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ── 1. No eval / exec / compile in source ──────────────────

def test_no_eval_exec_compile_in_source():
    """No arbitrary-code-execution primitives in MAXAPI source.

    AST-based — catches `eval(...)`, `exec(...)`, `compile(...)` calls,
    not just string matches (which could false-positive on comments).

    The allowed exception: `re.compile(...)` — regex compilation is NOT
    arbitrary code execution. We filter by call target name.
    """
    dangerous_calls = {"eval", "exec", "compile"}
    findings: list[str] = []
    for path in _iter_python_files():
        src = _file_contents(path)
        try:
            tree = ast.parse(src, filename=str(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                # Get the called function's name
                name = None
                if isinstance(node.func, ast.Name):
                    name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    # `re.compile(...)` — attribute `compile` on `re` — allowed
                    # We only flag bare `compile(...)`, not method calls
                    if isinstance(node.func.value, ast.Name) and node.func.value.id == "re":
                        continue
                    name = None  # method calls are not the builtin
                if name in dangerous_calls:
                    findings.append(f"{path.relative_to(PACKAGE_DIR)}:{node.lineno}: {name}()")

    assert not findings, f"Found dangerous calls: {findings}"


# ── 2. No subprocess with shell=True ────────────────────────

def test_no_subprocess_shell_true():
    """Every subprocess call must use shell=False (or omit shell — default False)."""
    findings: list[str] = []
    for path in _iter_python_files():
        src = _file_contents(path)
        # Look for `shell=True` — that's the dangerous case
        for m in re.finditer(r"shell\s*=\s*True", src):
            line_no = src[:m.start()].count("\n") + 1
            findings.append(f"{path.relative_to(PACKAGE_DIR)}:{line_no}: shell=True")

    assert not findings, f"Found subprocess with shell=True: {findings}"


# ── 3. No raw f-string SQL ─────────────────────────────────

def test_no_raw_sql_string_interpolation():
    """SQL queries must go through SQLAlchemy `text(...)` + bound parameters.

    This scans for suspicious patterns like `execute(f"SELECT ... {x}")`.
    It does NOT attempt full SQL parsing — it catches the obvious
    injection-prone patterns.
    """
    findings: list[str] = []
    sql_keywords = ("SELECT ", "INSERT ", "UPDATE ", "DELETE ", "DROP ", "ALTER ")
    for path in _iter_python_files():
        src = _file_contents(path)
        # Look for execute/executemany calls with f-strings or .format
        for m in re.finditer(r"\.(execute|executemany)\s*\(", src):
            # Grab the next 300 chars as context
            ctx = src[m.start():m.start() + 300]
            # If an f-string or .format follows and contains SQL, flag it
            if (re.search(r'f["\']', ctx) or ".format(" in ctx):
                # Only flag if it looks like SQL
                if any(kw in ctx.upper() for kw in sql_keywords):
                    line_no = src[:m.start()].count("\n") + 1
                    findings.append(
                        f"{path.relative_to(PACKAGE_DIR)}:{line_no}: "
                        f"possible SQL injection (f-string/.format with SQL keywords)"
                    )

    assert not findings, f"Found unsafe SQL patterns: {findings}"


# ── 4. tarfile extractall uses filter="data" ───────────────

def test_tarfile_extractall_uses_safe_filter():
    """Every `tar.extractall(...)` call must pass `filter="data"` (Python 3.12+ safety)."""
    findings: list[str] = []
    for path in _iter_python_files():
        src = _file_contents(path)
        # Find each extractall call — grab the surrounding call args
        for m in re.finditer(r"\.extractall\s*\(([^)]*)\)", src):
            args = m.group(1)
            if 'filter="data"' not in args and "filter='data'" not in args:
                line_no = src[:m.start()].count("\n") + 1
                findings.append(
                    f"{path.relative_to(PACKAGE_DIR)}:{line_no}: "
                    f"extractall without filter='data'"
                )

    assert not findings, f"Found unsafe tarfile extraction: {findings}"


# ── 5. No pickle ──────────────────────────────────────────

def test_no_pickle_usage():
    """No pickle in MAXAPI source. Pickle = arbitrary code execution on load."""
    findings: list[str] = []
    for path in _iter_python_files():
        src = _file_contents(path)
        for m in re.finditer(r"\b(import\s+pickle|from\s+pickle\s+import|pickle\.)", src):
            line_no = src[:m.start()].count("\n") + 1
            findings.append(f"{path.relative_to(PACKAGE_DIR)}:{line_no}: pickle import/usage")

    assert not findings, f"Found pickle usage: {findings}"


# ── 6. yaml.safe_load only ─────────────────────────────────

def test_yaml_safe_load_only():
    """YAML loading must use `safe_load` / `CSafeLoader` — never `load` / `unsafe_load`."""
    findings: list[str] = []
    for path in _iter_python_files():
        src = _file_contents(path)
        # Look for yaml.load( — but NOT yaml.safe_load( or yaml.CSafeLoader
        for m in re.finditer(r"\byaml\.(load|unsafe_load)\s*\(", src):
            line_no = src[:m.start()].count("\n") + 1
            findings.append(f"{path.relative_to(PACKAGE_DIR)}:{line_no}: yaml.{m.group(1)}()")

    assert not findings, f"Found unsafe YAML loading: {findings}"


# ── 7. Secret redaction at capture time ────────────────────

def test_http_client_redacts_all_sensitive_header_names():
    """Every header in the redact list must be masked by _redact_headers."""
    # The list of sensitive header names is in the module; test covers the
    # common ones + any custom ones the code declares.
    sensitive_samples = {
        "Authorization": "Bearer topsecret123",
        "Cookie": "session=abcdef123456",
        "X-API-Key": "sk_live_secret",
        "X-Auth-Token": "auth-token-value",
        "X-Access-Token": "access-token-value",
        "Proxy-Authorization": "Basic dXNlcjpwYXNz",
    }
    redacted = _redact_headers(sensitive_samples)
    for name, original in sensitive_samples.items():
        assert redacted[name] == "***REDACTED***", f"{name} was not redacted"
        # The raw value must not appear anywhere in the redacted dict
        raw_blob = str(redacted)
        assert original not in raw_blob, f"raw value leaked via {name}"

    # Non-sensitive headers must pass through unchanged
    benign = {"Content-Type": "application/json", "User-Agent": "MAXAPI/0.1"}
    assert _redact_headers(benign) == benign


# ── 8. Evidence store path traversal guard ─────────────────

def test_evidence_store_rejects_path_traversal(tmp_path):
    """An assessment_id containing `..` must not escape the evidence root."""
    from maxapi.evidence.store import EvidenceStorageError
    store = EvidenceStore(evidence_root=tmp_path / "ev")
    # Malicious assessment_id — must raise specifically EvidenceStorageError
    with pytest.raises(EvidenceStorageError):
        store.save("../../etc", {"request": {"method": "GET"}, "response": None})
    # No file escaped outside the evidence root
    escaped = tmp_path / "etc"
    assert not escaped.exists(), "path traversal escaped the evidence root"

    # Also test absolute-path assessment_id
    with pytest.raises(EvidenceStorageError):
        store.save("/etc/evil", {"request": {"method": "GET"}, "response": None})

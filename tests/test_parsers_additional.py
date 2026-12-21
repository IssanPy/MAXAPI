"""Tests for HAR, CSV, TXT, cURL, Insomnia parsers (Phase 2D).

30 collected tests:
- 6 HAR + 5 CSV + 4 TXT + 6 cURL + 4 Insomnia = 25 non-parametrized
- 1 parametrized × 5 formats = 5 collected
"""
from pathlib import Path

import pytest

from maxapi.parsers.base import SourceType
from maxapi.parsers.csv_parser import parse_csv_inventory
from maxapi.parsers.curl import parse_curl_file
from maxapi.parsers.har import parse_har
from maxapi.parsers.insomnia import parse_insomnia
from maxapi.parsers.txt import parse_txt_inventory

FIX = Path(__file__).parent / "fixtures" / "additional"


# ── HAR (6 tests) ────────────────────────────────────────────

def test_har_parses_entries():
    r = parse_har(FIX / "sample.har")
    assert len(r.normalized) == 2
    methods = {op.method for op in r.normalized}
    assert methods == {"GET", "POST"}


def test_har_extracts_query_params():
    r = parse_har(FIX / "sample.har")
    get = next(op for op in r.normalized if op.method == "GET")
    assert get.query_params["limit"] == "10"


def test_har_extracts_headers():
    r = parse_har(FIX / "sample.har")
    post = next(op for op in r.normalized if op.method == "POST")
    assert post.headers.get("Content-Type") == "application/json"


def test_har_extracts_body():
    r = parse_har(FIX / "sample.har")
    post = next(op for op in r.normalized if op.method == "POST")
    assert post.body is not None
    assert "Bob" in post.body["raw"]


def test_har_empty_is_valid(tmp_path):
    """Empty HAR (no entries) -> valid, total=0."""
    p = tmp_path / "empty.har"
    p.write_text('{"log": {"version": "1.2", "entries": []}}', encoding="utf-8")
    r = parse_har(p)
    assert r.summary.total_source_items == 0
    assert r.summary.sums_match_total


def test_har_invalid_json():
    p = FIX / "sample.har"
    # Use the invalid_json fixture from postman dir for the JSON error path
    bad = FIX / ".." / "postman" / "invalid_json.json"
    r = parse_har(bad)
    assert len(r.invalid) == 1
    assert "invalid JSON" in r.invalid[0].reason


# ── CSV (5 tests) ────────────────────────────────────────────

def test_csv_parses_rows():
    r = parse_csv_inventory(FIX / "endpoints.csv")
    assert len(r.normalized) == 3
    methods_paths = {(op.method, op.path) for op in r.normalized}
    assert ("GET", "/users") in methods_paths
    assert ("POST", "/users") in methods_paths
    assert ("GET", "/users/{id}") in methods_paths


def test_csv_extracts_host():
    r = parse_csv_inventory(FIX / "endpoints.csv")
    assert all(op.host == "api.example.com" for op in r.normalized)


def test_csv_blank_rows_skipped(tmp_path):
    p = tmp_path / "b.csv"
    p.write_text("method,path\n\nGET,/a\n\nPOST,/b\n", encoding="utf-8")
    r = parse_csv_inventory(p)
    assert len(r.normalized) == 2


def test_csv_duplicate_row(tmp_path):
    p = tmp_path / "d.csv"
    p.write_text("method,path\nGET,/x\nGET,/x\n", encoding="utf-8")
    r = parse_csv_inventory(p)
    assert len(r.normalized) == 1
    assert len(r.duplicate) == 1


def test_csv_missing_headers_is_invalid(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("foo,bar\n1,2\n", encoding="utf-8")
    r = parse_csv_inventory(p)
    assert len(r.invalid) == 1
    assert "must contain" in r.invalid[0].reason


# ── TXT (4 tests) ────────────────────────────────────────────

def test_txt_parses_method_path_lines():
    r = parse_txt_inventory(FIX / "endpoints.txt")
    assert len(r.normalized) == 3
    methods_paths = {(op.method, op.path) for op in r.normalized}
    assert ("GET", "/health") in methods_paths
    assert ("POST", "/users") in methods_paths
    assert ("GET", "/admin/stats") in methods_paths  # defaults to GET


def test_txt_skips_comments_and_blanks(tmp_path):
    p = tmp_path / "t.txt"
    p.write_text("# comment\n\nGET /a\n# another\nPOST /b\n", encoding="utf-8")
    r = parse_txt_inventory(p)
    assert len(r.normalized) == 2


def test_txt_invalid_line():
    p = FIX / "endpoints.txt"
    # Append a garbage line
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("GET /a\nnot a valid line\n")
        fname = f.name
    try:
        r = parse_txt_inventory(Path(fname))
        assert len(r.invalid) == 1
    finally:
        Path(fname).unlink()


def test_txt_duplicate_line(tmp_path):
    p = tmp_path / "d.txt"
    p.write_text("GET /x\nGET /x\n", encoding="utf-8")
    r = parse_txt_inventory(p)
    assert len(r.normalized) == 1
    assert len(r.duplicate) == 1


# ── cURL (6 tests) ───────────────────────────────────────────

def test_curl_parses_commands():
    r = parse_curl_file(FIX / "commands.curl")
    # 3 curl commands -> 3 normalized (POST, GET, DELETE)
    assert len(r.normalized) == 3


def test_curl_post_with_data():
    r = parse_curl_file(FIX / "commands.curl")
    post = next(op for op in r.normalized if op.method == "POST")
    assert post.path == "/users"
    assert post.body is not None
    assert "Alice" in post.body["raw"]


def test_curl_get_with_query():
    r = parse_curl_file(FIX / "commands.curl")
    get = next(op for op in r.normalized if op.method == "GET")
    assert get.query_params["page"] == "1"


def test_curl_headers_extracted():
    r = parse_curl_file(FIX / "commands.curl")
    get = next(op for op in r.normalized if op.method == "GET")
    assert get.headers.get("Accept") == "application/json"


def test_curl_bearer_redacted():
    """Authorization bearer token should be redacted in headers."""
    # The DELETE command has -H "Authorization: Bearer secret-token"
    r = parse_curl_file(FIX / "commands.curl")
    delete = next(op for op in r.normalized if op.method == "DELETE")
    # Authorization header must be present but token must be masked
    auth_header = delete.headers.get("Authorization", "")
    assert "secret-token" not in auth_header
    assert "REDACTED" in auth_header or auth_header == ""


def test_curl_malformed(tmp_path):
    p = tmp_path / "bad.curl"
    p.write_text("not a curl command\n", encoding="utf-8")
    r = parse_curl_file(p)
    assert len(r.invalid) == 1


# ── Insomnia (4 tests) ───────────────────────────────────────

def test_insomnia_parses_requests():
    r = parse_insomnia(FIX / "insomnia.json")
    assert len(r.normalized) == 2
    assert r.normalized[0].source_type == SourceType.INSOMNIA


def test_insomnia_non_request_resources_skipped():
    """Workspace entries are containers — not counted as source items."""
    r = parse_insomnia(FIX / "insomnia.json")
    # Only the 2 requests normalized, workspace not counted
    assert r.summary.total_source_items == 2


def test_insomnia_invalid_format_is_unsupported(tmp_path):
    p = tmp_path / "not_insomnia.json"
    p.write_text('{"hello": "world"}', encoding="utf-8")
    r = parse_insomnia(p)
    assert len(r.unsupported) == 1
    assert "Insomnia" in r.unsupported[0].reason


def test_insomnia_empty_resources(tmp_path):
    p = tmp_path / "empty.json"
    p.write_text('{"_format": "insomnia", "resources": []}', encoding="utf-8")
    r = parse_insomnia(p)
    assert r.summary.total_source_items == 0
    assert r.summary.sums_match_total


# ── Reconciliation contract (parametrized × 5) ───────────────

_RECON_FIXTURES = [
    ("har", "sample.har"),
    ("csv", "endpoints.csv"),
    ("txt", "endpoints.txt"),
    ("curl", "commands.curl"),
    ("insomnia", "insomnia.json"),
]


@pytest.mark.parametrize("kind,filename", _RECON_FIXTURES)
def test_reconciliation_math_holds_additional_formats(kind, filename):
    """Hard contract: sum of dispositions == total, for every format."""
    p = FIX / filename
    if kind == "har":
        r = parse_har(p)
    elif kind == "csv":
        r = parse_csv_inventory(p)
    elif kind == "txt":
        r = parse_txt_inventory(p)
    elif kind == "curl":
        r = parse_curl_file(p)
    else:
        r = parse_insomnia(p)
    s = r.summary
    assert s is not None
    assert s.sums_match_total, (
        f"reconciliation broken on {filename}: "
        f"sum != total ({s.normalized + s.duplicate + s.excluded + s.unsupported + s.invalid} != {s.total_source_items})"
    )

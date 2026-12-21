"""Tests for the Postman Collection v2.1 parser (Phase 2A).

12 tests covering dispositions, reconciliation math, URL normalization, and
error paths. The reconciliation contract
    normalized + duplicate + excluded + unsupported + invalid == total
must hold for every fixture.
"""
from pathlib import Path

import pytest

from maxapi.parsers.base import Disposition, SourceType
from maxapi.parsers.postman_collection import parse_postman_collection

FIXTURES = Path(__file__).parent / "fixtures" / "postman"


def _parse(name: str):
    return parse_postman_collection(FIXTURES / name)


# ── Happy path ───────────────────────────────────────────────

def test_parse_minimal_collection():
    r = _parse("minimal.json")
    assert len(r.normalized) == 1
    op = r.normalized[0]
    assert op.method == "GET"
    assert op.path == "/users"
    assert op.host == "api.example.com"
    assert op.source_type == SourceType.POSTMAN_COLLECTION


def test_parse_nested_folders():
    r = _parse("nested.json")
    assert len(r.normalized) == 3
    paths = {op.path for op in r.normalized}
    assert "/users/{id}" in paths
    assert "/invoices" in paths
    assert "/health" in paths


# ── Dispositions ─────────────────────────────────────────────

def test_duplicate_requests_detected():
    r = _parse("mixed.json")
    assert len(r.duplicate) == 1
    dup = r.duplicate[0]
    assert "duplicate" in dup.reason.lower()


def test_disabled_request_is_excluded():
    r = _parse("mixed.json")
    assert len(r.excluded) == 1
    assert "disabled" in r.excluded[0].reason.lower()


def test_malformed_request_is_invalid():
    r = _parse("mixed.json")
    # Two invalids: "No URL" + "Bad method"
    assert len(r.invalid) == 2
    reasons = " ".join(i.reason for i in r.invalid)
    assert "no URL" in reasons
    assert "invalid method" in reasons


def test_unsupported_item_is_marked():
    r = _parse("mixed.json")
    assert len(r.unsupported) == 1
    assert "GraphQL" in r.unsupported[0].reason


def test_v1_collection_returns_unsupported():
    r = _parse("v1.json")
    assert len(r.unsupported) == 1
    assert len(r.normalized) == 0
    assert "schema is not Postman Collection v2.x" in r.unsupported[0].reason


def test_invalid_json_returns_invalid():
    r = _parse("invalid_json.json")
    assert len(r.invalid) == 1
    assert "invalid JSON" in r.invalid[0].reason


# ── Reconciliation contract (the big one) ────────────────────

@pytest.mark.parametrize("fixture", [
    "minimal.json", "nested.json", "mixed.json", "v20.json", "v1.json", "invalid_json.json",
])
def test_reconciliation_math_holds(fixture):
    """The hard contract: every source item accounted for exactly once."""
    r = _parse(fixture)
    s = r.summary
    assert s is not None
    assert s.sums_match_total, (
        f"reconciliation broken on {fixture}: "
        f"normalized={s.normalized} + duplicate={s.duplicate} + excluded={s.excluded} "
        f"+ unsupported={s.unsupported} + invalid={s.invalid} "
        f"!= total={s.total_source_items}"
    )


def test_mixed_fixture_summary_counts():
    """Sanity-check exact counts on the mixed fixture."""
    r = _parse("mixed.json")
    s = r.summary
    assert s.normalized == 1       # only A
    assert s.duplicate == 1        # A duplicate
    assert s.excluded == 1         # Disabled
    assert s.invalid == 2          # No URL, Bad method
    assert s.unsupported == 1      # GraphQL
    assert s.total_source_items == 6
    assert s.sums_match_total


# ── URL normalization details ────────────────────────────────

def test_url_normalization_path_params():
    r = _parse("nested.json")
    id_ops = [op for op in r.normalized if op.path == "/users/{id}"]
    assert len(id_ops) == 1
    op = id_ops[0]
    assert "id" in op.path_params
    # The raw_url should still carry the original ':id' for evidence
    assert op.raw_url is not None and ":id" in op.raw_url


def test_method_normalized_to_upper():
    r = _parse("v20.json")
    assert len(r.normalized) == 1
    assert r.normalized[0].method == "GET"
    # v2.0 warning should be present
    assert any("v2.0" in w for w in r.warnings)


def test_host_extracted_from_url():
    r = _parse("minimal.json")
    assert r.normalized[0].host == "api.example.com"

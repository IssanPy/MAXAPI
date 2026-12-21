"""Phase 11 — evidence read-back + verify-all."""
from __future__ import annotations

import pytest

from maxapi.evidence.store import (
    EvidenceIntegrityError,
    EvidenceStorageError,
    EvidenceStore,
)


def _ex(body="{}"):
    return {"request": {"method": "GET", "url": "http://x"},
            "response": {"status_code": 200, "body_excerpt": body}}


def test_save_then_load_roundtrip(tmp_path):
    st = EvidenceStore(evidence_root=tmp_path)
    ev_id, _ = st.save("a1", _ex('{"k": 1}'))
    loaded = st.load("a1", ev_id)
    assert loaded["response"]["body_excerpt"] == '{"k": 1}'


def test_load_missing_raises_storage_error(tmp_path):
    st = EvidenceStore(evidence_root=tmp_path)
    with pytest.raises(EvidenceStorageError, match="not found"):
        st.load("a1", "deadbeef")


def test_load_tampered_raises_integrity_error(tmp_path):
    st = EvidenceStore(evidence_root=tmp_path)
    ev_id, path = st.save("a1", _ex('{"k": 1}'))
    # tamper the stored JSON
    import json as _json
    _d = _json.loads(path.read_text(encoding="utf-8"))
    _d["response"]["status_code"] = 599
    path.write_text(_json.dumps(_d), encoding="utf-8")
    with pytest.raises(EvidenceIntegrityError):
        st.load("a1", ev_id)


def test_verify_all_clean(tmp_path):
    st = EvidenceStore(evidence_root=tmp_path)
    st.save("a1", _ex('{"a": 1}'))
    st.save("a1", _ex('{"b": 2}'))
    res = st.verify_all_for_assessment("a1")
    assert res["checked"] == 2
    assert res["ok"] == 2
    assert res["corrupt"] == []


def test_verify_all_detects_corruption(tmp_path):
    st = EvidenceStore(evidence_root=tmp_path)
    ev_id, path = st.save("a1", _ex('{"a": 1}'))
    st.save("a1", _ex('{"b": 2}'))
    import json as _json
    _d = _json.loads(path.read_text(encoding="utf-8"))
    _d["response"]["status_code"] = 599
    path.write_text(_json.dumps(_d), encoding="utf-8")
    res = st.verify_all_for_assessment("a1")
    assert res["checked"] == 2
    assert res["ok"] == 1
    assert ev_id in res["corrupt"]


def test_verify_all_empty_assessment(tmp_path):
    st = EvidenceStore(evidence_root=tmp_path)
    res = st.verify_all_for_assessment("nope")
    assert res == {"checked": 0, "ok": 0, "corrupt": []}

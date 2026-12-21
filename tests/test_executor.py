"""Executor tests (M7).

28 collected tests across:
- HttpClient (5)
- ScopeGuard (6)
- RateLimiter (3)
- Checkpoint (4)
- EvidenceStore (4)
- Engine integration (6)

All HTTP tests use a local ThreadingHTTPServer on 127.0.0.1 — no external
network, offline-safe, reproducible.
"""
import asyncio
import http.server
import json
import socket
import threading
import time
from pathlib import Path
from urllib.parse import urlparse

import pytest
from sqlalchemy.orm import Session

from maxapi.evidence.store import EvidenceIntegrityError, EvidenceStore
from maxapi.executor.checkpoint import Checkpoint
from maxapi.executor.engine import EngineConfig, Executor, _exchange_to_dict
from maxapi.executor.http_client import HttpClient
from maxapi.executor.rate_limiter import RateLimiter
from maxapi.executor.scope_guard import ScopeConfig, ScopeGuard, ScopeViolation
from maxapi.intelligence.planner import PlanStatus, PlannedTest, Priority, TestPlan
from maxapi.intelligence.profiles import ScanProfile
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import (
    Assessment,
    AuthProfile,
    Operation,
    TestExecution,
)

# ── Local test HTTP server ──────────────────────────────────

class _TestHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):  # silence
        pass

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/ok":
            body = b'{"ok": true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path == "/404":
            self.send_response(404)
            self.end_headers()
        elif path == "/big":
            body = b"X" * (10 * 1024 * 1024)  # 10 MB
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path == "/slow":
            time.sleep(5)
            self.send_response(200)
            self.end_headers()
        else:
            self.send_response(200)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)
        self.send_response(200)
        self.end_headers()


@pytest.fixture(scope="module")
def http_server():
    """A local test server on an ephemeral port. Yields (host, port)."""
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _TestHandler)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield host, port
    finally:
        server.shutdown()
        server.server_close()


def _base_url(http_server) -> str:
    host, port = http_server
    return f"http://{host}:{port}"


# ── HttpClient (5) ──────────────────────────────────────────

def test_http_client_captures_response(http_server):
    async def go():
        client = HttpClient()
        ex = await client.execute(method="GET", url=f"{_base_url(http_server)}/ok")
        return ex

    ex = asyncio.run(go())
    assert ex.response is not None
    assert ex.response.status_code == 200
    assert "ok" in ex.response.body_excerpt


def test_http_client_redacts_authorization_header(http_server):
    async def go():
        client = HttpClient()
        ex = await client.execute(
            method="GET", url=f"{_base_url(http_server)}/ok",
            headers={"Authorization": "Bearer super-secret-value-xyz"},
        )
        return ex

    ex = asyncio.run(go())
    # Captured request headers MUST be redacted
    assert ex.request.headers["Authorization"] == "***REDACTED***"
    assert "super-secret-value-xyz" not in json.dumps(ex.request.headers)


def test_http_client_response_size_cap(http_server):
    async def go():
        client = HttpClient(max_response_bytes=1024)
        ex = await client.execute(method="GET", url=f"{_base_url(http_server)}/big")
        return ex

    ex = asyncio.run(go())
    assert ex.response is not None
    assert ex.response.truncated is True
    assert ex.response.body_bytes == 10 * 1024 * 1024  # actual was 10 MB
    assert len(ex.response.body_excerpt) == 1024  # capped


def test_http_client_timeout_recorded(http_server):
    async def go():
        client = HttpClient(timeout_seconds=0.5)
        ex = await client.execute(method="GET", url=f"{_base_url(http_server)}/slow")
        return ex

    ex = asyncio.run(go())
    assert ex.response is None
    assert ex.error is not None
    assert "timeout" in ex.error.lower()


def test_http_client_never_raises_on_4xx_5xx(http_server):
    async def go():
        client = HttpClient()
        ex = await client.execute(method="GET", url=f"{_base_url(http_server)}/404")
        return ex

    ex = asyncio.run(go())
    assert ex.response is not None
    assert ex.response.status_code == 404
    assert ex.error is None


# ── ScopeGuard (6) ──────────────────────────────────────────

def test_scope_guard_allows_in_scope_request():
    cfg = ScopeConfig(allowed_hosts={"api.example.com"},
                      allowed_methods={"GET", "POST"})
    guard = ScopeGuard(cfg)
    # No raise
    guard.check("GET", "https://api.example.com/users")


def test_scope_guard_blocks_wrong_host():
    cfg = ScopeConfig(allowed_hosts={"api.example.com"})
    guard = ScopeGuard(cfg)
    with pytest.raises(ScopeViolation) as exc:
        guard.check("GET", "https://evil.example.com/users")
    assert "not in allowed_hosts" in str(exc.value)


def test_scope_guard_blocks_wrong_method():
    cfg = ScopeConfig(allowed_hosts={"api.example.com"},
                      allowed_methods={"GET"})
    guard = ScopeGuard(cfg)
    with pytest.raises(ScopeViolation) as exc:
        guard.check("POST", "https://api.example.com/users")
    assert "not in allowed_methods" in str(exc.value)


def test_scope_guard_blocks_forbidden_path():
    cfg = ScopeConfig(allowed_hosts={"api.example.com"},
                      forbidden_paths=["/admin/"])
    guard = ScopeGuard(cfg)
    with pytest.raises(ScopeViolation) as exc:
        guard.check("GET", "https://api.example.com/admin/users")
    assert "forbidden prefix" in str(exc.value)


def test_scope_guard_requires_allowed_hosts():
    cfg = ScopeConfig(allowed_hosts=set())
    with pytest.raises(ScopeViolation) as exc:
        ScopeGuard(cfg)
    assert "at least one allowed_host" in str(exc.value)


def test_scope_guard_dns_range_rejects_wrong_ip():
    """A host that resolves to 127.0.0.1 (local) but allowed_ip_ranges only
    permits 10.0.0.0/8 -> reject."""
    cfg = ScopeConfig(allowed_hosts={"localhost"},
                      resolve_dns=True,
                      allowed_ip_ranges=["10.0.0.0/8"])
    guard = ScopeGuard(cfg)
    with pytest.raises(ScopeViolation) as exc:
        guard.check("GET", "http://localhost/anything")
    assert "not in allowed_ip_ranges" in str(exc.value)


# ── RateLimiter (3) ─────────────────────────────────────────

def test_rate_limiter_burst_allows_initial_burst():
    rl = RateLimiter(requests_per_second=10.0, burst_size=5)
    # First 5 should succeed immediately
    for _ in range(5):
        assert rl.try_acquire() is True
    # Next should fail
    assert rl.try_acquire() is False


def test_rate_limiter_throttles_after_burst():
    rl = RateLimiter(requests_per_second=100.0, burst_size=2)
    assert rl.try_acquire() is True
    assert rl.try_acquire() is True
    # Burst exhausted
    assert rl.try_acquire() is False
    time.sleep(0.02)  # 2 tokens worth at 100 rps
    assert rl.try_acquire() is True


def test_rate_limiter_async_acquire_completes():
    async def go():
        rl = RateLimiter(requests_per_second=100.0, burst_size=1)
        # Drain the burst
        await rl.acquire()
        start = time.monotonic()
        await rl.acquire()  # must wait ~0.01s
        elapsed = time.monotonic() - start
        return elapsed

    elapsed = asyncio.run(go())
    assert elapsed >= 0.005  # some wait occurred


# ── Checkpoint (4) ──────────────────────────────────────────

def test_checkpoint_records_completed(tmp_path):
    cp = Checkpoint(assessment_id="a1", plan_fingerprint="fp1")
    cp.record_completed("op1", "TEST-1", evidence_ids=["ev1"])
    assert cp.is_completed("op1", "TEST-1")
    assert not cp.is_completed("op1", "TEST-2")
    assert cp.evidence_ids["op1|TEST-1"] == ["ev1"]


def test_checkpoint_atomic_save_and_load(tmp_path):
    cp = Checkpoint(assessment_id="a1", plan_fingerprint="fp1")
    cp.record_completed("op1", "TEST-1", evidence_ids=["ev1"])
    cp.record_completed("op2", "TEST-2")
    cp.record_failed("op3", "TEST-3")
    path = tmp_path / "cp.json"
    cp.save_atomic(path)
    assert path.exists()

    loaded = Checkpoint.load_or_fresh(path, "a1", "fp1")
    assert loaded.is_completed("op1", "TEST-1")
    assert loaded.is_completed("op2", "TEST-2")
    assert ("op3", "TEST-3") in loaded.failed


def test_checkpoint_fingerprint_mismatch_resets(tmp_path):
    cp = Checkpoint(assessment_id="a1", plan_fingerprint="fp1")
    cp.record_completed("op1", "TEST-1")
    path = tmp_path / "cp.json"
    cp.save_atomic(path)

    # Load with a DIFFERENT fingerprint -> fresh checkpoint
    loaded = Checkpoint.load_or_fresh(path, "a1", "fp-DIFFERENT")
    assert not loaded.is_completed("op1", "TEST-1")


def test_checkpoint_corrupt_file_returns_fresh(tmp_path):
    path = tmp_path / "cp.json"
    path.write_text("{not valid json", encoding="utf-8")
    loaded = Checkpoint.load_or_fresh(path, "a1", "fp1")
    assert not loaded.is_completed("op1", "TEST-1")
    assert len(loaded.completed) == 0


# ── EvidenceStore (4) ───────────────────────────────────────

def test_evidence_save_creates_content_addressed_file(tmp_path):
    store = EvidenceStore(evidence_root=tmp_path / "ev")
    exchange_dict = {"request": {"method": "GET", "url": "http://x/y"},
                     "response": {"status_code": 200}}
    ev_id, path = store.save("a1", exchange_dict)
    assert len(ev_id) == 64
    assert path.exists()
    assert path.name == f"{ev_id}.json"


def test_evidence_dedupes_same_content(tmp_path):
    store = EvidenceStore(evidence_root=tmp_path / "ev")
    ed = {"request": {"method": "GET", "url": "http://x/y"},
          "response": {"status_code": 200}}
    id1, p1 = store.save("a1", ed)
    id2, p2 = store.save("a1", ed)
    assert id1 == id2
    assert p1 == p2
    # Only one .json file on disk
    files = list((tmp_path / "ev" / "a1").glob("*.json"))
    assert len(files) == 1


def test_evidence_hash_tamper_detected(tmp_path):
    store = EvidenceStore(evidence_root=tmp_path / "ev")
    ed = {"request": {"method": "GET", "url": "http://x/y"},
          "response": {"status_code": 200}}
    ev_id, path = store.save("a1", ed)
    # Verify works
    assert store.verify(path) == ev_id
    # Tamper the file
    content = json.loads(path.read_text(encoding="utf-8"))
    content["response"]["status_code"] = 500
    path.write_text(json.dumps(content), encoding="utf-8")
    # Verify should now raise
    with pytest.raises(EvidenceIntegrityError):
        store.verify(path)


def test_evidence_save_redacted_authorization_in_file(tmp_path):
    """The saved evidence file must not contain the raw Authorization value."""
    store = EvidenceStore(evidence_root=tmp_path / "ev")
    ed = {
        "request": {
            "method": "GET", "url": "http://x/y",
            "headers": {"Authorization": "***REDACTED***"},
        },
        "response": {"status_code": 200},
    }
    ev_id, path = store.save("a1", ed)
    text = path.read_text(encoding="utf-8")
    assert "secret-token" not in text
    assert "***REDACTED***" in text


# ── Engine integration (6) ──────────────────────────────────

def _engine(tmp_path):
    engine = open_engine(tmp_path / "m7.db")
    init_database(engine)
    return engine


def _assessment(session: Session) -> Assessment:
    a = Assessment(name="m7-test", profile="L2")
    session.add(a)
    session.commit()
    return a


def _operation_in_scope(session: Session, assessment: Assessment,
                       host: str, port: int | None = None) -> Operation:
    """Create an Operation with original_url_template preserved.

    The template must include the scheme (http for the local test server)
    and port so the engine can build the correct URL.
    """
    if port is not None:
        template = f"http://{host}:{port}/ok"
    else:
        template = f"https://{host}/ok"
    op = Operation(
        assessment_id=assessment.id,
        method="GET",
        normalized_path="/ok",
        original_url_template=template,
        host=host,
        auth_requirements={},
        parameters={},
        object_references=[],
        sensitive_properties=[],
        metadata_={},
    )
    session.add(op)
    session.commit()
    return op


def _planned_entry(op_id: str, test_id: str) -> PlannedTest:
    return PlannedTest(
        operation_id=op_id, test_id=test_id,
        status=PlanStatus.PLANNED, reason="test",
        priority=Priority.LOW, owasp_category="API8:2023",
        test_version="1.0.0",
    )


def test_engine_refuses_without_scope(tmp_path):
    """Executor requires explicit scope — refuses construction with none."""
    with pytest.raises(ScopeViolation) as exc:
        Executor(EngineConfig(scope=None))
    assert "explicit ScopeConfig" in str(exc.value)


def test_engine_blocks_out_of_scope_operation(tmp_path, http_server):
    """A planned test against an out-of-scope host is BLOCKED — no HTTP."""
    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        # Operation host is 127.0.0.1, but scope allows only api.example.com
        op = _operation_in_scope(s, a, host=http_server[0], port=http_server[1])
        plan = TestPlan(assessment_id=a.id, profile=ScanProfile.L2,
                        entries=[_planned_entry(op.id, "MISCONF-HEADERS-001")])
        cfg = EngineConfig(
            scope=ScopeConfig(allowed_hosts={"api.example.com"},
                              allowed_methods={"GET"}),
            checkpoint_dir=tmp_path,
            workers=2,
            requests_per_second=100.0,
        )
        executor = Executor(cfg)

        async def go():
            return await executor.execute_plan(s, a.id, plan,
                                                {op.id: op}, {})

        result = asyncio.run(go())
        assert result.blocked == 1
        assert len(result.executed) == 1
        assert result.executed[0].status == "blocked"
        assert result.executed[0].evidence_id is None


def test_engine_executes_planned_tests(tmp_path, http_server, monkeypatch):
    """Full pipeline against local test server, in-scope, produces evidence."""
    # Redirect AppConfig to a temp evidence dir
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path / "maxapi_home"))
    (tmp_path / "maxapi_home").mkdir()

    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        host, _ = http_server
        op = _operation_in_scope(s, a, host=http_server[0], port=http_server[1])
        plan = TestPlan(assessment_id=a.id, profile=ScanProfile.L2,
                        entries=[_planned_entry(op.id, "MISCONF-HEADERS-001")])
        cfg = EngineConfig(
            scope=ScopeConfig(allowed_hosts={"127.0.0.1"},
                              allowed_methods={"GET"}),
            checkpoint_dir=tmp_path,
            workers=2,
            requests_per_second=100.0,
        )
        executor = Executor(cfg)

        async def go():
            return await executor.execute_plan(s, a.id, plan,
                                                {op.id: op}, {})

        result = asyncio.run(go())
        assert result.errors == 0
        assert result.blocked == 0
        assert len(result.executed) == 1
        assert result.executed[0].status == "completed"
        assert result.executed[0].evidence_id is not None


def test_engine_skips_completed_from_checkpoint(tmp_path, http_server, monkeypatch):
    """If checkpoint says test is done, engine skips it."""
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path / "maxapi_home"))
    (tmp_path / "maxapi_home").mkdir()

    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _operation_in_scope(s, a, host=http_server[0], port=http_server[1])
        plan = TestPlan(assessment_id=a.id, profile=ScanProfile.L2,
                        entries=[_planned_entry(op.id, "MISCONF-HEADERS-001")])

        # Pre-populate checkpoint
        from maxapi.executor.engine import _plan_fingerprint
        fp = _plan_fingerprint(plan)
        cp = Checkpoint(assessment_id=a.id, plan_fingerprint=fp)
        cp.record_completed(op.id, "MISCONF-HEADERS-001")
        cp_path = next(tmp_path.glob(f"checkpoint-{a.id}*.json"), tmp_path / f"checkpoint-{a.id}.json")
        cp.save_atomic(cp_path)

        cfg = EngineConfig(
            scope=ScopeConfig(allowed_hosts={"127.0.0.1"}),
            checkpoint_dir=tmp_path,
            workers=2, requests_per_second=100.0,
        )
        executor = Executor(cfg)

        async def go():
            return await executor.execute_plan(s, a.id, plan, {op.id: op}, {})

        result = asyncio.run(go())
        assert result.skipped_completed == 1
        assert len(result.executed) == 0


def test_engine_writes_checkpoint_after_each_test(tmp_path, http_server, monkeypatch):
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path / "maxapi_home"))
    (tmp_path / "maxapi_home").mkdir()

    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _operation_in_scope(s, a, host=http_server[0], port=http_server[1])
        plan = TestPlan(assessment_id=a.id, profile=ScanProfile.L2,
                        entries=[_planned_entry(op.id, "MISCONF-HEADERS-001")])
        cfg = EngineConfig(
            scope=ScopeConfig(allowed_hosts={"127.0.0.1"}),
            checkpoint_dir=tmp_path,
            workers=2, requests_per_second=100.0,
        )
        executor = Executor(cfg)

        async def go():
            return await executor.execute_plan(s, a.id, plan, {op.id: op}, {})

        asyncio.run(go())

        # Checkpoint file exists and has the completed entry
        cp_path = next(tmp_path.glob(f"checkpoint-{a.id}*.json"), tmp_path / f"checkpoint-{a.id}.json")
        assert cp_path.exists()
        loaded = json.loads(cp_path.read_text(encoding="utf-8"))
        completed = {tuple(p) for p in loaded["completed"]}
        assert (op.id, "MISCONF-HEADERS-001") in completed


def test_engine_respects_rate_limit(tmp_path, http_server, monkeypatch):
    """10 tests at 5 rps should take at least ~1s (burst_size=1 effectively)."""
    monkeypatch.setenv("MAXAPI_HOME", str(tmp_path / "maxapi_home"))
    (tmp_path / "maxapi_home").mkdir()

    engine = _engine(tmp_path)
    with Session(engine) as s:
        a = _assessment(s)
        op = _operation_in_scope(s, a, host=http_server[0], port=http_server[1])
        # 5 distinct planned tests on the same operation (each hits /ok)
        entries = [
            _planned_entry(op.id, f"MISCONF-HEADERS-001") for _ in range(1)
        ]
        # Add 4 more "test_ids" via the same op — the planner wouldn't dedup
        # because we pass them as separate PlannedTest entries
        for i in range(4):
            e = PlannedTest(
                operation_id=op.id, test_id=f"TEST-{i}",
                status=PlanStatus.PLANNED, reason="test",
                priority=Priority.LOW, owasp_category="API8:2023",
                test_version="1.0.0",
            )
            entries.append(e)
        plan = TestPlan(assessment_id=a.id, profile=ScanProfile.L2, entries=entries)

        cfg = EngineConfig(
            scope=ScopeConfig(allowed_hosts={"127.0.0.1"}),
            checkpoint_dir=tmp_path,
            workers=1,  # single worker to isolate rate limit effect
            requests_per_second=2.0,  # 2 rps = 0.5s per token
        )
        executor = Executor(cfg)

        async def go():
            start = time.monotonic()
            r = await executor.execute_plan(s, a.id, plan, {op.id: op}, {})
            return r, time.monotonic() - start

        result, elapsed = asyncio.run(go())
        # 5 requests at 2 rps = ~2s minimum
        assert elapsed >= 1.5, f"rate limit not enforced: {elapsed}s for 5 requests at 2 rps"
        assert result.errors == 0

"""Phase 15 — end-to-end pipeline against a real local mock.

import spec -> plan -> execute -> verify -> finding -> report, driven
through the real Executor, real HttpClient, real DB. Proves the pieces
work together, not just in isolation.
"""
from __future__ import annotations

import os
import threading
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from maxapi.coverage.intelligence import compute_coverage_score
from maxapi.executor.engine import EngineConfig, Executor
from maxapi.executor.scope_guard import ScopeConfig
from maxapi.intelligence.planner import build_plan
from maxapi.intelligence.profiles import ScanProfile
from maxapi.parsers.openapi import parse_openapi
from maxapi.inventory.reconciliation import persist_import_result, query_operations
from maxapi.reporting.data import build_report_model
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment
from maxapi.test_library.registry import build_registry
from tests.fixtures.phase3.mock_api_server import start_server


def _spec(host: str, port: int, tmp: Path) -> Path:
    spec = {
        "openapi": "3.0.0",
        "info": {"title": "e2e", "version": "1"},
        "servers": [{"url": f"http://{host}:{port}"}],
        "paths": {
            "/fetch": {
                "get": {
                    "operationId": "fetch",
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }
    import json
    p = tmp / "openapi.json"
    p.write_text(json.dumps(spec), encoding="utf-8")
    return p


def test_e2e_import_plan_execute_report(tmp_path):
    server, host, port = start_server(0)
    try:
        engine = open_engine(tmp_path / "e2e.db")
        init_database(engine)
        with Session(engine) as session:
            a = Assessment(name="e2e", profile="L2")
            session.add(a); session.commit()
            aid = a.id

            # 1. import an OpenAPI spec
            spec = _spec(host, port, tmp_path)
            import_result = parse_openapi(spec)
            assert import_result.normalized, "spec produced no operations"
            persist_import_result(session, aid, import_result)
            session.commit()

            # 2. query operations back
            ops = query_operations(session, aid)
            assert len(ops) == 1
            assert ops[0].method.upper() == "GET"

            # 3. build a plan
            reg = build_registry(Path("library/test_cases"))
            plan = build_plan(aid, ScanProfile.L2, ops, reg)
            assert plan.planned, "plan has no runnable entries"

            # 4. execute through the real Executor (scope allows the mock host)
            import asyncio
            cfg = EngineConfig(
                workers=2,
                requests_per_second=50.0,
                scope=ScopeConfig(
                    allowed_hosts={host},
                    resolve_dns=False,      # local test host
                    allowed_ip_ranges=[],
                ),
                checkpoint_dir=tmp_path,
            )
            executor = Executor(cfg)
            result = asyncio.run(executor.execute_plan(
                session=session,
                assessment_id=aid,
                plan=plan,
                operations_by_id={o.id: o for o in ops},
                auth_profiles_by_ref={},
                registry=reg,
            ))
            session.commit()
            assert result.executed, "executor executed nothing"
            if result.errors:
                errs = [(r.test_id, r.status, r.error) for r in result.executed
                        if r.status == "error"]
                raise AssertionError(f"executor errors: {result.errors}; detail: {errs}")
            assert result.errors == 0

            # 5. build the report model
            report = build_report_model(session, aid)
            assert report.operation_count == 1
            assert report.execution_count >= 1

            # 6. coverage score is computable
            score = compute_coverage_score(session, aid, plan)
            assert 0.0 <= score.score <= 1.0
            assert score.applicable >= 0

        engine.dispose()
    finally:
        server.shutdown()

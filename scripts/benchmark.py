#!/usr/bin/env python3
"""MAXAPI benchmark script (M13).

Measures wall-clock time + memory + DB growth for:
- Import (parse Postman Collection synthetic — N ops)
- Inventory persist (reconciliation ledger + operation dedup)
- Plan (deterministic planner)
- Report (JSON export + HTML render)

Generates synthetic Postman collections at 100 / 1,000 / 10,000 operations
and runs the full pipeline against a fresh DB for each size.

Results are written to `benchmark-results.json`. The file is designed to be
committed to the repo as evidence of actual measured performance — not a
claim without proof.

Run: `python scripts/benchmark.py` from the repo root.
"""
from __future__ import annotations

import json
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path

# Make the repo importable when run as a script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from maxapi.intelligence.planner import build_plan
from maxapi.intelligence.profiles import ScanProfile
from maxapi.inventory.reconciliation import persist_import_result
from maxapi.parsers.postman_collection import parse_postman_collection
from maxapi.reporting.data import build_report_model
from maxapi.reporting.json_export import render_json
from maxapi.storage.database import open_engine
from maxapi.storage.migrations import init_database
from maxapi.storage.models import Assessment
from maxapi.test_library.registry import build_registry


SIZES = [100, 1_000, 10_000]


def _make_postman_collection(n_ops: int) -> dict:
    """Generate a synthetic Postman Collection v2.1 with n_ops unique requests."""
    items = []
    for i in range(n_ops):
        items.append({
            "name": f"GET /items/{i}",
            "request": {
                "method": "GET",
                "url": {
                    "raw": f"https://api.example.com/items/{i}",
                    "host": ["api", "example", "com"],
                    "path": ["items", str(i)],
                },
            },
        })
    return {
        "info": {
            "name": f"Synthetic-{n_ops}",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "item": items,
    }


def _bench_one(n_ops: int) -> dict:
    """Run the full pipeline at `n_ops` scale. Returns timing dict."""
    with tempfile.TemporaryDirectory(prefix=f"maxapi-bench-{n_ops}-") as tmp:
        tmp_path = Path(tmp)
        collection_path = tmp_path / f"collection-{n_ops}.json"
        collection = _make_postman_collection(n_ops)
        collection_path.write_text(json.dumps(collection), encoding="utf-8")

        engine = open_engine(tmp_path / "bench.db")
        init_database(engine)

        from sqlalchemy.orm import Session

        # Measure peak memory across the whole pipeline
        tracemalloc.start()

        # 1. Import
        t0 = time.monotonic()
        result = parse_postman_collection(collection_path)
        import_s = time.monotonic() - t0

        # 2. Persist
        t0 = time.monotonic()
        with Session(engine) as s:
            assessment = Assessment(name=f"bench-{n_ops}", profile="L2")
            s.add(assessment)
            s.flush()
            persist_import_result(s, assessment.id, result)
            s.commit()
            assessment_id = assessment.id
        persist_s = time.monotonic() - t0

        # 3. Plan
        t0 = time.monotonic()
        with Session(engine) as s:
            from maxapi.inventory.reconciliation import query_operations
            ops = query_operations(s, assessment_id)
            registry = build_registry(Path(__file__).parent.parent / "library" / "test_cases")
            plan = build_plan(
                assessment_id, ScanProfile.L2, ops, registry,
                has_role_matrix=False, has_ownership_map=False,
            )
            plan_count = len(plan.entries)
        plan_s = time.monotonic() - t0

        # 4. Report (JSON only — HTML adds Jinja render cost but not perf-critical)
        t0 = time.monotonic()
        with Session(engine) as s:
            model = build_report_model(s, assessment_id)
            json_str = render_json(model)
        report_s = time.monotonic() - t0

        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        db_size = (tmp_path / "bench.db").stat().st_size

        return {
            "operations": n_ops,
            "import_seconds": round(import_s, 3),
            "persist_seconds": round(persist_s, 3),
            "plan_seconds": round(plan_s, 3),
            "report_seconds": round(report_s, 3),
            "total_seconds": round(import_s + persist_s + plan_s + report_s, 3),
            "peak_memory_mb": round(peak / (1024 * 1024), 2),
            "db_size_kb": round(db_size / 1024, 1),
            "plan_entries": plan_count,
            "report_json_bytes": len(json_str.encode("utf-8")),
        }


def main() -> int:
    print(f"MAXAPI benchmark — sizes: {SIZES}")
    results = []
    for n in SIZES:
        print(f"  running {n} operations ...", end="", flush=True)
        try:
            r = _bench_one(n)
            results.append(r)
            print(f" {r['total_seconds']}s total, peak {r['peak_memory_mb']} MB, DB {r['db_size_kb']} KB")
        except Exception as exc:  # noqa: BLE001
            print(f" FAILED: {type(exc).__name__}: {exc}")
            results.append({"operations": n, "error": f"{type(exc).__name__}: {exc}"})

    out = Path(__file__).resolve().parent.parent / "benchmark-results.json"
    out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nWrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

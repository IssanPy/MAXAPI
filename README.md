# MAXAPI — API Security Assessment Platform

**Developed by Max · IssanPy Security Automation Toolkit**

An automated, locally-operated API security assessment platform. Import API
specifications, plan deterministic security tests, execute them safely with
scope enforcement, verify the results honestly, and generate professional
reports.

> **Honesty contract:** MAXAPI never promises 100% vulnerability detection.
> Automated verification emits POTENTIAL findings — CONFIRMED requires human
> review. Every imported source item is reconciled and accounted for. Every
> execution is recorded. Every failure is explained.

---

## What MAXAPI does

**Core lifecycle:**

    DISCOVER -> NORMALIZE -> CLASSIFY -> MAP IDENTITIES -> PLAN -> EXECUTE -> VERIFY -> RECORD -> REPORT -> RETEST

**Import formats supported:**
- Postman Collection v2.1 (and v2.0 compat)
- Postman Environment
- OpenAPI 3.0 / 3.1 (JSON and YAML)
- HAR 1.2
- CSV endpoint inventories
- TXT endpoint inventories
- cURL command files (parsed as text — never executed)
- Insomnia v4 exports

**Assessment capabilities:**
- 100% source-item reconciliation (every source item gets exactly one disposition)
- Deterministic operation identity + cross-source deduplication
- Auth profiles (8 types) + role matrix + safe credential references (never raw secrets)
- 6 verified test cases across 4 OWASP API Security Top 10 categories
- 6 OWASP categories honestly marked NOT_IMPLEMENTED with manual-test-plan entries
- 4 scan profiles (L1 Recon, L2 Standard, L3 Advanced, L4 Comprehensive)
- Deterministic test planner + calibrated time estimator
- Async HTTP executor — bounded workers, rate limiter, scope guard, checkpoints, evidence with sha256 tamper detection
- Verification engine — 6 assertion kinds, never auto-confirms
- Coverage center — 3 independent dimensions, role/env/per-op detail
- Environment diff — exact + user-declared prefix mapping + possibly-paired suggestions (never auto-merged)
- History, backup/restore, retest lifecycle with human-review confirmation

---

## Install

### System requirements

- **Linux** (primary platform; tested on Kali/Debian)
- **Python 3.11+**
- **System libraries for PDF generation:**
  - libpango-1.0-0
  - libpangoft2-1.0-0
  - libcairo2
  - libgdk-pixbuf-2.0-0

Install them on Debian/Ubuntu/Kali:

    sudo apt install -y libpango-1.0-0 libpangoft2-1.0-0 libcairo2 libgdk-pixbuf-2.0-0

### From source

    git clone <your-repo-url> MAXAPI
    cd MAXAPI
    python3 -m venv .venv
    source .venv/bin/activate
    pip install --upgrade pip
    pip install -e ".[dev]"

Or use the reproducible lock:

    pip install -r requirements-lock.txt
    pip install -e .

### Verify install

    maxapi version
    maxapi health
    python -m pytest tests/ -q

Expected: `maxapi 0.1.0` — health all-green — `316 passed`.

---

## Quickstart

### 1. Create an assessment

    maxapi             # launches the interactive menu

Or use the CLI:

    maxapi migrate     # ensure DB schema is current

### 2. Import an API specification

The parsers accept 9 formats. From Python:

    from pathlib import Path
    from maxapi.parsers.postman_collection import parse_postman_collection
    from maxapi.inventory.reconciliation import persist_import_result
    from maxapi.storage.database import open_engine
    from maxapi.storage.migrations import init_database
    from sqlalchemy.orm import Session

    engine = open_engine(Path("maxapi.db"))
    init_database(engine)

    result = parse_postman_collection(Path("collection.json"))
    with Session(engine) as s:
        persist_import_result(s, assessment_id, result)
        s.commit()

The reconciliation contract holds: every source item is `normalized`,
`duplicate`, `excluded`, `unsupported`, or `invalid` — sum equals total.

### 3. Plan and execute

The full pipeline is exercised in `tests/test_executor.py`,
`test_verification.py`, `test_coverage.py`, `test_environment_diff.py`,
and `test_history_backup_retest.py`. Start with the tests as canonical
usage examples.

### 4. Generate reports

    from maxapi.reporting.data import build_report_model
    from maxapi.reporting.html import write_html
    from maxapi.reporting.pdf import write_pdf
    from maxapi.reporting.json_export import write_json
    from maxapi.reporting.csv_export import write_findings_csv
    from maxapi.reporting.manual_plan import write_manual_plan

    model = build_report_model(session, assessment_id)
    write_html(model, Path("report.html"))
    write_pdf(model, Path("report.pdf"))
    write_json(model, Path("assessment.json"))
    write_findings_csv(model, Path("findings.csv"))
    write_manual_plan(model, Path("manual_test_plan.md"))

---

## CLI reference

    maxapi version      Print MAXAPI version
    maxapi health       Run readiness checks (non-interactive)
    maxapi migrate      Apply database migrations
    maxapi              Interactive main menu

---

## Architecture

**16-phase development, 316 tests, 22 bugs caught by the strict test gate, 0 shipped.**

Package structure:

    maxapi/
    ├── core/           # config, logging, exceptions, readiness
    ├── cli/            # Typer CLI entrypoint
    ├── parsers/        # 9 import formats
    ├── inventory/      # reconciliation ledger, operation identity, dedup
    ├── auth/           # auth profiles, role matrix, credential resolution
    ├── intelligence/   # profiles, planner, time estimator
    ├── test_library/   # YAML test cases + applicability rules + registry
    ├── executor/       # HTTP client, scope guard, rate limiter, checkpoint, engine
    ├── verification/   # assertion runners, verification engine, findings, retest
    ├── coverage/       # inventory + plan + execution coverage
    ├── environments/   # diff engine (exact + prefix mapping + possibly paired)
    ├── evidence/       # content-addressed evidence with sha256 tamper detection
    ├── reporting/      # HTML, PDF, CSV, JSON, manual plan, env diff HTML
    ├── storage/        # SQLAlchemy models, migrations, history, backup
    └── ui/             # Rich console, banner, menu

**Design principles:**
- **No silent failures.** Every failure has an error + a hint.
- **Database is the source of truth.** Reports are generated views of saved data.
- **Deterministic engine.** No LLM. No random payloads. No automatic vulnerability confirmation.
- **Resumable.** Checkpoints after each test; interrupted assessments resume cleanly.
- **Honest about scope.** 6 OWASP categories NOT_IMPLEMENTED appear in every report.

---

## Known limitations

See `docs/security-review.md` for full details, but the honest summary:

1. **DNS rebinding protection is partial** — host allowlist is the primary
   control; no IP pinning across the check-and-connect window.
2. **6 OWASP API Security Top 10 categories are NOT_IMPLEMENTED** — API3,
   API4, API6, API7, API9, API10 appear in every report's Manual Testing
   Requirements section.
3. **Automated verification emits POTENTIAL at most** — CONFIRMED requires
   human review via `confirm_finding()`.

---

## Security and performance

- **Security review:** `docs/security-review.md` — Bandit SAST + pip-audit
  dependency scan + MAXAPI's own security contracts (verified by
  `tests/test_security.py`).
- **Benchmark results:** `docs/benchmark-results.md` — import/persist/plan/report
  scaling at 100 / 1,000 / 10,000 operations.

---

## Development

    # Tests
    python -m pytest tests/ -q           # 316 tests

    # Security regression tests
    python -m pytest tests/test_security.py -v

    # Benchmark (takes a few minutes for 10k ops)
    python scripts/benchmark.py

    # Static analysis
    bandit -r maxapi/ -f screen --skip B101
    pip-audit --local

---

## License

Proprietary — see `LICENSE`.

---

## Version history

See `CHANGELOG.md`.

---

## v0.1.0 — completed state (as of the M15–M23 directive)

- **713 tests pass.** 19 YAML definitions, all 10 OWASP API Security Top 10:2023 categories. 25 assertion kinds, 19 mutation kinds, 4 logic modes.
- **CLI**: `maxapi version | health | migrate | assess | inventory | plan | coverage | report | history | findings | confirm | dismiss | env-diff | guide` + `--help`/`--version`. `assess --execute --scope-host` runs with explicit scope only.
- **Interactive menu**: colourised, real 01/02/06/07/08/09/10/11/12, honest placeholders 03/04/05.
- **Security**: automated verification never CONFIRMS a finding (human `confirm`/`dismiss` with reason only). 8/8 source guards, bandit 0 High / 0 Medium, 5 known Low, weasyprint 6 CVEs documented.
- **See `RELEASE_READINESS.md`** for the full §21 report and the two open decisions before a public release.

## Known limitations (v0.1.0)

- DNS rebinding: scope guard resolves the host once and checks the IP range at
  guard time; a check-to-connect TOCTOU window remains (no per-request IP
  pinning inside httpx). Authorized scopes + host allowlist are the primary control.
- No blind / OAST / time-based injection payloads. Injection and SSRF coverage
  are error-reflection and canary based only, by design.
- GraphQL is parsed via a regex normalizer, not a full grammar. WebSocket and
  gRPC endpoints are out of scope for v0.1.0.
- Coverage score is endpoint-test execution coverage, not vulnerability coverage.

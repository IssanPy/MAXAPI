# MAXAPI v0.1.0 — Release Readiness Report

> Per the Master Engineering Directive §21. **Recommendation: NOT READY for a
> public release without the two decision items below — READY for a controlled
> release once the owner decides on them.** No push / release has been done.

## 1. Features completed (verified against the code)

| Area | State | Evidence |
|---|---|---|
| 9 import formats (Postman collection/env, OpenAPI, HAR, CSV, TXT, cURL, Insomnia, GraphQL) | DONE | `maxapi/parsers/`; 49 existing + 19 matrix tests; petstore = 19 normalized (verified by running the parser) |
| Inventory reconciliation ledger (dedup, dispositions, hard contract) | DONE | `inventory/reconciliation.py`; unique constraint + contract tests |
| Auth profiles + role matrix | DONE | `auth/`, `AuthProfile`/`Role`/`RolePermission` models; `build_role_matrix` |
| YAML test library: 19 definitions, all 10 OWASP API Security Top 10:2023 | DONE | `library/test_cases/`; `test_phase14_library_audit.py` (15 checks) |
| 25 assertion kinds, 19 mutation kinds (3 allowlist families), 4 logic modes | DONE | `assertions.py` RUNNERS=25; `mutations.py`; `logic.py` |
| Planner + 4 scan profiles (L1–L4) + real precondition flags | DONE | `intelligence/planner.py`; `planner_preconditions` reads the DB |
| Executor: scope guard (host + method + forbidden-path + DNS/IP-range), rate limit, semaphore, checkpoint, retry, cancellation, TLS verify, no redirects, no env proxy | DONE | `executor/`; M19 tests; `test_engine_refuses_without_scope` |
| Verification: evidence-based, POTENTIAL-only, never auto-CONFIRMED | DONE | `verification/`; `test_report_never_contains_confirmed_without_human_review` |
| Coverage intelligence (gaps, score, recommendations) | DONE | `coverage/intelligence.py`; 9 tests |
| Evidence: content-addressed, integrity verify, load/verify-all | DONE | `evidence/store.py`; 6 tests |
| Findings lifecycle: potential → confirmed / false_positive (human only), retest | DONE | `verification/findings.py`, `retest.py`; CLI `confirm`/`dismiss` |
| History + compare_runs + backup/restore (checksum-verified) | DONE | `storage/history.py`, `backup.py` |
| Reporting: HTML, PDF (weasyprint), CSV, JSON, env-diff, coverage-intelligence section | DONE | `reporting/`; 18 existing + 5 phase-12 tests |
| CLI: version, health, migrate, assess (guided import→plan[→execute][→report]), inventory, plan, coverage, report, history, findings, confirm, dismiss, env-diff, guide, --version | DONE | `cli/main.py`; ~25 CLI tests |
| Interactive menu: colourised table, real 01/02/06/07/08/09/10/11/12, honest placeholders 03/04/05 | DONE | `ui/menu.py`; menu tests |
| Assessment lifecycle (created→importing→imported→planned→executing→executed→reported; failed; guarded transitions) | DONE | `storage/lifecycle.py`; 12 tests |

## 2. Features remaining / partial

- **Menu 03 (Auth & Roles) and 05 (Execute)** — 03 has a Python API but no interactive wizard; 05 needs explicit scope and is done via `maxapi assess --execute --scope-host` (menu 05 points at the CLI). **Not fake** — the hint says so.
- **Ownership map** — no DB-persisted ownership table; `has_ownership_map` is always **False** → BOLA/BOPLA stay UNPLANNED unless a caller passes it explicitly. Honest limitation, not faked.
- **Migration tests** — fresh/re-run/future-schema/rows-survive already covered by `test_storage.py` (9 tests) + M16 additions; a dedicated `test_migrations_fresh_and_existing.py` was not separately created (coverage exists in `test_storage.py`).
- **`plan` command on a fresh DB** — prints an empty plan (honest) rather than an error.

## 3. Test results

**713 passed, 0 failed, 1 warning** (`python -m pytest tests/ -q`).
New this directive (M15–M21): 40 tests across `test_m15_*`, `test_m16_*`, `test_m17_*`, `test_m18_*`, `test_m19_*`, `test_m20_*`, `test_m21_*`.

## 4. Security audit results

- `test_security.py` — **8/8 passed** (no eval/exec/compile, no `subprocess(shell=True)`, no raw SQL, tarfile safe filter, no pickle, YAML safe_load, header redaction, evidence path-traversal guard).
- **bandit** — **0 High, 0 Medium, 5 Low**: 2× B110 try/except-pass (logging/engine), 1× B112 try/except-continue (scope_guard), 2× B105 "hardcoded password" false-positives on the enum strings `all_must_pass` / `any_pass_means_secure` in `logic.py`. Left visible (not `# nosec`) — no suppression.
- **One finding from M15–M21 code fixed during M22**: a `random.choice` (B311) in the menu tip rotation → replaced with deterministic `_tip_index` rotation; no suppression.

## 5. Dependency audit results

`pip-audit --local` → **6 known vulnerabilities in 1 package — weasyprint 61.2**:
- PYSEC-2026-2034 (fix 68.0) ×2, PYSEC-2026-3412 (fix ?) ×2, PYSEC-2026-3940 (fix 70.0), PYSEC-2026-4311 (fix 70.0).
- **Click 8.1.8 (the Phase 13 pin for the Typer 0.12.5 `--help` fix) — clean.**
- Justification: weasyprint is the PDF renderer only (not exposed to untrusted network input). **Recommended fix before any public release: upgrade weasyprint to ≥70.0** (one-line `pip install -U weasyprint`; must then re-run the PDF tests — `test_pdf_renderer_produces_pdf`).

## 6. Known limitations (documented, not hidden)

- **Injection/SSRF**: error-based/reflection/canary only — no blind/time-based/OAST. Non-destructive payload allowlists by design.
- **GraphQL**: regex parser (not a full grammar); path-convention applicability; fixed synthetic probes; WebSocket/gRPC **NOT SUPPORTED**.
- **Scope guard**: DNS resolve + IP-range + guard-time pin; a check-to-connect TOCTOU window remains (true per-request IP pinning inside httpx not implemented).
- **Cancellation**: cooperative — checked between requests, not mid-flight.
- **Retry**: only transient connect/timeout on idempotent methods by default.
- **Coverage score**: one definition (`executed/(planned+unplanned)`, capped); report-side reason rollup empty unless a `TestPlan` is passed.
- **weasyprint 6 CVEs** (see §5).
- **No auto-confirmed findings** — by design; `confirm`/`dismiss` are human-only with a reason.

## 7. Installation verification

`python -m pytest tests/ -q` from the repo venv: **713 passed**. `python -m maxapi --help` renders; `maxapi version` → `maxapi 0.1.0`; `maxapi health` exits 0 on a fresh home. **A clean-venv `pip install .` was not run in this session** (the venv is the dev venv) — a clean-install test is a remaining item for the release checklist.

## 8. End-to-end demonstration

`maxapi assess --name Petstore --format openapi --file petstore-openapi.json --report`:
- parse → 19 normalized operations (verified by running the parser, not hardcoded)
- assessment created, ledger persisted, plan built (planned/unplanned + reasons), HTML report written
- `maxapi inventory|coverage|history <id>` read the DB
- `maxapi assess ... --execute --scope-host 127.0.0.1` against a local mock executes + moves the lifecycle to `executed`
- `tests/test_m15_operator_workflow.py`, `test_phase15_e2e.py`, `test_m19_executor_hardening.py::test_execute_with_scope_host_runs` prove it.

## 9. Documentation status

README / SECURITY.md / CHANGELOG.md refreshed in this block with a v0.1.0 completed-state note. Older sections kept (no destructive rewrite). The directive §18 list is covered in the refreshed README.

## 10. Final recommendation

**NOT READY for a public release until two owner decisions:**

1. **Upgrade weasyprint** to ≥70.0 (6 known CVEs; PDF renderer only — low exposure but a real advisory) — or explicitly accept as a documented limitation.
2. **Clean-venv install test** (`pip install .` in a fresh venv + `maxapi version/health/assess`) — not run this session.

**READY for a controlled release** (owner-approved, non-public) once those two are decided: the full suite is green (713), the security guards pass (8/8), bandit is 0 High / 0 Medium, and every advertised feature that this report lists as DONE was verified against the code.

**No push, no GitHub release, no commit, no publish has been performed.**

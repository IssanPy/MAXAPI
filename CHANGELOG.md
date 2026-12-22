## [0.1.4] — 2026-12-23

- **`maxapi list`** — list assessments from the CLI (id, name, profile, status, execs)
- **`maxapi list-auth <aid>`** — list auth profiles (ref, type, role, credential ✓/✗)
- **`maxapi edit-auth <aid> <ref> --new-token`** — edit auth profile in place
- **Readline history** — ↑ arrow recalls previous prompt inputs in the menu
- **Progress bar during scans** — `rich.progress.Progress` shows `[████████] 4321/7001  eta 4m 20s`
- 714 tests stay green.

---

## [0.1.3] — 2026-12-22

- **Postman env-file support** — `parse_postman_collection(path, env_file=...)` substitutes `{{baseUrl}}` / other `{{var}}` before normalization. `maxapi assess --env-file <env.json>` + menu 01 prompt for env file when format=postman.
- **Token prompt shows `*` per char** — instead of silent `password=True`, the bearer/api_key/basic prompt echoes `*` per character and prints `(received N chars)` or `(empty — no credential entered)` on Enter.
- 714 tests stay green.

---

## [0.1.2] — 2026-12-22

- **Scope host normalization** — paste a full URL, host:port, or bare hostname. Guard strips scheme/path/port and matches against httpx's parsed hostname. Menu 05 echoes the normalized form.
- **Back / quit in prompts** — `b` = back to previous step, `q` = cancel whole operation (nothing saved, no requests sent) in 05, 03, 01.
- **`maxapi delete <assessment-id>`** — delete an assessment + all related rows.
- **`maxapi delete-auth <assessment-id> <profile-ref>`** — delete one auth profile.
- **Menu 03** — lists existing auth profiles + offers "Delete an existing profile?" before adding more.
- 714 tests stay green.

---

## [0.1.1] — 2026-12-22

- Guided flow (01) stops after import + plan. No auto-scan.
- Auth profiles (03) prompt for bearer/API-key/basic credential (masked).
- Scope host required in 05. Rate limit / timeout / workers prompts. Pre-scan summary + confirm gate.
- Friendlier errors — `_friendly_msg()`, no raw tracebacks.
- Strict assessment-ID guard — "Run 01 first" instead of FK error.
- `maxapi update` — updates from GitHub main (pip, argv-based, no shell, 300s timeout).
- Config-digest-aware checkpoint paths.
- HistoryRecord records execution_count + finding_count per run.
- Cross-compare mode sends both identities (BOLA/BFLA real).
- Evidence baseline attachment for BOLA cross-compare.
- 714 passing (was 713).

---

# Changelog

All notable changes to MAXAPI are documented here.

## [0.1.0] — 2025-12-18

First feature-complete release. Built across 16 phases, 316 tests, 22 bugs
caught by the strict test gate (0 shipped).

### M1 — Foundation (43 tests)
- CLI (Typer + Rich), readiness checks, SQLite + SQLAlchemy schema + migrations
- 12-table schema including `history_records` (v2)
- Config, logging (rotating + redaction filter), exceptions
- Readiness checks: Python, dependencies, directories, DB integrity + WAL,
  disk space, test library

### M2 — Import formats (82 tests)
- Postman Collection v2.1 (+ v2.0 compat)
- Postman Environment
- OpenAPI 3.0/3.1 (JSON and YAML)
- HAR 1.2, CSV, TXT, cURL (parse-only), Insomnia v4
- Reconciliation ledger — 100% source-item accounting, hard sum-equals-total
- Content-addressed evidence store, safe tarfile extraction (filter="data")

### M3 — Inventory + operation identity (15 tests)
- Deterministic SHA-256 operation identity (assessment-scoped)
- Cross-source deduplication
- Idempotent re-imports
- Metadata merge across sources

### M4 — Auth profiles + role matrix (17 tests)
- 8 auth types (anonymous, bearer, basic, api_key, oauth2, jwt, cookie, custom)
- Role-permission matrix with allow/deny/unknown
- Credential references (env:/keyring:/file:) — never raw secrets
- Anonymous profiles cannot have a secret_ref

### M5 — Test-case library (17 tests)
- 6 verified test cases across 4 OWASP categories (API1, API2, API5, API8)
- 6 OWASP categories honestly marked NOT_IMPLEMENTED
- YAML schema validated with Pydantic
- Deterministic applicability rules (True / False / None per test)

### M6 — Planner + profiles + estimator (18 tests)
- 4 scan profiles (L1–L4), cumulative
- Deterministic planner with PLAN / UNPLANNED / NOT_APPLICABLE 3-level status
- Calibrated time estimator (p50/p90, confidence level)

### M7 — Executor (28 tests)
- Async httpx wrapper with bounded timeouts + size cap
- Scope guard: host allowlist, method restriction, forbidden paths, DNS/IP range check
- Token-bucket rate limiter
- Atomic checkpoint (skip completed on resume)
- Content-addressed evidence store (sha256 tamper detection)
- Executor refuses without explicit scope

### M8 — Verification (15 tests)
- 6 assertion kinds
- PASSED / POTENTIAL / INCONCLUSIVE / ERROR outcomes
- **Never auto-confirms** — lifecycle="potential" always
- No auto-confirm from status codes alone

### M9 — Coverage (15 tests)
- 3 independent dimensions: inventory, plan, execution
- Per-role, per-environment, per-operation breakdown
- Skipped/blocked/error NOT counted as executed

### M10 — Environment diff (17 tests)
- Exact match on (method, normalized_path)
- User-declared prefix mappings (e.g. /api/v2 <-> /v2)
- Possibly-paired suggestions (never auto-merged)
- Findings diff: new / resolved / recurring
- Never exposes secrets — only secret_ref strings

### M11 — History, backup, retest (19 tests)
- Migration v2: history_records + run_id column
- Migration v1 FROZEN as explicit DDL (fixes create_all retroactive issue)
- History service: start_run / attach_executions / finalize_run
- Backup: SQLite .backup() + evidence tar + sha256 manifest
- Restore: refuses non-empty target, verifies manifest + DB hash
- Retest lifecycle: potential->fixed / potential->recurring
- confirm_finding() — the ONLY path to lifecycle='confirmed' (human-review only)

### M12 — Professional reporting (17 tests)
- HTML report (Jinja2 template)
- PDF report (WeasyPrint — pinned pydyf<0.11 for API compat)
- CSV findings, JSON assessment export
- Manual test plan (MD) — honest about NOT_IMPLEMENTED categories
- Environment diff HTML
- Report consistency: JSON == DB == HTML == CSV

### M13 — Security and performance (8 tests)
- Benchmark script (100 / 1k / 10k ops)
- Bandit SAST + pip-audit recorded
- 8 security regression tests (no eval/exec, no shell=True, no raw SQL,
  safe tar extract, no pickle, yaml.safe_load only, secret redaction,
  path traversal guard)

### M14 — Packaging and release (5 tests)
- README, CHANGELOG, SECURITY, THIRD_PARTY_NOTICES, LICENSE
- Final acceptance smoke tests
- Git repository ready for push

### Security fixes (bugs caught before release)
- Bug #1: redaction regex exposed Bearer tokens
- Bug #4: cURL parser didn't redact Authorization header
- Bug #15: migration v1 used create_all (frozen DDL fix)
- Bug #22: EvidenceStore path traversal — assessment_id validation added

See `docs/security-review.md` for the full list and the Bandit + pip-audit output.

---

## [Unreleased — M15–M23] — Operator experience + release readiness

- Added `maxapi assess` (guided import → inventory → plan [→ execute with --scope-host] [→ report]), `plan`, `report`, `findings`, `confirm`, `dismiss`, `env-diff`, `guide`, `--version`.
- Interactive menu: colourised table, real handlers for 01/02/06/07/08/09/10/11/12; honest placeholders for 03/04/05.
- Assessment lifecycle guard (`storage/lifecycle.py`); DB audit + migration tests; import format matrix; planner preconditions from the real DB (auth profiles + role matrix).
- Executor: retry (idempotent methods), cooperative cancellation, explicit-scope execute.
- Fixed: CLI `--help` crash (Typer 0.12.5 ↔ Click 8.5.1 → pinned click<8.2 = 8.1.8); OpenAPI parser scheme drop (`http://` servers were probed over https); CSV/cURL parser names in the assess map.
- Bandit: fixed a B311 (`random` → deterministic tip rotation).
- 713 tests pass. See `RELEASE_READINESS.md`.

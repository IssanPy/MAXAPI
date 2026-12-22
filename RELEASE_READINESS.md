# MAXAPI v0.1.1 — Release Readiness Report

**Verdict: READY for public release.**

## Changes since v0.1.0

- 714 tests (dedup coverage test added)
- Guided flow stops after import + plan (no auto-scan)
- Auth profiles prompt for bearer/API-key/basic credential (masked)
- Scope host required in 05. Rate/timeout/workers prompts. Pre-scan summary + confirm gate.
- Friendlier errors — `_friendly_msg()`, no raw tracebacks
- Strict assessment-ID guard — "Run 01 first" instead of FK error
- `maxapi update` — updates from GitHub main (pip, argv-based, no shell, 300s timeout)
- Config-digest-aware checkpoint paths
- HistoryRecord records execution_count + finding_count per run
- Cross-compare mode sends both identities (BOLA + BFLA real)
- Evidence baseline attachment for BOLA cross-compare
- Library YAMLs ship in wheel (`maxapi/test_library/cases/`)
- Health check uses in-package library fallback (no degraded after pip install)
- weasyprint pin: >=70.0,<71 (drops 6 advisories from 61.2)
- pydyf>=0.11,<1 explicit direct dependency

## Security audit (final)

| Check | Result |
|---|---|
| test_security.py | 8/8 passed |
| bandit -ll | 0 High / 0 Medium (13 Low = intentional try/except/pass resilience — documented in SECURITY.md) |
| pip-audit | 0 CVEs except 1 documented exception (Pillow 13.0.0 CVE-2026-137940 — no fix exists, MAXAPI doesn't call ImageMath, transitive via weasyprint, CVSS Medium/local, review 2027-01-06) |
| gitleaks --log-opts="--all" | 0 leaks |
| clean-venv `pip install .` | weasyprint 70.0, `maxapi version` works, `maxapi health` = READY (19 YAMLs from in-package cases/), pip-audit only Pillow |
| scope guard | refuses without --scope-host; method allowlist; DNS/IP range |

## Known limitations

- DNS rebinding: guard-time pin only (TOCTOU window documented)
- No blind / OAST / time-based injection
- GraphQL: regex normalizer
- WebSocket / gRPC: out of scope for v0.1.x
- Coverage = execution coverage, not vulnerability coverage

## Recommendation

**READY for public release.** Both v0.1.0 blockers closed. Ship.

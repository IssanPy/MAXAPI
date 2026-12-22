# MAXAPI

**Automated API security assessment — locally, honestly, deterministically.**

## Why

Enterprise API security tools want your spec, your auth, your findings on their cloud. MAXAPI is the opposite — runs on your machine, every finding has evidence, every limitation is documented. Automated verification stops at POTENTIAL. CONFIRMED needs a human with a reason.

## Quick start

    pip install git+https://github.com/IssanPy/MAXAPI.git
    maxapi migrate
    maxapi

Menu: 01 import → 03 auth → 05 execute → 08 findings → 09 report.
CLI: `maxapi assess --name X --format openapi --file spec.json`

## What it does

- **Import** — Postman, OpenAPI, HAR, Insomnia, CSV, cURL, GraphQL
- **Plan** — 19 test cases, all 10 OWASP API Top 10:2023, 4 profiles L1-L4
- **Execute** — scope guard, rate limiter, checkpoints, evidence SHA-256, non-destructive
- **Verify** — PASSED / POTENTIAL / INCONCLUSIVE. CONFIRMED needs human review.
- **Report** — HTML, PDF, JSON, CSV, manual-plan
- **History** — run records with counts + timestamps

## Honest

1. Every source item accounted for (100% reconciliation)
2. Every finding has evidence (request, response, assertion, hash)
3. No finding CONFIRMED without a human
4. Every failure has a message + hint
5. Every run is recorded
6. Limitations documented in report + README + SECURITY.md

## Known limitations

- DNS rebinding: guard-time pin only
- No blind / OAST / time-based injection
- GraphQL: regex normalizer
- WebSocket / gRPC: out of scope for v0.1.x
- Coverage = execution coverage, not vulnerability coverage

## Security

- 0 bandit High / Medium (13 Low = intentional try/except/pass resilience)
- pip-audit: 1 documented exception (Pillow CVE-2026-137940)
- gitleaks: 0 leaks
- Scope guard: no requests without --scope-host
- Non-destructive payloads by design

## CLI

    maxapi | version | health | migrate | update
    maxapi assess --name X --format Y --file Z
    maxapi inventory | plan | coverage | report <id>
    maxapi history | findings <id>
    maxapi confirm <fid> --reason "..." | dismiss <fid> --reason "..."
    maxapi env-diff <a> <b> | guide

## Dev

    python -m pytest tests/ -q       # 714 passed
    bandit -r maxapi/ -f screen      # 0 High / 0 Medium
    pip-audit | gitleaks detect --source . --log-opts="--all"

## License

See LICENSE. History: CHANGELOG.md.

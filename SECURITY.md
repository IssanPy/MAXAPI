# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| 0.1.x   | yes — active |

## Reporting a vulnerability

MAXAPI is a security assessment tool. If you find a security issue in MAXAPI
itself (not in a target you're assessing), please report it responsibly:

- Open a GitHub issue marked `[SECURITY]` in the repository
- Or contact the maintainers directly

Do not file public issues for vulnerabilities that affect the tool's
security properties (scope guard, secret handling, path validation, etc.)
until a fix is available.

## Threat model — what MAXAPI defends against

MAXAPI is designed to be used by **authorized security professionals** against
**authorized targets**. Its security properties are:

1. **Never send an out-of-scope request.** The ScopeGuard is mandatory —
   Executor refuses to construct without an explicit ScopeConfig.
2. **Never expose secrets.** Credentials are references (env:, keyring:,
   file:), never raw values. Redaction happens at capture time. Reports show
   only `secret_ref_present` bool, never the value.
3. **Never auto-confirm vulnerabilities.** Automated verification emits
   POTENTIAL. CONFIRMED requires human review via `confirm_finding()`.
4. **Never destructively scan.** Mutating methods (POST/PUT/PATCH/DELETE) are
   NOT in the default allowed_methods. The tester must explicitly opt in.
5. **Never inject via SQL.** All queries use SQLAlchemy parameterized API.
   No raw f-string SQL — verified by `test_no_raw_sql_string_interpolation`.
6. **Never escape the evidence directory.** Path traversal in assessment_id
   is rejected. Verified by `test_evidence_store_rejects_path_traversal`.
7. **Never execute arbitrary code.** No eval/exec/compile. No pickle.
   No shell=True subprocess. Verified by security regression tests.

## What MAXAPI does NOT defend against

MAXAPI is not a sandbox. It does not defend against:

- **Malicious target responses** — a hostile target could send a huge body
  (capped at 5 MB by default) or slow responses (timeouts enforced). The
  attacker is assumed to be a **target**, not the operator.
- **Compromised credentials** — MAXAPI reads env vars / keyring entries;
  the security of those sources is the operator's responsibility.
- **A malicious operator** — MAXAPI is designed to be run by authorized
  professionals; there is no separation of privilege within the process.

## Known limitations (documented, not hidden)

### DNS rebinding protection — partial

**Location:** `maxapi/executor/scope_guard.py`

**Current:**
- Host allowlist (primary, strong)
- Optional IP range check at guard time (`allowed_ip_ranges`)
- **No IP pinning** across the check-and-connect window

**Impact:** a race window exists where DNS could return a different IP
between the guard check and the httpx request. Low severity — the host
allowlist is the effective control.

**Fix path (post-1.0):** custom httpx transport that resolves DNS once and
connects to the pinned IP.

### Six OWASP API Security Top 10 categories NOT_IMPLEMENTED

**Categories:** API3, API4, API6, API7, API9, API10.

**What MAXAPI does:** every report has a "Manual Testing Requirements"
section listing these 6 categories with recommendations. The report does not
claim comprehensive coverage.

**What MAXAPI does NOT do:** automatically test these 6 categories. If you
need full OWASP coverage, use MAXAPI for the 4 implemented categories and
perform manual testing for the other 6.


## Dependency CVE status (as of 2025-12-18)

`pip-audit --local` reports 4 known vulnerabilities in **weasyprint 61.2**:

- **PYSEC-2026-2034** (fix: 68.0)
- **PYSEC-2026-3412** (no fix listed)
- **PYSEC-2026-3940** (fix: 70.0)
- **PYSEC-2026-4311** (fix: 70.0)

### Why we have not bumped weasyprint yet

- WeasyPrint 61.2 pins `pydyf<0.11`; upgrading to 68.x or 70.x changes the
  `pydyf` API surface, and would require re-validating the PDF renderer.
- MAXAPI generates HTML **from its own Jinja2 template**, not from
  user-supplied HTML. WeasyPrint's CVEs affect rendering of *untrusted*
  HTML/CSS/SVG. MAXAPI's threat model does not include untrusted HTML
  as weasyprint input.
- The risk is therefore low for MAXAPI's use case — but **not zero**. If a
  future change ever renders user-supplied HTML to PDF, weasyprint must be
  upgraded.

### Fix path

Upgrade weasyprint to 70.x + drop the pydyf pin + re-test PDF rendering
in `tests/test_reporting.py::test_pdf_renderer_produces_pdf`. Scheduled for
v1.0 (post-0.1.0 hardening).

### pytest CVEs

`pytest` was bumped from 8.4.2 to >=9.0.3 to fix PYSEC-2026-1845. pytest is
a dev-only dependency — it does not ship in runtime environments.

---

## v0.1.0 — security posture (M15–M23)

- `tests/test_security.py`: 8/8 pass. bandit: 0 High, 0 Medium, 5 Low (2 B110, 1 B112, 2 B105 false-positives on enum strings — left visible, not suppressed). pip-audit: 6 weasyprint CVEs (PDF renderer only; upgrade ≥70.0 recommended).
- Scope guard: host + method allowlist + forbidden-path + DNS/IP-range check; refuses without explicit scope. DNS-rebinding TOCTOU window remains (documented).
- Automated findings are POTENTIAL only — `confirm`/`dismiss` require a human `--reason`.
- See `RELEASE_READINESS.md`.

---

## Accepted dependency exception (review by 2027-01-06)

**Pillow 13.0.0 — CVE-2026-137940** (ImageMath INT32_MIN divide by -1).
No fixed release exists as of this writing (13.0.0 is latest). MAXAPI does
not call `ImageMath`; Pillow is used only transitively by `weasyprint` for
PDF rendering. CVSS Medium, local attack vector. Remove this exception when
a fixed Pillow ships.

## Bandit Low findings (13 total)

All 13 Low findings are `B110` (`try/except/pass`) or `B112`
(`try/except/continue`) — defensive resilience guards around non-critical
operations (checkpoint fallback, history finalize, finding creation, menu
file writes). These are intentional: a failure in these paths must not
abort an in-progress security scan. No High or Medium findings exist.

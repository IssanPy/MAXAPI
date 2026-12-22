# Internal VAPT of the hosted operations console: scope

Owner: Ravi Chilukuri, Zensar Technologies (product owner and release approver). Version 2, 3 November 2026
(release 230). Internal. Prepared for the InfoSec team's request of 16 October 2026.

The test console is `https://d1nk85zt10kwfx.cloudfront.net` (green) on release 230 (commit 27b03093).
Names in angle brackets are filled in at kick-off, in the handover sent through InfoSec (never in git): `<tester1-email>`, `<tester2-email>`,
`<infosec-lead>`, `<owner-contact>`, `<test-instance-id>`, `<rds-endpoint>`, `<region>`.

## 1. Objectives

1. Find vulnerabilities in the console's web application and API that a signed-in or anonymous person could use:
   authentication, session handling, authorisation between roles, isolation between clients, injection, file
   handling, server-side request forgery, model prompt injection and data leakage through model calls.
2. Check the hosting configuration from the inside: the server (read only, through Session Manager), the database
   (read-only role), the edge (CloudFront, AWS WAF) and the outbound controls.
3. Confirm the controls in `ARCHITECTURE.md` section 5 work as described, and report where they do not.

## 2. In scope

| Target | Detail |
|---|---|
| Test console (green) | `https://d1nk85zt10kwfx.cloudfront.net` (the second CloudFront address), release 230. Reset before the test: demo data only, nothing from production. 8 console processes on Amazon RDS for PostgreSQL. |
| Console API | Every route in `api-endpoints.csv` (1,954 routes): `/api/v1/...`, `/scim/v2/...`, `/dp/v1/...`, `/sim/...`, `/healthz`, the static pages. The Postman collection covers all of them. |
| Sign-in | The pen-test Cognito user pool's hosted sign-in and the console's OIDC flow (`/api/v1/auth/sso/*`, `/sso/callback`), MFA, session lifetime and revocation. The pool is the test server's own: brute force, lockout and MFA bypass tests against the testers' own accounts are in scope there. Not Cognito's own infrastructure. |
| Server (green) | Read-only review through AWS Systems Manager Session Manager with the tester role: configuration, file permissions, listening services, nginx, squid allow-list, systemd units, logs. No changes, no service restarts, no package installs. |
| Database | Read-only connection with IAM database authentication as `cis_readonly` (grants, roles, TLS, encryption, data classification). No writes, no bulk export. |
| Edge | AWS WAF rule behaviour and logging, CloudFront headers and TLS, origin lock-down (direct calls to the server's address must fail). |
| Outbound controls | Whether the console can be made to call hosts outside the allow-list (SSRF through integrations, webhooks, model endpoints, URL fields). |
| Source code | The source archive produced by the owner (section 8): read for code review and to confirm findings. |

## 3. Out of scope

- **Production (blue)** and the main CloudFront address, unless the owner agrees in writing for a named test and
  window. Production's database is SQLite on blue's own disk; the database in section 2 is the test server's.
- **Denial of service** and volumetric testing: load tests, floods, slow-loris, resource exhaustion, large-upload
  floods, password spraying against the production user pool.
- **Third-party services themselves**: AWS (CloudFront, WAF, Cognito, Bedrock, RDS, S3, Secrets Manager, KMS, SSM),
  model providers, GitHub, integration vendors. Testing how the console uses them is in scope; attacking their
  infrastructure is not.
- **Social engineering** of staff, phishing, physical access.
- **Other AWS accounts and Regions**, the lab-builder role and lab environments, the owner's Mac console.
- Changing AWS account settings, IAM, security groups or WAF rules.
- Any real client data. The test console holds demo data only; if a tester finds something that looks like real
  client data, stop and tell the owner (section 4.4).

## 4. Rules of engagement

### 4.1 Windows

- Testing runs in agreed windows, `<start date>` to `<end date>`, `<hours and time zone>`. The servers may be stopped
  out of hours by the schedule (`terraform/schedule.tf`); the owner keeps green running during the windows.
- Tell the owner before any test that may slow the server: fuzzing a whole route group, upload tests, long scans.

### 4.2 Rate limits

- Keep below **10 requests a second per tester** and one scanner per tester at a time.
- The WAF blocks an address after 40,000 requests in 5 minutes (HTTP 429); the console limits each person to 1,200 API
  requests a minute and each address to 8,000, and sign-in more tightly. A 429 is expected behaviour, not a finding.
- Give the owner the testers' source addresses before the first window, so blocks can be told apart from attacks.
  The owner does not add allow-list rules for testers: testing goes through the same WAF as everyone.

### 4.3 Contacts

| Role | Name | Contact |
|---|---|---|
| Owner and approver | Ravi Chilukuri | `<owner-contact>` |
| InfoSec lead | `<infosec-lead>` | `<infosec-contact>` |
| Testers | `<tester1-name>`, `<tester2-name>` | `<tester1-email>`, `<tester2-email>` |

### 4.4 Stop conditions

Stop testing and call the owner at once when:

- a test reaches production (blue), another AWS account or a third party's systems;
- real client data or a real secret (a key, a password, a token) is seen anywhere;
- remote code execution, an authentication bypass or access to another client's data is confirmed (report it the
  same day; do not explore further);
- the test console stops answering or shows errors for other people;
- GuardDuty, Security Hub or the owner raises an alert the testers did not expect.

### 4.5 Data handling

- Demo data only (the demo clients `northwind-bank` and `contoso-retail`, made-up people and estates).
- Keep evidence (requests, screenshots, outputs) on InfoSec's own systems, encrypted, and delete it 90 days after the
  retest. Do not put tokens or session values in reports: show the first few characters only.
- Session tokens, IAM database tokens and Session Manager sessions are personal: do not share them between testers.

## 5. Accounts

### 5.1 The constraint

The console keys a person by e-mail address: one person has one role and belongs to one client at a time
(`controlplane/db.py` table `users`, `controlplane/access/invite.py`: someone of another client is refused). Two
tester addresses cannot hold all four roles in two clients at the same time. Plus-addressing or made-up variants of a
tester's address are not used.

### 5.2 The matrix: covered in phases

Each tester gets one sign-in in the pen-test user pool. The owner moves both testers through four phases, and through
them twice with the clients swapped (round B). In phases 1 to 3 the two testers sit in different clients, so every
phase also gives a pair for cross-client tests; in phase 4 both are platform admins, which also lets them test the
two-person rule.

| Phase | Role | Round A: tester 1 | Round A: tester 2 | Round B: tester 1 | Round B: tester 2 |
|---|---|---|---|---|---|
| 1 | Viewer | northwind-bank | contoso-retail | contoso-retail | northwind-bank |
| 2 | Operator | northwind-bank | contoso-retail | contoso-retail | northwind-bank |
| 3 | Client admin | northwind-bank | contoso-retail | contoso-retail | northwind-bank |
| 4 | Platform admin | every client | every client | (not repeated) | (not repeated) |

At the end, each tester has held each role in each demo client: 2 testers x 4 roles x 2 clients.

The owner runs, on the Mac, from the repository folder (always a dry run first):

```
controlplane/deploy/aws-host/vapt-accounts.sh --dry-run <tester1-email> <tester2-email>
controlplane/deploy/aws-host/vapt-accounts.sh --phase 1 <tester1-email> <tester2-email>
```

It creates each tester's sign-in in the pen-test pool (`invite.sh --sign-in-only`: an invitation e-mail with a
temporary password; MFA set up at the first sign-in), makes them platform admins in phase 4 (`set-role.sh`, through
SSM, audited), and prints the client and role to set in the console's Users & roles for phases 1 to 3. A role change
ends the tester's sessions; they sign in again. At the end the owner removes both testers (sign-ins switched off,
nothing deleted).

### 5.3 Other access

| Access | How | Granted by |
|---|---|---|
| Server (green), read only | Session Manager with the tester IAM role `vapt_ssm` (Terraform output `vapt_ssm_role_arn`), limited to the test server by its tag. No SSH. | Owner, for the test windows |
| Database, read only | IAM database authentication as `cis_readonly` (`controlplane/deploy/aws-host/sql/readonly_role.sql`), TLS `verify-full`, through a Session Manager port forward (the database has no public address). | Owner |

`WALKTHROUGH.md` has the commands.

## 6. What the testers get

| Item | File |
|---|---|
| This scope | `SCOPE.md` |
| Endpoint list (method, path, module, auth, permission, summary) | `api-endpoints.csv`, `api-endpoints.md` |
| Postman collection (bearer `{{token}}`, `{{baseUrl}}`, `{{tenant_id}}`, sign-in folder, sample bodies) and its environment | `postman_collection.json`, `vapt_environment.postman_environment.json` |
| Low-level architecture, data flows, third parties, controls | `ARCHITECTURE.md` |
| Walkthrough: sign-in, features, token for Postman, SSM, database | `WALKTHROUGH.md` |
| Source archive of the tested release | produced by the owner, below |
| The security posture and earlier scan results | `docs/SECURITY_POSTURE.md` |

The source archive is made by the owner from the commit the test console runs, and shared through InfoSec's own
file exchange (never e-mail):

```
git archive --format=zip --prefix=console-src/ -o console-src-230.zip 27b03093
shasum -a 256 console-src-230.zip
```

`git archive` takes only what is committed: no local settings, databases, keys or `var/` folder.

## 7. Reporting

One report per round, plus a same-day note for anything Critical or High.

For each finding:

- id, title, severity, CVSS 3.1 vector and score;
- affected route, page or component (the method and path as in `api-endpoints.csv`), role and client used;
- steps to reproduce, with requests and responses (tokens shortened);
- impact in plain words;
- suggested fix;
- evidence references.

### Severity

| Severity | CVSS 3.1 | Examples | Owner's target to fix |
|---|---|---|---|
| Critical | 9.0-10.0 | Remote code execution, authentication bypass, another client's data readable | 2 working days |
| High | 7.0-8.9 | Privilege escalation between roles, stored XSS, SSRF to internal addresses | 5 working days |
| Medium | 4.0-6.9 | Missing check on a low-value route, information disclosure | 20 working days |
| Low | 0.1-3.9 | Hardening, verbose messages | Next planned release |
| Informational | 0 | Observations, defence in depth | As agreed |

Known items a scanner will report (accepted, with reasons) are in `docs/SECURITY_POSTURE.md` section 13 and
`tools/security/accepted.yaml`; report them only if the tester can show more impact.

## 8. Retest

Fixes reach the test console through the normal release process (a pull request, CI, review, the integration
channel). The owner sends the release number and the list of fixed findings. The testers retest those findings
within 10 working days, with the same accounts, and update the report: fixed, partly fixed or not fixed. A finding
is closed when the retest shows it fixed.

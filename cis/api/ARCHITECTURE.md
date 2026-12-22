# Hosted console: low-level architecture for the internal VAPT

Owner: Ravi Chilukuri, Zensar Technologies. Version 1, 17 October 2026. Internal.

This describes the hosted operations console on AWS as built by the Terraform in
`controlplane/deploy/aws-host/terraform/` and the server tool `controlplane/deploy/aws-host/host/cis_host.py`. It is
the reference for the testers named in `SCOPE.md`. The wider posture is in `docs/SECURITY_POSTURE.md`; operations are
in `docs/HOSTED_INSTANCE.md` and `docs/PRODUCTION_SERVER.md`.

Placeholders in angle brackets (`<rds-endpoint>`) are given to the testers at kick-off.

## 1. Components

**For this test the roles are the other way round** (docs/hosted/VAPT_ON_GREEN.md): green, behind the second address,
is the test server, reset to demo data only, with its own IAM role, settings, key ring, user pool and release channel;
blue holds the fixed address and is production (one console process on SQLite). Read "green" for the test server and
"blue" for production in the diagrams below, which show the layout after the production move.

Two Ubuntu 24.04 servers in one VPC, blue and green. Green holds the fixed address and is production: 8 console
processes on one Amazon RDS for PostgreSQL database. Blue is the test (integration) environment: one console process
on SQLite, synthetic demo data only, its own settings secret, key ring and release channel. Each server has its own
CloudFront distribution in front of it; both distributions use the same AWS WAF web ACL.

```mermaid
flowchart LR
  user["Tester browser / Postman"] -->|"HTTPS, TLS 1.2+"| cfB["CloudFront: second address (blue, test)"]
  user -.->|"out of scope unless agreed"| cfG["CloudFront: main address (green, production)"]
  waf["AWS WAF web ACL<br/>managed rules + rate limit"] --- cfB
  waf --- cfG
  cfB -->|"HTTP or HTTPS + X-Origin-Verify"| blue
  cfG -->|"HTTP or HTTPS + X-Origin-Verify"| green
  user -->|"OIDC sign-in, MFA"| cognito["Amazon Cognito<br/>pen-test user pool"]

  subgraph vpc["VPC 10.72.0.0/24"]
    subgraph pub["Public subnet 10.72.0.0/25"]
      blue["Blue EC2 (test)<br/>nginx :80/:443<br/>console 127.0.0.1:8800<br/>SQLite"]
      green["Green EC2 (production)<br/>nginx<br/>console 127.0.0.1:8801-8808"]
      vpce["SSM interface endpoints"]
    end
    subgraph dbnet["Private DB subnets, two zones, no route out"]
      rds[("RDS PostgreSQL 16<br/>KMS, TLS forced")]
    end
  end
  green -->|"5432, verify-full"| rds
  blue --> vpce
  green --> vpce
  blue -->|"squid allow-list"| ext["Model providers, integrations, AWS APIs"]
  green -->|"squid allow-list"| ext
  blue --> s3[("S3 store bucket<br/>releases, backups")]
  green --> s3
  blue --> sm["Secrets Manager<br/>settings, key ring, model keys"]
  green --> sm
  blue --> bedrock["Amazon Bedrock<br/>with guardrail"]
  green --> bedrock
```

On each server:

| Process | Listens on | Reached by | Notes |
|---|---|---|---|
| nginx | 80, and 443 with origin TLS | CloudFront's origin-facing prefix list only (security group) | Checks the secret `X-Origin-Verify` header first; body limit as the console's (`host/files/nginx-cis.conf`) |
| Console (FastAPI, uvicorn) | 127.0.0.1:8800 on blue; 127.0.0.1:8801-8808 on green | nginx | Checks the origin header again; one process per person on green (`hash $http_authorization`) |
| Model gateway (LiteLLM) | 127.0.0.1, a free port | the console | Optional; routes model aliases to providers |
| Ollama (small local model) | 127.0.0.1:11434 | the console | Optional; model downloads through proxy port 3129 |
| squid (outbound proxy) | 127.0.0.1:3128, 127.0.0.1:3129 | the console's service user; Ollama's user | Allow-list, log or enforce mode (`host/cis_egress.py`) |
| nftables host firewall | | | Logs or refuses direct connections that bypass the proxy |
| SSM agent | outbound only | AWS Systems Manager | The only administrative access; no SSH daemon, no key pair, no port 22 |

## 2. Data flows

### 2.1 Sign-in: OpenID Connect, authorisation code with PKCE

The browser makes the PKCE verifier and keeps it in the tab's `sessionStorage`. The console exchanges the code
server-side with the app client's secret, checks the ID token (signature against the pool's JWKS, issuer, audience,
nonce), and returns its own opaque session token (`ses_...`). Cognito's tokens never reach the page.

```mermaid
sequenceDiagram
  autonumber
  participant B as Browser (console page)
  participant C as Console API
  participant P as Cognito hosted sign-in (pen-test pool)
  B->>B: make PKCE verifier, S256 challenge (web/src/sso.tsx)
  B->>C: POST /api/v1/auth/sso/start {email, code_challenge, return_to}
  C-->>B: authorize_url, state (state and nonce kept server-side)
  B->>P: GET /oauth2/authorize?response_type=code&code_challenge=...&state=...
  P->>P: password, then TOTP code (MFA required)
  P-->>B: 302 /sso/callback?code=...&state=...
  B->>C: POST /api/v1/auth/sso/callback {code, state, code_verifier}
  C->>P: POST /oauth2/token (code, verifier, client secret)
  P-->>C: ID, access and refresh tokens
  C->>C: verify ID token, look up the person (users table), JIT rules, personas
  C-->>B: console session token ses_... (only its SHA-256 is stored)
  B->>B: sessionStorage["cp.token"] = ses_...
  loop every ten minutes
    C->>P: refresh: is the person still enabled?
  end
```

Sessions last at most 8 hours and end after 30 minutes idle. Key approvals and settings changes ask for a recent
sign-in (step-up, `controlplane/access/stepup.py`).

### 2.2 An API request

```mermaid
sequenceDiagram
  autonumber
  participant B as Browser or Postman
  participant E as CloudFront + WAF
  participant N as nginx
  participant A as Console (FastAPI)
  participant D as Database (SQLite on blue)
  B->>E: HTTPS GET /api/v1/... Authorization: Bearer ses_...
  E->>E: WAF: IP reputation, anonymous IP, rate per address, common, bad inputs, Linux, SQLi, size rules
  E->>N: adds X-Origin-Verify, CloudFront-Viewer-TLS, X-Forwarded-For
  N->>N: origin header check, body limit
  N->>A: proxy to 127.0.0.1:8800
  A->>A: middleware: origin header, TLS 1.2+ check, body limit, rate limits, security headers
  A->>A: current_user (session digest lookup), presenter guard, require(user, perm, tenant)
  A->>D: tenant-scoped query (SQLAlchemy Core)
  A->>A: Service.audit for every change (hash chain)
  A-->>B: JSON, with HSTS, CSP, X-Frame-Options DENY, no-store
```

### 2.3 Model calls

Every model call goes through the console's routing and governor: the client's data-residency and third-party
switches decide which providers it may use (`controlplane/models/governor.py`, `controlplane/models/providers.py`).
Run records are redacted before they are stored (`factory/redact.py`). Each call records the prompt id and version
it used (`factory/prompts.py`).

```mermaid
flowchart TB
  agent["Agent run, help assistant, analysis"] --> route["Model routing: alias t1-slm / t2-open / t3-frontier<br/>factory/agents/backends.py"]
  route --> gov{"Governor: is this provider allowed<br/>for this client? budget?"}
  gov -->|no| rules["Refused before any network call;<br/>run continues on rules"]
  gov -->|yes| which{"Back end"}
  which --> bed["BedrockBackend<br/>Converse with guardrailIdentifier"]
  which --> ant["AnthropicBackend<br/>provider API"]
  which --> az["OpenAICompatBackend<br/>Azure AI Foundry / Azure OpenAI"]
  which --> orr["OpenRouterBackend<br/>third-party router, off unless the client allows"]
  which --> lite["LiteLLMBackend<br/>model gateway on 127.0.0.1"]
  which --> oll["OllamaBackend / vLLM<br/>on the server, 127.0.0.1"]
  lite --> bed
  lite --> ant
  lite --> az
  bed --> proxy["squid allow-list"]
  ant --> proxy
  az --> proxy
  orr --> proxy
  proxy --> aws["Amazon Bedrock in bedrock_region<br/>guardrail: content, PII, grounding;<br/>invocation logs to CloudWatch"]
  proxy --> prov["Provider endpoints over HTTPS"]
```

The server's IAM role may call a Bedrock text model only with the guardrail (`bedrock:GuardrailIdentifier` condition,
`terraform/bedrock.tf`). The guardrail blocks AWS keys, anonymises passwords, card and social security numbers, and
applies content filters and contextual grounding. Embedding and rerank calls for client knowledge return vectors, not
text, so they carry no guardrail.

### 2.4 Integrations and outbound traffic

```mermaid
flowchart LR
  console["Console, model gateway, lab tools,<br/>sandbox worker"] -->|"HTTPS_PROXY 127.0.0.1:3128"| squid["squid<br/>allow-list by host name"]
  squid -->|"on the list"| out["ITSM and chat integrations,<br/>model providers, Cognito, STS, S3, Bedrock,<br/>package indexes"]
  squid -.->|"not on the list: logged (log mode) or refused (enforce)"| logs["/var/log/squid/cis-refused-*.log"]
  console -.->|"direct connection"| nft["nftables: logged or refused"]
  inbound["Vendor webhooks: Slack, request forms, alert sources,<br/>ITSM business rules, billing"] -->|"through CloudFront and WAF"| verify["Self-authenticating routes:<br/>HMAC or per-source token, constant-time compare"]
```

In enforce mode the security group also limits egress to HTTPS, HTTP, DNS to the VPC resolver and NTP
(`terraform/egress.tf`). The allow-list accepts host names only, never addresses, and refuses wildcards over shared
suffixes. A platform admin may add entries (`PUT /api/v1/hosting/egress`, step-up, audited).

### 2.5 Backups and releases

```mermaid
flowchart LR
  subgraph ci["GitHub Actions (private repository)"]
    pr["Pull request, CI, review"] --> main["main"]
    main --> build["integration.yml: build the bundle once<br/>sha256 in its manifest"]
  end
  build -->|"OIDC role, write releases/channels/integration/ only"| bucket[("S3 store bucket<br/>SSE-S3, TLS only, versioned")]
  bucket -->|"release.yml after the approver: releases/latest.json"| bucket
  bucket -->|"updater timer, every few minutes: check pointer and every file's hash"| server["Server: install, health check,<br/>roll back by itself if unhealthy"]
  server -->|"daily 10:30 UTC: backups/ (blue: backups-integration/)"| bucket
  server -->|"status files"| bucket
```

GitHub signs in to AWS with OIDC (`terraform/github_oidc.tf`): no access keys; each role writes one channel's
objects only. Backups are kept 35 days. CloudTrail data events record every object read and write in the bucket.

## 3. Infrastructure

| Resource | Terraform | Settings that matter for testing |
|---|---|---|
| VPC `10.72.0.0/24`, one public subnet `10.72.0.0/25`, two private DB subnets | `network.tf` | Default security group admits nothing; VPC flow logs on (`logging.tf`) |
| Server security group | `network.tf`, `origin_tls.tf`, `egress.tf` | In: TCP 80 (and 443 with origin TLS) from the CloudFront origin-facing prefix list only. Out: all (log mode) or HTTPS, HTTP, DNS, NTP (enforce) |
| DB security group | `rds.tf` | In: 5432 from the console servers' group only |
| Endpoint security group, SSM interface endpoints | `endpoints.tf` | 443 from the servers |
| EC2 blue (`aws_instance.server`), green (`aws_instance.green`) | `instance.tf` | Ubuntu 24.04, IMDSv2 required (hop limit 1), encrypted gp3 root volume, own IAM role, no key pair |
| Elastic IPs: the fixed address and the second address | `instance.tf` | The fixed address moves to the live server; outbound calls leave from it |
| CloudFront x2 (main and second address) | `cdn.tf` | Redirect to HTTPS; `/assets/*` cached; security response headers policy (HSTS, frame-ancestors 'none'); origin header `X-Origin-Verify` |
| AWS WAF web ACL (both distributions) | `waf.tf` | IP reputation, anonymous IP, rate per address (40,000 per 5 minutes by default, `waf_rate_limit`), Common, Known bad inputs, Linux, SQLi, file-route and large-body rules; logs to `aws-waf-logs-*` |
| Cognito user pools: the main pool and the pen-test pool | `auth.tf` (pen-test pool behind `pentest_user_pool`) | Admin-created users only, MFA (TOTP) on, passwords of 14+ characters, code flow only, scopes openid email profile, access and ID tokens 60 minutes, refresh 12 hours |
| RDS PostgreSQL 16 (green) | `rds.tf` | Multi-AZ, KMS key of its own (rotated), `rds.force_ssl`, master password managed by RDS in Secrets Manager, deletion protection; IAM database authentication for the read-only role |
| S3 store bucket | `storage.tf` | SSE-S3, public access blocked, TLS 1.2+ only, versioning, lifecycle |
| S3 trail bucket, edge-logs bucket | `audit.tf`, `logging.tf` | KMS (audit key) for the trail; SSE-S3 for edge logs; 90 days |
| Secrets Manager: settings, key ring, model keys, integration settings and key ring, origin TLS, Azure sign-in | `secrets.tf`, `integration.tf`, `origin_tls.tf`, `labs.tf` | Copied at start to a root-only file in `/run` (tmpfs); never on disk |
| KMS keys: audit key, database key | `audit.tf`, `rds.tf` | Rotation on, 30-day deletion window |
| CloudWatch log groups: WAF, Bedrock invocations, RDS, DNS queries, management trail | `waf.tf`, `bedrock.tf`, `rds.tf`, `audit.tf`, `account_checks.tf` | 365 days (Bedrock 90) |
| CloudTrail: data events on the bucket; management trail with the account checks | `audit.tf`, `account_checks.tf` | |
| GuardDuty (console's Regions) | `guardduty.tf` | |
| Security Hub (Foundational, CIS), AWS Config, CIS alarms | `account_checks.tf` | On with `--account-checks on` |
| Bedrock guardrail and invocation logging | `bedrock.tf` | |
| SSM patch scan and inventory | `patching.tf` | |
| EventBridge Scheduler start and stop | `schedule.tf` | Servers may be stopped out of hours: agree test windows |
| Tester role for Session Manager (`vapt_ssm`) | added for this test | Scoped by instance tag to the test server |

## 4. Third parties

| Party | What for | Data sent | Where configured |
|---|---|---|---|
| Amazon Web Services | Hosting, edge, WAF, sign-in, storage, secrets, keys, logs, threat detection | Everything the console holds (demo data on blue) | `controlplane/deploy/aws-host/terraform/` |
| Amazon Bedrock | LLM provider for text generation (with the guardrail), embeddings and rerank | Prompts and answers; documents for client knowledge | `bedrock.tf`, `factory/agents/backends.py` (BedrockBackend) |
| Frontier model provider API (direct) | LLM provider | Prompts and answers, after redaction of stored records | `controlplane/models/providers.py`, model keys secret |
| Azure AI Foundry / Azure OpenAI | LLM provider, when a client chooses it | Prompts and answers | `controlplane/models/azure.py` |
| OpenRouter | Third-party model router; off unless the client allows third-party models | Prompts and answers | `controlplane/models/providers.py` |
| Ollama, vLLM, LiteLLM gateway | On the server itself (127.0.0.1) | None leaves the server | `controlplane/models/local.py`, `controlplane/models/config.py` |
| GitHub | Source, CI, release build; OIDC to AWS | Source code; no data | `.github/workflows/`, `github_oidc.tf` |
| Integration vendors (ITSM, chat, request forms, alert sources, billing) | Per client, when configured | What each integration needs | Console > Integrations; allow-list entries derived from them |
| Ubuntu archive, Python package index | Patching and installs | None | `host/install.sh`, `patching.tf` |

## 5. Security controls and where they are implemented

| Control | Where |
|---|---|
| Edge TLS, HTTPS redirect, response security headers | `terraform/cdn.tf` |
| WAF managed rules, rate limit, size rules, logs | `terraform/waf.tf` |
| Origin lock-down: CloudFront prefix list and secret origin header | `terraform/network.tf`, `terraform/cdn.tf`, `host/files/nginx-cis.conf`, `controlplane/hosting/__init__.py` |
| TLS 1.2+ for viewers (CloudFront-Viewer-TLS check), origin TLS | `controlplane/app.py`, `terraform/origin_tls.tf` |
| Sign-in: Cognito, MFA, invite-only, password policy, token lifetimes | `terraform/auth.tf` |
| OIDC code flow with PKCE, state, nonce; token verification | `controlplane/access/sso.py`, `controlplane/access/oidc.py`, `controlplane/web/src/sso.tsx` |
| Dev sign-in and demo seed refused in hosted mode | `controlplane/auth.py`, `controlplane/app.py` |
| Session tokens stored as digests; idle and absolute timeouts; revoke | `controlplane/access/sessions.py`, `controlplane/security.py` (`digest`) |
| Roles, permissions and tenant checks on every route | `controlplane/auth.py` (`PERMS`, `require`, `tenant_scope`), `controlplane/access/personas.py` |
| Step-up for key approvals and settings | `controlplane/access/stepup.py` |
| Dual authorization, just-in-time elevation, break-glass, access reviews | `controlplane/access/dual.py`, `elevation.py`, `breakglass.py`, `reviews.py` |
| Demo presenter restrictions | `controlplane/access/presenter.py` |
| Scoped, expiring API keys | `controlplane/access/apikeys.py` |
| SCIM bearer tokens | `controlplane/access/scim.py` |
| Data-plane request signatures | `controlplane/dp_api.py`, `factory/signing.py` |
| Webhook signatures and tokens (constant time) | `controlplane/gateway/api.py`; the list in `tools/security/dast_probe.py` (SELF_AUTH) |
| Rate limits (sign-in per address, API per caller) | `controlplane/ratelimit.py`, `controlplane/app.py` |
| Security headers, CSP, body size limit, error masking | `controlplane/app.py` |
| Safe parsing of XML and office files; archive member checks | `controlplane/safexml.py`, `controlplane/ooxml.py` |
| Stored secrets encrypted (Fernet key ring, rotation) | `controlplane/security.py`, `python -m controlplane rotate-keys` |
| Hash-chained audit trail | `controlplane/service.py` (`Service.audit`), `python -m controlplane verify-audit` |
| Model governor (residency, third-party switch, budget) | `controlplane/models/governor.py`, `controlplane/models/providers.py` |
| Bedrock guardrail on every generation call | `terraform/bedrock.tf`, `factory/agents/backends.py` |
| Redaction of personal data and secrets in run records | `factory/redact.py` |
| Agent guardrails and feature switches | `factory/guardrails.py`, `factory/controls.py` |
| Outbound proxy, allow-list, host firewall | `host/cis_egress.py`, `controlplane/hosting/egress.py`, `terraform/egress.tf` |
| Server hardening: IMDSv2, encrypted disk, no SSH, automatic updates | `terraform/instance.tf`, `host/install.sh`, `host/files/apt-*` |
| Admin access through Session Manager only | `terraform/instance.tf`, `terraform/endpoints.tf` |
| Secrets in Secrets Manager, copied to tmpfs at start | `terraform/secrets.tf`, `host/cis_host.py` (`render-env`) |
| Database: private subnets, TLS forced, KMS, IAM authentication | `terraform/rds.tf` |
| Bucket: encryption, TLS only, public access blocked, versioning | `terraform/storage.tf` |
| Logging: CloudTrail data events, flow logs, DNS query logs, WAF and edge logs | `terraform/audit.tf`, `terraform/logging.tf`, `terraform/waf.tf` |
| Threat detection and posture | `terraform/guardduty.tf`, `terraform/account_checks.tf` |
| Release integrity: one bundle, sha256 manifest, rollback | `tools/release/build_bundle.py`, `host/cis_host.py`, `docs/RELEASE_MANAGEMENT.md` |
| Repository guard and scans (secrets, dependencies, IaC, SAST, DAST) | `tools/release/guard_repo.py`, `tools/security/`, `.github/workflows/security.yml` |

Paths starting `terraform/` and `host/` are under `controlplane/deploy/aws-host/`.

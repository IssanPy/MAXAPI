# Walkthrough for the testers

Owner: Ravi Chilukuri, Zensar Technologies. Version 2, 3 November 2026 (release 230). Internal.

Read `SCOPE.md` first. Values in angle brackets come from the owner at kick-off.

## 1. First sign-in, with MFA

1. You get an invitation e-mail from the pen-test user pool: your e-mail address and a temporary password (valid
   7 days).
2. Open `https://d1nk85zt10kwfx.cloudfront.net`, choose **Sign in**, enter your e-mail. The console sends you to the hosted
   sign-in page.
3. Enter the temporary password, then choose your own: at least 14 characters, with upper and lower case, a number and
   a symbol.
4. Set up MFA: scan the QR code with an authenticator app (add it as "Other account"), enter the 6-digit code.
5. You land on the console's Home page. Every later sign-in asks for the password and a fresh code.

Lost the authenticator? Ask the owner to reset it (People tab, **Reset authenticator**); your password stays.

## 2. Roles, clients and switching

- You hold one role in one demo client at a time (`SCOPE.md` section 5). The owner moves you to the next phase; your
  sessions end with the change. Sign out and in again.
- The top bar shows who you are, your role and client. **Access** lists sessions (`/api/v1/access/sessions`) and can
  end them.
- As a **platform admin** (phase 4) you see every client: choose the client in the client picker in the top bar.
  The API takes the same choice as `?tenant=<client id>` on many routes, or the client id in the path
  (`/api/v1/clients/{tid}/...`).
- The two demo clients are `northwind-bank` and `contoso-retail`. A third, `fabrikam-health`, is there too and is in
  scope for isolation tests.

## 3. Where the main features are

| Area | Menu | Worth testing |
|---|---|---|
| Approvals of agent actions | Approvals | Who may approve; the two-person rule; step-up |
| Incidents, changes, problems, requests, housekeeping | Operations overview, Event hub, Runs, Service desk, CMDB & changes, Batch & housekeeping | Tenant isolation on lists and details; filters and search (injection) |
| Client settings | Client settings > Workflows, Connectors, Agents & models, Features & policy | Viewer and operator write attempts; autonomy raises |
| Clients and people | Clients & environments > a client > People | Inviting across clients; personas above your own role |
| Access | Access, Users & roles | Elevation, break-glass, API keys, single sign-on settings |
| Ticket analysis and documents | Clients & environments > a client > Knowledge > Ticket analysis, Documents & RAG | Uploads (type, size, archives, office files, XML), stored XSS in rendered content |
| Model use | Agents & models, the help assistant | Prompt injection, data from another client in answers, guardrail behaviour |
| Integrations and webhooks | Integrations; webhook routes in `api-endpoints.md` (self-authenticating) | SSRF through URL fields, signature checks, replay |
| Audit | Audit & compliance > Audit trail | Changes are recorded; export rights |
| Hosting | No page yet: the API only (platform admin) | The outbound allow-list (`PUT /api/v1/hosting/egress`) |

`api-endpoints.md` lists every route by module, with the permission its handler checks.

Coverage of the pack (release 230): 2,334 routes. All 863 that take a body have it written out. Every route has its
success answer documented: 1,907 with the answer the demo console gave (saved on each Postman request as an example,
and in `openapi.json` with a schema and headers), 427 where the demo console could not give one, each listed with the
reason in `api-endpoints.md` (mostly an object that only a multi-step flow creates). Every error answer has its JSON
shape. The examples come from demo data and are scrubbed: no keys, tokens or real e-mail addresses.

## 4. A token for Postman

Import `postman_collection.json` and `vapt_environment.postman_environment.json` into Postman and select the
environment **VAPT test console**. `baseUrl` is already the test console and `tenant_id` your client
(`northwind-bank`; the second tester sets `contoso-retail`). Every request then uses `Authorization: Bearer {{token}}`;
public, self-authenticating and data-plane routes are set to no auth.

The console keeps its session token in the browser tab's `sessionStorage`, under the key `cp.token`. It is not a
cookie. The token starts with `ses_`. There is no password route to the console itself: sign-in is single sign-on with
MFA, run by the browser. Two ways to get the token:

**From the browser (simplest).**

1. Sign in to the test console in your browser.
2. Open the developer tools (F12), **Console** tab, and run:

   ```
   sessionStorage.getItem("cp.token")
   ```

3. Paste the value into the environment's `token` (current value only, so it is not synced).

**From Postman (folder "0 Sign in").**

1. Set `tester_email` to your test e-mail and send **Start single sign-on (PKCE)**. It makes a PKCE verifier and keeps
   the `state` and the provider's address in `authorize_url`.
2. Open the developer tools in your browser (**Network**, tick **Preserve log**), then open `authorize_url` and sign in
   with MFA. The browser comes back to `/sso/callback?code=...&state=...`; the console page refuses a sign-in it did
   not start, so the code stays unused. Copy `code` from that address into `sso_code`.
3. Send **Finish single sign-on** within 10 minutes. Its test script stores the token in `token`. **Who am I** checks it.

Path variables (`{{pid}}`, `{{sid}}` ...) have demo defaults; take real ids from a list request first. Optional query
parameters are listed but switched off. Sample bodies come from the console's own tests or its request models.

Data-plane routes (`/dp/v1`) are signed with the environment's secret, not the token: set `dp_key_id` (the environment
id) and `dp_secret` (from the owner, for the test only). The collection's pre-request script sets `X-CIS-Env`,
`X-CIS-Ts` and `X-CIS-Sig` (hex HMAC-SHA256 of `ts.METHOD.path.sha256(body)`); a signature is accepted once, within
5 minutes.

The session ends after 30 minutes without a request and after 8 hours at most; signing out in the browser ends it at
once. A role change ends it too. Get a new token the same way.

`/api/openapi.json` and `/api/docs` are available to a signed-in person on the test console.

## 5. The server, through Session Manager

No SSH. Use the AWS CLI with the Session Manager plugin, and an AWS profile that assumes the tester role
(`<vapt-ssm-role-arn>`, from the owner) with your own AWS sign-in.

```
aws ssm start-session --target <test-instance-id> --document-name <vapt-session-document> --region <region> --profile vapt
```

The owner gives you the three values (`tofu output vapt_target_instance_id`, `vapt_session_document`,
`vapt_ssm_role_arn`). The role opens a session only on the tagged test server and only with that document: the shell
runs as the unprivileged user `vapt` (no sudo), times out after 20 minutes idle and 4 hours in all, and is logged,
encrypted, to CloudWatch Logs. Read only: look, do not change. Useful places: `/etc/nginx/sites-enabled/`, `/etc/squid/`, `/etc/cis/`,
`/opt/cis/`, `/var/log/cis/`, `/var/log/nginx/`, `/var/log/squid/`, `systemctl list-units 'cis-*'`,
`ss -tlnp`. Secrets are in `/run` (memory only) and readable by root only: report if you can read them without root.

Every session start is recorded in CloudTrail, and its content in the session log group.

## 6. The database, read only

The database has no public address. Forward a local port through Session Manager to it, then connect with an IAM
database token. The connection must verify the server's certificate (`sslmode=verify-full`) against the Amazon RDS
certificate bundle (`global-bundle.pem`, from the AWS documentation page "Using SSL/TLS to encrypt a connection to a
DB instance").

Terminal 1 (keep it open):

```
aws ssm start-session --target <test-instance-id> --region <region> --profile vapt --document-name AWS-StartPortForwardingSessionToRemoteHost --parameters host=<rds-endpoint>,portNumber=5432,localPortNumber=15432
```

Terminal 2:

```
export PGPASSWORD="$(aws rds generate-db-auth-token --hostname <rds-endpoint> --port 5432 --username cis_readonly --region <region> --profile vapt)"
psql "host=<rds-endpoint> hostaddr=127.0.0.1 port=15432 dbname=cis user=cis_readonly sslmode=verify-full sslrootcert=global-bundle.pem"
```

`hostaddr` sends the connection through the forward while the certificate is checked against the real name. The
token is valid for 15 minutes; generate a new one to reconnect. Do not save it.

Try: `\dn`, `\dt`, `\du`, `SELECT current_user, ssl FROM pg_stat_ssl JOIN pg_stat_activity USING (pid) WHERE pid =
pg_backend_pid();`. A write must fail; if one succeeds, stop and report it.

## 7. When something goes wrong

- HTTP 429: a rate limit. Slow down; it clears within minutes.
- HTTP 403 from CloudFront with a WAF page: a WAF rule. Note the time and request; the owner can find it in the WAF log.
- The console does not answer: tell the owner (a stop condition, `SCOPE.md` 4.4).

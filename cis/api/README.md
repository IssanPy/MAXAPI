# Internal VAPT pack: the hosted operations console

Owner: Ravi Chilukuri, Zensar Technologies. Version 2, 3 November 2026 (release 230). Internal.

What InfoSec asked for on 16 October 2026, for an internal vulnerability assessment and penetration test of the hosted
console (the green server on AWS, reset to demo data for the test; docs/hosted/VAPT_ON_GREEN.md).

This version describes release 230 (commit 27b03093), installed on the test console (green,
https://d1nk85zt10kwfx.cloudfront.net) on 3 November 2026: 2,334 routes, and all 863 that take a body written out.

| File | What it is | Kept current by |
|---|---|---|
| `SCOPE.md` | Objectives, in and out of scope, rules of engagement, accounts matrix, access, deliverables, reporting, retest | hand |
| `ARCHITECTURE.md` | Low-level architecture: components, data flows (sign-in, API, model calls, integrations, backups, releases), infrastructure, third parties, security controls and where they are implemented | hand |
| `WALKTHROUGH.md` | For testers: sign-in with MFA, roles and clients, main features, a token for Postman, Session Manager, read-only database | hand |
| `api-endpoints.csv` | Every route: method, path, area, module, auth, permission, headers, path and query parameters, body (model, handler or untyped) and its fields, expected responses, the success status, the answer and its top-level fields, feature switch, step-up, summary | generated |
| `api-endpoints.md` | The same, grouped by area, with counts, the body and answer coverage, the routes whose answer could not be captured and why, and the public routes | generated |
| `postman_collection.json` | Postman v2.1, ready to send: `{{baseUrl}}` (the test console), bearer `{{token}}` on every request, `{{tenant_id}}` (a demo client), a first folder "0 Sign in" that gets the token, a folder per area; every request with all its headers, path and query parameters, a complete JSON body, and a description with tables of headers, parameters (type, required, allowed values, default), body fields, the permission, the feature switch and the expected responses; the console's answer saved as an example on each request (and one captured error where there is one); data-plane routes signed by a pre-request script | generated |
| `openapi.json` | The console's OpenAPI 3.1 schema with the same additions: request bodies written out, an example per body, security schemes, headers, expected responses, `x-permission`, `x-feature-switch`, `x-step-up`; per operation the success status with a response schema, an example and its headers, and the JSON shape of every error answer (`Error`, `StepUpRequired`, `ValidationError`) | generated |
| `vapt_environment.postman_environment.json` | The same variables as a Postman environment, secrets empty | generated |

## Regenerating the endpoint list and the Postman collection

From the repository folder:

```
python tools/security/vapt_pack.py
python tools/security/vapt_pack.py --check
```

The first writes the five generated files; the second fails when they are not what the code gives now (the test
`tests/test_vapt_pack.py` runs it). Sample bodies and values come first from what the test suite sends each route
(`tools/security/vapt_examples.json`), then from the request models. Routes whose body has no model (`Dict[str, Any]` or a raw request) have their body written out by hand from the handler's code in `tools/security/vapt_bodies/*.json` (schema, example, extra headers, notes); `tests/test_vapt_pack.py` fails when a route that takes a body is not typed, or an example does not match its schema. A new route with a free-form body needs an entry there. After many
new routes or tests, refresh the samples with `python tools/security/vapt_pack.py --mine`; refused requests in the
tests (a 4xx check) are not used, and password, key and token fields are left empty. The generator builds the console in memory as the DAST probe does
(`tools/security/dast_probe.py`): no network, no real data. The output is sorted, so a re-run without code changes
gives no diff. It stops if anything in the output looks like a key, a token or a real e-mail address.

Regenerate after a change that adds, removes or changes a route, and before sending the pack.

## The answers

Every route's success answer is documented. Release 230: 2,334 routes, 1,907 with an answer the demo console
really gave (1,389 called directly, 518 recorded from the test suite), 427 not captured. Captured answers: JSON
1,797, file 87, text 15, empty (204) 7, stream 1. A route not captured still has its success status, a schema that
says why, and an empty example; `api-endpoints.md` lists each one with the console's own refusal. The reasons:

| Why | Routes |
|---|---:|
| Needs an object only a multi-step flow creates (404) | 274 |
| A persona, platform-owner or approval check (403) | 44 |
| Needs setup, an upload or a connected system first (409) | 42 |
| Needs real input: a file, a tower in scope, a running item (400, 422) | 41 |
| A signed call or a third-party token (401) | 18 |
| The console fails in demo mode (500, 503) | 8 |

The answers are kept in `tools/security/vapt_responses.json`, made small (two items per list) and scrubbed: no keys,
tokens or secrets (values under secret-like keys are `<redacted>`), and every e-mail address outside the example
domains is `user@example.com`. To refresh them, from the repository folder:

```
python tools/security/vapt_capture.py
VAPT_RECORD_DIR=<folder> PYTHONPATH=tools/security python -m pytest -q -n 2 -p vapt_record tests/<files>
python tools/security/vapt_record.py <folder>
python tools/security/vapt_capture.py --failed
python tools/security/vapt_pack.py
```

`vapt_capture.py` builds the seeded demo console in memory, signs in as the platform admin, turns every feature switch
on, signs the ServiceNow app's calls with a throwaway credential, and calls every route (20 seconds each), with the
network and new processes blocked: nothing leaves the machine. `vapt_record.py` is a pytest plugin that keeps the
first success answer per route the tests get; the merge only fills routes still without one. `--failed` retries only
those. `openapi.json` and `postman_collection.json` are over the guard's 5 MB limit with the answers; they are allowed
by name in `tools/release/guard_allow.txt`.

## The owner's steps

1. Terraform (owner): the pen-test user pool (`pentest_user_pool = true`; outputs `pentest_user_pool_id`,
   `pentest_client_id`), the tester role for Session Manager (output `vapt_ssm_role_arn`) and the read-only database
   role (`controlplane/deploy/aws-host/sql/readonly_role.sql`). Read the plan, then apply.
2. Accounts, phase by phase (`SCOPE.md` section 5), dry run first:

   ```
   controlplane/deploy/aws-host/vapt-accounts.sh --dry-run <tester1-email> <tester2-email>
   controlplane/deploy/aws-host/vapt-accounts.sh --phase 1 <tester1-email> <tester2-email>
   ```

3. The source archive of the tested release (`SCOPE.md` section 6), with `git archive`.
4. Send the pack through InfoSec's file exchange, with the placeholders filled in.
5. After the test: remove both testers in Users & roles, switch off the tester role, and drop the read-only role.

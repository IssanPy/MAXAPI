# Console API endpoints

Owner: Ravi Chilukuri, Zensar Technologies. Generated from the console's own route table by
`python tools/security/vapt_pack.py`; do not edit by hand (`--check` fails when it is stale).

Release 230: 2334 routes in 105 areas. The same list as CSV: `api-endpoints.csv`; every request with its headers, parameters, body and responses: `postman_collection.json` and `openapi.json`.

Auth: **bearer** is the console's session token (`Authorization: Bearer <token>`, see WALKTHROUGH.md).
**public** and **self-authenticating** routes are the DAST probe's allow-lists
(`tools/security/dast_probe.py`, PUBLIC and SELF_AUTH); anything else that answers an anonymous caller is
a finding. Permission is the role permission the handler checks itself (`require` or `has`); empty means
the check sits in a helper or the route only needs a signed-in person, and the tester should confirm it.
The console takes no cookies and no CSRF token: every call carries the bearer token. A feature switch that
is off answers 409. Step-up routes need a recent sign-in (401 step_up_required otherwise).

## Coverage

| | Routes |
|---|---:|
| Routes | 2334 |
| Routes that take a body | 863 |
| Body typed from the request model | 0 |
| Body written out from the handler's code | 863 |
| Body not typed | 0 |
| Behind a feature switch | 334 (off by default: 153) |
| Need a recent sign-in (step-up) | 16 |
| Success answer captured from the demo console | 1907 |
| Success answer from the response model | 0 |
| Success answer not captured | 427 |

Captured answers by kind: empty 7, file 87, json 1797, stream 1, text 15.

Not captured, and why:

- `POST /api/messages: the demo console refused every call: 401 (a Bot Framework token for a configured bot is needed)`
- `POST /api/v1/access/breakglass/seal: the demo console refused every call: 404 (Not Found)`
- `POST /api/v1/access/delegations: the demo console refused every call: 409 (user@example.com is not an active user of this client)`
- `POST /api/v1/access/delegations/{did}/revoke: the demo console refused every call: 404 (Not Found)`
- `POST /api/v1/access/groups: the demo console refused every call: 409 (not users of this client: user@example.com)`
- `DELETE /api/v1/access/groups/{gid}: the demo console refused every call: 404 (Not Found)`
- `PATCH /api/v1/access/groups/{gid}: the demo console refused every call: 404 (Not Found)`
- `POST /api/v1/access/requests/{rid}/withdraw: the demo console refused every call: 404 (not found: 'rec-cf-sto-01')`
- `POST /api/v1/access/reviews/{rid}/complete: the demo console refused every call: 404 (not found: 'rec-cf-sto-01')`
- `PATCH /api/v1/access/reviews/{rid}/items: the demo console refused every call: 404 (not found: 'rec-cf-sto-01')`
- `POST /api/v1/access/sessions/revoke-all: the demo console refused every call: 404 (not found)`
- `POST /api/v1/access/sso/discover: the demo console refused every call: 409 (could not read https://login.microsoftonline.com/00000000-0000-4000-8000-000000000001/v2.0)`
- `DELETE /api/v1/access/sso/mappings/{mid}: the demo console refused every call: 404 (not found: demo-mid)`
- `PATCH /api/v1/access/sso/mappings/{mid}: the demo console refused every call: 404 (not found: demo-mid)`
- `DELETE /api/v1/access/sso/{sid}: the demo console refused every call: 404 (not found: fixture-disk-cascade)`
- `GET /api/v1/access/sso/{sid}/scim-tokens: the demo console refused every call: 404 (not found: fixture-disk-cascade)`
- `PUT /api/v1/access/sso/{sid}/secret: the demo console refused every call: 404 (not found: fixture-disk-cascade)`
- `POST /api/v1/access/units: the demo console refused every call: 409 (user@example.com is not a user of this client)`
- `DELETE /api/v1/access/units/{uid}: the demo console refused every call: 404 (Not Found)`
- `PATCH /api/v1/access/units/{uid}: the demo console refused every call: 404 (Not Found)`
- `POST /api/v1/access/units/{uid}/members: the demo console refused every call: 404 (Not Found)`
- `POST /api/v1/access/users/personas/remove: the demo console refused every call: 404 (not found: 'user@example.com')`
- `GET /api/v1/access/view-as: the demo console refused every call: 403 (only the platform owner can view the console as another persona)`
- `POST /api/v1/access/view-as: the demo console refused every call: 403 (only the platform owner can view the console as another persona)`
- `POST /api/v1/access/view-as/end: the demo console refused every call: 403 (only the platform owner can view the console as another persona)`
- `GET /api/v1/admin/vm-console: the demo console refused every call: 404 (lab not found)`
- `POST /api/v1/agent-marketplace/external/{agent_id}/request: the demo console refused every call: 404 (no such agent or request)`
- `POST /api/v1/agent-marketplace/requests/{rid}/close: the demo console refused every call: 404 (no such agent or request)`
- `POST /api/v1/agent-marketplace/{aid}/add: the demo console refused every call: 404 (no such agent or request)`
- `POST /api/v1/agent-marketplace/{aid}/remove: the demo console refused every call: 404 (no such agent or request)`
- `PUT /api/v1/agent-register/owners: the demo console refused every call: 409 (user@example.com is not an active person in this console)`
- `POST /api/v1/agent-register/{aid}/accept: the demo console refused every call: 403 (only the agent's named owner can accept its ownership)`
- `POST /api/v1/agent-registry/external: the demo console refused every call: 422 (the agent card was refused: agents.vendor.example: the name does not resolve (nodename nor)`
- `GET /api/v1/agent-registry/external/{aid}: the demo console refused every call: 404 (no such external agent)`
- `PUT /api/v1/agent-registry/external/{aid}: the demo console refused every call: 404 (no such external agent)`
- `POST /api/v1/agent-registry/external/{aid}/check: the demo console refused every call: 404 (no such external agent)`
- `POST /api/v1/agent-registry/external/{aid}/disable: the demo console refused every call: 404 (no such external agent)`
- `POST /api/v1/agent-registry/external/{aid}/enable: the demo console refused every call: 404 (no such external agent)`
- `POST /api/v1/agent-registry/external/{aid}/try: the demo console refused every call: 404 (no such external agent)`
- `POST /api/v1/agent-registry/external/{aid}/verify: the demo console refused every call: 404 (no such external agent)`
- `GET /api/v1/agent-registry/ours/{aid}/card: the demo console refused every call: 404 (no such agent)`
- `GET /api/v1/approvals/{aid}/plan: the demo console refused every call: 404 (no such approval)`
- `POST /api/v1/auth/password-reset/confirm: the demo console refused every call: 422 (Choose a password of at least 14 characters, with upper-case and lower-case letters, a num)`
- `POST /api/v1/auth/sso/discover: the demo console refused every call: 404 (no single sign-on is set up for this e-mail domain)`
- `GET /api/v1/automations/runs/{rid}: the demo console refused every call: 404 (not found: 'rec-cf-sto-01')`
- `GET /api/v1/automations/runs/{rid}/report.csv: the demo console refused every call: 404 (not found: 'rec-cf-sto-01')`
- `POST /api/v1/automations/{aid}/baselines: the demo console refused every call: 409 (Run the automation first; the baseline is taken from the latest run.)`
- `GET /api/v1/autoprojects/templates/{tid}: the demo console refused every call: 404 (no such template)`
- `GET /api/v1/autoprojects/{pid}/docs/{did}: the demo console refused every call: 404 (no such project)`
- `GET /api/v1/autoprojects/{pid}/docs/{did}/download: the demo console refused every call: 404 (no such project)`
- `POST /api/v1/autoprojects/{pid}/gates/{gate}/request: the demo console refused every call: 404 (no such project)`
- `POST /api/v1/autoprojects/{pid}/labs/{key}/plan: the demo console refused every call: 404 (no such project)`
- `POST /api/v1/batch/connections/{iid}/read: the demo console refused every call: 409 (BMC Control-M: CONTROLM_URL and an API token (or a user and password) are needed)`
- `GET /api/v1/brand-studio/campaigns/{cid}: the demo console refused every call: 404 (not found)`
- `PUT /api/v1/brand-studio/campaigns/{cid}: the demo console refused every call: 404 (not found)`
- `POST /api/v1/brand-studio/items/{iid}/check: the demo console refused every call: 404 (no such item)`
- `POST /api/v1/brand-studio/items/{iid}/publish: the demo console refused every call: 404 (no such item)`
- `POST /api/v1/brand-studio/items/{iid}/regenerate: the demo console refused every call: 404 (no such item)`
- `DELETE /api/v1/brand-studio/kit/assets/{aid}: the demo console refused every call: 404 (not found)`
- `GET /api/v1/brand-studio/kit/assets/{aid}: the demo console refused every call: 404 (not found)`
- `POST /api/v1/builder/simulate: the demo console refused every call: 422 (the spec does not pass the checks: validate it first)`
- `POST /api/v1/builder/variants: the demo console refused every call: 422 (the spec does not pass the checks)`
- `POST /api/v1/builder/workflows: the demo console refused every call: 422 (the spec does not pass the checks)`
- `GET /api/v1/builder/workflows/{wid}: the demo console refused every call: 404 (no such workflow)`
- `POST /api/v1/builder/workflows/{wid}/approve: the demo console refused every call: 404 (no such workflow)`
- `GET /api/v1/builder/workflows/{wid}/base: the demo console refused every call: 404 (no such workflow)`
- `GET /api/v1/builder/workflows/{wid}/diff: the demo console refused every call: 404 (no such workflow)`
- `POST /api/v1/builder/workflows/{wid}/labrun: the demo console refused every call: 404 (no such workflow)`
- `GET /api/v1/builder/workflows/{wid}/labruns: the demo console refused every call: 404 (no such workflow)`
- `POST /api/v1/builder/workflows/{wid}/merge: the demo console refused every call: 404 (no such workflow)`
- `POST /api/v1/builder/workflows/{wid}/promote: the demo console refused every call: 404 (no such workflow)`
- `POST /api/v1/builder/workflows/{wid}/promote/confirm: the demo console refused every call: 404 (no such workflow)`
- `POST /api/v1/builder/workflows/{wid}/promote/decline: the demo console refused every call: 404 (no such workflow)`
- `POST /api/v1/builder/workflows/{wid}/retire: the demo console refused every call: 404 (no such workflow)`
- `POST /api/v1/builder/workflows/{wid}/rollback: the demo console refused every call: 404 (no such workflow)`
- `GET /api/v1/builder/workflows/{wid}/runs: the demo console refused every call: 404 (no such workflow)`
- `GET /api/v1/builder/workflows/{wid}/shadow: the demo console refused every call: 404 (no such workflow)`
- `POST /api/v1/builder/workflows/{wid}/upgrade: the demo console refused every call: 404 (no such workflow)`
- `POST /api/v1/builder/workflows/{wid}/versions: the demo console refused every call: 404 (no such workflow)`
- `GET /api/v1/catalog/layers/{layer_id}: the demo console refused every call: 404 (no layer business)`
- `POST /api/v1/clients/{tid}/academy/certifications/{cid}/remove: the demo console refused every call: 404 (no record of this certification for that person)`
- `POST /api/v1/clients/{tid}/academy/certifications/{cid}/verify: the demo console refused every call: 404 (that person has not recorded this certification)`
- `PUT /api/v1/clients/{tid}/academy/manage: the demo console refused every call: 404 (no role service-desk-l1 in this client's academy)`
- `GET /api/v1/clients/{tid}/academy/manage/roles/{rid}: the demo console refused every call: 404 (no role rec-cf-sto-01 in this client's academy)`
- `GET /api/v1/clients/{tid}/academy/roles/{rid}: the demo console refused every call: 404 (no role rec-cf-sto-01 in this client's academy)`
- `POST /api/v1/clients/{tid}/academy/roles/{rid}/access/{aid}: the demo console refused every call: 404 (no role rec-cf-sto-01 in this client's academy)`
- `POST /api/v1/clients/{tid}/academy/roles/{rid}/modules/{mid}: the demo console refused every call: 404 (no role rec-cf-sto-01 in this client's academy)`
- `POST /api/v1/clients/{tid}/academy/roles/{rid}/quiz: the demo console refused every call: 404 (no role rec-cf-sto-01 in this client's academy)`
- `PATCH /api/v1/clients/{tid}/cost-optimisation/backlog/{pid}: the demo console refused every call: 409 (no run yet: load the exports (or the demo estate) first)`
- `GET /api/v1/clients/{tid}/cost-optimisation/gates: the demo console refused every call: 409 (no run yet: load the exports (or the demo estate) first)`
- `POST /api/v1/clients/{tid}/cost-optimisation/inbox/preview: the demo console refused every call: 404 (no such file in the import folder)`
- `GET /api/v1/clients/{tid}/cost-optimisation/jobs/{jid}: the demo console refused every call: 404 (no such job (jobs are kept while the console runs))`
- `GET /api/v1/clients/{tid}/cost-optimisation/ledgers: the demo console refused every call: 409 (no run yet: load the exports (or the demo estate) first)`
- `GET /api/v1/clients/{tid}/cost-optimisation/levers: the demo console refused every call: 409 (no run yet: load the exports (or the demo estate) first)`
- `GET /api/v1/clients/{tid}/cost-optimisation/levers/{lid}: the demo console refused every call: 409 (no run yet: load the exports (or the demo estate) first)`
- `POST /api/v1/clients/{tid}/cost-optimisation/load: the demo console refused every call: 409 (that upload is no longer kept (uploads wait two hours): send the file again)`
- `GET /api/v1/clients/{tid}/cost-optimisation/position: the demo console refused every call: 409 (no run yet: load the exports (or the demo estate) first)`
- `GET /api/v1/clients/{tid}/cost-optimisation/register.xlsx: the demo console refused every call: 409 (no run yet: load the exports (or the demo estate) first)`
- `POST /api/v1/clients/{tid}/cost-optimisation/runs: the demo console refused every call: 409 (no records yet: upload the exports first)`
- `POST /api/v1/clients/{tid}/cost-optimisation/uploads: the demo console refused every call: 400 (no file: send the export as the multipart field "file")`
- `DELETE /api/v1/clients/{tid}/cost-optimisation/uploads/{uid}: the demo console refused every call: 409 (that upload is no longer kept (uploads wait two hours): send the file again)`
- `POST /api/v1/clients/{tid}/cost-optimisation/uploads/{uid}/remap: the demo console refused every call: 409 (that upload is no longer kept (uploads wait two hours): send the file again)`
- `POST /api/v1/clients/{tid}/cost-optimisation/verifications: the demo console refused every call: 409 (no run yet: load the exports (or the demo estate) first)`
- `POST /api/v1/clients/{tid}/cost-optimisation/verifications/{vid}/withdraw: the demo console refused every call: 404 (not found for this client)`
- `DELETE /api/v1/clients/{tid}/deployment/credentials/{kind}: the demo console refused every call: 404 (kind is one of aws, azure, gcp, itsm)`
- `GET /api/v1/clients/{tid}/entity-graph/neighbourhood: the demo console refused every call: 400 (ref: a record reference, an intake record id or a node key)`
- `GET /api/v1/clients/{tid}/entity-graph/signal: the demo console refused every call: 404 (no such record in this client's entity graph)`
- `GET /api/v1/clients/{tid}/gateway/alerts/{aid}/triage: the demo console refused every call: 404 (not found)`
- `POST /api/v1/clients/{tid}/gateway/requests: the demo console refused every call: 400 (no products are set up for the gateway yet (Automation gateway > Settings))`
- `GET /api/v1/clients/{tid}/gateway/requests/{rid}: the demo console refused every call: 404 (not found)`
- `POST /api/v1/clients/{tid}/gateway/requests/{rid}/approve: the demo console refused every call: 404 (not found)`
- `POST /api/v1/clients/{tid}/gateway/requests/{rid}/cancel: the demo console refused every call: 404 (not found)`
- `POST /api/v1/clients/{tid}/gateway/requests/{rid}/decline: the demo console refused every call: 404 (not found)`
- `POST /api/v1/clients/{tid}/gateway/runbooks/git: the demo console refused every call: 500 (the console could not finish this request (reference e1f445f9); the reason is in its log)`
- `POST /api/v1/clients/{tid}/gateway/runbooks/upload: the demo console refused every call: 400 (no files: send .md, .markdown, .yaml or .yml runbooks, or a .zip of the runbooks folder)`
- `DELETE /api/v1/clients/{tid}/gateway/runbooks/{rbid}: the demo console refused every call: 404 (not found)`
- `GET /api/v1/clients/{tid}/gateway/runbooks/{rbid}: the demo console refused every call: 404 (not found)`
- `POST /api/v1/clients/{tid}/gateway/runbooks/{rbid}/test: the demo console refused every call: 404 (not found)`
- `POST /api/v1/clients/{tid}/gateway/schedules: the demo console refused every call: 400 (the command would be refused: product is needed)`
- `PUT /api/v1/clients/{tid}/gateway/schedules/{sid}: the demo console refused every call: 404 (not found)`
- `POST /api/v1/clients/{tid}/gateway/schedules/{sid}/run: the demo console refused every call: 404 (not found)`
- `POST /api/v1/clients/{tid}/knowledge/confidential/release: the demo console refused every call: 404 (nothing held back with those ids)`
- `DELETE /api/v1/clients/{tid}/knowledge/outputs/{oid}: the demo console refused every call: 404 (no output T01-01)`
- `PUT /api/v1/clients/{tid}/knowledge/sources/{sid}: the demo console refused every call: 404 (no such knowledge source)`
- `PATCH /api/v1/clients/{tid}/knowledge/video/{sid}: the demo console refused every call: 404 (no such recording for this client)`
- `GET /api/v1/clients/{tid}/knowledge/video/{sid}/frames/{fid}.jpg: the demo console refused every call: 404 (no such recording for this client)`
- `POST /api/v1/clients/{tid}/knowledge/video/{sid}/publish: the demo console refused every call: 404 (no such recording for this client)`
- `GET /api/v1/clients/{tid}/knowledge/video/{sid}/sop.docx: the demo console refused every call: 404 (no such recording for this client)`
- `GET /api/v1/clients/{tid}/knowledge/video/{sid}/sop.md: the demo console refused every call: 404 (no such recording for this client)`
- `GET /api/v1/clients/{tid}/knowledge/video/{sid}/sop.zip: the demo console refused every call: 404 (no such recording for this client)`
- `PUT /api/v1/clients/{tid}/knowledge/video/{sid}/transcript: the demo console refused every call: 404 (no such recording for this client)`
- `POST /api/v1/clients/{tid}/now-handled/{nid}/dismiss: the demo console refused every call: 404 (no such note)`
- `POST /api/v1/clients/{tid}/password-reset/requests/{rid}/decline: the demo console refused every call: 404 (not found)`
- `POST /api/v1/clients/{tid}/patching/campaigns: the demo console refused every call: 400 (the health URL must be http(s)://localhost or 127.0.0.1 with a plain path)`
- `GET /api/v1/clients/{tid}/patching/campaigns/{cid}: the demo console refused every call: 404 (no such campaign)`
- `POST /api/v1/clients/{tid}/patching/campaigns/{cid}/cancel: the demo console refused every call: 404 (no such campaign)`
- `GET /api/v1/clients/{tid}/patching/campaigns/{cid}/evidence.csv: the demo console refused every call: 404 (no such campaign)`
- `POST /api/v1/clients/{tid}/patching/campaigns/{cid}/halt: the demo console refused every call: 404 (no such campaign)`
- `POST /api/v1/clients/{tid}/patching/campaigns/{cid}/resume: the demo console refused every call: 404 (no such campaign)`
- `POST /api/v1/clients/{tid}/patching/campaigns/{cid}/rollback: the demo console refused every call: 404 (no such campaign)`
- `POST /api/v1/clients/{tid}/patching/campaigns/{cid}/start: the demo console refused every call: 404 (no such campaign)`
- `POST /api/v1/clients/{tid}/patching/campaigns/{cid}/submit: the demo console refused every call: 404 (no such campaign)`
- `POST /api/v1/clients/{tid}/patching/emergency: the demo console refused every call: 400 (the health URL must be http(s)://localhost or 127.0.0.1 with a plain path)`
- `GET /api/v1/clients/{tid}/pipelines/runs/{rid}: the demo console refused every call: 404 (no such run)`
- `POST /api/v1/clients/{tid}/pipelines/runs/{rid}/cancel: the demo console refused every call: 404 (no such rec-cf-sto-01)`
- `POST /api/v1/clients/{tid}/pipelines/runs/{rid}/rerun-agent: the demo console refused every call: 404 (no such rec-cf-sto-01)`
- `POST /api/v1/clients/{tid}/pipelines/runs/{rid}/rerun-stage: the demo console refused every call: 404 (no such rec-cf-sto-01)`
- `GET /api/v1/clients/{tid}/pipelines/runs/{rid}/trace: the demo console refused every call: 404 (no such run)`
- `POST /api/v1/clients/{tid}/poc-scorecard/tickets: the demo console refused every call: 404 (no such recommendation for this client)`
- `POST /api/v1/clients/{tid}/poc-scorecard/verdicts: the demo console refused every call: 404 (no such recommendation for this client)`
- `POST /api/v1/clients/{tid}/preventive/findings/{fid}/narrative: the demo console refused every call: 404 (no such finding)`
- `POST /api/v1/clients/{tid}/preventive/findings/{fid}/problem: the demo console refused every call: 404 (no such finding)`
- `POST /api/v1/clients/{tid}/preventive/findings/{fid}/state: the demo console refused every call: 404 (no such finding)`
- `POST /api/v1/clients/{tid}/preventive/findings/{fid}/transition: the demo console refused every call: 404 (no such finding)`
- `POST /api/v1/clients/{tid}/scripts/{sid}/send-back: the demo console refused every call: 404 (not found for this client)`
- `POST /api/v1/clients/{tid}/scripts/{sid}/try: the demo console refused every call: 404 (not found for this client)`
- `GET /api/v1/clients/{tid}/scripts/{sid}/uses/{uid}: the demo console refused every call: 404 (not found for this client)`
- `POST /api/v1/clients/{tid}/servicenow-app/install: the demo console refused every call: 404 (apr-3f9c2a1b7d is not an install approval of this client)`
- `POST /api/v1/clients/{tid}/servicenow-app/users: the demo console refused every call: 400 (no active console user user@example.com)`
- `DELETE /api/v1/clients/{tid}/servicenow-app/users/{snow_user}: the demo console refused every call: 404 (no mapping for sample)`
- `POST /api/v1/clients/{tid}/skill-overlays/{agent}/versions/{v}/evaluate: the demo console refused every call: 404 (no version 1 of the A01 overlay)`
- `GET /api/v1/clients/{tid}/transition/answers/{qid}: the demo console refused every call: 404 (no such KT question for this client)`
- `POST /api/v1/clients/{tid}/transition/answers/{qid}/merge: the demo console refused every call: 404 (no such KT question for this client)`
- `POST /api/v1/clients/{tid}/transition/answers/{qid}/merge/accept: the demo console refused every call: 404 (no such KT question for this client)`
- `POST /api/v1/clients/{tid}/transition/answers/{qid}/vote: the demo console refused every call: 404 (no such KT question for this client)`
- `POST /api/v1/clients/{tid}/transition/answers/{qid}/{action}: the demo console refused every call: 404 (no such action: pick, unpick, drop, restore, link or unlink)`
- `POST /api/v1/clients/{tid}/transition/articles/upload: the demo console refused every call: 400 (send the files as multipart/form-data, in the field "file")`
- `GET /api/v1/clients/{tid}/transition/articles/{doc_id}: the demo console refused every call: 404 (no such knowledge article for this client)`
- `PATCH /api/v1/clients/{tid}/transition/articles/{doc_id}: the demo console refused every call: 404 (no such knowledge article for this client)`
- `GET /api/v1/clients/{tid}/transition/articles/{doc_id}/download: the demo console refused every call: 404 (no such knowledge article for this client)`
- `POST /api/v1/clients/{tid}/transition/articles/{doc_id}/links: the demo console refused every call: 404 (no such knowledge article or task in scope for this client)`
- `DELETE /api/v1/clients/{tid}/transition/articles/{doc_id}/links/{task_row}: the demo console refused every call: 404 (no such knowledge article or task in scope for this client)`
- `PATCH /api/v1/clients/{tid}/transition/articles/{doc_id}/source: the demo console refused every call: 404 (no such knowledge article for this client)`
- `POST /api/v1/clients/{tid}/transition/monitoring/alerts: the demo console refused every call: 400 (pick a tower in scope)`
- `POST /api/v1/clients/{tid}/transition/monitoring/tools: the demo console refused every call: 400 (pick a tower in scope)`
- `DELETE /api/v1/clients/{tid}/transition/monitoring/{rid}: the demo console refused every call: 404 (no such monitoring record)`
- `PATCH /api/v1/clients/{tid}/transition/monitoring/{rid}: the demo console refused every call: 404 (not found for this client)`
- `POST /api/v1/clients/{tid}/transition/signoffs: the demo console refused every call: 400 (pick a tower in scope)`
- `POST /api/v1/clients/{tid}/transition/tasks: the demo console refused every call: 400 (pick a tower in scope)`
- `PATCH /api/v1/clients/{tid}/transition/tasks/{rid}: the demo console refused every call: 404 (not found for this client)`
- `POST /api/v1/clients/{tid}/transition/towers/{tower}/advance: the demo console refused every call: 404 (no such tower in scope)`
- `GET /api/v1/clients/{tid}/vendors-assets/assets/{aid}: the demo console refused every call: 404 (not found for this client)`
- `GET /api/v1/clients/{tid}/vendors-assets/licences/{lid}: the demo console refused every call: 404 (not found for this client)`
- `POST /api/v1/cloud-finops/actions: the demo console refused every call: 404 (no such recommendation or client)`
- `POST /api/v1/cloud-finops/live/read: the demo console refused every call: 404 (no such AWS cloud account)`
- `POST /api/v1/cmdb/certification/owners: the demo console refused every call: 404 (not found: process card-payments)`
- `GET /api/v1/cmdb/certification/{kind}/{ref}: the demo console refused every call: 404 (not found: process svc-customer-portal)`
- `POST /api/v1/cmdb/certification/{kind}/{ref}/attest: the demo console refused every call: 404 (not found: process svc-customer-portal)`
- `POST /api/v1/cmdb/cis/{ci_id}/servicenow/refresh: the demo console refused every call: 409 (ServiceNow is not the primary CMDB (Integrations > Primary ITSM, CMDB and assets))`
- `POST /api/v1/cmdb/jsm/cleanup: the demo console refused every call: 500 (the console could not finish this request (reference 1c8694df); the reason is in its log)`
- `POST /api/v1/cmdb/jsm/push: the demo console refused every call: 409 (connect Jira Cloud first (Integrations > Jira Cloud): JSM and Assets use its site, e-mail )`
- `POST /api/v1/cmdb/jsm/test-asset: the demo console refused every call: 409 (connect Jira Cloud first (Integrations > Jira Cloud): JSM and Assets use its site, e-mail )`
- `POST /api/v1/cmdb/relationships: the demo console refused every call: 400 (both ends must be different CIs in the CMDB)`
- `POST /api/v1/cmdb/servicenow/sync: the demo console refused every call: 409 (ServiceNow is not the primary CMDB (Integrations > Primary ITSM, CMDB and assets): nothing)`
- `PUT /api/v1/compliance/profile/{tid}: the demo console refused every call: 409 (3 environment(s) are outside European Union / EEA: Azure production, AWS production, Prima)`
- `POST /api/v1/data-platforms/actions/{did}/run: the demo console refused every call: 404 (no data action KBD-1a2b3c4d)`
- `POST /api/v1/data-platforms/{iid}/actions: the demo console refused every call: 400 (Databricks offers repair_run, restart_cluster, start_warehouse; not resume_warehouse)`
- `GET /api/v1/data-platforms/{iid}/snapshot: the demo console refused every call: 400 (Databricks: DATABRICKS_HOST and a token (DATABRICKS_TOKEN) or a service principal (DATABRI)`
- `GET /api/v1/deferred/{jid}: the demo console refused every call: 404 (no such request: the console keeps a slow request's answer for 10 minutes and forgets it w)`
- `GET /api/v1/eng/code-quality/fix/{fid}: the demo console refused every call: 404 (no such fix draft)`
- `POST /api/v1/eng/delivery/items/{iid}/draft: the demo console refused every call: 404 (not found: manageengine)`
- `GET /api/v1/eng/delivery/prs/github: the demo console refused every call: 409 (GitHub is not set up: add GITHUB_TOKEN and GITHUB_REPO on the Integrations page)`
- `POST /api/v1/eng/delivery/trace/accept: the demo console refused every call: 404 (not found: it-4f2a9c1b3e)`
- `POST /api/v1/eng/delivery/trace/discover: the demo console refused every call: 404 (not found: ws-3f9a1c2b7d)`
- `POST /api/v1/eng/labs/{lid}/story/link: the demo console refused every call: 404 (no such lab)`
- `GET /api/v1/eng/migrate/db/jobs/{jid}: the demo console refused every call: 404 (no such job)`
- `PATCH /api/v1/eng/migrate/db/projects/{pid}: the demo console refused every call: 404 (no such project)`
- `POST /api/v1/eng/migrate/db/projects/{pid}/cutover/{action}: the demo console refused every call: 404 (no such project)`
- `POST /api/v1/eng/migrate/db/projects/{pid}/decommission: the demo console refused every call: 404 (no such project)`
- `POST /api/v1/eng/migrate/db/projects/{pid}/delta/start: the demo console refused every call: 404 (no such project)`
- `POST /api/v1/eng/migrate/db/projects/{pid}/gates/{gate}/decide: the demo console refused every call: 404 (no such project)`
- `POST /api/v1/eng/migrate/db/projects/{pid}/sample/writes: the demo console refused every call: 404 (no such project)`
- `DELETE /api/v1/eng/migrate/portfolios/{pid}/apps/{aid}: the demo console refused every call: 404 (no such portfolio)`
- `PATCH /api/v1/eng/migrate/portfolios/{pid}/apps/{aid}: the demo console refused every call: 404 (no such portfolio)`
- `GET /api/v1/eng/migrate/portfolios/{pid}/apps/{aid}/runbook: the demo console refused every call: 404 (no such portfolio)`
- `POST /api/v1/eng/migrate/portfolios/{pid}/decide: the demo console refused every call: 404 (no such portfolio)`
- `POST /api/v1/eng/migrate/portfolios/{pid}/submit: the demo console refused every call: 404 (no such portfolio)`
- `POST /api/v1/eng/migrate/portfolios/{pid}/waves: the demo console refused every call: 404 (no such portfolio)`
- `GET /api/v1/eng/quality/gate/{wid}: the demo console refused every call: 404 (no such workspace)`
- `GET /api/v1/eng/quality/jobs/{jid}: the demo console refused every call: 404 (no such job)`
- `GET /api/v1/eng/quality/workspaces/{wid}: the demo console refused every call: 500 (the console could not finish this request (reference 7a083ad5); the reason is in its log)`
- `POST /api/v1/eng/quality/workspaces/{wid}/flaky: the demo console refused every call: 403 (running this workspace's code was revoked (Approve first: ask for it, a platform admin dec)`
- `GET /api/v1/eng/quality/workspaces/{wid}/generated/file: the demo console refused every call: 404 (no such generated file)`
- `POST /api/v1/eng/quality/workspaces/{wid}/mutation: the demo console refused every call: 403 (running this workspace's code was revoked (Approve first: ask for it, a platform admin dec)`
- `POST /api/v1/eng/quality/workspaces/{wid}/run: the demo console refused every call: 403 (running this workspace's code was revoked (Approve first: ask for it, a platform admin dec)`
- `GET /api/v1/eng/quality/workspaces/{wid}/sandbox: the demo console refused every call: 500 (the console could not finish this request (reference 9995c6d0); the reason is in its log)`
- `POST /api/v1/eng/quality/workspaces/{wid}/sandbox/decide: the demo console refused every call: 500 (the console could not finish this request (reference 5b5aed32); the reason is in its log)`
- `POST /api/v1/eng/quality/workspaces/{wid}/sandbox/request: the demo console refused every call: 500 (the console could not finish this request (reference aeb1811b); the reason is in its log)`
- `POST /api/v1/eng/quality/workspaces/{wid}/sandbox/revoke: the demo console refused every call: 500 (the console could not finish this request (reference 37b3b891); the reason is in its log)`
- `GET /api/v1/eng/quality/workspaces/{wid}/tdd/{sid}: the demo console refused every call: 404 (not found: 'fixture-disk-cascade')`
- `POST /api/v1/eng/quality/workspaces/{wid}/tdd/{sid}/{step}: the demo console refused every call: 404 (not found: 'fixture-disk-cascade')`
- `POST /api/v1/eng/quality/workspaces/{wid}/verify: the demo console refused every call: 403 (running this workspace's code was revoked (Approve first: ask for it, a platform admin dec)`
- `POST /api/v1/eng/repos/connect: the demo console refused every call: 400 (GitHub is not connected: a platform admin adds its token under Platform > Integrations (gi)`
- `DELETE /api/v1/eng/repos/{wid}: the demo console refused every call: 404 (no such workspace)`
- `POST /api/v1/eng/repos/{wid}/check: the demo console refused every call: 404 (no such workspace)`
- `POST /api/v1/eng/reverse/analyses: the demo console refused every call: 404 (no such workspace)`
- `GET /api/v1/eng/reverse/workspaces/{ws_id}/bundle: the demo console refused every call: 404 (no such workspace)`
- `GET /api/v1/eng/reverse/workspaces/{ws_id}/diagrams/{did}: the demo console refused every call: 404 (no such workspace)`
- `GET /api/v1/eng/reverse/workspaces/{ws_id}/docs/{path:path}: the demo console refused every call: 404 (no such workspace)`
- `GET /api/v1/eng/reverse/workspaces/{ws_id}/result/{section}: the demo console refused every call: 404 (no such workspace)`
- `GET /api/v1/eng/reverse/workspaces/{ws_id}/sevenr.json: the demo console refused every call: 404 (no such workspace)`
- `POST /api/v1/eng/workspaces/git: the demo console refused every call: 400 (git.example.test: the name does not resolve (nodename nor servname provided, or not known))`
- `DELETE /api/v1/essence/consent/{tid}/contributions/{cid}: the demo console refused every call: 404 (no item C-FLAGS of client northwind-bank)`
- `PATCH /api/v1/essence/gaps/{gid}: the demo console refused every call: 404 (no proposal demo-gid)`
- `GET /api/v1/essence/jobs/{jid}: the demo console refused every call: 404 (no rebuild PAY-SWIFT-MT940-IN)`
- `DELETE /api/v1/essence/patterns/{pid}: the demo console refused every call: 404 (no pattern store-opening)`
- `PATCH /api/v1/essence/review/imported/{fp}: the demo console refused every call: 404 (no imported pattern sample)`
- `POST /api/v1/events/ingest: the demo console refused every call: 400 (empty body)`
- `POST /api/v1/events/outbound/outbox/{row_id}/discard: the demo console refused every call: 404 (no dead letter by that id)`
- `POST /api/v1/events/outbound/outbox/{row_id}/requeue: the demo console refused every call: 404 (no dead letter by that id)`
- `POST /api/v1/evolve/candidates/{cid}/live: the demo console refused every call: 404 (no candidate C-FLAGS)`
- `POST /api/v1/execdemo/progress: the demo console refused every call: 403 (only for the Executive demo persona)`
- `POST /api/v1/execdemo/run: the demo console refused every call: 403 (only for the Executive demo persona)`
- `GET /api/v1/execdemo/run/{run_id}: the demo console refused every call: 403 (only for the Executive demo persona)`
- `POST /api/v1/feedback: the demo console refused every call: 400 (send the files as multipart/form-data, in the field "file")`
- `GET /api/v1/feedback/items/{ref}: the demo console refused every call: 404 (no such submission)`
- `GET /api/v1/feedback/items/{ref}/attachments/{aid}: the demo console refused every call: 404 (no such submission)`
- `GET /api/v1/feedback/items/{ref}/attachments/{aid}/email: the demo console refused every call: 404 (no such submission)`
- `POST /api/v1/feedback/items/{ref}/comments: the demo console refused every call: 404 (no such submission)`
- `POST /api/v1/feedback/items/{ref}/seen: the demo console refused every call: 404 (no such submission)`
- `POST /api/v1/feedback/triage/{ref}: the demo console refused every call: 404 (no such submission)`
- `GET /api/v1/feedback/triage/{ref}/backlog: the demo console refused every call: 404 (no such submission)`
- `POST /api/v1/gateway/alerts/{tid}: the demo console refused every call: 401 (bad or missing X-Gateway-Token)`
- `POST /api/v1/gateway/form/{tid}: the demo console refused every call: 401 (bad or missing X-Gateway-Token)`
- `POST /api/v1/gateway/slack/{tid}/command: the demo console refused every call: 401 (bad or missing Slack signature)`
- `POST /api/v1/gateway/slack/{tid}/events: the demo console refused every call: 401 (bad or missing Slack signature)`
- `POST /api/v1/gateway/teams/{tid}/messages: the demo console refused every call: 401 (bad or missing Bot Framework token)`
- `POST /api/v1/guidewire/guided/allow-demo: the demo console refused every call: 409 (start the Guidewire sandbox lab first: the allow-list belongs to it)`
- `GET /api/v1/guidewire/guided/{rid}/proof: the demo console refused every call: 404 (no such guided run)`
- `POST /api/v1/guidewire/guided/{rid}/{action}: the demo console refused every call: 404 (advance or stop)`
- `GET /api/v1/guidewire/jobs/{jid}: the demo console refused every call: 404 (no such job (the console keeps the last ones, and forgets them when it restarts))`
- `POST /api/v1/guidewire/sandbox/admins: the demo console refused every call: 409 (no sandbox is set up in Integrations > Guidewire InsuranceSuite)`
- `PUT /api/v1/guidewire/sandbox/allow: the demo console refused every call: 400 (run_batch_process cannot run here: none of the centers it needs is set up in Integrations)`
- `GET /api/v1/guidewire/sandbox/batches: the demo console refused every call: 400 (pick PolicyCenter, BillingCenter or ClaimCenter (set up in Integrations))`
- `POST /api/v1/guidewire/sandbox/lab: the demo console refused every call: 409 (set up the sandbox in Integrations > Guidewire InsuranceSuite first (flavour cloud or self)`
- `POST /api/v1/guidewire/sandbox/learn: the demo console refused every call: 409 (no sandbox is set up in Integrations > Guidewire InsuranceSuite)`
- `POST /api/v1/guidewire/sandbox/read: the demo console refused every call: 400 (pick a center that is set up in Integrations (pc, bc, cc or cm))`
- `GET /api/v1/guidewire/sandbox/report: the demo console refused every call: 404 (no report yet: press Learn the API first)`
- `POST /api/v1/guidewire/sandbox/requests: the demo console refused every call: 400 (start the sandbox lab first: the request is worked by its agents)`
- `POST /api/v1/guidewire/sandbox/requests/{rid}/cancel: the demo console refused every call: 400 (no request rec-cf-sto-01)`
- `POST /api/v1/guidewire/sandbox/test: the demo console refused every call: 409 (no sandbox is set up in Integrations > Guidewire InsuranceSuite)`
- `POST /api/v1/guidewire/showcase/actions/{aid}: the demo console refused every call: 404 (This step is not available in this console.)`
- `POST /api/v1/integrations/{iid}/check-rights: the demo console refused every call: 409 (connect ServiceNow first: SNOW_INSTANCE, SNOW_USER and SNOW_PASSWORD)`
- `GET /api/v1/labs/accounts/{aid}/quota-requests: the demo console refused every call: 404 (not found: 'EXT-log-triage')`
- `POST /api/v1/labs/accounts/{aid}/register: the demo console refused every call: 404 (not found: 'EXT-log-triage')`
- `POST /api/v1/labs/{lid}/setup: the demo console refused every call: 404 (not found: 'infrastructure')`
- `GET /api/v1/labs/{lid}/spot-price: the demo console refused every call: 404 (not found: 'infrastructure')`
- `GET /api/v1/live-labs/process-map/approvals/{aid}: the demo console refused every call: 404 (no such approval you may see)`
- `GET /api/v1/live-labs/process-map/runs/{rid}: the demo console refused every call: 404 (no such run (the console keeps the recent ones))`
- `GET /api/v1/mcp/servers/{sid}: the demo console refused every call: 400 (no MCP server fixture-disk-cascade)`
- `PATCH /api/v1/mcp/servers/{sid}: the demo console refused every call: 400 (no MCP server fixture-disk-cascade)`
- `DELETE /api/v1/mcp/servers/{sid}/tools/{tool}/mapping: the demo console refused every call: 400 (no MCP server fixture-disk-cascade)`
- `PATCH /api/v1/me/pins: the demo console refused every call: 400 (order must list your own pins, each once)`
- `GET /api/v1/msp/problems/{pid}/rca: the demo console refused every call: 404 (not found)`
- `GET /api/v1/netops/labs/{lid}/cisco-plan: the demo console refused every call: 404 (not found: 'infrastructure')`
- `POST /api/v1/netops/labs/{lid}/diagnose: the demo console refused every call: 404 (not found: 'infrastructure')`
- `POST /api/v1/netops/labs/{lid}/sequence/stop: the demo console refused every call: 404 (no scenario has run on this lab since the console started)`
- `PUT /api/v1/netops/labs/{lid}/twin/snapshots/{sid}/baseline: the demo console refused every call: 404 (no such lab)`
- `PUT /api/v1/platform/switches/{key}: the demo console refused every call: 409 (aws_notices is switched on its own page (/aws-notices))`
- `GET /api/v1/processes/impact: the demo console refused every call: 404 (not found: EVI-000903)`
- `DELETE /api/v1/processes/{pid}/steps/{sid}: the demo console refused every call: 404 (not found: order-to-cash)`
- `PATCH /api/v1/processes/{pid}/steps/{sid}: the demo console refused every call: 404 (not found: order-to-cash)`
- `POST /api/v1/processes/{pid}/steps/{sid}/links: the demo console refused every call: 404 (not found: order-to-cash)`
- `DELETE /api/v1/processes/{pid}/steps/{sid}/links/{index}: the demo console refused every call: 404 (not found: order-to-cash)`
- `POST /api/v1/processes/{pid}/steps/{sid}/sla-samples: the demo console refused every call: 404 (not found: order-to-cash)`
- `GET /api/v1/sandboxes/identity/live/runs/{rid}: the demo console refused every call: 404 (no such identity lab run)`
- `POST /api/v1/sandboxes/identity/live/runs/{rid}/{action}: the demo console refused every call: 404 (continue, mover, leaver or stop)`
- `POST /api/v1/sandboxes/identity/live/start: the demo console refused every call: 409 (the identity lab cannot start: Salesforce: Salesforce is not set up in Integrations; Oracl)`
- `POST /api/v1/sandboxes/oracle-fsm/guided/{rid}/{action}: the demo console refused every call: 404 (advance or stop)`
- `POST /api/v1/sandboxes/oracle-fsm/live: the demo console refused every call: 409 (the live run cannot start: Oracle Field Service is not set up in Integrations; start the O)`
- `POST /api/v1/sandboxes/oracle-fsm/live-setup/values: the demo console refused every call: 409 (Oracle Field Service is not set up in Integrations)`
- `GET /api/v1/sandboxes/oracle-fsm/live/{rid}/proof: the demo console refused every call: 404 (no such live run)`
- `POST /api/v1/sandboxes/oracle-fsm/live/{rid}/{action}: the demo console refused every call: 404 (advance or stop)`
- `GET /api/v1/sandboxes/oracle/live/runs/{rid}: the demo console refused every call: 404 (no such live run)`
- `POST /api/v1/sandboxes/oracle/live/{lid}/start: the demo console refused every call: 409 (the live run cannot start: Oracle Fusion is not set up in Integrations)`
- `POST /api/v1/sandboxes/salesforce/baseline: the demo console refused every call: 409 (no Salesforce sandbox is set up in Integrations)`
- `POST /api/v1/sandboxes/salesforce/demo/{sid}/{action}: the demo console refused every call: 409 (start the Salesforce sandbox lab first: the staging approval belongs to it)`
- `GET /api/v1/sandboxes/salesforce/live/runs/{rid}: the demo console refused every call: 404 (no such live run)`
- `POST /api/v1/sandboxes/salesforce/live/runs/{rid}/{action}: the demo console refused every call: 404 (continue, stop or choose)`
- `POST /api/v1/sandboxes/salesforce/live/{lid}/start: the demo console refused every call: 409 (the live run cannot start: Salesforce is not set up in Integrations)`
- `GET /api/v1/sandboxes/{system}/report: the demo console refused every call: 404 (no report yet: press Learn the API first)`
- `PUT /api/v1/separation/projects/{pid}/lab: the demo console refused every call: 404 (no such project)`
- `POST /api/v1/separation/projects/{pid}/lab/plan: the demo console refused every call: 404 (no such project)`
- `GET /api/v1/separation/projects/{pid}/waves/{wid}: the demo console refused every call: 404 (no such project)`
- `POST /api/v1/separation/projects/{pid}/waves/{wid}/servicenow: the demo console refused every call: 404 (no such project)`
- `POST /api/v1/servicedesk/mine/{key}/rate: the demo console refused every call: 404 (no such request of yours)`
- `GET /api/v1/servicedesk/portal/requests/{key}: the demo console refused every call: 404 (no such request of yours)`
- `POST /api/v1/servicedesk/servicenow/inbound: the demo console refused every call: 503 (the webhook secret is not set (Integrations > ServiceNow > Connect: SNOW_WEBHOOK_SECRET))`
- `POST /api/v1/servicedesk/swarms/{sid}/actions/{eid}/approve: the demo console refused every call: 404 (no such item fixture-disk-cascade/1)`
- `POST /api/v1/servicedesk/swarms/{sid}/actions/{eid}/decline: the demo console refused every call: 404 (no such item fixture-disk-cascade/1)`
- `POST /api/v1/servicedesk/swarms/{sid}/post: the demo console refused every call: 404 (no such item fixture-disk-cascade)`
- `POST /api/v1/servicedesk/swarms/{sid}/status: the demo console refused every call: 404 (no such item fixture-disk-cascade)`
- `POST /api/v1/servicedesk/voice/agent: the demo console refused every call: 400 (Not yet: enter the ElevenLabs API key in Integrations (ElevenLabs, voice agent); build the)`
- `GET /api/v1/servicedesk/voice/calls/{conversation_id}: the demo console refused every call: 400 (ElevenLabs (voice agent): not set up: ELEVENLABS_API_KEY missing in var/integrations.env o)`
- `POST /api/v1/servicedesk/voice/phone: the demo console refused every call: 400 (create the voice agent first)`
- `GET /api/v1/servicedesk/voice/simulate/{call_id}: the demo console refused every call: 404 (no such simulated call)`
- `GET /api/v1/servicedesk/voice/voices: the demo console refused every call: 400 (ElevenLabs (voice agent): not set up: ELEVENLABS_API_KEY missing in var/integrations.env o)`
- `GET /api/v1/snow-app/agents: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/agents/autonomy-request: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/approvals: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/approvals/{aid}/decide: the demo console refused every call: 400 (approve is true or false)`
- `GET /api/v1/snow-app/catalogue: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/catalogue/{task}/request: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/changes: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/drills: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/drills: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/estate: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/estate/{ci_id}: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/estate/{ci_id}/metrics: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/events: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/events/{eid}: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/feed: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/home: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/knowledge: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/notifications: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/overview: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/patterns: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/patterns/{pid}/raise-problem: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/records/event: the demo console refused every call: 400 (table is one of incident, change_request, problem, sc_req_item)`
- `GET /api/v1/snow-app/records/{table}/{ref}/analysis: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/records/{table}/{ref}/ask: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/records/{table}/{ref}/diagnose: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/records/{table}/{ref}/escalate: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/records/{table}/{ref}/propose-fix: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/records/{table}/{ref}/timeline: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/runs/{run_id}: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/work: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/work/{key}: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/work/{key}/ask: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/work/{key}/escalate: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `GET /api/v1/snow-app/work/{key}/report: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/snow-app/work/{key}/report/post: the demo console refused every call: 403 (ana.agent is not mapped to a console user of this client (Integrations > ServiceNow app))`
- `POST /api/v1/stories/major/{mid}/resolve: the demo console refused every call: 404 (not found: 'demo-mid')`
- `POST /api/v1/stories/runs/{rid}/approve: the demo console refused every call: 404 (not found: 'rec-cf-sto-01')`
- `GET /api/v1/tickets/plans/{pid}/crm-runs: the demo console refused every call: 404 (no plan store-opening)`
- `GET /api/v1/tickets/plans/{pid}/erp-demo.html: the demo console refused every call: 404 (no plan store-opening)`
- `GET /api/v1/tickets/plans/{pid}/erp-demo.md: the demo console refused every call: 404 (no plan store-opening)`
- `GET /api/v1/tickets/plans/{pid}/erp-runs: the demo console refused every call: 404 (no plan store-opening)`
- `POST /api/v1/tickets/plans/{pid}/erp-runs: the demo console refused every call: 404 (no plan store-opening)`
- `GET /api/v1/tickets/plans/{pid}/families.html: the demo console refused every call: 404 (no plan store-opening)`
- `GET /api/v1/tickets/plans/{pid}/families.md: the demo console refused every call: 404 (no plan store-opening)`
- `GET /api/v1/tickets/plans/{pid}/fsm-demo.html: the demo console refused every call: 404 (no plan store-opening)`
- `GET /api/v1/tickets/plans/{pid}/fsm-demo.md: the demo console refused every call: 404 (no plan store-opening)`
- `GET /api/v1/tickets/plans/{pid}/fsm-runs: the demo console refused every call: 404 (no plan store-opening)`
- `POST /api/v1/tickets/plans/{pid}/fsm-runs: the demo console refused every call: 404 (no plan store-opening)`
- `GET /api/v1/tickets/plans/{pid}/fsm-runs/{rid}: the demo console refused every call: 404 (no plan store-opening)`
- `POST /api/v1/tickets/plans/{pid}/replay: the demo console refused every call: 404 (no plan store-opening)`
- `DELETE /api/v1/tickets/studies/{sid}: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `POST /api/v1/tickets/studies/{sid}/compare-read: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `GET /api/v1/tickets/studies/{sid}/erp-plan: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `GET /api/v1/tickets/studies/{sid}/erp-runs: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `POST /api/v1/tickets/studies/{sid}/erp-runs: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `GET /api/v1/tickets/studies/{sid}/families: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `GET /api/v1/tickets/studies/{sid}/fsm-plan: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `GET /api/v1/tickets/studies/{sid}/fsm-runs: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `POST /api/v1/tickets/studies/{sid}/fsm-runs: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `GET /api/v1/tickets/studies/{sid}/plan: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `GET /api/v1/tickets/studies/{sid}/read-figures: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `POST /api/v1/tickets/studies/{sid}/reread: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `GET /api/v1/tickets/studies/{sid}/source: the demo console refused every call: 404 (no study fixture-disk-cascade (studies are kept in memory for the 20 most recent))`
- `POST /api/v1/vuln/assets/{aid:path}/release: the demo console refused every call: 404 (not found: 'probe-aid')`
- `POST /api/v1/vuln/assets/{aid:path}/remediate: the demo console refused every call: 404 (not found: probe-aid)`
- `POST /api/v1/vuln/defender/disable: the demo console refused every call: 409 (no Azure account: add one under Cloud accounts first)`
- `POST /api/v1/vuln/defender/enable: the demo console refused every call: 409 (no Azure account: add one under Cloud accounts first)`
- `POST /api/v1/vuln/runs/{rid}/decide: the demo console refused every call: 404 (not found: 'rec-cf-sto-01')`
- `GET /api/v1/wireless/checks/{check}: the demo console refused every call: 404 (not run yet)`
- `POST /api/v1/wiz/check: the demo console refused every call: 409 (Wiz is not set up: enter the service account on Integrations > Wiz)`
- `POST /api/v1/wiz/fixes/{fix_id}/apply: the demo console refused every call: 404 (no such fix)`
- `POST /api/v1/wiz/fixes/{fix_id}/decision: the demo console refused every call: 404 (no such fix)`
- `POST /dp/v1/agents/register: the demo console refused every call: 401 (bad or missing data-plane signature)`
- `POST /dp/v1/agents/resolve: the demo console refused every call: 401 (bad or missing data-plane signature)`
- `POST /dp/v1/agents/{agent_id}/deregister: the demo console refused every call: 401 (bad or missing data-plane signature)`
- `POST /dp/v1/calibration: the demo console refused every call: 401 (bad or missing data-plane signature)`
- `GET /healthz/busy: the demo console refused every call: 404 (not found)`
- `DELETE /mcp: the demo console refused every call: 401`
- `GET /mcp: the demo console refused every call: 401`
- `GET /mcp/{tid}: the demo console refused every call: 401`
- `GET /scim/v2/Groups/{gid}: the demo console refused every call: 401 (the token is not valid)`
- `PUT /scim/v2/Groups/{gid}: the demo console refused every call: 422 (invalid body)`
- `GET /scim/v2/ResourceTypes/{name}: the demo console refused every call: 401 (the token is not valid)`
- `GET /scim/v2/Schemas: the demo console refused every call: 401 (the token is not valid)`
- `GET /scim/v2/Schemas/{sid}: the demo console refused every call: 401 (the token is not valid)`
- `GET /scim/v2/Users/{uid}: the demo console refused every call: 401 (the token is not valid)`
- `DELETE /sim/guidewire/{path:path}: the demo console refused every call: 404 (the Guidewire simulator is off)`
- `GET /sim/guidewire/{path:path}: the demo console refused every call: 404 (the Guidewire simulator is off)`
- `PATCH /sim/guidewire/{path:path}: the demo console refused every call: 404 (the Guidewire simulator is off)`
- `POST /sim/guidewire/{path:path}: the demo console refused every call: 404 (the Guidewire simulator is off)`

| Auth | Routes |
|---|---:|
| SCIM bearer token | 17 |
| bearer | 2210 |
| data-plane signature | 15 |
| public | 22 |
| public (console page or static file) | 14 |
| self-authenticating | 56 |

## Public and self-authenticating routes

| Method | Path | Why |
|---|---|---|
| GET | `/.well-known/oauth-authorization-server` | MCP authorization server metadata (RFC 8414): endpoints and scopes |
| GET | `/.well-known/oauth-protected-resource` | MCP protected-resource metadata (RFC 9728): resource and issuer only |
| GET | `/.well-known/oauth-protected-resource/mcp` | MCP protected-resource metadata (RFC 9728): resource and issuer only |
| GET | `/.well-known/oauth-protected-resource/mcp/{tid}` | MCP protected-resource metadata for one client's endpoint |
| GET | `/api/docs` | OpenAPI viewer: open with dev sign-in only; in proxy and oidc mode it needs a signed-in person (R9) |
| GET | `/api/openapi.json` | OpenAPI schema: open with dev sign-in only; in proxy and oidc mode it needs a signed-in person (R9) |
| POST | `/api/v1/auth/dev-login` | dev sign-in (CP_AUTH_MODE=dev only; 404 otherwise) |
| GET | `/api/v1/auth/dev-users` | dev sign-in picker (CP_AUTH_MODE=dev only; 404 otherwise) |
| POST | `/api/v1/auth/password-reset/confirm` | the code and the new password; one answer for every wrong, expired or used code, a lock after 5 failures, rate limited per address |
| GET | `/api/v1/auth/password-reset/options` | sign-in page: whether Forgot password? is offered (nothing about anyone) |
| POST | `/api/v1/auth/password-reset/request` | sends a reset code to an eligible person; one answer for every e-mail, padded to the same time, rate limited per e-mail and per address |
| POST | `/api/v1/auth/sso/callback` | identity provider's answer (checked by the flow's state) |
| POST | `/api/v1/auth/sso/discover` | e-mail domain -> identity provider (home-realm discovery) |
| GET | `/api/v1/auth/sso/options` | sign-in page: which identity providers are offered |
| POST | `/api/v1/auth/sso/start` | starts an OIDC/SAML sign-in |
| POST | `/api/v1/billing/webhook` | Stripe-Signature over the raw body; 503 until the signing secret is set |
| POST | `/api/v1/events/ingest` | per-source ingest token or a signed-in operator |
| POST | `/api/v1/events/ingest/{source}` | per-source ingest token or a signed-in operator (404 for an unknown source) |
| POST | `/api/v1/gateway/alerts/{tid}` | alert webhook: X-Gateway-Token compared in constant time; 401 otherwise |
| POST | `/api/v1/gateway/form/{tid}` | request form webhook: X-Gateway-Token compared in constant time; 401 otherwise |
| POST | `/api/v1/gateway/slack/{tid}/command` | Slack slash command: v0 HMAC-SHA256 over v0:timestamp:body with the client's signing secret, at most 5 minutes old; 401 otherwise |
| POST | `/api/v1/gateway/slack/{tid}/events` | Slack Events API: the same v0 signature; 401 otherwise |
| GET | `/api/v1/journey/config` | whether the public questionnaire, its model and submit are on (no client data) |
| GET | `/api/v1/meta` | brand, sign-in mode and catalogue summary for the sign-in page |
| GET | `/api/v1/password-reset/link/{token}` | one-time link page: shows only a button; 404/410 for an unknown, used or expired token; never reveals or uses up the value |
| POST | `/api/v1/password-reset/link/{token}` | one-time link button: reveals the value once and wipes it, or records the manager's answer; 404/410 for an unknown, used or expired token |
| POST | `/api/v1/servicedesk/mail/graph` | Microsoft Graph subscription: the validation token echoed as text; notifications need GRAPH_CLIENT_STATE (constant time); the message is read from the mailbox by the console; 503 until set up |
| POST | `/api/v1/servicedesk/mail/ses` | SES receiving through SNS: the desk's topic only, the SNS signature verified with the certificate from sns.<region>.amazonaws.com; 503 until set up |
| POST | `/api/v1/servicedesk/servicenow/inbound` | ServiceNow business rule: HMAC over timestamp and body with SNOW_WEBHOOK_SECRET (constant time); 503 until the secret is set |
| POST | `/api/v1/servicedesk/slack/events` | Slack Events API for the desk: v0 HMAC-SHA256 over v0:timestamp:body with SLACK_SIGNING_SECRET, 5 minutes, constant time; 503 until it is set |
| POST | `/api/v1/servicedesk/teams/messages` | the desk's Teams bot: a Bot Framework RS256 token (published keys, issuer, audience TEAMS_BOT_APP_ID, service URL, tenant); 401 otherwise, 503 unset |
| POST | `/api/v1/servicedesk/telemetry/ingest` | endpoint telemetry feed: X-Desk-Telemetry-Token compared in constant time with DESK_TELEMETRY_TOKEN (503 until it is set), else a signed-in platform admin; 401 otherwise |
| POST | `/api/v1/servicedesk/twilio/inbound` | Twilio SMS and WhatsApp: X-Twilio-Signature, HMAC-SHA1 over the URL and sorted form fields with TWILIO_AUTH_TOKEN, constant time, and the account's AccountSid; 401 otherwise, 503 unset |
| POST | `/api/v1/signup` | public sign-up (closed unless switched on; rate limited, optional captcha) |
| GET | `/api/v1/signup/config` | public sign-up page: whether sign-up is open, trial length (nothing secret) |
| POST | `/api/v1/signup/confirm` | one-time e-mailed sign-up token (rate limited) |
| GET | `/api/v1/snow-app/agents` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/agents/autonomy-request` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/approvals` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/approvals/{aid}/decide` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/catalogue` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/catalogue/{task}/request` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/changes` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/drills` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/drills` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/estate` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/estate/{ci_id}` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/estate/{ci_id}/metrics` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/events` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/events/{eid}` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/feed` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/home` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/knowledge` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/notifications` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/overview` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/patterns` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/patterns/{pid}/raise-problem` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/ping` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/records/event` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/records/{table}/{ref}/analysis` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/records/{table}/{ref}/ask` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/records/{table}/{ref}/diagnose` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/records/{table}/{ref}/escalate` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/records/{table}/{ref}/propose-fix` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/records/{table}/{ref}/timeline` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/runs/{run_id}` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/work` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/work/{key}` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/work/{key}/ask` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/work/{key}/escalate` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| GET | `/api/v1/snow-app/work/{key}/report` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/api/v1/snow-app/work/{key}/report/post` | the ServiceNow app (controlplane/snowapp): HMAC-SHA256 over method, path, person, roles and body with the client's app credential, 5 minutes, nonce once; 401 otherwise, then the mapped console user's permission |
| POST | `/dp/v1/enroll` | data-plane enrolment with a one-time, 24-hour token |
| GET | `/healthz` | liveness probe |
| GET | `/oauth/authorize` | OAuth authorization request: a registered client_id and its exact redirect URI, PKCE S256; only sends the browser to the console's consent page, where a signed-in person decides |
| POST | `/oauth/register` | RFC 7591 registration of a public client (grants nothing: a person still signs in and consents); redirect URIs checked, rate limited per address |
| POST | `/oauth/revoke` | RFC 7009 revocation by the assistant: client_id and its own token; 401 without a client |
| POST | `/oauth/token` | OAuth token endpoint: a one-time code with its PKCE verifier, the same client and redirect URI, or a refresh token bound to the client; 400/401 otherwise, failures rate limited |

## academy

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/academy` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, counts, features, itsm, meta, overview, pass_mark, programme, roles, shift, source, tenant | Home |
| GET | `/api/v1/clients/{tid}/academy/certifications` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | can, certifications, counts, expiring_days, learning_hosts, matrix, need_names, roles | Get Certs |
| GET | `/api/v1/clients/{tid}/academy/certifications/team` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | all_roles, certifications, expiring_days, people, role, roles, totals | Get Cert Team |
| GET | `/api/v1/clients/{tid}/academy/certifications/team.csv` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 text/csv | file | Get Cert Team Csv |
| PUT | `/api/v1/clients/{tid}/academy/certifications/{cid}/link` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | link, warning | Put Cert Link |
| POST | `/api/v1/clients/{tid}/academy/certifications/{cid}/record` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | mine | Post Cert Record |
| POST | `/api/v1/clients/{tid}/academy/certifications/{cid}/remove` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Cert Remove |
| POST | `/api/v1/clients/{tid}/academy/certifications/{cid}/verify` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Cert Verify |
| GET | `/api/v1/clients/{tid}/academy/manage` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | edits, focus, itsm, meta, pass_mark, roles, shift, shift_models, towers | Get Manage |
| PUT | `/api/v1/clients/{tid}/academy/manage` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Put Manage |
| GET | `/api/v1/clients/{tid}/academy/manage/roles/{rid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Get Manage Role |
| GET | `/api/v1/clients/{tid}/academy/roles/{rid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Get Role |
| POST | `/api/v1/clients/{tid}/academy/roles/{rid}/access/{aid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Access Confirmed |
| POST | `/api/v1/clients/{tid}/academy/roles/{rid}/modules/{mid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Module Done |
| POST | `/api/v1/clients/{tid}/academy/roles/{rid}/quiz` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Take Quiz |
| GET | `/api/v1/clients/{tid}/academy/roster` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | pass_mark, people, ready, roles, suggestions | Get Roster |
| POST | `/api/v1/clients/{tid}/academy/roster` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | assigned, skipped | One person ({"email", "role"}) or many at once ({"emails": [..], "role"}: each one assigned and audited; an address that is not an e-mail address is skipped with the reason). |
| POST | `/api/v1/clients/{tid}/academy/roster/remove` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | removed | Remove Roster |

## access

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/access/alerts` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of values | Alerts |
| POST | `/api/v1/access/alerts/{aid}/ack` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | ok | Ack |
| GET | `/api/v1/access/audit.csv` | bearer |  | none |  | 200 401 403 422 429 | 200 text/csv | file | Audit Csv |
| GET | `/api/v1/access/breakglass` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | alerts, items | Bg List |
| POST | `/api/v1/access/breakglass` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | created_at, created_by, email, label, last_used, open_reviews, pending_request, request_id, sealed, state, tenant_id, unsealed_until, uses | Bg Create |
| POST | `/api/v1/access/breakglass/seal` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Seal a break-glass account again: {"email"}. |
| POST | `/api/v1/access/breakglass/unseal` | bearer | decide | handler |  | 200 202 401 403 404 409 422 429 | 200 application/json | approvals, approved_by, decided_at, declined_by, different_team, ended_at, ended_by, expires_at, id, kind, kind_name, payload, reason, requested_at, requested_by, required, result, rule_names, rules,  | Ask to unseal a break-glass account: {"email", "reason", "hours"}. |
| POST | `/api/v1/access/delegations` | bearer | decide | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Add Delegation |
| POST | `/api/v1/access/delegations/{did}/revoke` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Revoke Delegation |
| POST | `/api/v1/access/elevations` | bearer |  | handler |  | 200 202 401 403 404 409 422 429 | 202 application/json | approvals, approved_by, can_decide, decided_at, declined_by, different_team, ended_at, ended_by, esign, expires_at, id, kind, kind_name, mine, payload, reason, requested_at, requested_by, required, re | Elevate |
| POST | `/api/v1/access/groups` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Add Group |
| DELETE | `/api/v1/access/groups/{gid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Remove Group |
| PATCH | `/api/v1/access/groups/{gid}` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Edit Group |
| POST | `/api/v1/access/keys` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, expires_at, id, key, last_used, name, owner, prefix, revoked_at, revoked_by, rotated_from, scopes, shown_once, state, tenant_id | A new key: shown once in the answer, stored hashed. |
| POST | `/api/v1/access/keys/{kid}/revoke` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, expires_at, id, last_used, name, owner, prefix, revoked_at, revoked_by, rotated_from, scopes, state, tenant_id | Revoke Key |
| POST | `/api/v1/access/keys/{kid}/rotate` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, expires_at, id, key, last_used, name, owner, prefix, revoked_at, revoked_by, rotated_from, scopes, shown_once, state, tenant_id | Rotate Key |
| GET | `/api/v1/access/me` | bearer | view_access | none |  | 200 401 403 429 | 200 application/json | alerts, base_role, coarse, elevated, elevation, email, fine, fine_names, personas, role, scopes, tenant_id, to_decide | Me |
| GET | `/api/v1/access/org` | bearer | manage_teams; view_access | none |  | 200 401 403 422 429 | 200 application/json | delegations, full, groups, kinds, tenant_id, units | Get Org |
| GET | `/api/v1/access/personas` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | items, permissions, presenter, role_defaults, roles, towers | Personas |
| POST | `/api/v1/access/personas` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | base_role, builtin, created_at, created_by, description, id, name, permissions, scopes, status, tenant_id, updated_at | Create Persona |
| DELETE | `/api/v1/access/personas/{pid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | ok | Retire Persona |
| PATCH | `/api/v1/access/personas/{pid}` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | base_role, builtin, created_at, created_by, description, id, name, permissions, scopes, status, tenant_id, updated_at | Edit Persona |
| GET | `/api/v1/access/policy` | bearer | manage_access_policy | none |  | 200 401 403 422 429 | 200 application/json | can_edit, can_weaken, enabled, rules, source, tenant_id, updated_at, updated_by, warnings | Get Policy |
| PUT | `/api/v1/access/policy` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | enabled, rules, source, tenant_id, updated_at, updated_by, warnings | Put Policy |
| GET | `/api/v1/access/privileges` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | agents, connectors, counts, dual, expansion, privileged_capabilities, reasons, safeguards, tasks, tasks_enabled | Privileges |
| GET | `/api/v1/access/requests` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of values | Requests |
| POST | `/api/v1/access/requests/{rid}/decide` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | approvals, approved_by, decided_at, declined_by, different_team, ended_at, ended_by, expires_at, id, kind, kind_name, payload, reason, requested_at, requested_by, required, result, rule_names, rules,  | Decide |
| POST | `/api/v1/access/requests/{rid}/end` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | approvals, approved_by, decided_at, declined_by, different_team, ended_at, ended_by, expires_at, id, kind, kind_name, payload, reason, requested_at, requested_by, required, result, rule_names, rules,  | End |
| POST | `/api/v1/access/requests/{rid}/withdraw` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Withdraw |
| GET | `/api/v1/access/reviews` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | due, items | List Reviews |
| POST | `/api/v1/access/reviews` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | comment, completed_at, completed_by, due_at, id, items, kind, ref, started_at, started_by, status, summary, tenant_id | Start Review |
| GET | `/api/v1/access/reviews/{rid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | comment, completed_at, completed_by, due_at, id, items, kind, ref, started_at, started_by, status, summary, tenant_id | Get Review |
| POST | `/api/v1/access/reviews/{rid}/complete` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Complete Review |
| PATCH | `/api/v1/access/reviews/{rid}/items` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Review Item |
| GET | `/api/v1/access/route` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | group | Route |
| GET | `/api/v1/access/service-accounts` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | items, max_days, platform_scopes, scopes, tenant_id | Service Accounts |
| POST | `/api/v1/access/service-accounts` | bearer |  | handler |  | 200 202 400 401 403 404 409 422 429 | 200 application/json | email, held, name, role, tenant_id | Create Service Account |
| GET | `/api/v1/access/session` | bearer |  | none |  | 200 400 401 403 404 409 429 | 200 application/json | sso | Session Info |
| POST | `/api/v1/access/session/logout` | bearer |  | none |  | 200 401 403 429 | 200 application/json | logout_url, ok | Logout |
| POST | `/api/v1/access/session/refresh` | bearer |  | none |  | 200 400 401 403 404 409 429 | 200 application/json | sso | Refresh |
| POST | `/api/v1/access/session/stepup` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | authorize_url, purpose, state | Sign in again (prompt=login, max_age=0) to confirm a key approval. |
| GET | `/api/v1/access/sessions` | bearer |  | none |  | 200 400 401 403 422 429 | 200 application/json | current, items, scope | Everyone sees their own sessions; people who manage users see their client's. One person's sessions: POST /sessions/search with the e-mail in the body, never in the URL (proxy and access logs keep... |
| POST | `/api/v1/access/sessions/revoke-all` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Sign a person out everywhere (yourself: every other session too). |
| POST | `/api/v1/access/sessions/search` | bearer |  | handler |  | 200 401 403 422 429 | 200 application/json | current, items, scope | One person's sessions (or, without an e-mail, the same list as GET /sessions): {"email", "tenant", "ended"}. |
| POST | `/api/v1/access/sessions/{sid}/revoke` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | ok | Revoke Session |
| GET | `/api/v1/access/sso` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | can_switch_off_stepup, items, kinds, personas, redirect_uri, scim_url, stepup_default, tenant_id | Connections |
| POST | `/api/v1/access/sso` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | allowed_domains, audience, claims, client_id, created_at, created_by, default_persona, discovery, enabled, has_secret, id, idle_minutes, issuer, jit, jwks_uri, kind, kind_name, name, readonly, redirec | Create |
| POST | `/api/v1/access/sso/discover` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Discover |
| DELETE | `/api/v1/access/sso/mappings/{mid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Remove Mapping |
| PATCH | `/api/v1/access/sso/mappings/{mid}` | bearer |  | handler |  | 200 202 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Edit Mapping |
| POST | `/api/v1/access/sso/scim-tokens/{token_id}/revoke` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | ok | Revoke Scim Token |
| DELETE | `/api/v1/access/sso/{sid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Remove |
| PATCH | `/api/v1/access/sso/{sid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | allowed_domains, audience, claims, client_id, created_at, created_by, default_persona, discovery, enabled, has_secret, id, idle_minutes, issuer, jit, jwks_uri, kind, kind_name, name, readonly, redirec | Edit |
| POST | `/api/v1/access/sso/{sid}/mappings` | bearer |  | handler |  | 200 202 400 401 403 404 409 422 429 | 200 application/json | id, status | Add Mapping |
| POST | `/api/v1/access/sso/{sid}/preview` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | default_used, matched, persona_names, personas, role, skipped, tenant_id | What a person with these groups and app roles would get (nothing changes). |
| GET | `/api/v1/access/sso/{sid}/scim-tokens` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Scim Tokens |
| POST | `/api/v1/access/sso/{sid}/scim-tokens` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | expires_at, id, scim_url, shown_once, token | Issue Scim Token |
| PUT | `/api/v1/access/sso/{sid}/secret` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | The client secret: stored encrypted, never shown again (an empty value removes it). |
| POST | `/api/v1/access/sso/{sid}/test` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | authorize_url, purpose, state | Test sign-in: the admin signs in at the provider (as themselves or a test user) and sees the claims and what the console would do. Nobody is created or changed. |
| GET | `/api/v1/access/two-people` | bearer | read; write_settings | none |  | 200 400 401 403 422 429 | 200 application/json | can_mark, can_unmark, default, tenant, workflows | The client's workflows marked as needing two people, and what the caller may change. |
| PUT | `/api/v1/access/two-people` | bearer | write_settings | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | kind, two_people, workflow | {tenant_id, workflow, two_people: true\|false, reason}. Marking: client and platform admins; taking it off: platform admins. Audited as two_people.set or two_people.clear. |
| POST | `/api/v1/access/units` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Add Unit |
| DELETE | `/api/v1/access/units/{uid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Remove Unit |
| PATCH | `/api/v1/access/units/{uid}` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Edit Unit |
| POST | `/api/v1/access/units/{uid}/members` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Members |
| GET | `/api/v1/access/users` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | items, tenant_id | Users |
| POST | `/api/v1/access/users/personas/assign` | bearer |  | handler |  | 200 202 401 403 404 409 422 429 | 200 application/json | email, ok, persona | Give a persona: {"email", "persona_id", "reason"}. An admin-level one is an access request (approved by others) unless the client has neither four-eyes nor dual authorization. |
| POST | `/api/v1/access/users/personas/remove` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Take a persona away: {"email", "persona_id"}. |
| GET | `/api/v1/access/view-as` | bearer |  | none |  | 200 401 403 429 | 200 application/json (not captured) | (not captured) | Get View |
| POST | `/api/v1/access/view-as` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Start |
| POST | `/api/v1/access/view-as/end` | bearer |  | none |  | 200 401 403 429 | 200 application/json (not captured) | (not captured) | End |
| POST | `/api/v1/auth/password-reset/confirm` | public |  | handler | password_reset (on, client) | 200 400 409 422 429 502 | 200 application/json (not captured) | (not captured) | {"email", "code", "password"}: the new password, with the code. Then every session ends and a notice is e-mailed. One answer for a wrong, expired or used code; five failures lock the e-mail for 30... |
| GET | `/api/v1/auth/password-reset/options` | public |  | none | password_reset (on, client) | 200 429 | 200 application/json | code_minutes, enabled, password_rule | Whether the sign-in page shows "Forgot password?": the switch is on and this console holds passwords (the user pool). Says nothing about any person. |
| POST | `/api/v1/auth/password-reset/request` | public |  | handler | password_reset (on, client) | 200 409 422 429 | 200 application/json | code_minutes, message, ok, organisation | {"email"}: a reset code by e-mail to an invited, active person; the same answer for every e-mail, after the same time. An e-mail whose domain signs in with its organisation is told to reset there (... |
| POST | `/api/v1/auth/sso/callback` | public |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created, email, expires_at, id, idle_minutes, return_to, token | The browser came back from the provider: code, state and the PKCE verifier it kept. |
| POST | `/api/v1/auth/sso/discover` | public |  | handler |  | 200 404 422 429 | 200 application/json (not captured) | (not captured) | Discover For |
| GET | `/api/v1/auth/sso/options` | public |  | none |  | 200 429 | 200 application/json | enabled, single | Whether single sign-on is set up (the sign-in page then asks for a work e-mail). |
| POST | `/api/v1/auth/sso/start` | public |  | handler |  | 200 400 403 404 409 422 429 | 200 application/json | authorize_url, purpose, state | The browser sends its PKCE challenge (S256) and gets the provider's authorize URL and the state to check. |
| GET | `/api/v1/clients/{tid}/people` | bearer | invite_people | none |  | 200 401 403 404 422 429 | 200 application/json | can_invite, console_url, invitation_text, invites_closed, items, personas, rate, signin, signin_check, tenant_id, valid_days | The client's people with each one's state (the console's records and, on the hosted console, the user pool's), what the caller may do for each, the personas the caller may invite (with what each is... |
| POST | `/api/v1/clients/{tid}/people/invite` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | already, console_url, created, email, next, ok, persona, reactivated, signin, signin_state | {"email", "name", "persona"}: add (or reactivate) the person in this client with the persona, and create their sign-in. Answers what happens next in one sentence. |
| POST | `/api/v1/clients/{tid}/people/remove` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | email, next, ok, sessions_ended, signin_state | Deactivate the person in the console, end their sessions and switch off their sign-in in the user pool. Nothing is deleted: inviting them again switches both back on. |
| POST | `/api/v1/clients/{tid}/people/resend` | bearer |  | handler |  | 200 401 403 404 409 422 429 502 | 200 application/json | console_url, email, next, ok, signin, signin_state | Send the invitation e-mail again: a new temporary password, valid INVITE_VALID_DAYS again, so it also renews an expired invitation (Cognito AdminCreateUser with MessageAction RESEND). Someone who h... |
| POST | `/api/v1/clients/{tid}/people/reset-authenticator` | bearer |  | handler |  | 200 401 403 404 409 422 429 502 | 200 application/json | email, next, ok, result, sessions_ended | {"email", "confirm": true}: for someone stuck with the authenticator app (a lost phone, the wrong kind of account in the app). Removes their authenticator in the user pool: at the next sign-in they... |
| GET | `/api/v1/platform/password-reset` | bearer | platform | none | password_reset (on, client) | 200 401 403 429 | 200 application/json | code_minutes, codes, limits, on, signin | Platform Get |
| POST | `/api/v1/platform/password-reset` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | ok, on | {"on": bool}: "Forgot password?" for everyone on this console (each client also has its own switch). |
| GET | `/scim/v2/Groups` | SCIM bearer token |  | none |  | 200 401 429 | 200 application/scim+json | Resources, itemsPerPage, schemas, startIndex, totalResults | List groups |
| POST | `/scim/v2/Groups` | SCIM bearer token |  | none |  | 200 201 401 422 429 | 201 application/scim+json | displayName, externalId, id, members, meta, schemas | Create group |
| DELETE | `/scim/v2/Groups/{gid}` | SCIM bearer token |  | none |  | 200 204 401 404 429 | 204 application/json | empty | Delete group |
| GET | `/scim/v2/Groups/{gid}` | SCIM bearer token |  | none |  | 200 401 404 429 | 200 application/json (not captured) | (not captured) | Get group |
| PATCH | `/scim/v2/Groups/{gid}` | SCIM bearer token |  | none |  | 200 401 404 422 429 | 200 application/scim+json | displayName, externalId, id, members, meta, schemas | Patch group |
| PUT | `/scim/v2/Groups/{gid}` | SCIM bearer token |  | none |  | 200 401 404 422 429 | 200 application/json (not captured) | (not captured) | Replace group |
| GET | `/scim/v2/ResourceTypes` | SCIM bearer token |  | none |  | 200 401 429 | 200 application/scim+json | Resources, itemsPerPage, schemas, startIndex, totalResults | Resource types |
| GET | `/scim/v2/ResourceTypes/{name}` | SCIM bearer token |  | none |  | 200 401 404 429 | 200 application/json (not captured) | (not captured) | Resource type |
| GET | `/scim/v2/Schemas` | SCIM bearer token |  | none |  | 200 401 429 | 200 application/json (not captured) | (not captured) | Schemas |
| GET | `/scim/v2/Schemas/{sid}` | SCIM bearer token |  | none |  | 200 401 404 429 | 200 application/json (not captured) | (not captured) | Schema |
| GET | `/scim/v2/ServiceProviderConfig` | SCIM bearer token |  | none |  | 200 401 429 | 200 application/scim+json | authenticationSchemes, bulk, changePassword, documentationUri, etag, filter, meta, patch, schemas, sort | Service provider config |
| GET | `/scim/v2/Users` | SCIM bearer token |  | none |  | 200 401 429 | 200 application/scim+json | Resources, itemsPerPage, schemas, startIndex, totalResults | List users |
| POST | `/scim/v2/Users` | SCIM bearer token |  | none |  | 200 201 401 422 429 | 201 application/scim+json | active, displayName, emails, externalId, id, meta, name, schemas, urn:ietf:params:scim:schemas:extension:enterprise:2.0:User, userName | Create user |
| DELETE | `/scim/v2/Users/{uid}` | SCIM bearer token |  | none |  | 200 204 401 404 429 | 204 application/json | empty | Deprovision: the person is deactivated in the console (kept for the audit trail) and their sessions end. |
| GET | `/scim/v2/Users/{uid}` | SCIM bearer token |  | none |  | 200 401 404 429 | 200 application/json (not captured) | (not captured) | Get user |
| PATCH | `/scim/v2/Users/{uid}` | SCIM bearer token |  | none |  | 200 401 404 422 429 | 200 application/scim+json | active, displayName, emails, externalId, id, meta, name, schemas, urn:ietf:params:scim:schemas:extension:enterprise:2.0:User, userName | Patch user |
| PUT | `/scim/v2/Users/{uid}` | SCIM bearer token |  | none |  | 200 401 404 422 429 | 200 application/scim+json | active, displayName, emails, externalId, id, meta, name, schemas, title, urn:ietf:params:scim:schemas:extension:enterprise:2.0:User, userName | Replace user |

## agentid

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/agent-register` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | can, client, default_owner, engine, env, generated_at, items, read_only, summary, tenant | Get Register |
| GET | `/api/v1/agent-register/export` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 text/csv | file | Export |
| GET | `/api/v1/agent-register/leases` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | items | Get Leases |
| PUT | `/api/v1/agent-register/owners` | bearer | platform; read | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Put Owners |
| GET | `/api/v1/agent-register/{aid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | activity, agent_id, can, capabilities, card, card_hash, connector_count, connectors, core, credentials, default_escalation, default_tier, description, enabled, id, job, leases, limits, name, owners, p | Get Agent |
| POST | `/api/v1/agent-register/{aid}/accept` | bearer | read | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Accept |
| POST | `/api/v1/agent-register/{aid}/pause` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | agent, agent_id, ok, paused, why | Pause |
| POST | `/api/v1/agent-register/{aid}/resume` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | agent, agent_id, ok, paused, why | Resume |

## agentkpis

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/agent-kpis` | bearer |  | none | agent_kpis (on, client) | 200 401 403 409 422 429 | 200 application/json | cause_labels, causes, clients, cloud_cost_note, cost_sources, days, demo_runs, dims, groups, outcomes, period, series, tiers, totals, truncated | Kpis |
| GET | `/api/v1/agent-kpis/export.csv` | bearer |  | none | agent_kpis (on, client) | 200 401 403 409 422 429 | 200 text/csv | file | Export Csv |
| GET | `/api/v1/agent-kpis/quality` | bearer |  | none | agent_kpis (on, client) | 200 401 403 409 422 429 | 200 application/json | agents, days, notes, online, period, suites | Quality |
| GET | `/api/v1/agent-kpis/runs` | bearer |  | none | agent_kpis (on, client) | 200 401 403 409 422 429 | 200 application/json | days, dim, items, key, metric, period, total, value | Runs |

## agentobs

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| DELETE | `/api/v1/agent-observability/export` | bearer | write_settings | none | agent_observability (on, client); agent_trace_export (off: 409 until turned on, client) | 200 400 401 403 409 422 429 | 200 application/json | allowed, configured, enabled, endpoint, feature, header, key_set, limits, note, project, protocol, protocols, queued, refusal, set_at, set_by, state, stats, tenant | Export Remove |
| GET | `/api/v1/agent-observability/export` | bearer |  | none | agent_observability (on, client); agent_trace_export (off: 409 until turned on, client) | 200 400 401 403 409 422 429 | 200 application/json | allowed, configured, enabled, endpoint, feature, header, key_set, limits, note, project, protocol, protocols, queued, refusal, set_at, set_by, state, stats, tenant | Export View |
| PUT | `/api/v1/agent-observability/export` | bearer | write_settings | handler | agent_observability (on, client); agent_trace_export (off: 409 until turned on, client) | 200 400 401 403 409 422 429 | 200 application/json | allowed, configured, enabled, endpoint, feature, header, key_set, limits, note, project, protocol, protocols, queued, refusal, set_at, set_by, state, stats, tenant | Export Set |
| POST | `/api/v1/agent-observability/export/test` | bearer | write_settings | none | agent_observability (on, client); agent_trace_export (off: 409 until turned on, client) | 200 400 401 403 409 422 429 | 200 application/json | at, message, ms, ok, refused, status, view | Export Test |
| GET | `/api/v1/agent-observability/fleet` | bearer |  | none | agent_observability (on, client) | 200 401 403 409 422 429 | 200 application/json | active_24h, clients, paused, running, waiting | Fleet |
| GET | `/api/v1/agent-observability/reach` | bearer |  | none | agent_observability (on, client) | 200 401 403 409 422 429 | 200 application/json | agents, days, items, system_changes, unapproved_writes | Reach |
| GET | `/api/v1/agent-observability/rollback` | bearer |  | none | agent_observability (on, client) | 200 401 403 409 422 429 | 200 application/json | acted_runs, count, days, failed, items, rates, worked | Rollback |
| GET | `/api/v1/agent-observability/runs` | bearer |  | none | agent_observability (on, client) | 200 401 403 409 422 429 | 200 application/json | days, items, total, totals | Runs |
| GET | `/api/v1/agent-observability/runs/{rid}/trace` | bearer |  | none | agent_observability (on, client) | 200 401 403 404 409 422 429 | 200 application/json | approvals, links, note, run, source, spans, start | Run Trace |
| GET | `/api/v1/agent-observability/security` | bearer |  | none | agent_observability (on, client) | 200 401 403 409 422 429 | 200 application/json | days, direct_db_refusals, gateway_lock_refusals, guard_blocks, injection, providers, quarantined, redactions, refused_calls, scope_denials, unusual | Security |
| GET | `/api/v1/agent-observability/status` | bearer |  | none | agent_observability (on, client) | 200 401 403 409 422 429 | 200 application/json | enabled, export, local, retention_days, runs_in_memory, tenants | Status |

## agentregistry

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/agent-marketplace` | bearer | write_settings | none | agent_marketplace (on, client); external_agents (off: 409 until turned on, client) | 200 400 401 403 409 422 429 | 200 application/json | can_change, external, external_agents_on, platform, switch, tenant | Listing |
| POST | `/api/v1/agent-marketplace/external/{agent_id}/request` | bearer |  | handler | agent_marketplace (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Request External |
| GET | `/api/v1/agent-marketplace/requests` | bearer | platform | none | agent_marketplace (on, client) | 200 400 401 403 409 422 429 | 200 application/json | requests | Requests |
| POST | `/api/v1/agent-marketplace/requests/{rid}/close` | bearer | platform | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Close |
| POST | `/api/v1/agent-marketplace/{aid}/add` | bearer |  | none | agent_marketplace (on, client) | 200 202 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Add |
| POST | `/api/v1/agent-marketplace/{aid}/remove` | bearer |  | none | agent_marketplace (on, client) | 200 202 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Remove |
| GET | `/api/v1/agent-registry` | bearer | platform; read | none | external_agents (off: 409 until turned on, client) | 200 400 401 403 409 422 429 | 200 application/json | can_manage, external, ours, switch, switch_on | Listing |
| GET | `/api/v1/agent-registry/directory` | bearer |  | none | agent_registry (off: 409 until turned on, client) | 200 400 401 403 409 422 429 | 200 application/json | agents, switch, switch_on, tenant | Listing |
| GET | `/api/v1/agent-registry/directory/resolve` | bearer |  | none | agent_registry (off: 409 until turned on, client) | 200 400 401 403 409 422 429 | 200 application/json | agents | Resolve |
| POST | `/api/v1/agent-registry/external` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Register |
| GET | `/api/v1/agent-registry/external/{aid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | One |
| PUT | `/api/v1/agent-registry/external/{aid}` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Edit |
| POST | `/api/v1/agent-registry/external/{aid}/check` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Check |
| POST | `/api/v1/agent-registry/external/{aid}/disable` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Disable |
| POST | `/api/v1/agent-registry/external/{aid}/enable` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Enable |
| POST | `/api/v1/agent-registry/external/{aid}/try` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Try Call |
| POST | `/api/v1/agent-registry/external/{aid}/verify` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Verify |
| GET | `/api/v1/agent-registry/ours/{aid}/card` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Our Card |
| GET | `/api/v1/agent-registry/sends` | bearer | platform; read | none |  | 200 400 401 403 422 429 | 200 application/json | items | Sends |
| POST | `/dp/v1/agents/register` | data-plane signature |  | handler | agent_registry (off: 409 until turned on, client) | 200 401 409 422 429 | 200 application/json (not captured) | (not captured) | Dp Register |
| POST | `/dp/v1/agents/resolve` | data-plane signature |  | handler | agent_registry (off: 409 until turned on, client) | 200 401 409 422 429 | 200 application/json (not captured) | (not captured) | Dp Resolve |
| POST | `/dp/v1/agents/{agent_id}/deregister` | data-plane signature |  | none | agent_registry (off: 409 until turned on, client) | 200 401 404 409 422 429 | 200 application/json (not captured) | (not captured) | Dp Deregister |

## agentsafety

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/tenants/{tid}/agent-safety` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | breakers, can_edit, four_eyes, settings, standing, tenant, why_not | Get View |
| PUT | `/api/v1/tenants/{tid}/agent-safety` | bearer | write_settings | handler |  | 200 202 401 403 404 409 422 429 | 200 application/json | changed, held, scopes, settings | Put Settings |
| POST | `/api/v1/tenants/{tid}/agent-safety/preview` | bearer | read | handler |  | 200 401 403 404 422 429 | 200 application/json | changes, errors, four_eyes, nothing, ok, rows, second_person | Post Preview |
| GET | `/api/v1/tenants/{tid}/agent-safety/standing-write` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | count, days, expected, items, no_approval, ok, tenant, with_approval, write_leases | Get Standing |

## aigateway

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| POST | `/api/v1/ai-gateway/cache/invalidate` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | invalidated, note | Invalidate Cache |
| GET | `/api/v1/ai-gateway/guard-events` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | items | Get Guard Events |
| GET | `/api/v1/ai-gateway/metrics` | bearer | platform | none |  | 200 401 403 422 429 | 200 application/json | cache, days, guards, routes, trace | Get Metrics |
| GET | `/api/v1/ai-gateway/profiles` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | applied, last_result, profiles, reminder | List Profiles |
| GET | `/api/v1/ai-gateway/profiles/reminder` | bearer | read | none |  | 200 401 403 429 | 200 application/json | state | The reminder for the console's banner (platform admins; others get none). |
| POST | `/api/v1/ai-gateway/profiles/{pid}/apply` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | applied_at, applied_by, done, id, name, remind_at, reminder | Apply Profile |
| POST | `/api/v1/ai-gateway/profiles/{pid}/enforce-agent-runs` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | agent_modes, at, profile, state, text | Enforce |
| GET | `/api/v1/ai-gateway/settings` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | active, cache, defaults, private, router, settings, trace | Get Settings |
| PUT | `/api/v1/ai-gateway/settings` | bearer | platform | handler |  | 200 202 400 401 403 422 429 | 200 application/json | active, cache, defaults, private, router, settings, trace | Put Settings |
| POST | `/api/v1/ai-gateway/settings/reset` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | active, cache, defaults, private, router, settings, trace | Reset Settings |
| GET | `/api/v1/ai-gateway/traces` | bearer | platform | none |  | 200 401 403 422 429 | 200 application/json | trace, traces | Recent Traces |
| POST | `/api/v1/help/ask/stream` | bearer | read | handler |  | 200 400 401 403 422 429 | 200 text/event-stream | stream | The help assistant's answer as Server-Sent Events: status events while it works, the answer in pieces once it is complete and checked, then the whole result (as POST /api/v1/help/ask returns it). |
| GET | `/api/v1/runs/{rid}/trace` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | export, local, note, run_id, source, traces | Run Trace |

## aiproof

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| POST | `/api/v1/ai-proof/check` | bearer | platform | none |  | 200 401 403 409 429 | 200 application/json | at, since, steps | Check Route |
| GET | `/api/v1/ai-proof/feed` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | at, day, hour, rows | Feed Route |
| GET | `/api/v1/ai-proof/status` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | at, batfish, can_edit, decisions, gateway, presenter | Status Route |

## approvalchannels

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/approval-channels` | bearer | read | none |  | 200 401 403 429 | 200 application/json | announced, can_decide_in_slack, errors, ready, running, settings, since, slack_bot | Status |
| PUT | `/api/v1/approval-channels` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | announced, can_decide_in_slack, errors, ready, running, settings, since, slack_bot | Put |
| POST | `/api/v1/approval-channels/run` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | pass, status | Run |

## approvalplan

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/approvals/{aid}/plan` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Plan |

## automations

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/automations` | bearer | read | none |  | 200 401 403 429 | 200 application/json | automations, can_run, cmdb, event_hub, fleet, schedule_choices | Overview |
| GET | `/api/v1/automations/fleet` | bearer | read | none |  | 200 400 401 403 422 429 | 200 application/json | devices, mode | Fleet |
| POST | `/api/v1/automations/fleet/reset` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | devices, problems, scenario | Fleet Reset |
| GET | `/api/v1/automations/runs` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | array of values | Runs |
| GET | `/api/v1/automations/runs/{rid}` | bearer | read | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Run Detail |
| GET | `/api/v1/automations/runs/{rid}/report.csv` | bearer | read | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Run Csv |
| GET | `/api/v1/automations/schedules` | bearer | read | none |  | 200 401 403 429 | 200 application/json | core-switch-9300-health, ofc-router-health, sdwan-health, switch-6805-health | Schedules |
| GET | `/api/v1/automations/{aid}` | bearer | read | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | checks, collect, connector, default_schedule_minutes, family, id, last, live, mapping, name, original, platform, related_tasks, report_task, running, schedule, simulated_devices, summary, team_format | Detail |
| GET | `/api/v1/automations/{aid}/baselines` | bearer | read | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | array of captured_at, captured_by, config_lines, device, keys, source, summary | Baselines |
| POST | `/api/v1/automations/{aid}/baselines` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Capture |
| POST | `/api/v1/automations/{aid}/run` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, actor, automation, error, events, finished_at, id, mode, report, started_at, status, summary, trigger | Run Now |
| PUT | `/api/v1/automations/{aid}/schedule` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | enabled, every_minutes, last_at, last_error, mode, next_at, updated_by | Schedule |

## autoprojects

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/autoprojects` | bearer |  | none |  | 200 400 401 403 422 429 | 200 application/json | can, clients, counts, demo, kind, projects, templates | Projects |
| POST | `/api/v1/autoprojects` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | checks, client, demo, end_date, id, kind, late, name, next_gate, offering_id, phase, phases, progress, risks, source, start_date, status, target, template, template_id, tenant_id, tower | Create |
| GET | `/api/v1/autoprojects/catalogue` | bearer |  | none |  | 200 400 401 403 409 422 429 | 200 application/json | all, can, clients, facets, filters, items, labels, overview, page, page_size, pages, q, sort, total | Catalogue |
| GET | `/api/v1/autoprojects/catalogue/{oid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | can, clients, labels, offering, related, template | Offering |
| POST | `/api/v1/autoprojects/catalogue/{oid}/start` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | checks, client, demo, end_date, id, kind, late, name, next_gate, offering_id, phase, phases, progress, risks, source, start_date, status, target, template, template_id, tenant_id, tower | Start |
| POST | `/api/v1/autoprojects/demo` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created, project | Demo |
| GET | `/api/v1/autoprojects/templates` | bearer |  | none |  | 200 400 401 403 422 429 | 200 application/json | array of category, checks, decisions, depth, gates, has_design, id, kind, labs, name, phases, raci, source, summary, target, tasks, waves, weeks | Templates |
| GET | `/api/v1/autoprojects/templates/{tid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Template |
| DELETE | `/api/v1/autoprojects/{pid}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | removed | Delete Project |
| GET | `/api/v1/autoprojects/{pid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | agents, can, card, connections, design, phases, project, supervisor, tasks, template, today | Project |
| PATCH | `/api/v1/autoprojects/{pid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, created_by, demo, id, kind, name, notes, offering_id, start_date, status, template_id, tenant_id, tower, updated_at, updated_by | Patch Project |
| GET | `/api/v1/autoprojects/{pid}/checks` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | check, runs | Checks |
| POST | `/api/v1/autoprojects/{pid}/checks/run` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | results | Run Checks |
| POST | `/api/v1/autoprojects/{pid}/checks/{check}/run` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | check_key, evidence, id, kind, mode, project_id, raid, run_at, run_by, run_no, status, summary, tenant_id | Run Check |
| GET | `/api/v1/autoprojects/{pid}/decisions` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, decisions | Decisions |
| PUT | `/api/v1/autoprojects/{pid}/decisions/{key}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | choice, chosen, decided, default, id, note, options, task, task_name, task_row, topic, updated_at, updated_by, why | Put Decision |
| GET | `/api/v1/autoprojects/{pid}/docs` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, docs | Docs |
| GET | `/api/v1/autoprojects/{pid}/docs/{did}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Doc |
| GET | `/api/v1/autoprojects/{pid}/docs/{did}/download` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Download |
| POST | `/api/v1/autoprojects/{pid}/docs/{kind}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | agent, content, generated_at, generated_by, id, kind, project_id, sources, tenant_id, title, version | Generate |
| GET | `/api/v1/autoprojects/{pid}/gates` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, gates | Gates |
| POST | `/api/v1/autoprojects/{pid}/gates/{gate}/request` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Request Gate |
| GET | `/api/v1/autoprojects/{pid}/labs` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, labs | Labs |
| PATCH | `/api/v1/autoprojects/{pid}/labs/{key}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | blueprint, blueprint_name, id, key, kind, lab, lab_id, name, note, project_id, status, tenant_id, updated_at, updated_by | Patch Lab |
| POST | `/api/v1/autoprojects/{pid}/labs/{key}/plan` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Create the blueprint's lab through the Labs service and run its plan (no cloud resource is made: the build waits for an approval of its cost on the Labs page). Needs "labs" (platform admins). |
| GET | `/api/v1/autoprojects/{pid}/raid` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, raid | Raid |
| POST | `/api/v1/autoprojects/{pid}/raid` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, id, key, kind, mitigation, origin, owner, project_id, severity, status, tenant_id, text, updated_at, updated_by | Add Raid |
| PATCH | `/api/v1/autoprojects/{pid}/raid/{rid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, id, key, kind, mitigation, origin, owner, project_id, severity, status, tenant_id, text, updated_at, updated_by | Patch Raid |
| POST | `/api/v1/autoprojects/{pid}/tasks` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | doc, end_date, id, key, name, note, ord, owner, package, party, phase, project_id, start_date, status, tenant_id, updated_at, updated_by | Add Task |
| PATCH | `/api/v1/autoprojects/{pid}/tasks/{task}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | doc, end_date, id, key, name, note, ord, owner, package, party, phase, project_id, start_date, status, tenant_id, updated_at, updated_by | Patch Task |

## awsorg

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/aws-org` | bearer | write_settings | none |  | 200 401 403 404 422 429 | 200 application/json | accounts, can_change, counts, discovery, limits, principal, region_choices, settings, switch, tenant_id, totals | View |
| GET | `/api/v1/clients/{tid}/aws-org/accounts` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | accounts, counts, offset, total, totals | Get Accounts |
| POST | `/api/v1/clients/{tid}/aws-org/accounts` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | action, changed | Post Accounts |
| POST | `/api/v1/clients/{tid}/aws-org/alarms` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | accounts, alarms, calls, errors, events_per_second, hub, ingest_seconds, read_seconds | Post Alarms |
| POST | `/api/v1/clients/{tid}/aws-org/check` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | accounts, calls, read_seconds, regions, seconds, statuses | Post Check |
| POST | `/api/v1/clients/{tid}/aws-org/discover` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | accounts, at, by, calls, left, new, org_id, ous, seconds | Post Discover |
| POST | `/api/v1/clients/{tid}/aws-org/inventory` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | account_regions, calls, errors, instances, read_seconds, seconds, skipped_fresh | Post Inventory |
| PUT | `/api/v1/clients/{tid}/aws-org/settings` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | accounts, can_change, counts, discovery, limits, principal, region_choices, settings, switch, tenant_id, totals | Put Settings |
| GET | `/api/v1/clients/{tid}/aws-org/template` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | external_id, files, home_region, lint, notes, operator_roles, principal, principal_set, revoke, steps | Get Template |
| GET | `/api/v1/clients/{tid}/usage` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | charge_basis, currency, days_in_month, days_sampled, last_sample, management_account_id, month, notes, org_id, period, rows, totals, unit_price | Get Usage |
| GET | `/api/v1/clients/{tid}/usage.csv` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/csv | file | Get Usage Csv |

## backup

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/admin/backup` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | account, every_h, excludes, history, includes, keep_days, last, last_success, next_at, reason, running, supported, target | Backup Status |
| POST | `/api/v1/admin/backup` | bearer | platform | none |  | 200 401 403 409 422 429 | 200 application/json | account_id, at, audit_entries, blob, by, bytes, container, db_bytes, db_sha256, deleted, duration_s, kept, ok, oldest, reason, resource_group, sha256, storage_account, subscription_id, tables | Back up the console's database to the Azure subscription now. ?wait=true waits for the result. |

## backupops

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/backups` | bearer | labs; platform; read; write_settings | none | backup_assurance (on, client); backup_fixes (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | accounts, approvals_tenant, as_of, can, findings, fixes, label, plans, policy, simulated, source, totals, vaults | Overview |
| GET | `/api/v1/backups/actions` | bearer | read | none | backup_assurance (on, client) | 200 401 403 409 422 429 | 200 application/json | array of values | Actions |
| POST | `/api/v1/backups/actions` | bearer |  | handler | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, decided_by, finding, finding_data, fix, id, note, op, requested_at, requested_by, result, simulated, source, status, target, task, tenant, title, what | Propose |
| POST | `/api/v1/backups/actions/reset` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | actions, reset, tests | Reset |
| GET | `/api/v1/backups/coverage.csv` | bearer | read | none | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 text/csv | file | Coverage Csv |
| GET | `/api/v1/backups/findings.csv` | bearer | read | none | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 text/csv | file | Findings Csv |
| GET | `/api/v1/backups/live` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | accounts, message, state | Live |
| POST | `/api/v1/backups/live/read` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | account, aws_account, message, read_at, status | Live Read |
| PUT | `/api/v1/backups/live/settings` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | role_arn, security_group, subnet | Live Settings |
| PUT | `/api/v1/backups/policy` | bearer |  | handler | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | policy | Set Policy |
| GET | `/api/v1/backups/reports` | bearer | read | none | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | accounts, by_tier, current, label, month, months, simulated, tests, totals, trend | Reports |
| GET | `/api/v1/backups/reports/{month}.csv` | bearer | read | none | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 text/csv | file | Report Csv |
| GET | `/api/v1/backups/reports/{month}/evidence.zip` | bearer | read | none | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 application/zip | file | Evidence |
| GET | `/api/v1/backups/reports/{month}/tests.csv` | bearer | read | none | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 text/csv | file | Report Tests Csv |
| GET | `/api/v1/backups/resources` | bearer | read | none | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | array of account, account_name, age_hours, arn, id, in_plan, kind, last_backup, last_job, latest_rp, name, needs_backup, plans, region, rpo_hours, tier, tiered, vault, within_rpo | Resources |
| GET | `/api/v1/backups/restore-tests` | bearer | labs; platform; read; write_settings | none | backup_assurance (on, client); backup_restore_tests_live (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | can, native_plan, schedule, tests | Tests |
| POST | `/api/v1/backups/restore-tests/run` | bearer |  | handler | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | tests | Run Tests |
| PUT | `/api/v1/backups/restore-tests/schedule` | bearer | labs | handler | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | day, last_month, mode, next_run, on, per_tier, source, tiers_due_next | Set Schedule |
| GET | `/api/v1/backups/restore-tests/{tid}` | bearer | read | none | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | account, account_name, checks, cleanup, error, finished, id, intact, isolation, mode, month, outcome, probe, recovery_point_age_hours, recovery_point_arn, recovery_point_created, region, requested_by, | Test |
| GET | `/api/v1/backups/storage` | bearer | platform; read; write_settings | none | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | accounts, can, estimated, label, moved, price_note, rows, simulated, source, thresholds, totals | Storage |
| GET | `/api/v1/backups/storage.csv` | bearer | read | none | backup_assurance (on, client) | 200 400 401 403 404 409 422 429 | 200 text/csv | file | Storage Csv |

## batch

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/batch` | bearer | read | none |  | 200 401 403 429 | 200 application/json | alerts, applications, can_control, can_decide, control, counts, critical_path, edges, forecast, paused, proposals, simulated, slas, window | Overview |
| GET | `/api/v1/batch/actions` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | array of values | Actions |
| GET | `/api/v1/batch/connections` | bearer | read | none |  | 200 401 403 429 | 200 application/json | adapters, simulator | Connections |
| POST | `/api/v1/batch/connections/{iid}/read` | bearer | platform | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Read a scheduler set up in Integrations (read-only; platform admins, as the Integrations test is). |
| GET | `/api/v1/batch/critical-path` | bearer | read | none |  | 200 401 403 404 409 422 429 | 200 application/json | array of application, attempts, critical, deadline, ef_min, end, es_min, expected_min, forced, held_by, host, id, name, owner, payments, predicted_end, predicted_start, rc, sla, slack_min, start, stat | Critical Path |
| GET | `/api/v1/batch/housekeeping` | bearer | read | none |  | 200 401 403 429 | 200 application/json | items | Housekeeping |
| GET | `/api/v1/batch/jobs` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | items, total | Jobs |
| GET | `/api/v1/batch/jobs/{jid}` | bearer | read | none |  | 200 401 403 404 409 422 429 | 200 application/json | application, attempts, business_owner, calendar, chain, classification, critical, deadline, downstream, ef_min, end, es_min, expected_min, financial, folder, forced, held_by, history_min, host, id, lo | Job |
| GET | `/api/v1/batch/proposals` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | array of values | Proposals |
| GET | `/api/v1/batch/proposals/{pid}` | bearer | read | none |  | 200 401 403 404 409 422 429 | 200 application/json | actions, application, approval_id, clock, cls, created_at, decided_by, id, job, kind, mode, night, outcome, plan, sim_at, sla, source, status, summary, task_id, timeline, updated_at | Proposal |
| POST | `/api/v1/batch/proposals/{pid}/decide` | bearer | decide | handler |  | 200 401 403 404 409 422 429 | 200 application/json | actions, application, approval_id, clock, cls, created_at, decided_by, id, job, kind, mode, night, outcome, plan, sim_at, sla, source, status, summary, task_id, timeline, updated_at | Decide |
| POST | `/api/v1/batch/simulator/advance` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | clock, events, proposals | Advance |
| POST | `/api/v1/batch/simulator/reset` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | clock, end_minutes, finished, minutes, night, running, seed, speed, speeds | Reset |
| POST | `/api/v1/batch/simulator/speed` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | clock, end_minutes, finished, minutes, night, running, seed, speed, speeds | Speed |
| POST | `/api/v1/batch/simulator/start` | bearer | platform | handler |  | 200 401 403 404 409 422 429 | 200 application/json | clock, end_minutes, finished, minutes, night, running, seed, speed, speeds | Start |
| POST | `/api/v1/batch/simulator/stop` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | clock, end_minutes, finished, minutes, night, running, seed, speed, speeds | Stop |

## billing

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/billing/banner` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | show | Banner |
| POST | `/api/v1/billing/check` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | detail, ok | Check |
| GET | `/api/v1/billing/editions` | bearer |  | none |  | 200 401 403 429 | 200 application/json | editions, install, plans, prices | Editions |
| GET | `/api/v1/billing/overview` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | items | Overview |
| GET | `/api/v1/billing/settings` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | events, install, plans, prices, settings, stripe, webhook_url | Get Settings |
| PUT | `/api/v1/billing/settings` | bearer | platform | handler |  | 200 401 403 404 409 422 429 | 200 application/json | events, install, plans, prices, settings, stripe, webhook_url | Put Settings |
| GET | `/api/v1/billing/tenants/{tid}` | bearer | read | none |  | 200 401 403 404 409 422 429 | 200 application/json | can_checkout, can_manage, can_portal, edition, editions, install, invoices, limits, notices, prices, sales_contact, subscription, tenant, use | Tenant Billing |
| POST | `/api/v1/billing/tenants/{tid}/checkout` | bearer |  | handler |  | 200 401 403 404 409 422 429 502 | 200 application/json | id, url | Checkout |
| POST | `/api/v1/billing/tenants/{tid}/portal` | bearer |  | none |  | 200 401 403 404 409 422 429 502 | 200 application/json | url | Portal |
| POST | `/api/v1/billing/tenants/{tid}/trial` | bearer | platform | handler |  | 200 401 403 404 409 422 429 | 200 application/json | billing_enabled, canceled_at, card_on_file, current_period_end, customer, days_left, grace_ends_at, message, price_key, quantity, read_only, reason, status, trial_ends_at, warning | Trial |
| POST | `/api/v1/billing/tick` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | enabled, expired, reminders | Tick |
| POST | `/api/v1/billing/webhook` | self-authenticating |  | handler |  | 200 400 401 413 429 503 | 200 application/json | duplicate, id, result, type | Webhook |
| POST | `/api/v1/signup` | public |  | handler |  | 200 403 404 409 422 429 | 200 application/json | link, message, sent, token | Signup |
| GET | `/api/v1/signup/config` | public |  | none |  | 200 429 | 200 application/json | brand, captcha_required, edition, enabled, free, trial_days | Signup Config |
| POST | `/api/v1/signup/confirm` | public |  | handler |  | 200 403 404 409 422 429 | 200 application/json | email, free, signed_in, tenant_id, token, trial_ends_at | Signup Confirm |

## bizops

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/bizops/demos` | bearer | read | none |  | 200 401 403 429 | 200 application/json | items | Demos |
| POST | `/api/v1/bizops/demos/{did}/start` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json | approval, change, decided_by, demo, evidence_hash, evidence_ok, function, id, next, paused, ran_at, ran_by, started_at, started_by, status, steps, systems, task | Start |
| GET | `/api/v1/bizops/functions` | bearer | labs; read | none | function_dashboards (off: 409 until turned on, client) | 200 401 403 409 429 | 200 application/json | can_run_demos, dashboards_on, demos, functions, honesty, tasks | Functions |
| GET | `/api/v1/bizops/functions/{fid}` | bearer | read | none | function_dashboards (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | areas, by_autonomy, by_status, by_stream, dashboards_on, demo_defs, demos, id, name, never, out_of_scope, person_runs, personas, processes, recurring, related, status, status_words, summary, systems,  | Function |
| GET | `/api/v1/bizops/functions/{fid}/dashboard` | bearer | read | none | function_dashboards (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | days, empty_why, function, name, note, now, recent, records, risk, sample, scope, source_errors, sources, status, throughput, tiles, waiting | Function Dashboard |
| GET | `/api/v1/bizops/runs` | bearer | labs | none |  | 200 401 403 422 429 | 200 application/json | items | Runs |
| GET | `/api/v1/bizops/runs/{rid}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json | approval, change, decided_by, demo, evidence_hash, evidence_ok, function, id, next, paused, ran_at, ran_by, started_at, started_by, status, steps, systems, task | Run |
| POST | `/api/v1/bizops/runs/{rid}/decide` | bearer | decide | handler |  | 200 401 403 404 409 422 429 | 200 application/json | approval, change, decided_by, demo, evidence_hash, evidence_ok, function, id, next, paused, ran_at, ran_by, started_at, started_by, status, steps, systems, task | Decide |
| POST | `/api/v1/bizops/runs/{rid}/run` | bearer | decide | none |  | 200 401 403 404 409 422 429 | 200 application/json | approval, change, decided_by, demo, evidence_hash, evidence_ok, function, id, next, paused, ran_at, ran_by, started_at, started_by, status, steps, systems, task | Run Change |
| GET | `/api/v1/bizops/tasks/{tid}/walkthrough` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | kind, note, steps, task | Task Walkthrough |
| GET | `/api/v1/bizops/workbench/cockpit` | bearer |  | none | business_workbench (off: 409 until turned on, client) | 200 401 403 409 422 429 | 200 application/json | ages, at, empty_why, items, persona, pipelines, routes, sample, tiles | Workbench Cockpit |
| GET | `/api/v1/bizops/workbench/records/{rid}` | bearer |  | none | business_workbench (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | can_close, files, note, pack, persona, pipeline, record, route, sample, score, switches, tabs | Workbench Record |
| POST | `/api/v1/bizops/workbench/records/{rid}/disposition` | bearer | decide | handler | business_workbench (off: 409 until turned on, client) | 200 400 401 403 404 405 409 422 429 | 200 application/json | can_close, files, note, pack, persona, pipeline, record, route, sample, score, switches, tabs | Workbench Disposition |

## brandstudio

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/brand-studio/approvals` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 401 403 409 422 429 | 200 application/json | items, may_decide | Approvals |
| GET | `/api/v1/brand-studio/campaigns` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 401 403 409 422 429 | 200 application/json | campaigns, channels | Campaign List |
| POST | `/api/v1/brand-studio/campaigns` | bearer |  | handler | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | audience, brief, channels, created_at, created_by, id, items, name, schedule, status, updated_at | Campaign Create |
| GET | `/api/v1/brand-studio/campaigns/{cid}` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Campaign Get |
| PUT | `/api/v1/brand-studio/campaigns/{cid}` | bearer |  | handler | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Campaign Update |
| POST | `/api/v1/brand-studio/campaigns/{cid}/draft` | bearer |  | handler | brand_studio (off: 409 until turned on, platform); brand_studio_client_data (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | audience, brief, channels, created_at, created_by, id, items, made, name, schedule, status, updated_at | Campaign Draft |
| POST | `/api/v1/brand-studio/campaigns/{cid}/submit` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | audience, blocked, brief, channels, created_at, created_by, id, items, name, schedule, status, submitted, updated_at | Campaign Submit |
| GET | `/api/v1/brand-studio/channels` | bearer | read | none |  | 200 401 403 429 | 200 application/json | channels | Channels |
| GET | `/api/v1/brand-studio/items` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 401 403 409 422 429 | 200 application/json | items | Item List |
| POST | `/api/v1/brand-studio/items` | bearer |  | handler | brand_studio (off: 409 until turned on, platform); brand_studio_client_data (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, approved_version, brief, campaign_id, content, created_at, created_by, exports, findings, format, format_label, id, note, releases, requested_by, sources, status, tenant_id, title, update | Item Create |
| GET | `/api/v1/brand-studio/items/{iid}` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, approved_version, brief, campaign_id, content, created_at, created_by, exports, findings, format, format_label, id, releases, requested_by, sources, status, tenant_id, title, updated_at,  | Item Get |
| PUT | `/api/v1/brand-studio/items/{iid}` | bearer |  | handler | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, approved_version, brief, campaign_id, content, created_at, created_by, exports, findings, format, format_label, id, releases, requested_by, sources, status, tenant_id, title, updated_at,  | Item Edit |
| POST | `/api/v1/brand-studio/items/{iid}/check` | bearer |  | handler | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Item Check |
| GET | `/api/v1/brand-studio/items/{iid}/export` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/markdown | file | Item Export File |
| GET | `/api/v1/brand-studio/items/{iid}/preview` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | html, n, template | Item Preview |
| POST | `/api/v1/brand-studio/items/{iid}/publish` | bearer |  | handler | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Item Publish |
| POST | `/api/v1/brand-studio/items/{iid}/regenerate` | bearer |  | handler | brand_studio (off: 409 until turned on, platform); brand_studio_client_data (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Item Regenerate |
| POST | `/api/v1/brand-studio/items/{iid}/submit` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, approved_version, brief, campaign_id, content, created_at, created_by, exports, findings, format, format_label, id, releases, requested_by, sources, status, tenant_id, title, updated_at,  | Item Submit |
| GET | `/api/v1/brand-studio/items/{iid}/voice` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 audio/mpeg | file | Item Voice File |
| POST | `/api/v1/brand-studio/items/{iid}/voice` | bearer |  | none | brand_studio (off: 409 until turned on, platform); brand_studio_voice (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | bytes, n | Item Voice |
| GET | `/api/v1/brand-studio/kit` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 401 403 409 422 429 | 200 application/json | assets, guidelines, kinds, kit, own, platform_assets, scope | Kit Get |
| PUT | `/api/v1/brand-studio/kit` | bearer |  | handler | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | kit | Kit Put |
| POST | `/api/v1/brand-studio/kit/assets` | bearer |  | handler | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | ctype, id, info, kind, name, sha256, size, uploaded_at, uploaded_by | Kit Upload |
| DELETE | `/api/v1/brand-studio/kit/assets/{aid}` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Kit Asset Remove |
| GET | `/api/v1/brand-studio/kit/assets/{aid}` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Kit Asset |
| POST | `/api/v1/brand-studio/kit/reset` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 401 403 409 422 429 | 200 application/json | kit | Kit Reset |
| GET | `/api/v1/brand-studio/library` | bearer |  | none | brand_studio (off: 409 until turned on, platform) | 200 401 403 409 422 429 | 200 application/json | items | Library |
| PUT | `/api/v1/brand-studio/platform-switch` | bearer |  | handler |  | 200 400 401 403 422 429 | 200 application/json | on | Platform Switch |
| GET | `/api/v1/brand-studio/sources` | bearer |  | none | brand_studio (off: 409 until turned on, platform); brand_studio_client_data (off: 409 until turned on, client) | 200 401 403 409 422 429 | 200 application/json | offerings, sources | Sources |
| GET | `/api/v1/brand-studio/status` | bearer |  | none | brand_studio (off: 409 until turned on, platform); brand_studio_client_data (off: 409 until turned on, client); brand_studio_voice (off: 409 until turned on, client) | 200 401 403 409 422 429 | 200 application/json | can, channels, client_data, connectors, formats, name, off_note, on, scope, sources, switch, voice | Status |

## brief

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/client-brief/settings` | bearer | read | none |  | 200 401 403 429 | 200 application/json | max_tokens, narrative, tier | Get Settings |
| PUT | `/api/v1/client-brief/settings` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | max_tokens, narrative, tier | Put Settings |
| GET | `/api/v1/clients/{tid}/brief` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, counts, figures, generated_at, narrative_settings, next, plan_cap, privacy, profile, state, tenant, unassigned | Brief |
| GET | `/api/v1/clients/{tid}/brief.md` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/markdown | file | Brief Md |
| GET | `/api/v1/clients/{tid}/brief.xlsx` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | file | Brief Xlsx |
| POST | `/api/v1/clients/{tid}/brief/attach` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | attached | Attach |
| POST | `/api/v1/clients/{tid}/brief/narrative` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | claims, mode, note | Narrative |

## builder

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/builder/bases` | bearer |  | none | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | items, tenant | The catalogue workflows this client may make a variant of (each of their connectors switched on). |
| GET | `/api/v1/builder/catalogue` | bearer |  | none | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | agents, autonomy, levels, operations, patterns, scripts, streams, tenant, towers | Get Catalogue |
| POST | `/api/v1/builder/draft` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | notes, refused, spec | Post Draft |
| POST | `/api/v1/builder/import-agentflow` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | check, counts, description, draft, edges, format, mapped, name, not_mapped, notes, order | An agent-builder workflow file (or template) read into a builder draft: mapped and not mapped, with why. |
| POST | `/api/v1/builder/simulate` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Simulate |
| POST | `/api/v1/builder/validate` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | errors, ok, privilege, problems | Post Validate |
| POST | `/api/v1/builder/variants` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | {tenant, base, name?, spec?, changelog?}: the client's variant of a catalogue workflow, draft v1. |
| GET | `/api/v1/builder/workflows` | bearer |  | none | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | can, items, me, shadow_runs_needed, tenant | Get Workflows |
| POST | `/api/v1/builder/workflows` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Workflow |
| GET | `/api/v1/builder/workflows/{wid}` | bearer |  | none | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Get Workflow |
| POST | `/api/v1/builder/workflows/{wid}/approve` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Approve |
| GET | `/api/v1/builder/workflows/{wid}/base` | bearer |  | none | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Get Base |
| GET | `/api/v1/builder/workflows/{wid}/diff` | bearer |  | none | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Get Diff |
| POST | `/api/v1/builder/workflows/{wid}/labrun` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Labrun |
| GET | `/api/v1/builder/workflows/{wid}/labruns` | bearer |  | none | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Get Labruns |
| POST | `/api/v1/builder/workflows/{wid}/merge` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Merge |
| POST | `/api/v1/builder/workflows/{wid}/promote` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Promote |
| POST | `/api/v1/builder/workflows/{wid}/promote/confirm` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Promote Confirm |
| POST | `/api/v1/builder/workflows/{wid}/promote/decline` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Promote Decline |
| POST | `/api/v1/builder/workflows/{wid}/retire` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Retire |
| POST | `/api/v1/builder/workflows/{wid}/review` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | approved_version, autonomy, base, by, can, candidate, four_eyes, id, latest, name, pinned, promotion, ref, rollback_to, status, tenant, updated_at, version, versions | Post Review |
| POST | `/api/v1/builder/workflows/{wid}/rollback` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Rollback |
| GET | `/api/v1/builder/workflows/{wid}/runs` | bearer |  | none | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Get Runs |
| GET | `/api/v1/builder/workflows/{wid}/shadow` | bearer |  | none | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Get Shadow |
| POST | `/api/v1/builder/workflows/{wid}/upgrade` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Upgrade |
| POST | `/api/v1/builder/workflows/{wid}/versions` | bearer |  | handler | workflow_builder (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Version |

## campaign

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/campaigns` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of values | List |
| POST | `/api/v1/campaigns` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | approvals, auto_approve, budget_usd, coverage, created_at, created_by, current, duration_s, estimate, finished_at, id, labs, name, progress, results, running_here, spec, spend, spend_usd, started_at,  | Create |
| GET | `/api/v1/campaigns/meta` | bearer |  | none |  | 200 401 403 429 | 200 application/json | accounts, blueprints, labs, limits, presets | Meta |
| POST | `/api/v1/campaigns/preview` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | builds, estimate_usd, faults, minutes, spec, steps, warnings | Preview |
| GET | `/api/v1/campaigns/{cid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | approvals, auto_approve, budget_usd, coverage, created_at, created_by, current, duration_s, estimate, finished_at, id, labs, name, progress, results, running_here, spec, spend, spend_usd, started_at,  | Get |
| GET | `/api/v1/campaigns/{cid}/report` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | approvals, campaign, cost, coverage, duration_s, failures, labs, rows, spec, totals | Report |
| GET | `/api/v1/campaigns/{cid}/report.csv` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 text/csv | file | Report Csv |
| POST | `/api/v1/campaigns/{cid}/{action}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | approvals, auto_approve, budget_usd, coverage, created_at, created_by, current, duration_s, estimate, finished_at, id, labs, name, progress, results, running_here, spec, spend, spend_usd, started_at,  | Control |

## catalogmap

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/catalog/map` | bearer | read | none |  | 200 401 403 429 | 200 application/json | agents, autonomy, examples, levels, patterns, streams, summary, tasks, towers | Catalog Map |
| GET | `/api/v1/catalog/tasks/{task_id}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | act, agents, autonomy, autonomy_name, autonomy_what, comms, connectors, coverage, diagnose, escalates_to, escalates_to_name, id, manual_min, name, pattern, precheck, rollback, stacks, stream, stream_n | Task Detail |

## catalogstamp

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/version` | bearer |  | none |  | 200 401 403 429 | 200 application/json | catalogue, hosted, release, release_source | The release this console runs and the catalogue stamp: open both consoles and compare the lines. |

## clientautonomy

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/tenants/{tid}/task-autonomy` | bearer | read | none |  | 200 401 403 404 409 422 429 | 200 application/json | can_edit, client, design_time, dual_for_autonomous, four_eyes, items, max_reason, min_reason, read_only_why, scope, tenant, tower, towers, vocabulary | Get View |
| PUT | `/api/v1/tenants/{tid}/task-autonomy` | bearer |  | handler |  | 200 202 400 401 403 404 409 422 429 | 200 application/json | applied, change_request, held, refused, unchanged, waiting | Put Changes |
| POST | `/api/v1/tenants/{tid}/task-autonomy/tower` | bearer |  | handler |  | 200 202 400 401 403 404 409 422 429 | 200 application/json | applied, change_request, held, refused, tasks, tower, unchanged, waiting | Put Tower |

## clientcontrols

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/autonomy-vocabulary` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | active, names, ours, preset, presets | Get Vocabulary |
| GET | `/api/v1/clients/{tid}/controls` | bearer | read | none | approved_model_gateway_only (off: 409 until turned on, client); design_time_autonomy (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | apim, autonomy_file, gateway, gateway_status, presets, switches, tenant, updated_at, updated_by, vocabulary | Get Controls |
| PUT | `/api/v1/clients/{tid}/controls` | bearer | write_settings | handler | approved_model_gateway_only (off: 409 until turned on, client); design_time_autonomy (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | apim, autonomy_file, gateway, gateway_status, presets, switches, tenant, updated_at, updated_by, vocabulary | Put Controls |
| GET | `/api/v1/tenants/{tid}/task-autonomy/file` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/yaml | file | Export File |
| POST | `/api/v1/tenants/{tid}/task-autonomy/file` | bearer | read | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | can_rollback, changed, current, design_time, previous, signing_key, tenant | Import File |
| POST | `/api/v1/tenants/{tid}/task-autonomy/file/rollback` | bearer | read | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | can_rollback, changed, current, design_time, previous, signing_key, tenant | Rollback File |
| GET | `/api/v1/tenants/{tid}/task-autonomy/file/status` | bearer | read | none | design_time_autonomy (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | can_rollback, current, design_time, previous, signing_key, tenant | File Status |

## clientinsights

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/insights` | bearer | platform; read; write_settings | none |  | 200 401 403 404 422 429 | 200 application/json | client_summary, demos, knowledge, summary, tenant, tickets, transition | Insights |
| GET | `/api/v1/clients/{tid}/preventive` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, counts, filters, findings, generated_at, notes, overlap_note, sources, tenant | Preventive |
| GET | `/api/v1/clients/{tid}/preventive.csv` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/csv | file | Preventive Csv |
| GET | `/api/v1/clients/{tid}/preventive.xlsx` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | file | Preventive Xlsx |
| POST | `/api/v1/clients/{tid}/preventive/findings/{fid}/narrative` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Narrative |
| POST | `/api/v1/clients/{tid}/preventive/findings/{fid}/problem` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | A problem record from the finding (repeat offenders, incident chains, re-opened tickets): on its CI when it has one; an open record on that CI is used as it is. |
| POST | `/api/v1/clients/{tid}/preventive/findings/{fid}/state` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | {"status": "planned"} mark as planned (with an optional "reason": a note), {"status": "dismissed", "reason"} dismiss with why, {"status": "open"} open it again. |
| POST | `/api/v1/clients/{tid}/preventive/findings/{fid}/transition` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | An item in the client's transition plan (week 2, ours): the transition's own route adds it, with its checks and its audit (the client's transition team and operators); the finding is then marked as... |

## clientknowledge

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/knowledge` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | accept, archive_max_files, can, counts, documents, jobs, kinds, max_docs, max_mb, memory, model, notes, outputs, pursuit, refresh, restricted_hidden, retrieval, rev, skills, tenant | Overview |
| POST | `/api/v1/clients/{tid}/knowledge/ask` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | answer, citations, known, mode, note | Ask |
| GET | `/api/v1/clients/{tid}/knowledge/chunks/{cid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | doc_id, doc_kind, doc_title, filename, heading, id, kind_name, ord, text | Passage |
| GET | `/api/v1/clients/{tid}/knowledge/confidential` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | commercial, counts, install, items, pursuit, released, scan | Listing |
| POST | `/api/v1/clients/{tid}/knowledge/confidential/release` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Release |
| POST | `/api/v1/clients/{tid}/knowledge/confidential/remove` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | kinds, purged, removed | Remove |
| POST | `/api/v1/clients/{tid}/knowledge/confidential/scan` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | commercial, counts, install, items, pursuit, released, scan | Scan |
| DELETE | `/api/v1/clients/{tid}/knowledge/documents` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | purged, removed | Every document of this client removed (?all=true), and everything taken from them purged. |
| POST | `/api/v1/clients/{tid}/knowledge/documents` | bearer |  | none |  | 200 400 401 403 404 413 422 429 | 200 application/json | files | Upload |
| DELETE | `/api/v1/clients/{tid}/knowledge/documents/{did}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | purged, removed | The document's text, and everything taken from it: "What we know" items, direction outputs, the transition's KT answers and risks (purge.py). |
| PATCH | `/api/v1/clients/{tid}/knowledge/documents/{did}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | bytes, chars, chunks, commercial, error, filename, fmt, id, kind, kind_by, kind_name, sha256, size, status, tenant_id, title, units, updated_at, uploaded_at, uploaded_by | Patch Document |
| POST | `/api/v1/clients/{tid}/knowledge/documents/{did}/wrong-client` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | purged, removed, reupload, studies | A document uploaded to the wrong client: removed from this client completely (its text, everything taken from it, the ticket studies made from the file, and its row). Nothing is copied anywhere: bo... |
| GET | `/api/v1/clients/{tid}/knowledge/export` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/zip | file | The client's Knowledge as a zip (export.py): its admins and platform admins only, never a demo presenter; audited with counts and the zip's SHA-256. |
| POST | `/api/v1/clients/{tid}/knowledge/feedback` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | id, passages, replaced, vote | Post Feedback |
| GET | `/api/v1/clients/{tid}/knowledge/health` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | can, coverage_pct, details, documents, feedback, job, last_index, passages, poor, probe, recommend, rerank, rev, search, thresholds, vectors, verdict | Get Health |
| POST | `/api/v1/clients/{tid}/knowledge/health/probe` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | job | Start Probe |
| GET | `/api/v1/clients/{tid}/knowledge/jobs/{jid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | created_at, doc_id, error, finished_at, id, kind, label, owner, pct, result, seconds, stage, started_at, status, tenant_id | Job |
| GET | `/api/v1/clients/{tid}/knowledge/memory` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | jobs, memory, notes | Get Memory |
| POST | `/api/v1/clients/{tid}/knowledge/memory/refresh` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | job | Refresh Memory |
| GET | `/api/v1/clients/{tid}/knowledge/notes` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | notes | List Notes |
| POST | `/api/v1/clients/{tid}/knowledge/notes` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, created_by, id, text | Add Note |
| DELETE | `/api/v1/clients/{tid}/knowledge/notes/{nid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | removed | Remove Note |
| GET | `/api/v1/clients/{tid}/knowledge/outputs` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | jobs, outputs | List Outputs |
| POST | `/api/v1/clients/{tid}/knowledge/outputs` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | job | Generate |
| DELETE | `/api/v1/clients/{tid}/knowledge/outputs/{oid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Remove Output |
| GET | `/api/v1/clients/{tid}/knowledge/outputs/{oid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | citations, created_at, created_by, id, markdown, mode, model, playbook, rev, route, status, title | Get Output |
| GET | `/api/v1/clients/{tid}/knowledge/outputs/{oid}.md` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/markdown | file | Output Md |
| POST | `/api/v1/clients/{tid}/knowledge/purge` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | documents, purged | Purge what documents removed before purging existed left behind (their text in older "What we know" versions, outputs and transition answers). |
| GET | `/api/v1/clients/{tid}/knowledge/pursuit` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | badge, can_change, changed_at, changed_by, invites, on, reason, since, staff | The client's pursuit workspace: on or off and the badge the client's page shows (everyone who may read it). |
| PUT | `/api/v1/clients/{tid}/knowledge/pursuit` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | badge, can_change, changed, changed_at, changed_by, documents, invites, on, reason, records, since, staff | Switch the client's pursuit workspace on or off ({"on": true\|false, "reason"}): platform admins only, never a demo presenter. On: its held-back documents become commercial (platform staff only). Of... |
| GET | `/api/v1/clients/{tid}/knowledge/retrieval` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | budget_usd, built, candidate, checks, choice, choice_why, contextual, job, label, may_choose, mode, own, passages, private_required, regulated, rerank, vector_index, vectors, why | Retrieval Status |
| DELETE | `/api/v1/clients/{tid}/knowledge/retrieval/candidate` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | discarded, dropped_rows | Discard Model |
| POST | `/api/v1/clients/{tid}/knowledge/retrieval/candidate` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | candidate, estimate, job | "Try a model" (a candidate index beside the live one, then the retrieval check on both), or with use_when_done "Re-index with" it (used as soon as it is built). One per client at a time; a budget p... |
| POST | `/api/v1/clients/{tid}/knowledge/retrieval/candidate/use` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | choice, dropped_rows, model, own, used | "Use this model": the client's choice, its index record and its vectors swap in one transaction; the older model's vectors are dropped in it. |
| POST | `/api/v1/clients/{tid}/knowledge/retrieval/check` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | job | Recall@k of keyword retrieval and of this client's current retrieval, on questions made from its own headings (numbers only are kept and shown). |
| GET | `/api/v1/clients/{tid}/knowledge/retrieval/options` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | budget_usd, candidate, console_default, contextual_default, current, may_choose, options, passages, private_required, region, regulated, rerankers, tokens | The models this console offers this client (Bedrock by Region; private or self-hosted only for a regulated client), with the one-off cost and time for its passages, and the rerankers. |
| GET | `/api/v1/clients/{tid}/knowledge/retrieval/refresh` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | at, budget_usd, catch_up_h, default_at, dense, enabled, last, may_manage, next_at, next_due_now, results, running, runs, tz, tz_source, updated_at, updated_by, why | The client's nightly refresh: the switch, the time and time zone, the last run and the next. |
| PUT | `/api/v1/clients/{tid}/knowledge/retrieval/refresh` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | at, budget_usd, catch_up_h, default_at, dense, enabled, last, may_manage, next_at, next_due_now, results, running, runs, tz, tz_source, updated_at, updated_by, why | Switch the nightly refresh on or off and set its time ({"enabled", "at": "HH:MM"}, in the client's time zone): the people who manage the client's knowledge (its admins and platform admins, or manag... |
| POST | `/api/v1/clients/{tid}/knowledge/retrieval/reindex` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | estimate, job | Embed this client's passages with the current model in the background: all of them ({"full": true}, the default; the older model's vectors are dropped when it ends) or only those without a current... |
| GET | `/api/v1/clients/{tid}/knowledge/skills` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | skills | List Skills |
| DELETE | `/api/v1/clients/{tid}/knowledge/skills/{sid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | purged, removed | The skill and the document its text was indexed as (with everything taken from it, purge.py). |
| GET | `/api/v1/clients/{tid}/knowledge/skills/{sid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | archive, content, created_at, created_by, description, doc_id, files, folder, id, meta, name, scripts | Get Skill |
| GET | `/api/v1/clients/{tid}/knowledge/sources` | bearer |  | none | sharepoint_knowledge (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | can, every_s, feature, on, sources | List Sources |
| POST | `/api/v1/clients/{tid}/knowledge/sources` | bearer |  | handler | sharepoint_knowledge (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | job, source | Add Source |
| POST | `/api/v1/clients/{tid}/knowledge/sources/drives` | bearer |  | handler | sharepoint_knowledge (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | drives | Find Drives |
| POST | `/api/v1/clients/{tid}/knowledge/sources/sites` | bearer |  | handler | sharepoint_knowledge (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | sites | Find Sites |
| DELETE | `/api/v1/clients/{tid}/knowledge/sources/{sid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | documents_removed, removed | Remove Source |
| PUT | `/api/v1/clients/{tid}/knowledge/sources/{sid}` | bearer |  | handler | sharepoint_knowledge (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Set Source |
| POST | `/api/v1/clients/{tid}/knowledge/sources/{sid}/sync` | bearer |  | none | sharepoint_knowledge (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | job | Sync Now |
| GET | `/api/v1/clients/{tid}/knowledge/summary` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, error, failed, rev, stale, summary | Get Summary |
| POST | `/api/v1/clients/{tid}/knowledge/summary` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | job | Refresh Summary |
| GET | `/api/v1/clients/{tid}/knowledge/video` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, limits, sops, tools | List Videos |
| POST | `/api/v1/clients/{tid}/knowledge/video` | bearer |  | handler |  | 200 400 401 403 404 413 422 429 507 | 200 application/json | created_at, created_by, doc_id, duration, error, flagged, frames, id, info, job_id, part_size, parts, published_at, published_by, received, received_bytes, resumed, status, steps, title, transcript_by | Create Upload |
| DELETE | `/api/v1/clients/{tid}/knowledge/video/{sid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | purged, removed | Remove |
| GET | `/api/v1/clients/{tid}/knowledge/video/{sid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | created_at, created_by, doc_id, draft, duration, error, flagged, frames, id, info, job_id, part_size, parts, published_at, published_by, status, steps, title, transcript_bytes, transcript_fmt, transcr | Get Video |
| PATCH | `/api/v1/clients/{tid}/knowledge/video/{sid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Review |
| POST | `/api/v1/clients/{tid}/knowledge/video/{sid}/cancel` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | cancelled, status | Cancel |
| GET | `/api/v1/clients/{tid}/knowledge/video/{sid}/frames/{fid}.jpg` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Frame |
| PUT | `/api/v1/clients/{tid}/knowledge/video/{sid}/parts/{n}` | bearer |  | none |  | 200 400 401 403 404 409 413 415 422 429 | 200 application/json | complete, part, parts, received | Put Part |
| POST | `/api/v1/clients/{tid}/knowledge/video/{sid}/process` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | job, sop | Process |
| POST | `/api/v1/clients/{tid}/knowledge/video/{sid}/publish` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Publish |
| GET | `/api/v1/clients/{tid}/knowledge/video/{sid}/sop.docx` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Download Docx |
| GET | `/api/v1/clients/{tid}/knowledge/video/{sid}/sop.md` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Download Md |
| GET | `/api/v1/clients/{tid}/knowledge/video/{sid}/sop.zip` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Download Zip |
| PUT | `/api/v1/clients/{tid}/knowledge/video/{sid}/transcript` | bearer |  | none |  | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Put Transcript |
| GET | `/api/v1/clients/{tid}/knowledge/workflows` | bearer |  | none | knowledge_suggestions (on, client) | 200 401 403 404 422 429 | 200 application/json | can, enabled, hows, workflows | Every workflow of the client that has articles, with its articles and why each is linked. |
| POST | `/api/v1/clients/{tid}/knowledge/workflows/refresh` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | added, kept, removed | Read the transition (and the published managed-services articles) again now. |
| GET | `/api/v1/clients/{tid}/knowledge/workflows/{wf}` | bearer |  | none | knowledge_suggestions (on, client) | 200 401 403 404 422 429 | 200 application/json | articles, can, candidates, enabled, off, workflow | One workflow's articles (person links first), the ones a person kept off, and the client's articles to link. |
| POST | `/api/v1/clients/{tid}/knowledge/workflows/{wf}/links` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | article, linked, workflow | {"article"}: the article linked to the workflow by a person (it comes first); audited. |
| DELETE | `/api/v1/clients/{tid}/knowledge/workflows/{wf}/links/{article}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | article, linked, workflow | The article kept off the workflow by a person, whatever the transition derives; audited. |
| GET | `/api/v1/knowledge/confidential` | bearer |  | none |  | 200 401 403 429 | 200 application/json | clients, install, version | Overview |
| GET | `/api/v1/knowledge/for/{kind}/{ref}` | bearer | write_settings | none | knowledge_suggestions (on, client) | 200 401 403 404 422 429 | 200 application/json | at, attach, cached, can, client, enabled, items, kind, mine, ref, workflow | The record's top articles from its client's sources (cached a minute per record). |
| GET | `/api/v1/knowledge/for/{kind}/{ref}/articles/{article}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | href, id, kind, kind_name, markdown, ref, source, source_name, status, status_name, title, truncated | One of the record's client's articles as Markdown (the record's own check: never another client's). |
| POST | `/api/v1/knowledge/for/{kind}/{ref}/attach` | bearer |  | handler | knowledge_suggestions (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | added, number, system | {"articles": [...]}: "Add these articles to the ticket" as a work note on its ServiceNow record. |
| POST | `/api/v1/knowledge/for/{kind}/{ref}/feedback` | bearer |  | handler | knowledge_suggestions (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | article, counts, vote | {"article", "vote": 1 \| -1 \| 0}: helpful, not helpful, or take it back. One vote per person per suggestion. |
| GET | `/api/v1/knowledge/playbooks` | bearer | read | none |  | 200 401 403 429 | 200 application/json | playbooks | List Playbooks |
| GET | `/api/v1/knowledge/retrieval` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | bedrock_check, bedrock_models, bedrock_refused, bedrock_rerank_regions, bedrock_rerankers, budget_usd, default_model, default_rerank, host_region, marketplace_message, names, price, private_providers, | Get Retrieval Settings |
| PUT | `/api/v1/knowledge/retrieval` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | auto_embed, candidate_budget_usd, contextual, dimensions, floor, model, price_per_mtok, private_model, private_provider, private_url, provider, region, rerank, rerank_candidates, rerank_model, rerank_ | Put Retrieval Settings |
| POST | `/api/v1/knowledge/retrieval/bedrock-check` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | applied, at, embed, host_role, region, rerank, where | One tiny call to Titan Text Embeddings V2 and one reranker (Amazon Rerank 1.0 where offered, else Cohere Rerank 3.5 unless this account cannot buy it) through this server's role, or the console's A... |
| DELETE | `/api/v1/knowledge/retrieval/bedrock-refused` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | cleared, refused | After the AWS account's billing is fixed: a third-party Bedrock model refused for want of an AWS Marketplace purchase (or, without ?model=, every one) may be tried again. Platform admins, not demo... |
| GET | `/api/v1/knowledge/settings` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | ask_tier, max_tokens, model, private_only, tier | Get Settings |
| PUT | `/api/v1/knowledge/settings` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | ask_tier, max_tokens, model, private_only, tier | Put Settings |

## clientprofile

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/industries` | bearer | read | none |  | 200 401 403 429 | 200 application/json | industries | Industries |
| GET | `/api/v1/clients/{tid}/profile` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | can_loosen, can_tighten, industries, industry, industry_default, industry_name, input_guard, override, private, private_choices, reasons, regulated, route, source, tenancy_alias, tenant | Get Profile |
| PUT | `/api/v1/clients/{tid}/profile` | bearer | manage_tenants; write_settings | handler |  | 200 400 401 403 404 422 429 | 200 application/json | can_loosen, can_tighten, industries, industry, industry_default, industry_name, input_guard, override, private, private_choices, reasons, regulated, route, source, tenancy_alias, tenant | Put Profile |

## clientprogramme

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| DELETE | `/api/v1/clients/{tid}/programme` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | ok | Remove |
| GET | `/api/v1/clients/{tid}/programme` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, candidates, counts, programme, rag, rag_text, rows, tenant | Programme |
| PUT | `/api/v1/clients/{tid}/programme` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, created_by, id, name, owner, tenant_id, updated_at, updated_by | Save |
| POST | `/api/v1/clients/{tid}/programme/links` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | id, kind, linked_at, linked_by, ord, owner, programme_id, ref_id, tenant_id | Add Link |
| DELETE | `/api/v1/clients/{tid}/programme/links/{lid}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | ok | Remove Link |
| PATCH | `/api/v1/clients/{tid}/programme/links/{lid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | id, kind, linked_at, linked_by, ord, owner, programme_id, ref_id, tenant_id | Edit Link |

## clientscripts

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/scripts` | bearer |  | none | client_scripts (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | can, counts, feature_on, items, me, options, tenant | Tab |
| POST | `/api/v1/clients/{tid}/scripts` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approved_version, check, created_at, created_by, description, header_params, id, in_use, language, language_name, last_used, may, meta, name, owner, platform, platform_name, risk, risk_name, rollback, | Upload |
| POST | `/api/v1/clients/{tid}/scripts/check` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | check, header, sha256, size, suggested | Check |
| GET | `/api/v1/clients/{tid}/scripts/workflows` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | items | Workflows |
| GET | `/api/v1/clients/{tid}/scripts/{sid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | approved_version, check, created_at, created_by, description, header_params, id, in_use, language, language_name, last_used, may, meta, name, owner, platform, platform_name, risk, risk_name, rollback, | One |
| PATCH | `/api/v1/clients/{tid}/scripts/{sid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approved_version, check, created_at, created_by, description, header_params, id, in_use, language, language_name, last_used, may, meta, name, owner, platform, platform_name, risk, risk_name, rollback, | Edit |
| POST | `/api/v1/clients/{tid}/scripts/{sid}/approve` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approved_version, check, created_at, created_by, description, header_params, id, in_use, language, language_name, last_used, may, meta, name, owner, platform, platform_name, risk, risk_name, rollback, | Approve |
| GET | `/api/v1/clients/{tid}/scripts/{sid}/labs` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | labs, os, why_none | Labs |
| PUT | `/api/v1/clients/{tid}/scripts/{sid}/mapping` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approved_version, check, created_at, created_by, description, header_params, id, in_use, language, language_name, last_used, may, meta, name, owner, platform, platform_name, risk, risk_name, rollback, | Mapping |
| POST | `/api/v1/clients/{tid}/scripts/{sid}/retire` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approved_version, check, created_at, created_by, description, header_params, id, in_use, language, language_name, last_used, may, meta, name, owner, platform, platform_name, risk, risk_name, rollback, | Retire |
| POST | `/api/v1/clients/{tid}/scripts/{sid}/review` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approved_version, check, created_at, created_by, description, header_params, id, in_use, language, language_name, last_used, may, meta, name, owner, platform, platform_name, risk, risk_name, rollback, | Review |
| POST | `/api/v1/clients/{tid}/scripts/{sid}/send-back` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Send Back |
| POST | `/api/v1/clients/{tid}/scripts/{sid}/try` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Try It |
| GET | `/api/v1/clients/{tid}/scripts/{sid}/uses` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | items | Uses |
| GET | `/api/v1/clients/{tid}/scripts/{sid}/uses/{uid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Use |
| POST | `/api/v1/clients/{tid}/scripts/{sid}/versions` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approved_version, check, created_at, created_by, description, header_params, id, in_use, language, language_name, last_used, may, meta, name, owner, platform, platform_name, risk, risk_name, rollback, | Version |
| GET | `/api/v1/clients/{tid}/scripts/{sid}/versions/{v}/body` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | body, id, language, sha256, version | Version Body |

## cmdb

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/cmdb/assurance/settings` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | certification_auto, certification_due_days, certification_period, certification_remind_days, certification_target_pct, confidence_half_life_days, confidence_low, conflict_age_target_days, freshness_ta | Get Settings |
| POST | `/api/v1/cmdb/assurance/settings` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | certification_auto, certification_due_days, certification_period, certification_remind_days, certification_target_pct, confidence_half_life_days, confidence_low, conflict_age_target_days, freshness_ta | Post Settings |
| GET | `/api/v1/cmdb/blast/{ci_id}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | ci, degraded, down, impacted, max_distance, name, score, services, services_detail, summary, type | Blast |
| GET | `/api/v1/cmdb/certification` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | campaign, can_manage, counts, coverage_pct, items, period_days, read_only, settings, total | Certification |
| GET | `/api/v1/cmdb/certification-options` | bearer | manage_users; platform | none |  | 200 401 403 422 429 | 200 application/json | groups, people | Certification Options |
| GET | `/api/v1/cmdb/certification/audit` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | items | Certification Audit |
| POST | `/api/v1/cmdb/certification/campaigns` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | closed_at, counts, due_at, id, name, period, progress, started_at, started_by, status | Start Campaign |
| POST | `/api/v1/cmdb/certification/campaigns/{cid}/close` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | closed_at, counts, due_at, id, name, period, progress, started_at, started_by, status | Close Campaign |
| POST | `/api/v1/cmdb/certification/owners` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Set Owner |
| GET | `/api/v1/cmdb/certification/{kind}/{ref}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Certification Item |
| POST | `/api/v1/cmdb/certification/{kind}/{ref}/attest` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Attest |
| GET | `/api/v1/cmdb/cis` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | by_cloud, items, total | Every CI carries cloud (azure \| aws \| console), cloud_id (the cloud resource id) and console_url (the Azure portal or AWS console page of a CI read from a real account). ?cloud=aws (or azure, conso... |
| POST | `/api/v1/cmdb/cis` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | attributes, azure_id, class, cloud, cloud_id, cloud_label, console_url, created_at, criticality, environment, id, jsm_id, jsm_key, lab_id, name, origin, owner, real, seen_at, snow_sys_id, source, stat | Add Ci |
| GET | `/api/v1/cmdb/cis/{ci_id}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | blast, ci, confidence, incidents, jsm_url, processes, quarantine, relationships, window_now, windows | Ci Detail |
| PATCH | `/api/v1/cmdb/cis/{ci_id}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | attributes, azure_id, class, cloud, cloud_id, cloud_label, console_url, created_at, criticality, environment, id, jsm_id, jsm_key, lab_id, name, origin, owner, real, seen_at, snow_sys_id, source, stat | Edit Ci |
| POST | `/api/v1/cmdb/cis/{ci_id}/servicenow/refresh` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Refresh from ServiceNow (ServiceNow as the primary CMDB): the CI's record and its cmdb_rel_ci relationships into the console's CMDB. Read only on ServiceNow's side. 409 when ServiceNow is not the p... |
| GET | `/api/v1/cmdb/confidence/{ci_id}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | age_days, agreeing, attested, attested_at, band, base, confirmed_at, conflicts, corroboration, decay, disagreeing, flags, fresh_days, half_life_days, inferred, last_observed, method, method_label, pen | Confidence |
| GET | `/api/v1/cmdb/conflicts` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | items | Conflicts |
| GET | `/api/v1/cmdb/deltas` | bearer | labs | none |  | 200 401 403 422 429 | 200 application/json | items | Deltas |
| POST | `/api/v1/cmdb/deltas/snapshot` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | new, obsolete, open, snapshot | Check Now |
| GET | `/api/v1/cmdb/deltas/{sid}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json | added, at, baseline, by, changed, cis, counts, id, previous, rels, rels_added, rels_removed, removed, retired, revived, trigger | One Delta |
| POST | `/api/v1/cmdb/demo/reset` | bearer |  | handler |  | 200 401 403 422 429 | 200 application/json | windows | Demo Reset |
| POST | `/api/v1/cmdb/discover` | bearer |  | none |  | 200 401 403 429 | 200 application/json | added, at, by, delta, labs, relationships, retired, took_s, updated | Discover |
| GET | `/api/v1/cmdb/freeze` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | at, demo_windows_in_lab_runs, frozen, horizon_days, labs, labs_frozen, next, now, upcoming | Read only: the change freezes in force now and the next one, and per lab whether one holds its runs (controlplane/cmdb/freeze.py). The Labs pages show it to presenters. |
| GET | `/api/v1/cmdb/graph` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | edges, estate_freeze, estate_window, focus, nodes, windows | Graph |
| GET | `/api/v1/cmdb/health` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | counts, findings, last_delta, measured_from, per_process, per_tenant, proposals, score, stale_days, tasks | Health |
| GET | `/api/v1/cmdb/health/settings` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | keep_snapshot_data, keep_snapshots, stale_days | Health Settings |
| POST | `/api/v1/cmdb/health/settings` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | keep_snapshot_data, keep_snapshots, stale_days | Save Health Settings |
| GET | `/api/v1/cmdb/jsm` | bearer |  | none |  | 200 401 403 429 | 200 application/json | change_type, configured, dep_mode, desk, fields, host, jira_project, job, last_change, last_pull, last_push, last_test, last_test_asset, links, plan, project, request_types, schema, schema_info, site, | Jsm Status |
| POST | `/api/v1/cmdb/jsm/cleanup` | bearer |  | none |  | 200 401 403 429 500 | 200 application/json (not captured) | (not captured) | Jsm Cleanup |
| POST | `/api/v1/cmdb/jsm/link` | bearer |  | handler |  | 200 401 403 422 429 | 200 application/json | detail, ok | Jsm Link |
| POST | `/api/v1/cmdb/jsm/pull` | bearer |  | none |  | 200 401 403 429 | 200 application/json | detail, ok | Jsm Pull |
| POST | `/api/v1/cmdb/jsm/push` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Jsm Push |
| POST | `/api/v1/cmdb/jsm/settings` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | configured, host, jira_project, project, schema, site | Jsm Settings |
| POST | `/api/v1/cmdb/jsm/test` | bearer |  | none |  | 200 401 403 429 | 200 application/json | detail, ok | Jsm Test |
| POST | `/api/v1/cmdb/jsm/test-asset` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Jsm Test Asset |
| GET | `/api/v1/cmdb/knowledge/causal-chain/{ci}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | candidates, ci, name, summary | Causal Chain |
| GET | `/api/v1/cmdb/knowledge/golden/{ci}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | ci, items, sources, updated_at | Golden |
| PUT | `/api/v1/cmdb/knowledge/golden/{ci}` | bearer | platform | handler |  | 200 401 403 404 422 429 | 200 application/json | ci, items, sources, updated_at | Set Golden |
| POST | `/api/v1/cmdb/knowledge/golden/{ci}/drift` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | checked, ci, drift, golden, summary | Drift |
| GET | `/api/v1/cmdb/knowledge/graph` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | edges, focus, nodes | Graph |
| GET | `/api/v1/cmdb/knowledge/precedent/{ci}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | ci, incidents, task | Precedent |
| GET | `/api/v1/cmdb/live` | bearer |  | none |  | 200 401 403 429 | 200 application/json | enabled, jsm, jsm_ready, lab_runs, last_jsm, last_roll, windows | Live |
| POST | `/api/v1/cmdb/live` | bearer |  | handler |  | 200 401 403 422 429 | 200 application/json | enabled, jsm, jsm_ready, lab_runs, last_jsm, last_roll, windows | Live Settings |
| POST | `/api/v1/cmdb/live/schedule` | bearer |  | none |  | 200 401 403 429 | 200 application/json | added, changed, enabled, jsm, live, moved, removed | Live Schedule |
| GET | `/api/v1/cmdb/now` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | active, at, cis, estate_freeze, estate_window, frozen, suppressed, upcoming | Now |
| GET | `/api/v1/cmdb/overview` | bearer |  | none |  | 200 401 403 429 | 200 application/json | conflicts, counts, criticality, discovering, discovery, in_window, jsm, labs, live, now, rel_types, samples_stale, types | Overview |
| GET | `/api/v1/cmdb/reconciliation` | bearer | labs | none |  | 200 401 403 422 429 | 200 application/json | items, rules | Reconciliation |
| GET | `/api/v1/cmdb/reconciliation/precedence` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | attributes, default, sources, tenants | Precedence |
| POST | `/api/v1/cmdb/reconciliation/precedence` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | attributes, default, sources, tenants | Save Precedence |
| POST | `/api/v1/cmdb/relationships` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Add Rel |
| DELETE | `/api/v1/cmdb/relationships/{rel_id}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | ok | Delete Rel |
| GET | `/api/v1/cmdb/report` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 text/csv | file | Report |
| POST | `/api/v1/cmdb/report/snapshot` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | stored | Report Snapshot |
| POST | `/api/v1/cmdb/servicenow/import` | bearer |  | none |  | 200 401 403 429 | 200 application/json | detail, ok | Snow Import |
| POST | `/api/v1/cmdb/servicenow/pull` | bearer |  | none |  | 200 401 403 429 | 200 application/json | at, by, detail, ok | ServiceNow's blackout schedules (freezes) and change requests with planned dates onto the change calendar. Read only: nothing is written to ServiceNow. |
| GET | `/api/v1/cmdb/servicenow/sync` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | add_new, last, max_cis, max_rels, minutes, next_due, primary, rel_watermark, watermark | Snow Sync Status |
| POST | `/api/v1/cmdb/servicenow/sync` | bearer | platform | none |  | 200 401 403 409 429 | 200 application/json (not captured) | (not captured) | Snow Sync Now |
| GET | `/api/v1/cmdb/sor` | bearer |  | none |  | 200 401 403 429 | 200 application/json | at, by, cap, configured, host, job, last_push, last_test_asset, mode, synced, total, will_create | Sor |
| POST | `/api/v1/cmdb/sor` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | at, by, cap, configured, host, job, last_push, last_test_asset, mode, push, synced, total, will_create | Set Sor |
| GET | `/api/v1/cmdb/stewardship` | bearer | labs | none |  | 200 401 403 422 429 | 200 application/json | counts, items | Stewardship |
| POST | `/api/v1/cmdb/stewardship/scan` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | new, obsolete, open | Stewardship Scan |
| GET | `/api/v1/cmdb/stewardship/tasks` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | items, rules | Stewardship Tasks |
| POST | `/api/v1/cmdb/stewardship/{pid}/{action}` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | change, ci_id, confidence, created_at, created_by, decided_at, decided_by, detail, id, key, kind, note, result, status, task, title, updated_at | Stewardship Decide |
| GET | `/api/v1/cmdb/window-for` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | window | Window For |
| GET | `/api/v1/cmdb/windows` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | items | Windows |
| POST | `/api/v1/cmdb/windows` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | window | Add Window |
| DELETE | `/api/v1/cmdb/windows/{wid}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | ok | Delete Window |
| PATCH | `/api/v1/cmdb/windows/{wid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | approval, ci_ids, counts, cover_impacted, created_at, created_by, end, ext_key, ext_status, ext_url, id, kind, notes, scope, source, start, status, suppress, tenant_id, title, updated_at | Edit Window |
| GET | `/api/v1/processes` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | counts, criticality, domains, items, sources | Processes |
| POST | `/api/v1/processes` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, created_by, criticality, description, domain, edited, hours, id, kpis, name, owner, sla, source, status, steps, team, tenant_id, updated_at | Create |
| GET | `/api/v1/processes/impact` | bearer | labs | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Impact |
| GET | `/api/v1/processes/options` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | blueprints, criticality, domains, lab_apps, targets, types | Options |
| POST | `/api/v1/processes/reset` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | added, processes, reset | Reset |
| DELETE | `/api/v1/processes/{pid}` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, created_by, criticality, description, domain, edited, hours, id, kpis, name, owner, sla, source, status, steps, team, tenant_id, updated_at | Archive |
| GET | `/api/v1/processes/{pid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | affected, batch, criticality, description, domain, edited, health, health_label, hours, id, kpis, name, owner, sla, sla_status, source, sources, status, steps, summary, team, tenant_id, updated_at | One |
| PATCH | `/api/v1/processes/{pid}` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, created_by, criticality, description, domain, edited, hours, id, kpis, name, owner, sla, source, status, steps, team, tenant_id, updated_at | Edit |
| GET | `/api/v1/processes/{pid}/sla` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json | days, name, process, proposals, proposals_only, since, steps, summary, target_pct | Each step's measured SLA and the routing proposals made from them (proposals only; process_sla.py). |
| POST | `/api/v1/processes/{pid}/steps` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, created_by, criticality, description, domain, edited, hours, id, kpis, name, owner, sla, source, status, steps, team, tenant_id, updated_at | Add Step |
| DELETE | `/api/v1/processes/{pid}/steps/{sid}` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Delete Step |
| PATCH | `/api/v1/processes/{pid}/steps/{sid}` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Edit Step |
| POST | `/api/v1/processes/{pid}/steps/{sid}/links` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Add Link |
| DELETE | `/api/v1/processes/{pid}/steps/{sid}/links/{index}` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Remove Link |
| POST | `/api/v1/processes/{pid}/steps/{sid}/sla-samples` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Response samples for a step from monitoring or the business application: {samples: [{at, seconds, source, ref}]}. |

## compliance

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| POST | `/api/v1/compliance/attest` | bearer | platform; write_settings | handler |  | 200 401 403 404 409 422 429 | 200 application/json | control, id, valid_until | Attest |
| GET | `/api/v1/compliance/attestations` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of values | Attestations |
| GET | `/api/v1/compliance/changes` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | array of can_decide, comment, decided_at, decided_by, dual, esign, id, kind, mine, payload, reason, reasons, requested_at, requested_by, result, signatures, status, summary, tenant_id | Changes |
| POST | `/api/v1/compliance/changes/{cid}/decide` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | comment, decided_at, decided_by, id, kind, payload, reason, reasons, requested_at, requested_by, result, signatures, status, summary, tenant_id | Decide Change |
| POST | `/api/v1/compliance/changes/{cid}/withdraw` | bearer | read | none |  | 200 401 403 404 409 422 429 | 200 application/json | comment, decided_at, decided_by, id, kind, payload, reason, reasons, requested_at, requested_by, result, signatures, status, summary, tenant_id | Withdraw Change |
| GET | `/api/v1/compliance/esign/{tid}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | auth_mode, max_age_s, name, required | Esign |
| GET | `/api/v1/compliance/evidence` | bearer | platform; write_settings | none |  | 200 401 403 422 429 | 200 application/zip | file | Evidence |
| GET | `/api/v1/compliance/iso42001` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | by_theme, certification, controls, coverage, evidence, framework, note, summary, tenant, themes | ISO/IEC 42001 Annex A mapped to the platform's evidence (iso42001.yaml), with live figures for the client asked about (a client's people: their own client). Counts only: it names no person. No cert... |
| GET | `/api/v1/compliance/itil` | bearer |  | none |  | 200 401 403 429 | 200 application/json | by_group, coverage, framework, groups, note, practices, problems, summary, terms, version | The ITIL 4 practices map (itil.yaml): what the platform does for each practice, with the catalogue's live workflow counts. The same for every signed-in role: it names no client and no person. |
| GET | `/api/v1/compliance/meta` | bearer |  | none |  | 200 401 403 429 | 200 application/json | auth_mode, frameworks, region_map, regions, retention_defaults, retention_min | Meta |
| GET | `/api/v1/compliance/poam/{tid}` | bearer | write_settings | none |  | 200 401 403 404 409 422 429 | 200 text/csv | file | FedRAMP POA&M (CSV) for one client from its open findings (poam.py); the header row only when there are none. The same rights as the client's evidence pack: it names assets, weaknesses and people.... |
| POST | `/api/v1/compliance/privacy/access` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | approvals_decided, audit_entries, change_requests, generated_at, generated_by, labs, pinned_pages, settings_changed, signatures, subject, user | Subject Access |
| POST | `/api/v1/compliance/privacy/erase` | bearer | platform | handler |  | 200 401 403 404 409 422 429 | 200 application/json | client_knowledge, counts, kept, pseudonym | Erase |
| GET | `/api/v1/compliance/profile/{tid}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | allowed_regions, data_region, esign, four_eyes, frameworks, gaps, legal_hold, needs, pii_redaction, retention, retention_floor, tenant_id, updated_at, updated_by | Get Profile |
| PUT | `/api/v1/compliance/profile/{tid}` | bearer | manage_tenants | handler |  | 200 202 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Put Profile |
| GET | `/api/v1/compliance/regions/{tid}` | bearer | manage_tenants; read | none |  | 200 401 403 404 422 429 | 200 application/json | allowed, can_edit, denied, group_names, groups, known, reason, updated_at, updated_by, warnings | The client's allowed and denied regions (regionpolicy.py; docs/REGION_GUARDRAILS.md) and the named groups. |
| PUT | `/api/v1/compliance/regions/{tid}` | bearer | manage_tenants | handler |  | 200 401 403 404 409 422 429 | 200 application/json | allowed, denied, reason, updated_at, updated_by, warnings | {"allowed": ["APAC"], "denied": ["us-*"], "reason": "..."}: the provider's admin sets where the client's labs and agents may act (manage_tenants: what the client's contract says). Audited. |
| GET | `/api/v1/compliance/regions/{tid}/preview` | bearer | labs; read | none |  | 200 401 403 404 409 422 429 | 200 application/json | accounts, allowed, bad, denied, warnings | ?allowed=APAC,ap-*&denied=us-*: what the client's rule would do if saved, before saving (nothing is stored): the entries refused, the warnings ("unknown region name; check spelling") and, for peopl... |
| POST | `/api/v1/compliance/retention/run` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | at, clients, eng_sealed, held, labs | Run Retention |
| GET | `/api/v1/compliance/status` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | auth_mode, controls, domains, frameworks, generated_at, key_id, note, profiles, scope, summary | Status |

## core

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/admin/leader` | bearer |  | none |  | 200 401 403 429 | 200 application/json | active, advisory_lock, expires_at, holder, me, mode, name, since, ttl_s | Which console replica runs the background jobs (platform admins; controlplane/leader.py). |
| GET | `/api/v1/admin/restart` | bearer |  | none |  | 200 401 403 429 | 200 application/json | idle, last, pending, waiting_for | Restart Status |
| POST | `/api/v1/admin/restart` | bearer |  | handler |  | 200 401 403 409 422 429 | 200 application/json | at, by, reason | Restart |
| GET | `/api/v1/admin/threads` | bearer |  | none |  | 200 401 403 404 429 | 200 application/json | AnyIO worker thread, MainThread, asyncio-portal-13820a870, automation-gateway, event-publisher, evolve-scan, hitl-sweeper, snowapp-push, wiz-daily-check | Stack of every thread (platform admins): for diagnosing a stuck lab loop or run without a restart. |
| GET | `/api/v1/admin/vm-console` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The serial console text of one lab VM (platform admins, read only): boot and day-0 errors of a device that the lab cannot reach. AWS: EC2 console output; Azure: boot diagnostics are not wired here. |
| GET | `/api/v1/approvals` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of values | product: 'ops' (Operations > Approvals), 'eng' (Engineering > Approvals) or empty for both (the phone); see controlplane/engineering/approvals.py. Each row says its product; an Engineering one also... |
| GET | `/api/v1/approvals/waiting` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | eng, ops | How many approvals wait in each inbox, {"ops": n, "eng": m}: two counts in one read-only transaction, for the pointer from one Approvals page to the other (no rows, no decoration). |
| POST | `/api/v1/approvals/{aid}/decide` | bearer | decide | handler |  | 200 401 403 404 409 422 429 | 200 application/json | id, signature, status | Decide |
| GET | `/api/v1/audit` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of action, actor, detail, hash, id, prev_hash, request_id, role, target, tenant_id, ts | Audit |
| GET | `/api/v1/audit/verify` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | entries, ok | Audit Verify |
| POST | `/api/v1/auth/dev-login` | public |  | handler |  | 200 404 422 429 | 200 application/json | token | Dev Login |
| GET | `/api/v1/auth/dev-users` | public |  | none |  | 200 404 429 | 200 application/json | array of email, name, role, tenant_id | Dev Users |
| GET | `/api/v1/catalog` | bearer |  | none |  | 200 401 403 429 | 200 application/json | features, plans, summary, towers | Catalog |
| DELETE | `/api/v1/environments/{env_id}` | bearer | manage_envs | none |  | 200 202 401 403 404 409 422 429 | 200 application/json | ok | Delete Env |
| PATCH | `/api/v1/environments/{env_id}` | bearer | manage_envs | handler |  | 200 401 403 404 409 422 429 | 200 application/json | ok | {"name": "Lab: Demo OS"}: rename an environment (display name only; its id and secret are unchanged). |
| POST | `/api/v1/environments/{env_id}/rotate` | bearer | manage_envs | none |  | 200 401 403 404 409 422 429 | 200 application/json | enrollment_token, id, steps | Rotate Env |
| GET | `/api/v1/me` | bearer |  | none |  | 200 401 403 429 | 200 application/json | email, hosted, lab_builds, name, permissions, personas, presenter, release, role, scopes, tenant_id, view_as, view_as_allowed | Me |
| GET | `/api/v1/meta` | public |  | none |  | 200 429 | 200 application/json | auth_mode, brand, catalog, demo, flavours, levels, logout_url, owner, roles | Meta |
| GET | `/api/v1/overview` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | environments, environments_by_flavour, environments_by_state, global_kill_switch, model_cost_month, outcomes_7d, pending_approvals, runs_7d, runs_by_day, tenant_rows, tenants, tenants_paused | Overview |
| POST | `/api/v1/platform/kill-switch` | bearer | platform | handler |  | 200 202 401 403 422 429 | 200 application/json | ok | Platform Kill |
| GET | `/api/v1/runs` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | items, total | Runs |
| GET | `/api/v1/runs/{rid}` | bearer | labs; read | none |  | 200 202 401 403 404 422 429 | 200 application/json | act, agents, autonomy, decision_mode, effective_autonomy, env_id, finished_at, freeze_hold, held_by_freeze, id, notes, outcome, pattern, run_id, stages, started_at, stream, task_id, task_name, tenant_ | Run Detail |
| GET | `/api/v1/tenants` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of environments, id, name, online, paused, plan, plan_name, resolved_7d, runs_7d, sample, status | List Tenants |
| POST | `/api/v1/tenants` | bearer | manage_tenants | handler |  | 200 401 403 404 409 422 429 | 200 application/json | id, name, plan | Create Tenant |
| GET | `/api/v1/tenants/{tid}` | bearer | read | none |  | 200 401 403 404 409 422 429 | 200 application/json | environments, plan, plans, tenant | Get Tenant |
| PATCH | `/api/v1/tenants/{tid}` | bearer | manage_tenants | handler |  | 200 401 403 404 409 422 429 | 200 application/json | ok | Patch Tenant |
| GET | `/api/v1/tenants/{tid}/agents` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | items, tiers | Agents |
| POST | `/api/v1/tenants/{tid}/bulk` | bearer | write_settings | handler |  | 200 202 401 403 404 409 422 429 | 200 application/json | changed, connectors, scopes, tasks | Onboarding shortcuts: switch on the lighthouse set, a tower or an expansion layer's first tasks - the tasks and the connectors their operations need - optionally in shadow (tasks at L0, connectors... |
| GET | `/api/v1/tenants/{tid}/connectors` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | enabled, enabled_total, items, limit | The client's connectors with their switches: core by default; `source=expansion\|all` lists the expansion layers' designed connectors too (docs/EXPANSION_RUNS.md), marked `expansion`. |
| GET | `/api/v1/tenants/{tid}/connectors/{cid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | auth, enabled, expansion, id, least_privilege, mode, name, operations, source, summary, tasks, vendor | Connector Detail |
| POST | `/api/v1/tenants/{tid}/environments` | bearer | manage_envs | handler |  | 200 401 403 404 409 422 429 | 200 application/json | enrollment_token, expires_in_hours, id, steps | Create Env |
| GET | `/api/v1/tenants/{tid}/features` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | items, plan, policy | Features |
| POST | `/api/v1/tenants/{tid}/impact` | bearer | read | handler |  | 200 401 403 404 409 422 429 | 200 application/json | autonomy_changes, disabled, rerouted, stop_acting, tasks_switched_on | Impact |
| POST | `/api/v1/tenants/{tid}/kill-switch` | bearer | kill | handler |  | 200 202 401 403 404 409 422 429 | 200 application/json | changed, scopes | Tenant Kill |
| GET | `/api/v1/tenants/{tid}/models` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | agents, cost_by_day, cost_by_tier, promotions, total_calls, total_cost | Models |
| GET | `/api/v1/tenants/{tid}/overview` | bearer | read | none |  | 200 401 403 404 409 422 429 | 200 application/json | approvals, at, attention, big, connectors, estate, health, recent, runs, tenant | The client's home (the Overview tab, /clients/<id>): big numbers, estate, health, what needs attention and the latest runs, one client only (controlplane/clientoverview.py). Another client's people... |
| PUT | `/api/v1/tenants/{tid}/settings` | bearer | kill | handler |  | 200 202 401 403 404 409 422 429 | 200 application/json | changed, scopes | Put Settings |
| GET | `/api/v1/tenants/{tid}/tasks` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | design_time, design_time_why, items, layers, max_towers, proof, total, towers, towers_on, vocabulary | The client's tasks with their switches. Core tasks by default; `lens=` (or `source=expansion\|all`, `layer=`) adds the expansion layers' tasks, each marked with its layer (docs/EXPANSION_RUNS.md). |
| GET | `/api/v1/usage` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | items, month | Usage |
| GET | `/api/v1/usage.csv` | bearer |  | none |  | 200 401 403 422 429 | 200 text/csv | file | Usage Csv |
| GET | `/api/v1/users` | bearer | manage_users | none |  | 200 401 403 429 | 200 application/json | array of active, created_at, email, last_login, name, presenter, role, tenant_id | List Users |
| POST | `/api/v1/users` | bearer | manage_users; platform | handler |  | 200 202 401 403 404 409 422 429 | 200 application/json | ok | {"email", "name", "role", "tenant_id"}; role "presenter" (or "platform_admin" with "presenter": true) adds a demo presenter: a platform admin without the confidential pages (docs/ACCESS.md). |
| POST | `/api/v1/users/update` | bearer |  | handler |  | 200 202 401 403 404 409 422 429 | 200 application/json | changed, email, ok, presenter | Change a person's name, role or active flag: {"email": ..., "active": false}. {"presenter": true \| false} makes a platform admin a demo presenter or a full platform admin again (platform admins; au... |
| GET | `/healthz` | public |  | none |  | 200 | 200 application/json | ok | Healthz |
| GET | `/{path:path}` | public (console page or static file) |  | none |  | 200 302 404 503 | 200 text/html | text | Spa |

## costopt

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/cost-optimisation` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | can, classes, counts, demo_available, job, levers, max_mb, notice, records, run, settings, streams, summary, tenant, ttc | Tab |
| GET | `/api/v1/clients/{tid}/cost-optimisation/assumptions` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | can_edit, hash, history, meta, sources, updated_at, updated_by, values, version | Assumptions |
| PUT | `/api/v1/clients/{tid}/cost-optimisation/assumptions` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | hash, run, updated_at, updated_by, values, version | Assumptions Save |
| POST | `/api/v1/clients/{tid}/cost-optimisation/assumptions/reset` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | hash, run, updated_at, updated_by, values, version | Assumptions Reset |
| GET | `/api/v1/clients/{tid}/cost-optimisation/backlog` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | projects, run | Backlog |
| PATCH | `/api/v1/clients/{tid}/cost-optimisation/backlog/{pid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Backlog Decide |
| GET | `/api/v1/clients/{tid}/cost-optimisation/control-plane` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | access, agents, approvals, connectors, estate, run, runs, stages | Control Plane |
| POST | `/api/v1/clients/{tid}/cost-optimisation/demo` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | job | Demo |
| GET | `/api/v1/clients/{tid}/cost-optimisation/gates` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Gates |
| GET | `/api/v1/clients/{tid}/cost-optimisation/inbox` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | files, folder | Inbox |
| POST | `/api/v1/clients/{tid}/cost-optimisation/inbox/preview` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Inbox Preview |
| GET | `/api/v1/clients/{tid}/cost-optimisation/jobs/{jid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Job |
| GET | `/api/v1/clients/{tid}/cost-optimisation/ledgers` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Ledgers |
| GET | `/api/v1/clients/{tid}/cost-optimisation/levers` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Levers |
| GET | `/api/v1/clients/{tid}/cost-optimisation/levers/{lid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Lever |
| POST | `/api/v1/clients/{tid}/cost-optimisation/load` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Load |
| GET | `/api/v1/clients/{tid}/cost-optimisation/position` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Position |
| GET | `/api/v1/clients/{tid}/cost-optimisation/register.xlsx` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Register |
| GET | `/api/v1/clients/{tid}/cost-optimisation/renewals` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | calendar, horizon_months, levers, renewals | Renewals |
| POST | `/api/v1/clients/{tid}/cost-optimisation/renewals` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | contract, created_at, created_by, days_left, id, lever_names, levers, notes, notice_date, notice_days, notice_days_left, owner, publisher, renewal_date, source, status, tenant_id, updated_at, updated_ | Renewal Add |
| POST | `/api/v1/clients/{tid}/cost-optimisation/renewals/import` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | added, dry_run, refused, valid | Renewal Import |
| DELETE | `/api/v1/clients/{tid}/cost-optimisation/renewals/{rid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | ok | Renewal Remove |
| PATCH | `/api/v1/clients/{tid}/cost-optimisation/renewals/{rid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | contract, created_at, created_by, days_left, id, lever_names, levers, notes, notice_date, notice_days, notice_days_left, owner, publisher, renewal_date, source, status, tenant_id, updated_at, updated_ | Renewal Change |
| GET | `/api/v1/clients/{tid}/cost-optimisation/runs` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | runs | Runs |
| POST | `/api/v1/clients/{tid}/cost-optimisation/runs` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Run Now |
| PUT | `/api/v1/clients/{tid}/cost-optimisation/settings` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | baseline, currency, sharing, target, updated_at, updated_by | Settings |
| DELETE | `/api/v1/clients/{tid}/cost-optimisation/sources` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | removed | Remove All |
| GET | `/api/v1/clients/{tid}/cost-optimisation/sources` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | classes, records, uploads | Sources |
| DELETE | `/api/v1/clients/{tid}/cost-optimisation/sources/{cls}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | removed | Remove Class |
| POST | `/api/v1/clients/{tid}/cost-optimisation/uploads` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Upload |
| DELETE | `/api/v1/clients/{tid}/cost-optimisation/uploads/{uid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Forget Upload |
| POST | `/api/v1/clients/{tid}/cost-optimisation/uploads/{uid}/remap` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Remap |
| POST | `/api/v1/clients/{tid}/cost-optimisation/verifications` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Verify |
| POST | `/api/v1/clients/{tid}/cost-optimisation/verifications/{vid}/withdraw` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Withdraw |

## coverage

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/coverage` | bearer | read | none |  | 200 401 403 429 | 200 application/json | by_cloud, by_tower, catalog, definitions, dimensions, evidence, expansion, generated_at, labs_by_cloud, live, simulated, wired | Coverage |

## dataplatforms

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/data-platforms` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | adapters, layers | Connections |
| GET | `/api/v1/data-platforms/actions` | bearer | platform | none |  | 200 401 403 422 429 | 200 application/json | items | Actions |
| POST | `/api/v1/data-platforms/actions/{did}/run` | bearer | platform | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Run Action |
| GET | `/api/v1/data-platforms/trace` | bearer | platform | none |  | 200 401 403 422 429 | 200 application/json | errors, first_failed, how, plan, problems, read_at | Trace |
| POST | `/api/v1/data-platforms/{iid}/actions` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Request Action |
| GET | `/api/v1/data-platforms/{iid}/snapshot` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Snapshot |

## decisions

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/decisions/bench` | bearer | read | none |  | 200 401 403 429 | 200 application/json | candidates, defaults, history, job, last, limits, sets | Bench View |
| POST | `/api/v1/decisions/bench` | bearer | platform | handler |  | 200 400 401 403 409 422 429 | 200 application/json | candidates, defaults, history, job, last, limits, sets | Bench Start |
| POST | `/api/v1/decisions/bench/stop` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | candidates, defaults, history, job, last, limits, sets | Bench Stop |
| GET | `/api/v1/decisions/explain/recent` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | items | Recent |
| GET | `/api/v1/decisions/explain/runs/{run_id}` | bearer | read | none | decision_explainability (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | enabled, items, run_id, tenant_id | Run Records |
| POST | `/api/v1/decisions/explain/runs/{run_id}` | bearer | decide | handler | decision_explainability (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | enabled, record | Score Run |
| GET | `/api/v1/decisions/explain/settings` | bearer | read | none |  | 200 401 403 429 | 200 application/json | can_edit, defaults, narrative, tier, workflows | Get Settings |
| PUT | `/api/v1/decisions/explain/settings` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | narrative, tier, workflows | Put Settings |
| GET | `/api/v1/decisions/recent` | bearer | platform | none |  | 200 400 401 403 422 429 | 200 application/json | items | Recent |
| PUT | `/api/v1/decisions/settings` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | active, can_edit, clef, days, openai_map, providers, settings, total, use_cases | Save |
| GET | `/api/v1/decisions/status` | bearer | read | none |  | 200 401 403 429 | 200 application/json | active, can_edit, clef, days, openai_map, providers, settings, total, use_cases | Status |
| POST | `/api/v1/decisions/test-clef` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | at, by, cost, error, latency_ms, model, ok, probability, route, source, tokens_in, via | Test Clef |

## deepdive

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/deep-dives` | bearer | read | none |  | 200 401 403 429 | 200 application/json | pages, statuses, updated | Pages |
| GET | `/api/v1/deep-dives/{slug}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | accounts, architecture, benchmark, counts, demos, features, headline, href, icon, labels, limits, name, others, questions, results, roadmap, run, slug, sources, statuses, tower, updated, what | Page |

## deferral

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/deferred/{jid}` | bearer |  | none |  | 200 202 401 403 404 422 429 500 | 200 application/json (not captured) | (not captured) | A slow request's answer: 202 X-Deferred: running while it runs, then its own status and JSON (X-Deferred: done). Only for the person who sent it. |
| GET | `/healthz/busy` | public (console page or static file) |  | none |  | 200 404 | 200 application/json (not captured) | (not captured) | For the server's own updater only (cis_host.py, before it restarts the console for a release): what is running that a restart would cut - a live step or a demo staging mid-write, a write journal wi... |

## dp_api

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| POST | `/dp/v1/approvals` | data-plane signature |  | handler |  | 200 401 429 | 200 application/json | id | Approval Request |
| GET | `/dp/v1/approvals/decided` | data-plane signature |  | none |  | 200 401 429 | 200 application/json | array of values | Decided |
| POST | `/dp/v1/approvals/{aid}/delivered` | data-plane signature |  | none |  | 200 401 404 405 422 429 | 200 application/json | ok | Delivered |
| POST | `/dp/v1/calibration` | data-plane signature |  | handler |  | 200 401 429 | 200 application/json (not captured) | (not captured) | Model answers' stated confidence against the verified outcome, from the data plane's model-backed stages. |
| GET | `/dp/v1/config` | data-plane signature |  | none |  | 200 304 401 422 429 | 200 application/json | bundle, signature | Config |
| POST | `/dp/v1/enroll` | public |  | handler |  | 200 401 422 429 | 200 application/json | env_id, secret, tenant_id | Enroll |
| POST | `/dp/v1/heartbeat` | data-plane signature |  | handler |  | 200 401 429 | 200 application/json | desired_version | Heartbeat |
| POST | `/dp/v1/runs` | data-plane signature |  | handler |  | 200 401 429 | 200 application/json | stored | Runs |
| POST | `/dp/v1/usage` | data-plane signature |  | handler |  | 200 401 429 | 200 application/json | stored | Usage |

## engineering

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/eng/adoption` | bearer |  | none | eng_adoption (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | accepted, active_days, assistants_used, basis, days, illustrative, items, since, tenant, time_saved_hours, uses | Adoption |
| GET | `/api/v1/eng/agents` | bearer |  | none | eng_agent_cards (on, client) | 200 400 401 403 404 422 429 | 200 application/json | cards, coverage, items, problems | List Agents |
| GET | `/api/v1/eng/agents/route` | bearer |  | none | eng_agent_cards (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | agents, note, request | Route Request |
| GET | `/api/v1/eng/agents/{agent_id}` | bearer |  | none | eng_agent_cards (on, client) | 200 400 401 403 404 422 429 | 200 application/json | autonomy, card, evidence, hands_off_to, id, job, limits, mission, model_tier, modules, name, patterns, refuses, role, served, serves, status, tools | Get Agent |
| POST | `/api/v1/eng/assist/ask` | bearer |  | handler | eng_knowledge_sources (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | answer, citations, found, mode, model, parts, question, searched, workspace | Ask |
| POST | `/api/v1/eng/assist/brief` | bearer |  | handler | eng_knowledge_sources (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | architecture, cascade, citations, history, implementation, intent, item, knowledge, markdown, mode, model, notes, report, sections, source, tests, workspace | The Change brief: the same item as /impact, its result in typed, cited sections (brief.py). Read only. |
| POST | `/api/v1/eng/assist/impact` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | areas, citations, confidence, effort, item, model, notes, searched, source, suggestions, terms, understood, workspace | Impact |
| POST | `/api/v1/eng/assist/query` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | note, parts, query, target, unused | Query |
| GET | `/api/v1/eng/assist/status` | bearer | eng_analyse; eng_manage_backlog | none |  | 200 400 401 403 404 422 429 | 200 application/json | can_accept, can_model, features, model, more, tenant | Status |
| POST | `/api/v1/eng/assist/stories/accept` | bearer | eng_analyse; eng_manage_backlog | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | made | Stories Accept |
| POST | `/api/v1/eng/assist/stories/draft` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | counts, drafts, markdown, model, notes, questions, status | Stories Draft |
| GET | `/api/v1/eng/backlog` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | counts, items | List Backlog |
| GET | `/api/v1/eng/backlog/candidates` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | incidents, problems | Candidates |
| POST | `/api/v1/eng/backlog/from-ops` | bearer | decide; eng_manage_backlog | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, created_by, decided_at, decided_by, decision_comment, evidence, existing, id, kind, note, priority, seq, source_id, source_kind, source_link, status, stream, summary, tenant_id, title, upd | Send To Engineering |
| GET | `/api/v1/eng/backlog/{iid}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | can_decide, created_at, created_by, decided_at, decided_by, decision_comment, evidence, id, kind, note, priority, seq, source_id, source_kind, source_link, status, stream, summary, tenant_id, title, u | Get Item |
| POST | `/api/v1/eng/backlog/{iid}/decide` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, decided_at, decided_by, decision_comment, evidence, id, kind, note, priority, seq, source_id, source_kind, source_link, status, stream, summary, tenant_id, title, updated_at | Decide |
| POST | `/api/v1/eng/backlog/{iid}/done` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, decided_at, decided_by, decision_comment, evidence, id, kind, note, priority, seq, source_id, source_kind, source_link, status, stream, summary, tenant_id, title, updated_at | Done |
| GET | `/api/v1/eng/catalog` | bearer |  | none |  | 200 401 403 429 | 200 application/json | areas, check, counts, cutovers, dispositions, patterns, roles, rules, streams, tasks, tools, version | Catalog |
| GET | `/api/v1/eng/code-assistants` | bearer |  | none | eng_code_assistants (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | can_model, groups, items, model, tenant, tool_map | Assistants |
| GET | `/api/v1/eng/code-assistants/files` | bearer |  | none | eng_code_assistants (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | items, workspace | Files |
| POST | `/api/v1/eng/code-assistants/run` | bearer |  | handler | eng_code_assistants (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | assistant, code, description, group, kind, lang, markdown, notes, options, path, result, title, workspace | Run |
| POST | `/api/v1/eng/code-assistants/save` | bearer |  | handler | eng_code_assistants (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | name, saved | Save |
| GET | `/api/v1/eng/code-assistants/saved` | bearer |  | none | eng_code_assistants (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | items, workspace | Saved |
| GET | `/api/v1/eng/code-assistants/saved/file` | bearer |  | none | eng_code_assistants (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | markdown, name | Saved File |
| GET | `/api/v1/eng/code-quality/fix` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | items | List Fixes |
| POST | `/api/v1/eng/code-quality/fix/propose` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | issue, note, proposed | Propose |
| GET | `/api/v1/eng/code-quality/fix/{fid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Get Fix |
| POST | `/api/v1/eng/code-quality/fix/{fid}/pull-request` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | draft, pull_request | Pull Request |
| POST | `/api/v1/eng/code-quality/fix/{fid}/recheck` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | id, local, note, patched, pull_request, sonar, status | Recheck |
| POST | `/api/v1/eng/code-quality/link` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | branch, project, workspace | Link |
| GET | `/api/v1/eng/code-quality/report` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | branch, gate, hotspots, issues, project, workspace | Report |
| GET | `/api/v1/eng/code-quality/status` | bearer | eng_analyse | none |  | 200 400 401 403 404 422 429 | 200 application/json | can_analyse, features, fixers, git, model, sonar_connected, tenant | Status |
| GET | `/api/v1/eng/codemap/docs` | bearer |  | none | eng_code_map (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | items, workspace | Docs List |
| POST | `/api/v1/eng/codemap/docs` | bearer |  | handler | eng_code_map (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | citations, facts, lang, markdown, mode, model, name, scope, status, target, title, workspace | Docs Draft |
| GET | `/api/v1/eng/codemap/docs/file` | bearer |  | none | eng_code_map (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | markdown, name | Docs File |
| POST | `/api/v1/eng/codemap/docs/save` | bearer |  | handler | eng_code_map (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | bytes, name, saved | Docs Save |
| GET | `/api/v1/eng/codemap/map` | bearer |  | none | eng_code_map (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | counts, cycles, edges, entry_points, files, hubs, languages, level, mermaid, nodes, notes, precision, targets, truncated, workspace | Code Map |
| GET | `/api/v1/eng/convert/jobs/{jid}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | error, finished_at, id, kind, params, progress, project_id, result, stage, started_at, started_by, status, tenant_id | Job |
| GET | `/api/v1/eng/convert/paths` | bearer |  | none |  | 200 401 403 429 | 200 application/json | families, paths | Paths |
| GET | `/api/v1/eng/convert/paths/{pid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | automation, constructs, effort, equivalence, family, family_name, id, manual, model_assist, name, risks, rules, rules_built, select, seven_r, source, target, tier | Path One |
| POST | `/api/v1/eng/convert/preview` | bearer |  | handler |  | 200 400 401 403 404 409 413 422 429 | 200 application/json | auto_lines, checks, flags, lines, notes, outputs, path, rules, source, status, targets, units | The rules of a path on one pasted file, in memory (nothing is stored, nothing is executed). |
| GET | `/api/v1/eng/convert/projects` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | array of values | Projects |
| POST | `/api/v1/eng/convert/projects` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | assessment, automated_pct, conversion, created_at, created_by, equivalence, equivalence_verdict, handoff, id, jobs, name, options, path, path_info, path_name, plan, review, review_status, sandbox, sta | Create |
| DELETE | `/api/v1/eng/convert/projects/{rid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | deleted | Remove |
| GET | `/api/v1/eng/convert/projects/{rid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | assessment, automated_pct, conversion, created_at, created_by, equivalence, equivalence_verdict, handoff, id, jobs, name, options, path, path_info, path_name, plan, review, review_status, sandbox, sta | Project |
| GET | `/api/v1/eng/convert/projects/{rid}/diff` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | checks, flags, rules, source, status, targets, units | Diff |
| GET | `/api/v1/eng/convert/projects/{rid}/files` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | array of auto_lines, flags, lines, model_drafts, outputs, source, status, units | Files |
| GET | `/api/v1/eng/convert/projects/{rid}/report` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | duration_s, engine, files, generated_at, manual, model, name, path, path_name, project, risks, rules, schema, source_workspace_id, summary, target_workspace_id, tier | Report |
| GET | `/api/v1/eng/convert/projects/{rid}/report.md` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/plain | text | Report Md |
| POST | `/api/v1/eng/convert/projects/{rid}/review/{action}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, comment, equivalence, requested_at, requested_by, status, target | Review |
| POST | `/api/v1/eng/convert/projects/{rid}/sandbox/{action}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | active, comment, decided_at, decided_by, expires_at, reason, requested_at, requested_by, status, tenant_id, workspace_id | Sandbox |
| POST | `/api/v1/eng/convert/projects/{rid}/{step}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | error, finished_at, id, kind, params, progress, project_id, result, stage, started_at, started_by, status, tenant_id | Step |
| GET | `/api/v1/eng/convert/settings` | bearer |  | none |  | 200 401 403 429 | 200 application/json | daily_budget_usd, max_tokens, max_units, model_enabled, redact, tier | Get Settings |
| PUT | `/api/v1/eng/convert/settings` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | daily_budget_usd, max_tokens, max_units, model_enabled, redact, tier | Put Settings |
| GET | `/api/v1/eng/convert/status` | bearer | eng_analyse; eng_approve_merge | none |  | 200 401 403 429 | 200 application/json | can_convert, can_review, delivery, engine, model, paths, rules, sandbox | Status |
| GET | `/api/v1/eng/delivery` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | counts, integrations, me, settings, strategies, tasks, tenant, waiting | Overview |
| GET | `/api/v1/eng/delivery/actions` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | array of values | List Actions |
| GET | `/api/v1/eng/delivery/actions/{aid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval, approval_id, created_at, done_at, id, kind, payload, permission, ref_id, requested_by, result, status, tenant_id, what | Get Action |
| POST | `/api/v1/eng/delivery/actions/{aid}/decide` | bearer | decide | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval, approval_id, created_at, done_at, id, kind, payload, permission, ref_id, requested_by, result, status, tenant_id, what | Decide |
| POST | `/api/v1/eng/delivery/ambiguity` | bearer |  | handler |  | 200 401 403 422 429 | 200 application/json | findings | Ambiguity |
| GET | `/api/v1/eng/delivery/envs` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | array of values | List Envs |
| POST | `/api/v1/eng/delivery/envs` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, cost, created_at, created_by, detail, expires_at, health, id, name, owner, purpose, status, template, tenant_id, torn_down_at, ttl_hours, updated_at | Add Env |
| GET | `/api/v1/eng/delivery/envs/templates` | bearer |  | none |  | 200 401 403 429 | 200 application/json | max_local_hours, max_ttl_hours, templates | Templates |
| GET | `/api/v1/eng/delivery/envs/{eid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, cost, created_at, created_by, detail, expires_at, health, id, name, owner, purpose, status, template, tenant_id, torn_down_at, ttl_hours, updated_at | Get Env |
| POST | `/api/v1/eng/delivery/envs/{eid}/extend` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, cost, created_at, created_by, detail, expires_at, health, id, name, owner, purpose, status, template, tenant_id, torn_down_at, ttl_hours, updated_at | Extend |
| POST | `/api/v1/eng/delivery/envs/{eid}/teardown` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, cost, created_at, created_by, detail, expires_at, id, name, owner, purpose, status, template, tenant_id, torn_down_at, ttl_hours, updated_at | Teardown |
| POST | `/api/v1/eng/delivery/export` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval, approval_id, created_at, done_at, id, kind, payload, permission, ref_id, requested_by, result, status, tenant_id, what | Export |
| POST | `/api/v1/eng/delivery/gherkin` | bearer |  | handler |  | 200 401 403 422 429 | 200 application/json | gherkin, invest, parsed, ready, splits, story | Preview: Gherkin from a story and criteria, with its checks. Stores nothing. |
| POST | `/api/v1/eng/delivery/import/jira` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | new, read, updated | Import Jira |
| POST | `/api/v1/eng/delivery/import/text` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | array of body, checks, children, created_at, created_by, criteria, drafts, estimate, estimate_hint, ext, gherkin, id, key, kind, labels, parent_id, source, splits, status, tenant_id, title, trace, upd | Import Text |
| GET | `/api/v1/eng/delivery/items` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | array of values | List Items |
| POST | `/api/v1/eng/delivery/items` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | body, checks, children, created_at, created_by, criteria, drafts, estimate, estimate_hint, ext, gherkin, id, key, kind, labels, parent_id, source, splits, status, tenant_id, title, trace, updated_at | Add Item |
| DELETE | `/api/v1/eng/delivery/items/{iid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | deleted | Del Item |
| GET | `/api/v1/eng/delivery/items/{iid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | body, checks, children, created_at, created_by, criteria, drafts, estimate, estimate_hint, ext, gherkin, id, key, kind, labels, parent_id, source, splits, status, tenant_id, title, trace, updated_at | Get Item |
| PUT | `/api/v1/eng/delivery/items/{iid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | body, checks, children, created_at, created_by, criteria, drafts, estimate, estimate_hint, ext, gherkin, id, key, kind, labels, parent_id, source, splits, status, tenant_id, title, trace, updated_at | Put Item |
| POST | `/api/v1/eng/delivery/items/{iid}/draft` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Draft Item |
| POST | `/api/v1/eng/delivery/items/{iid}/drafts/{n}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | body, checks, children, created_at, created_by, criteria, drafts, estimate, estimate_hint, ext, gherkin, id, key, kind, labels, parent_id, source, splits, status, tenant_id, title, trace, updated_at | Decide Draft |
| POST | `/api/v1/eng/delivery/items/{iid}/split` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | array of body, checks, children, created_at, created_by, criteria, drafts, estimate, estimate_hint, ext, gherkin, id, key, kind, labels, parent_id, source, splits, status, tenant_id, title, trace, upd | Split Item |
| GET | `/api/v1/eng/delivery/prs` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | array of values | List Prs |
| POST | `/api/v1/eng/delivery/prs/diff` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, analysis, author, base, body, checks, created_at, created_by, detail, eval_run_id, files, gate, head, head_sha, id, number, repo, reviews, source, state, status, tenant_id, title, updated_at, | Analyse Diff |
| GET | `/api/v1/eng/delivery/prs/github` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Github Open |
| POST | `/api/v1/eng/delivery/prs/github` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, analysis, author, base, body, checks, created_at, created_by, detail, eval_run_id, files, gate, head, head_sha, id, number, repo, reviews, source, state, status, tenant_id, title, updated_at, | Import Github |
| POST | `/api/v1/eng/delivery/prs/local` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, analysis, author, base, body, checks, created_at, created_by, detail, eval_run_id, files, gate, head, head_sha, id, number, repo, reviews, source, state, status, tenant_id, title, updated_at, | Create Local |
| GET | `/api/v1/eng/delivery/prs/{pid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, analysis, author, base, body, checks, created_at, created_by, detail, eval_run_id, files, gate, head, head_sha, id, number, repo, reviews, source, state, status, tenant_id, title, updated_at, | Get Pr |
| POST | `/api/v1/eng/delivery/prs/{pid}/checks` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, analysis, author, base, body, checks, created_at, created_by, detail, eval_run_id, files, gate, head, head_sha, id, number, repo, reviews, source, state, status, tenant_id, title, updated_at, | Report Check |
| POST | `/api/v1/eng/delivery/prs/{pid}/eval` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, analysis, author, base, body, checks, created_at, created_by, detail, eval_run_id, files, gate, head, head_sha, id, number, repo, reviews, source, state, status, tenant_id, title, updated_at, | Link Eval |
| POST | `/api/v1/eng/delivery/prs/{pid}/merge` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | action, actions, analysis, author, base, body, checks, created_at, created_by, detail, eval_run_id, files, gate, head, head_sha, id, number, repo, reviews, source, state, status, tenant_id, title, upd | Ask for the merge: the gate must pass; a person then approves (here, on the Approvals page or the phone). |
| POST | `/api/v1/eng/delivery/prs/{pid}/publish` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval, approval_id, created_at, done_at, id, kind, payload, permission, ref_id, requested_by, result, status, tenant_id, what | Publish |
| POST | `/api/v1/eng/delivery/prs/{pid}/refresh` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, analysis, author, base, body, checks, created_at, created_by, detail, eval_run_id, files, gate, head, head_sha, id, number, repo, reviews, source, state, status, tenant_id, title, updated_at, | Refresh |
| POST | `/api/v1/eng/delivery/prs/{pid}/reviews` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, analysis, author, base, body, checks, created_at, created_by, detail, eval_run_id, files, gate, head, head_sha, id, number, repo, reviews, source, state, status, tenant_id, title, updated_at, | Review |
| GET | `/api/v1/eng/delivery/releases` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | array of values | List Releases |
| POST | `/api/v1/eng/delivery/releases` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, approval_id, change_id, created_at, created_by, env_id, health, history, id, items, name, notes, plan, prs, service, state, step, strategy, target_state, tenant_id, updated_at, version | Add Release |
| GET | `/api/v1/eng/delivery/releases/{rid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, approval_id, change_id, created_at, created_by, env_id, health, history, id, items, name, notes, plan, prs, service, state, step, strategy, target_state, tenant_id, updated_at, version | Get Release |
| POST | `/api/v1/eng/delivery/releases/{rid}/cancel` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, approval_id, change_id, created_at, created_by, env_id, health, history, id, items, name, notes, plan, prs, service, state, step, strategy, target_state, tenant_id, updated_at, version | Cancel |
| GET | `/api/v1/eng/delivery/releases/{rid}/clashes` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | checked_at, findings, note, release_id, rules, summary, verdict, window | The release clash check: the release's change record against the change calendar (cmdb/calendar.clashes). Read only; it changes nothing in the calendar or the release. |
| POST | `/api/v1/eng/delivery/releases/{rid}/fault` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, approval_id, change_id, created_at, created_by, env_id, health, history, id, items, name, notes, plan, prs, service, state, step, strategy, target_state, tenant_id, updated_at, version | Fault |
| GET | `/api/v1/eng/delivery/releases/{rid}/notes` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/markdown | text | Release Notes |
| POST | `/api/v1/eng/delivery/releases/{rid}/rollback` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, approval_id, change, change_id, created_at, created_by, env_id, health, history, id, items, name, notes, plan, prs, service, state, step, strategy, target_state, tenant_id, updated_at, versio | Rollback |
| POST | `/api/v1/eng/delivery/releases/{rid}/submit` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, approval_id, change, change_id, created_at, created_by, env_id, health, history, id, items, name, notes, plan, prs, service, state, step, strategy, target_state, tenant_id, updated_at, versio | Submit Release |
| GET | `/api/v1/eng/delivery/settings` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | drafting, drafting_usage, gate_policy | Get Settings |
| PUT | `/api/v1/eng/delivery/settings` | bearer | write_settings | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | drafting, drafting_usage, gate_policy | Put Settings |
| POST | `/api/v1/eng/delivery/testdata/generate` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | check, export, order, pii, preview, problems, schema, seed | Td Generate |
| GET | `/api/v1/eng/delivery/testdata/jobs/{jid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, error, finished_at, id, kind, params, progress, result, status, tenant_id | Td Job |
| GET | `/api/v1/eng/delivery/testdata/jobs/{jid}/file` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/zip | file | Td File |
| POST | `/api/v1/eng/delivery/testdata/mask` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | pii_after, pii_before, rows, rules | Td Mask |
| POST | `/api/v1/eng/delivery/testdata/schema` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | order, problems, tables | Td Schema |
| POST | `/api/v1/eng/delivery/testdata/volume` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, error, finished_at, id, kind, params, progress, result, status, tenant_id | Td Volume |
| POST | `/api/v1/eng/delivery/trace/accept` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Accept Links |
| POST | `/api/v1/eng/delivery/trace/discover` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Discover |
| POST | `/api/v1/eng/delivery/trace/links` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | existing, id | Add Link |
| DELETE | `/api/v1/eng/delivery/trace/links/{lid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | deleted | Del Link |
| GET | `/api/v1/eng/delivery/trace/matrix` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | counts, gaps, rows | Matrix |
| GET | `/api/v1/eng/delivery/trace/node` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | downstream, upstream | Trace Node |
| POST | `/api/v1/eng/delivery/trace/results` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | recorded | Test results from CI: {"results": [{"id": "tests/test_x.py::test_y", "status": "pass"}]} or {"junit": "<xml>"}. |
| GET | `/api/v1/eng/home` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | catalogue, feedback, me, modules, roles, rules, streams, workspaces | Home |
| GET | `/api/v1/eng/knowledge` | bearer |  | none | eng_knowledge_sources (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | items | List Links |
| POST | `/api/v1/eng/knowledge/link` | bearer |  | handler | eng_knowledge_sources (on, client) | 200 400 401 403 404 409 422 429 500 | 200 application/json | linked, skipped | Link |
| POST | `/api/v1/eng/knowledge/refresh` | bearer |  | handler | eng_knowledge_sources (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | failed, refreshed, unchanged | Refresh |
| GET | `/api/v1/eng/knowledge/status` | bearer |  | none | eng_knowledge_sources (on, client) | 200 400 401 403 404 422 429 | 200 application/json | can_link, on, sources, tenant | Status |
| DELETE | `/api/v1/eng/knowledge/{lid}` | bearer |  | none | eng_knowledge_sources (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | document_removed, unlinked | Unlink |
| GET | `/api/v1/eng/labs` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | can_make, labs | List Labs |
| POST | `/api/v1/eng/labs` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, created_by, id, made, name, sample, sample_name, scripts, story, tenant_id, updated_at, workspace_id | Make Lab |
| GET | `/api/v1/eng/labs/samples` | bearer |  | none |  | 200 401 403 429 | 200 application/json | samples | Samples |
| GET | `/api/v1/eng/labs/samples/{sid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | demos, files, id, languages, markers, name, planted, readme, scripts, stats, summary | Sample |
| GET | `/api/v1/eng/labs/showcase` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can_start, labs, ran, run, samples_total, tenant | Get Showcase |
| POST | `/api/v1/eng/labs/showcase` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | can_start, labs, ran, run, samples_total, tenant | Post Showcase |
| GET | `/api/v1/eng/labs/status` | bearer |  | none |  | 200 401 403 429 | 200 application/json | auth_mode, can_make, mac, notes, people, sandbox, tools | Status |
| DELETE | `/api/v1/eng/labs/{lid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | deleted, notes | Remove |
| GET | `/api/v1/eng/labs/{lid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | created_at, created_by, id, made, me, name, sample, sample_name, scripts, story, tenant_id, updated_at, workspace_id, workspace_ok | Get Lab |
| POST | `/api/v1/eng/labs/{lid}/companion` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | sample, workspace_id | Companion |
| POST | `/api/v1/eng/labs/{lid}/reset` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | created_at, created_by, id, made, name, notes, sample, sample_name, scripts, story, tenant_id, updated_at, workspace_id | Reset |
| POST | `/api/v1/eng/labs/{lid}/scripts/{script}/steps/{step_id}` | bearer | decide | none |  | 200 400 401 403 404 422 429 | 200 application/json | result, script, step | Run Step |
| POST | `/api/v1/eng/labs/{lid}/story/link` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Story Link |
| POST | `/api/v1/eng/labs/{lid}/story/problem` | bearer | decide | none |  | 200 401 403 404 409 422 429 | 200 application/json | application, ci, closed_at, closed_by, counts, created_at, facts, first_seen, id, known_error, last_seen, narrative, permanent_fix, reopened, root_cause, root_cause_run, runs, seq, status, tenant_id,  | The story's Operations problem record: three slow-response incident runs on the order service, remembered as Operations remembers runs, so the problem record opens as it would (controlplane/memory)... |
| GET | `/api/v1/eng/library/features` | bearer |  | none |  | 200 401 403 429 | 200 application/json | items | Features |
| GET | `/api/v1/eng/me` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | can_read, can_send_feedback, email, permissions, personas, role, roles, tenant | Me |
| POST | `/api/v1/eng/migrate/db/assess-ddl` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | assessed_at, blockers, change_rate, conversion_counts, data_issues, effort, incompatibilities, inventory, mode, pair, recommendation, risk | Assess Ddl |
| GET | `/api/v1/eng/migrate/db/connections` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | can_use, source, target | Connections |
| POST | `/api/v1/eng/migrate/db/convert` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | inventory, report, text | Convert Ddl |
| GET | `/api/v1/eng/migrate/db/jobs/{jid}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Get Job |
| GET | `/api/v1/eng/migrate/db/pairs` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of built, cdc, connector_names, connectors, id, note, source, source_name, target, target_name | Pairs |
| GET | `/api/v1/eng/migrate/db/projects` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | array of values | Projects |
| POST | `/api/v1/eng/migrate/db/projects` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | assessment, capture, cdc_method, conversion, created_at, created_by, cutover, cutover_state, decommission, gates, id, jobs, loop, name, options, pair, pair_info, plan, route, source, state, status, st | Create Project |
| DELETE | `/api/v1/eng/migrate/db/projects/{pid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | ok | Delete Project |
| GET | `/api/v1/eng/migrate/db/projects/{pid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | assessment, capture, cdc_method, conversion, created_at, created_by, cutover, cutover_state, decommission, gates, id, jobs, loop, name, options, pair, pair_info, plan, route, source, state, status, st | Get Project |
| PATCH | `/api/v1/eng/migrate/db/projects/{pid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Update Project |
| POST | `/api/v1/eng/migrate/db/projects/{pid}/checklist` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | array of done, gate, how, id, what | Checklist |
| POST | `/api/v1/eng/migrate/db/projects/{pid}/cutover/{action}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Cutover |
| GET | `/api/v1/eng/migrate/db/projects/{pid}/ddl` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/plain | text | Project Ddl |
| POST | `/api/v1/eng/migrate/db/projects/{pid}/decommission` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Decommission |
| GET | `/api/v1/eng/migrate/db/projects/{pid}/delta` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | applied_total, job, kind, lag, running | Delta |
| POST | `/api/v1/eng/migrate/db/projects/{pid}/delta/start` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Delta Start |
| POST | `/api/v1/eng/migrate/db/projects/{pid}/delta/stop` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | job, stopped | Delta Stop |
| GET | `/api/v1/eng/migrate/db/projects/{pid}/evidence` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | assessment, chunks, conflicts, conversion, cutover_history, exported_at, exported_by, gates, jobs, plan, project, sha256 | Evidence |
| POST | `/api/v1/eng/migrate/db/projects/{pid}/gates/{gate}` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | approval_id, comment, decided_at, decided_by, gate, id, name, note, requested_at, requested_by, status, used | Request Gate |
| POST | `/api/v1/eng/migrate/db/projects/{pid}/gates/{gate}/decide` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Decide Gate |
| GET | `/api/v1/eng/migrate/db/projects/{pid}/jobs` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | array of values | Project Jobs |
| GET | `/api/v1/eng/migrate/db/projects/{pid}/route` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | how, reads, reads_from, state, strategy, writes, writes_to | Route |
| GET | `/api/v1/eng/migrate/db/projects/{pid}/runbook` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/markdown | text | Project Runbook |
| POST | `/api/v1/eng/migrate/db/projects/{pid}/sample/writes` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Sample Writes |
| POST | `/api/v1/eng/migrate/db/projects/{pid}/steps/{step}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | error, evidence, evidence_hash, finished_at, id, progress, project_id, started_at, started_by, status, step, tenant_id | Run Step |
| GET | `/api/v1/eng/migrate/db/strategies` | bearer |  | none |  | 200 401 403 429 | 200 application/json | compare, strategies | Strategies |
| GET | `/api/v1/eng/migrate/portfolios` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | array of values | Portfolios |
| POST | `/api/v1/eng/migrate/portfolios` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | apps, created_at, created_by, gate, id, name, plan, settings, status, summary, tenant_id, updated_at | Create Portfolio |
| DELETE | `/api/v1/eng/migrate/portfolios/{pid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | ok | Delete Portfolio |
| GET | `/api/v1/eng/migrate/portfolios/{pid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | apps, created_at, created_by, gate, id, name, plan, settings, status, summary, tenant_id, updated_at | Get Portfolio |
| POST | `/api/v1/eng/migrate/portfolios/{pid}/apps` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | added, ignored, portfolio, updated | Add Apps |
| POST | `/api/v1/eng/migrate/portfolios/{pid}/apps/cmdb` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | added, ignored, portfolio, updated | Add From Cmdb |
| DELETE | `/api/v1/eng/migrate/portfolios/{pid}/apps/{aid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Delete App |
| PATCH | `/api/v1/eng/migrate/portfolios/{pid}/apps/{aid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Update App |
| GET | `/api/v1/eng/migrate/portfolios/{pid}/apps/{aid}/runbook` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Runbook |
| POST | `/api/v1/eng/migrate/portfolios/{pid}/decide` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Decide Portfolio |
| GET | `/api/v1/eng/migrate/portfolios/{pid}/export` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/markdown | file | Export Portfolio |
| POST | `/api/v1/eng/migrate/portfolios/{pid}/score` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | apps, created_at, created_by, gate, id, name, plan, settings, status, summary, tenant_id, updated_at | Score |
| POST | `/api/v1/eng/migrate/portfolios/{pid}/submit` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Submit |
| POST | `/api/v1/eng/migrate/portfolios/{pid}/waves` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Waves |
| GET | `/api/v1/eng/migrate/questionnaire` | bearer |  | none |  | 200 401 403 429 | 200 application/json | sections, version | Questionnaire |
| GET | `/api/v1/eng/migrate/vocabulary` | bearer |  | none |  | 200 401 403 429 | 200 application/json | compare, connectors, cutovers, dispositions, engines, pairs, rules, strategies | Vocabulary |
| GET | `/api/v1/eng/planner/flows` | bearer |  | none | eng_planner (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | agents, count, flows, mean, problems, tenant, version | Flows |
| POST | `/api/v1/eng/planner/propose` | bearer | eng_analyse | handler | eng_planner (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | agents, dry_run, flow, found, judge, metrics, mode, model, model_note, plan, problems, proposal_only, repairs, request, routing, rules_plan, valid, waiting, waves | Propose |
| GET | `/api/v1/eng/planner/status` | bearer | eng_analyse | none | eng_planner (on, client) | 200 400 401 403 404 422 429 | 200 application/json | can_model, judge, max_steps, model, on, on_failure, tenant | Status |
| GET | `/api/v1/eng/preference` | bearer |  | none |  | 200 401 403 429 | 200 application/json | product, source | Get Preference |
| PUT | `/api/v1/eng/preference` | bearer |  | handler |  | 200 400 401 403 422 429 | 200 application/json | product, source | Put Preference |
| GET | `/api/v1/eng/quality/capabilities` | bearer |  | none |  | 200 401 403 429 500 | 200 application/json | can, model, sandbox, templates, tools | Capabilities |
| GET | `/api/v1/eng/quality/gate/{wid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Gate |
| GET | `/api/v1/eng/quality/jobs/{jid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Job |
| GET | `/api/v1/eng/quality/settings` | bearer |  | none |  | 200 401 403 429 | 200 application/json | approval_hours, coverage_min, cpu_s, daily_budget_usd, flaky_reruns, fsize_mb, max_tokens, mem_mb, model_enabled, nofile, nproc, perf_regression_pct, require_network_isolation, tier, timeout_s | Get Settings |
| PUT | `/api/v1/eng/quality/settings` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | approval_hours, coverage_min, cpu_s, daily_budget_usd, flaky_reruns, fsize_mb, max_tokens, mem_mb, model_enabled, nofile, nproc, perf_regression_pct, require_network_isolation, tier, timeout_s | Put Settings |
| DELETE | `/api/v1/eng/quality/targets` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | targets | Remove Target |
| GET | `/api/v1/eng/quality/targets` | bearer |  | none |  | 200 401 403 429 | 200 application/json | targets | Get Targets |
| POST | `/api/v1/eng/quality/targets` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | targets | Add Target |
| GET | `/api/v1/eng/quality/workspaces` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | workspaces | Workspaces |
| GET | `/api/v1/eng/quality/workspaces/{wid}` | bearer | write_settings | none |  | 200 401 403 404 422 429 500 | 200 application/json (not captured) | (not captured) | Workspace |
| POST | `/api/v1/eng/quality/workspaces/{wid}/accessibility` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | at, by_impact, measured, pages, reasons, rules, verdict | Accessibility |
| POST | `/api/v1/eng/quality/workspaces/{wid}/api-tests` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | created_at, created_by, error, finished_at, id, kind, params, result, started_at, status, tenant_id, workspace_id | Api Tests |
| POST | `/api/v1/eng/quality/workspaces/{wid}/bdd` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | created_at, created_by, error, finished_at, id, kind, params, result, started_at, status, tenant_id, workspace_id | Bdd Route |
| POST | `/api/v1/eng/quality/workspaces/{wid}/flaky` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Flaky |
| POST | `/api/v1/eng/quality/workspaces/{wid}/generate` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | created_at, created_by, error, finished_at, id, kind, params, result, started_at, status, tenant_id, workspace_id | Generate |
| GET | `/api/v1/eng/quality/workspaces/{wid}/generated` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | files, generated_at, items, notes | Generated |
| GET | `/api/v1/eng/quality/workspaces/{wid}/generated/file` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Generated File |
| POST | `/api/v1/eng/quality/workspaces/{wid}/impact` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | affected, changed, edges, not_in_workspace, run_all, selected, tests_total, why_all | Impact |
| GET | `/api/v1/eng/quality/workspaces/{wid}/jobs` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | jobs | Ws Jobs |
| POST | `/api/v1/eng/quality/workspaces/{wid}/mutation` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Mutation |
| POST | `/api/v1/eng/quality/workspaces/{wid}/perf` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | created_at, created_by, error, finished_at, id, kind, params, result, started_at, status, tenant_id, workspace_id | Perf Route |
| POST | `/api/v1/eng/quality/workspaces/{wid}/report` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | as_of, id, policy, reasons, sections, tenant, verdict, workspace | Report |
| GET | `/api/v1/eng/quality/workspaces/{wid}/reports` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | reports | Reports |
| POST | `/api/v1/eng/quality/workspaces/{wid}/run` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Run |
| GET | `/api/v1/eng/quality/workspaces/{wid}/sandbox` | bearer |  | none |  | 200 401 403 404 422 429 500 | 200 application/json (not captured) | (not captured) | Sandbox State |
| POST | `/api/v1/eng/quality/workspaces/{wid}/sandbox/decide` | bearer |  | handler |  | 200 401 403 404 409 422 429 500 | 200 application/json (not captured) | (not captured) | Sandbox Decide |
| POST | `/api/v1/eng/quality/workspaces/{wid}/sandbox/request` | bearer |  | handler |  | 200 401 403 404 409 422 429 500 | 200 application/json (not captured) | (not captured) | Sandbox Request |
| POST | `/api/v1/eng/quality/workspaces/{wid}/sandbox/revoke` | bearer | write_settings | handler |  | 200 401 403 404 422 429 500 | 200 application/json (not captured) | (not captured) | Sandbox Revoke |
| POST | `/api/v1/eng/quality/workspaces/{wid}/security` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | created_at, created_by, error, finished_at, id, kind, params, result, started_at, status, tenant_id, workspace_id | Security |
| POST | `/api/v1/eng/quality/workspaces/{wid}/security/accept` | bearer | write_settings | handler |  | 200 401 403 404 409 422 429 | 200 application/json | accepted | Accept |
| GET | `/api/v1/eng/quality/workspaces/{wid}/tdd` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | sessions | Tdd List |
| POST | `/api/v1/eng/quality/workspaces/{wid}/tdd` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | created_at, created_by, id, overlay, patch, requirement, requirement_ref, source, status, steps, target, tenant_id, test, title, updated_at, workspace_id | Tdd Create |
| GET | `/api/v1/eng/quality/workspaces/{wid}/tdd/{sid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Tdd Get |
| POST | `/api/v1/eng/quality/workspaces/{wid}/tdd/{sid}/{step}` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Tdd Step |
| POST | `/api/v1/eng/quality/workspaces/{wid}/verify` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Verify |
| GET | `/api/v1/eng/repos` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | items | List Links |
| POST | `/api/v1/eng/repos/connect` | bearer |  | handler | eng_legacy_vcs (on, client); eng_repo_connectors (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Connect |
| GET | `/api/v1/eng/repos/status` | bearer | eng_analyse | none | eng_legacy_vcs (on, client); eng_repo_connectors (on, client) | 200 400 401 403 404 422 429 | 200 application/json | can_connect, clone, legacy_on, on, poll_every_s, providers, tenant | Status |
| DELETE | `/api/v1/eng/repos/{wid}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Disconnect |
| POST | `/api/v1/eng/repos/{wid}/check` | bearer |  | handler | eng_legacy_vcs (on, client); eng_repo_connectors (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Check |
| GET | `/api/v1/eng/reverse/analyses` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | items | List Analyses |
| POST | `/api/v1/eng/reverse/analyses` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Start Analysis |
| GET | `/api/v1/eng/reverse/analyses/{job_id}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | cached, created_at, created_by, error, finished_at, id, options, progress, stage, started_at, status, summary, tenant_id, workspace_id | Get Analysis |
| POST | `/api/v1/eng/reverse/analyses/{job_id}/cancel` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | cancelled | Cancel Analysis |
| GET | `/api/v1/eng/reverse/settings` | bearer |  | none |  | 200 401 403 429 | 200 application/json | daily_budget_usd, max_tokens, model_enabled, tier, time_limit_s | Get Settings |
| PUT | `/api/v1/eng/reverse/settings` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | daily_budget_usd, max_tokens, model_enabled, tier, time_limit_s | Put Settings |
| GET | `/api/v1/eng/reverse/status` | bearer |  | none |  | 200 401 403 429 | 200 application/json | can_analyse, engine, narrative, parsers, readers, scanners, time_limit_s | Status |
| GET | `/api/v1/eng/reverse/workspaces/{ws_id}/bundle` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Bundle |
| GET | `/api/v1/eng/reverse/workspaces/{ws_id}/diagrams/{did}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Diagram |
| GET | `/api/v1/eng/reverse/workspaces/{ws_id}/docs/{path:path}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Doc |
| GET | `/api/v1/eng/reverse/workspaces/{ws_id}/result/{section}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Result |
| GET | `/api/v1/eng/reverse/workspaces/{ws_id}/sevenr.json` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Sevenr File |
| GET | `/api/v1/eng/scaffold/languages` | bearer |  | none |  | 200 401 403 429 | 200 application/json | columns, rows, summary | Languages |
| GET | `/api/v1/eng/scaffold/projects` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | can_create, items | List Projects |
| POST | `/api/v1/eng/scaffold/projects` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | files, stack, workspace | Create Project |
| GET | `/api/v1/eng/scaffold/projects/{wid}/zip` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/zip | file | Project Zip |
| GET | `/api/v1/eng/scaffold/stacks` | bearer |  | none |  | 200 401 403 429 | 200 application/json | counts, includes, items | List Stacks |
| GET | `/api/v1/eng/scaffold/stacks/{stack_id}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | files, problems, readme, stack, values | Preview |
| GET | `/api/v1/eng/workspaces` | bearer |  | none | eng_repo_connectors (on, client) | 200 400 401 403 404 422 429 | 200 application/json | can_upload, git_enabled, items, max_mb | List Workspaces |
| POST | `/api/v1/eng/workspaces` | bearer |  | handler |  | 200 400 401 403 404 413 422 429 | 200 application/json | bytes, created_at, created_by, files, id, name, notes, outputs, owner, sealed, source, tenant_id, used_at | Upload |
| POST | `/api/v1/eng/workspaces/git` | bearer |  | handler | eng_repo_connectors (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Clone |
| DELETE | `/api/v1/eng/workspaces/{wid}` | bearer | write_settings | none |  | 200 401 403 404 422 429 | 200 application/json | id, ok | Delete Workspace |
| GET | `/api/v1/eng/workspaces/{wid}` | bearer | eng_analyse; write_settings | none |  | 200 401 403 404 422 429 | 200 application/json | bytes, can_delete, created_at, created_by, files, id, name, notes, outputs, owner, sealed, source, tenant_id, tree, used_at | Get Workspace |
| GET | `/api/v1/eng/workspaces/{wid}/file` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | binary, language, path, size, text, truncated | Get File |

## entitygraph

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/entity-graph` | bearer | decide | none | entity_graph (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | can, communities, legend, stats, tenant | Page |
| GET | `/api/v1/clients/{tid}/entity-graph/graph` | bearer |  | none | entity_graph (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | communities, edges, legend, nodes, stats, truncated | Graph |
| GET | `/api/v1/clients/{tid}/entity-graph/neighbourhood` | bearer |  | none | entity_graph (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Neighbourhood |
| POST | `/api/v1/clients/{tid}/entity-graph/rebuild` | bearer |  | handler | entity_graph (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | communities, edges, high, method, nodes, raised, sample | Rebuild |
| GET | `/api/v1/clients/{tid}/entity-graph/signal` | bearer |  | none | entity_graph (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Signal |

## essence

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/essence` | bearer |  | none |  | 200 401 403 429 | 200 application/json | build, clients, console, contributions, coverage_pct, imported, job, k_distribution, patterns, proposals, settings, status, streams, towers | Get Overview |
| GET | `/api/v1/essence/consent` | bearer |  | none |  | 200 401 403 429 | 200 application/json | contoso-retail, demo-labs, fabrikam-health, northwind-bank | Every client's consent to sharing its tickets across clients (off until recorded; consent.py). |
| GET | `/api/v1/essence/consent/{tid}` | bearer | manage_tenants | none |  | 200 401 403 404 422 429 | 200 application/json | at, by, can_edit, contract_ref, contributions, count, on, reason, tenant, what | One client's Shared learning screen: its consent, what is shared and how it is scrubbed, and the items it has contributed (consent.view). Platform admins (demo presenters read); `can_edit` says who... |
| PUT | `/api/v1/essence/consent/{tid}` | bearer | manage_tenants | handler |  | 200 401 403 404 409 422 429 | 200 application/json | at, by, contract_ref, on, reason, removed | {"on", "contract_ref", "reason"}: record the client's contract consent (a reference is required) or withdraw it (what the client contributed is removed). The provider's admin, not a demo presenter.... |
| DELETE | `/api/v1/essence/consent/{tid}/contributions/{cid}` | bearer | manage_tenants | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | {"reason"}: remove one item the client contributed; later rebuilds refuse the same wording from this client. The provider's admin, not a demo presenter. Audited with counts only. |
| GET | `/api/v1/essence/coverage` | bearer |  | none |  | 200 401 403 429 | 200 application/json | empty, other, top_gaps, towers | The coverage map (coverage.py): shares and bands only, with each top gap's proposal. |
| GET | `/api/v1/essence/gaps` | bearer |  | none |  | 200 400 401 403 422 429 | 200 application/json | gaps, total | Get Gaps |
| GET | `/api/v1/essence/gaps/export.yaml` | bearer |  | none |  | 200 401 403 429 | 200 application/yaml | file | Export |
| PATCH | `/api/v1/essence/gaps/{gid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Decide |
| GET | `/api/v1/essence/jobs/{jid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Get Job |
| GET | `/api/v1/essence/patterns` | bearer |  | none |  | 200 400 401 403 422 429 | 200 application/json | page, pages, patterns, total | Get Patterns |
| DELETE | `/api/v1/essence/patterns/{pid}` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | {"reason"}: remove a pattern (a wrong reading): its items go now and never come back in a rebuild. Audited. |
| POST | `/api/v1/essence/rebuild` | bearer |  | handler |  | 200 400 401 403 409 422 429 | 200 application/json | job, poll | Post Rebuild |
| GET | `/api/v1/essence/review/export.json` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | catalogue, console, counts, exported_at, format, note, records, release, scope, version | The anonymised review (gaps, enrichments, decisions) as a file for the other console: every client's patterns, or with ?client= one client's only. No ticket text, phrasings, notes, client names or... |
| POST | `/api/v1/essence/review/import` | bearer |  | handler |  | 200 400 401 403 422 429 | 200 application/json | added, applied, catalogue_there, conflict, conflicts, coverage, duplicate, own, records, refused, same, scope, source | Merge the other console's review file by pattern fingerprint: new patterns added (marked with their console), decisions applied only where this console has none, disagreements kept as conflicts. |
| GET | `/api/v1/essence/review/imported` | bearer |  | none |  | 200 401 403 429 | 200 application/json | added, conflicts, consoles, items | Review Imported |
| PATCH | `/api/v1/essence/review/imported/{fp}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | This console's decision on a pattern only the other console has. |
| GET | `/api/v1/essence/search` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | query, results, summary | Get Search |

## evals

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/evals` | bearer | read | none |  | 200 401 403 429 | 200 application/json | can_edit, can_run, decision_model, held, latest, running, settings, suites, switches | Overview |
| GET | `/api/v1/evals/datasets` | bearer | read | none |  | 200 401 403 429 | 200 application/json | can_promote, changelog, datasets, saturation, version | Get Datasets |
| GET | `/api/v1/evals/feedback` | bearer | read | none |  | 200 400 401 403 422 429 | 200 application/json | can_review, counts, items | Get Feedback |
| POST | `/api/v1/evals/feedback` | bearer | read | handler |  | 200 400 401 403 404 422 429 | 200 application/json | id, message, status | Post Feedback |
| POST | `/api/v1/evals/feedback/{fid}/review` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | case, case_id, id, status | Review Feedback |
| GET | `/api/v1/evals/held` | bearer | read | none |  | 200 400 401 403 422 429 | 200 application/json | can_decide, items | Get Held |
| POST | `/api/v1/evals/held/{hid}/{action}` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | id, status | Decide Held |
| POST | `/api/v1/evals/judge/calibrate` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | agreement, confusion, id, inter_annotator, judge, judged, kappa, may_gate, mode, n, tier, why | Judge Calibrate |
| GET | `/api/v1/evals/judge/items` | bearer | read | none |  | 200 401 403 429 | 200 application/json | calibrations, can_calibrate, can_label, gating, items, judge, judge_gates, judge_tier, kappa_min, labelled, min_labels, people | Judge Items |
| PUT | `/api/v1/evals/judge/items/{item_id}` | bearer | read | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | id, label | Judge Label |
| GET | `/api/v1/evals/labellers` | bearer | read | none |  | 200 401 403 429 | 200 application/json | agreement, invite, labellers, me, roles, seed_total | Assignments, each labeller's progress on the 39 seed outputs, Fleiss' and pairwise Cohen's kappa. |
| DELETE | `/api/v1/evals/labellers/{email}` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | agreement, invite, labellers, me, roles, seed_total | Remove Labeller |
| PUT | `/api/v1/evals/labellers/{email}` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | agreement, invite, labellers, me, roles, seed_total | Assign Labeller |
| GET | `/api/v1/evals/online` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | alerts, counts, days, feature, groups, settings | Get Online |
| GET | `/api/v1/evals/runs` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | items | List Runs |
| POST | `/api/v1/evals/runs` | bearer | platform | handler |  | 200 400 401 403 409 422 429 | 200 application/json | candidate_run_id, cases, run_id, trials | Run Now |
| GET | `/api/v1/evals/runs/{rid}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | accuracy, baseline_id, by, by_agent, by_check, by_stage, by_tier, by_variant, case_pass, config, cost, digest, done_cases, failing, finished_at, gate, id, label, latency_p95_ms, metrics, mode, n_cases | Get Run |
| GET | `/api/v1/evals/runs/{rid}/cases` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | items, total | Run Cases |
| GET | `/api/v1/evals/runs/{rid}/cases/{case_id}/transcripts` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | items | Get Transcripts |
| GET | `/api/v1/evals/settings` | bearer | read | none |  | 200 401 403 429 | 200 application/json | can_edit, decision_model, settings, switches | Get Settings |
| PUT | `/api/v1/evals/settings` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | can_edit, decision_model, settings, switches | Put Settings |
| GET | `/api/v1/evals/suites/{suite}/export` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/yaml | file | Export |
| POST | `/api/v1/evals/suites/{suite}/promote` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | case_ids, promoted, suite | Promote |
| GET | `/api/v1/evals/trends` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | items | Get Trends |

## events

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/events` | bearer | read | none |  | 200 400 401 403 422 429 | 200 application/json | items, page, pages, total | Events |
| GET | `/api/v1/events/categories` | bearer |  | none |  | 200 401 403 429 | 200 application/json | categories, dropped, hub_events, published, queued, recent, settings | Categories |
| POST | `/api/v1/events/chaos` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 500 | 200 application/json | by, counts, elapsed_s, error, faults, finished_at, id, kind, notes, params, phase, rate, sent, started_at, status, story, total | Chaos Start |
| POST | `/api/v1/events/clear` | bearer | platform | handler |  | 200 400 401 403 409 422 429 | 200 application/json | events, incidents, windows | Clear |
| GET | `/api/v1/events/coverage` | bearer | read | none |  | 200 401 403 429 | 200 application/json | agents, connectors, definitions, tasks | Coverage |
| GET | `/api/v1/events/estates` | bearer | labs; read | none |  | 200 401 403 429 | 200 application/json | labs, synthetic | Estates |
| GET | `/api/v1/events/incidents` | bearer | read | none |  | 200 400 401 403 422 429 | 200 application/json | items, page, pages, total | Incidents |
| GET | `/api/v1/events/incidents/{iid}` | bearer | labs; read | none |  | 200 401 403 404 422 429 | 200 application/json | agent, blast_radius, by_disposition, by_source, cis, coverage, created_at, dup_count, event_count, events, events_total, fault_id, fingerprints, first_seen, flapping, id, keys, lab_id, last_seen, merg | Incident |
| POST | `/api/v1/events/incidents/{iid}/{action}` | bearer | decide; labs | handler |  | 200 401 403 404 409 422 429 | 200 application/json | incident, ticket | Incident Action |
| POST | `/api/v1/events/ingest` | self-authenticating |  | none |  | 200 400 401 413 422 429 | 200 application/json (not captured) | (not captured) | Ingest Normalized |
| POST | `/api/v1/events/ingest/{source}` | self-authenticating |  | none |  | 200 400 401 404 413 422 429 | 200 application/json | accepted, clears, correlated, duplicates, incidents_opened, incidents_updated, source, suppressed | Ingest Vendor |
| GET | `/api/v1/events/item/{eid}/payload` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | kept, note, payload | The payload as the tool sent it (webhooks and uploads keep it), or re-rendered from the normalized event. |
| GET | `/api/v1/events/outbound` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | enabled, hub_dispositions, max_retries, outbox, outbox_max_attempts, sinks | Outbound Settings |
| PUT | `/api/v1/events/outbound` | bearer | platform | handler |  | 200 401 403 409 422 429 | 200 application/json | enabled, hub_dispositions, max_retries, outbox, outbox_max_attempts, sinks | Put Outbound |
| GET | `/api/v1/events/outbound/outbox` | bearer | platform | none |  | 200 401 403 422 429 | 200 application/json | counts, dead, on | Outbox Status |
| POST | `/api/v1/events/outbound/outbox/{row_id}/discard` | bearer | platform | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Outbox Discard |
| POST | `/api/v1/events/outbound/outbox/{row_id}/requeue` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Outbox Requeue |
| POST | `/api/v1/events/outbound/{sink}/test` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | event, ok, result | Test Sink |
| POST | `/api/v1/events/realstorm` | bearer | labs; platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, alarms, by, cleanup, counts, elapsed_s, error, finished_at, id, incident, itsm, kind, lab, notes, params, phase, root, sent, simulated, started_at, status, total | A real storm on a built lab (realstorm.py): real faults on several resources, the cloud's alarms, one incident, ServiceNow when the client allows it. Platform admins with the labs permission, as ch... |
| POST | `/api/v1/events/realstorm/cleanup` | bearer | labs; platform | handler |  | 200 400 401 403 404 409 422 429 500 | 200 application/json | done, lab_id, steps | Put back everything a real storm on the lab may have left (its clean-up record): every reset tried. |
| GET | `/api/v1/events/rules` | bearer | read | none |  | 200 401 403 429 | 200 application/json | array of values | Rules |
| POST | `/api/v1/events/rules` | bearer | write_settings | handler |  | 200 400 401 403 404 409 422 429 500 | 200 application/json | check, created_at, created_by, enabled, expires_at, hits, id, name, note, resource, severity, source | Add Rule |
| DELETE | `/api/v1/events/rules/{rid}` | bearer | write_settings | none |  | 200 401 403 404 422 429 | 200 application/json | ok | Remove Rule |
| PATCH | `/api/v1/events/rules/{rid}` | bearer | write_settings | handler |  | 200 400 401 403 404 409 422 429 500 | 200 application/json | check, created_at, created_by, enabled, expires_at, hits, id, name, note, resource, severity, source | Edit Rule |
| GET | `/api/v1/events/settings` | bearer | read | none |  | 200 401 403 429 | 200 application/json | auto_ticket, change_suppress, flap_changes, flap_window_s, floor, grace_s, keep_raw, window_s | Settings |
| PUT | `/api/v1/events/settings` | bearer | write_settings | handler |  | 200 400 401 403 422 429 | 200 application/json | auto_ticket, change_suppress, flap_changes, flap_window_s, floor, grace_s, keep_raw, window_s | Save Settings |
| GET | `/api/v1/events/sources` | bearer | read | none |  | 200 401 403 429 | 200 application/json | also, public_url, sources | Sources |
| DELETE | `/api/v1/events/sources/{source}/token` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | ok | Revoke Token |
| POST | `/api/v1/events/sources/{source}/token` | bearer | platform | handler |  | 200 401 403 404 422 429 | 200 application/json | note, path, source, token | Make Token |
| GET | `/api/v1/events/stats` | bearer | read | none |  | 200 400 401 403 422 429 | 200 application/json | dispositions, first, funnel, incidents, last, noise_removed_pct, per_source, since, storm, suppression | Stats |
| GET | `/api/v1/events/storm` | bearer | read | none |  | 200 401 403 429 | 200 application/json | (empty object) | Storm Status |
| POST | `/api/v1/events/storm` | bearer | labs; platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | by, counts, elapsed_s, error, faults, finished_at, id, kind, notes, params, phase, rate, sent, started_at, status, story, total | Storm Start |
| POST | `/api/v1/events/storm/stop` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | id, ok, running | Storm Stop |
| POST | `/api/v1/events/upload` | bearer | platform | handler |  | 200 400 401 403 409 413 422 429 | 200 application/json | by, counts, elapsed_s, error, faults, finished_at, id, kind, notes, params, phase, rate, sent, started_at, status, story, total | Upload |
| GET | `/api/v1/events/windows` | bearer | read | none |  | 200 401 403 429 | 200 application/json | cmdb, hub, note | Windows |

## evolve

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/evolve` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, gaps, internal, live, name, notes, on, tagline | Get Client Card |
| GET | `/api/v1/clients/{tid}/now-handled` | bearer | read; write_settings | none |  | 200 401 403 404 422 429 | 200 application/json | can, notes | Get Now Handled |
| POST | `/api/v1/clients/{tid}/now-handled/{nid}/dismiss` | bearer | write_settings | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Post Dismiss |
| GET | `/api/v1/evolve` | bearer |  | none |  | 200 401 403 429 | 200 application/json | beads_prefix, by_channel, by_source, can, kinds, last_scan, loop, name, refused, score, settings, shared, sources, statuses, tagline, towers, what | Get Overview |
| GET | `/api/v1/evolve/backlog.csv` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/csv | file | Get Backlog Csv |
| GET | `/api/v1/evolve/backlog.jsonl` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/x-ndjson | empty | Get Backlog Jsonl |
| GET | `/api/v1/evolve/backlog.sh` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/x-shellscript | file | Get Backlog Sh |
| GET | `/api/v1/evolve/candidates` | bearer |  | none |  | 200 400 401 403 422 429 | 200 application/json | candidates | Get Candidates |
| GET | `/api/v1/evolve/candidates/{cid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | bead, category, channels, checks, counts, decision, draft, draft_check, history, id, merged_into, near, notes_sent, priority, problem, proposed_pattern, reason, release, scope, score, score_parts, sim | Get Candidate |
| GET | `/api/v1/evolve/candidates/{cid}/backlog` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | bd_command, bead, github_body | Get Backlog Item |
| POST | `/api/v1/evolve/candidates/{cid}/draft` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | bead, category, channels, checks, counts, decision, draft, draft_check, history, id, merged_into, near, notes_sent, priority, problem, proposed_pattern, reason, release, scope, score, score_parts, sim | Post Draft |
| GET | `/api/v1/evolve/candidates/{cid}/draft.patch` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/x-diff | file | Get Draft Patch |
| GET | `/api/v1/evolve/candidates/{cid}/draft.yaml` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/x-yaml | file | Get Draft Yaml |
| POST | `/api/v1/evolve/candidates/{cid}/live` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Live |
| POST | `/api/v1/evolve/candidates/{cid}/release` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | bead, category, channels, checks, counts, decision, draft, draft_check, history, id, merged_into, near, notes_sent, priority, problem, proposed_pattern, reason, release, scope, score, score_parts, sim | Post Release |
| POST | `/api/v1/evolve/candidates/{cid}/simulate` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | bead, category, channels, checks, counts, decision, draft, draft_check, history, id, merged_into, near, notes_sent, priority, problem, proposed_pattern, reason, release, scope, score, score_parts, sim | Post Simulate |
| POST | `/api/v1/evolve/candidates/{cid}/triage` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | bead, category, channels, checks, counts, decision, draft, draft_check, history, id, merged_into, near, notes_sent, priority, problem, proposed_pattern, reason, release, scope, score, score_parts, sim | Post Triage |
| POST | `/api/v1/evolve/scan` | bearer |  | none |  | 200 401 403 409 429 | 200 application/json | at, candidates, events, itsm, on, runs, servicedesk | Post Scan |
| PUT | `/api/v1/evolve/settings` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | beads_prefix, by_channel, by_source, can, kinds, last_scan, loop, name, refused, score, settings, shared, sources, statuses, tagline, towers, what | Put Settings |

## execdemo

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/execdemo/clients/{tid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | estate_ready, executives, persona | Get Client |
| POST | `/api/v1/execdemo/clients/{tid}/invite` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | already, console_url, created, email, estate, first_signin, invitation_text, next, ok, persona, reactivated, signin, signin_state | Post Invite |
| POST | `/api/v1/execdemo/progress` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Post Progress |
| POST | `/api/v1/execdemo/run` | bearer |  | none |  | 200 401 403 409 429 | 200 application/json (not captured) | (not captured) | Post Run |
| GET | `/api/v1/execdemo/run/{run_id}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Get Run |
| GET | `/api/v1/execdemo/tour` | bearer |  | none |  | 200 401 403 429 | 200 application/json | features, note, progress, tenant, title, welcome | Get Tour |

## expansion

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/catalog/expansion-runs` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | definition, items, layers, levels, not_in_twin, total, totals, twin | Every expansion task as a run (controlplane/expansion/runs.py): totals and per layer always; the task rows filtered by layer, level (catalogued, simulated, wired, live) or a task id. |
| GET | `/api/v1/catalog/layers` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | core, horizontal, layers, lens, levels, privileges, problems, reach, statuses, streams, summary, tiers, valid | Layers |
| GET | `/api/v1/catalog/layers/{layer_id}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Layer |
| GET | `/api/v1/coverage/exclusions` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | categories, counts, horizontal, items, lens, not_yet, statuses | Exclusions |

## fastapi

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/docs` | public |  | none |  | 200 429 | 200 text/html | text | Swagger ui html |
| GET | `/api/openapi.json` | public |  | none |  | 200 429 | 200 application/json | components, info, openapi, paths | Openapi |
| GET | `/docs/oauth2-redirect` | public (console page or static file) |  | none |  | 200 | 200 text/html | text | Swagger ui redirect |

## feedback

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| POST | `/api/v1/feedback` | bearer |  | none |  | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Post Submit |
| POST | `/api/v1/feedback/check` | bearer |  | handler |  | 200 401 403 422 429 | 200 application/json | categories, warning | Post Check |
| GET | `/api/v1/feedback/items/{ref}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Get Item |
| GET | `/api/v1/feedback/items/{ref}/attachments/{aid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Get Attachment |
| GET | `/api/v1/feedback/items/{ref}/attachments/{aid}/email` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Get Email |
| POST | `/api/v1/feedback/items/{ref}/comments` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Post Comment |
| POST | `/api/v1/feedback/items/{ref}/seen` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Post Seen |
| GET | `/api/v1/feedback/mine` | bearer |  | none |  | 200 401 403 429 | 200 application/json | items, news | Get Mine |
| PUT | `/api/v1/feedback/settings` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | settings | Put Settings |
| GET | `/api/v1/feedback/status` | bearer |  | none |  | 200 401 403 429 | 200 application/json | accept, can_triage, kinds, limits, mine, news, on, priorities, privacy, statuses, warning | Get Status |
| GET | `/api/v1/feedback/triage` | bearer |  | none |  | 200 400 401 403 404 429 | 200 application/json | beads_prefix, clients, counts, items, settings, total | Get Triage |
| GET | `/api/v1/feedback/triage/backlog.jsonl` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/x-ndjson | empty | Get Backlog Jsonl |
| GET | `/api/v1/feedback/triage/backlog.sh` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 text/x-shellscript | file | Get Backlog Sh |
| GET | `/api/v1/feedback/triage/export.csv` | bearer |  | none |  | 200 400 401 403 404 429 | 200 text/csv | file | Get Triage Csv |
| POST | `/api/v1/feedback/triage/{ref}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Post Triage |
| GET | `/api/v1/feedback/triage/{ref}/backlog` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Get Backlog Item |

## finops_cloud

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/cloud-finops` | bearer | labs; platform; read; write_settings | none |  | 200 400 401 403 422 429 | 200 application/json | can, design, message, plays, provider, status | Page |
| GET | `/api/v1/cloud-finops/actions` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | array of values | Actions |
| POST | `/api/v1/cloud-finops/actions` | bearer | platform; write_settings | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Propose |
| POST | `/api/v1/cloud-finops/actions/reset` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | actions, reset | Reset |
| GET | `/api/v1/cloud-finops/estate.csv` | bearer | read | none |  | 200 401 403 429 | 200 text/csv | file | Estate Csv |
| GET | `/api/v1/cloud-finops/live` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | accounts, message, permission, state | Live |
| POST | `/api/v1/cloud-finops/live/read` | bearer | labs | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Live Read |
| GET | `/api/v1/cloud-finops/plays` | bearer | read | none |  | 200 401 403 429 | 200 application/json | automation, beyond_aws, categories, framework, plays, sources | Plays |
| GET | `/api/v1/cloud-finops/recommendations/{rid}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | accounts, approver, automation, category, category_name, commitment_interaction, confidence, counted, effort, enabler, evidence, guardrail, id, items, items_total, name, owner, phase, play, play_detai | Recommendation |

## gateway

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| POST | `/api/messages` | bearer |  | none | teams_bot (off: 409 until turned on, client) | 200 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Bot Framework Messages |
| GET | `/api/v1/clients/{tid}/gateway` | bearer | decide; write_settings | none |  | 200 401 403 404 422 429 | 200 application/json | can, enabled, mode, products, secrets, settings, slack_commands | Overview |
| GET | `/api/v1/clients/{tid}/gateway/alerts` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | array of values | Alerts |
| POST | `/api/v1/clients/{tid}/gateway/alerts` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | closed_at, count, fingerprint, first_seen, id, last_seen, name, product, resource, samples, severity, source, state, suppressed, ticket, ticket_url, triage | Add Alert |
| POST | `/api/v1/clients/{tid}/gateway/alerts/{aid}/close` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | closed_at, count, fingerprint, first_seen, id, last_seen, name, product, resource, samples, severity, source, state, suppressed, ticket, ticket_url, triage | Close Alert |
| GET | `/api/v1/clients/{tid}/gateway/alerts/{aid}/triage` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Alert Triage |
| GET | `/api/v1/clients/{tid}/gateway/catalogue` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | array of aliases, approval, category, connectors, executor, guards, id, manual_minutes, name, params, reads_only, risk, rollback, secrets, steps, summary, window | Catalogue |
| POST | `/api/v1/clients/{tid}/gateway/chat` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | kind, text | The chat assistant from the console: the same answer Slack would get (requests are in the caller's name). |
| GET | `/api/v1/clients/{tid}/gateway/insights` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | alert_occurrences, alerts_open, by_channel, by_command, by_product, days, done, hours_saved, median_minutes, no_person_share, refused, requests, running, tickets_avoided, waiting | Insights |
| POST | `/api/v1/clients/{tid}/gateway/preview` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | checks, command, command_name, decision, env, needs, params, prod, product, risk, role, understood | Preview |
| GET | `/api/v1/clients/{tid}/gateway/report` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/html | text | Report |
| GET | `/api/v1/clients/{tid}/gateway/requests` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | array of values | Requests |
| POST | `/api/v1/clients/{tid}/gateway/requests` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Submit |
| GET | `/api/v1/clients/{tid}/gateway/requests/{rid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Request One |
| POST | `/api/v1/clients/{tid}/gateway/requests/{rid}/approve` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Approve |
| POST | `/api/v1/clients/{tid}/gateway/requests/{rid}/cancel` | bearer | decide | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Cancel |
| POST | `/api/v1/clients/{tid}/gateway/requests/{rid}/decline` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Decline |
| GET | `/api/v1/clients/{tid}/gateway/runbooks` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | array of values | Runbooks |
| POST | `/api/v1/clients/{tid}/gateway/runbooks/git` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 500 | 200 application/json (not captured) | (not captured) | Runbooks Git |
| POST | `/api/v1/clients/{tid}/gateway/runbooks/upload` | bearer |  | none |  | 200 400 401 403 404 409 411 413 422 429 | 200 application/json (not captured) | (not captured) | Runbooks Upload |
| DELETE | `/api/v1/clients/{tid}/gateway/runbooks/{rbid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Runbook Delete |
| GET | `/api/v1/clients/{tid}/gateway/runbooks/{rbid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Runbook One |
| POST | `/api/v1/clients/{tid}/gateway/runbooks/{rbid}/test` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Runbook Test |
| GET | `/api/v1/clients/{tid}/gateway/schedules` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | array of values | Schedules |
| POST | `/api/v1/clients/{tid}/gateway/schedules` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Add Schedule |
| PUT | `/api/v1/clients/{tid}/gateway/schedules/{sid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Put Schedule |
| POST | `/api/v1/clients/{tid}/gateway/schedules/{sid}/run` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Run Schedule |
| PUT | `/api/v1/clients/{tid}/gateway/settings` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | channels, env_words, mode, oncall, people, policy, products, runbooks | Put Settings |
| POST | `/api/v1/gateway/alerts/{tid}` | self-authenticating |  | handler |  | 200 400 401 404 409 422 429 | 200 application/json (not captured) | (not captured) | Alert In |
| POST | `/api/v1/gateway/form/{tid}` | self-authenticating |  | handler |  | 200 400 401 404 409 422 429 | 200 application/json (not captured) | (not captured) | {request_type, fields: {...}, reporter, issue_key}: a request form mapped to a command by its request type. |
| POST | `/api/v1/gateway/slack/{tid}/command` | self-authenticating |  | handler |  | 200 401 404 422 429 | 200 application/json (not captured) | (not captured) | Slack Command |
| POST | `/api/v1/gateway/slack/{tid}/events` | self-authenticating |  | handler |  | 200 400 401 404 422 429 | 200 application/json (not captured) | (not captured) | Slack Events |
| POST | `/api/v1/gateway/teams/{tid}/messages` | bearer |  | none | teams_bot (off: 409 until turned on, client) | 200 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Teams Messages |

## guidewire

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/guidewire` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | connection, faults, health, incidents, runs, security, signals | Overview |
| GET | `/api/v1/guidewire/business` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | nonprod, nonprod_why, on, processes, readiness, runs | Business Status |
| POST | `/api/v1/guidewire/business/nonprod` | bearer |  | handler |  | 200 401 403 422 429 | 200 application/json | nonprod, nonprod_why, on, processes, readiness, runs | A platform admin who is not a demo presenter confirms the connected tenant is not production (audited, with its hosts); the confirmation belongs to this connection and lapses when Integrations poin... |
| POST | `/api/v1/guidewire/business/runs` | bearer |  | handler |  | 200 400 401 403 409 422 429 | 200 application/json | approved_by, at, by, created, ended, error, id, lines, name, params, process, run_approval, status, steps, task | {"process", "params"}: plan a business-process run and ask a person to approve it once (Approvals). Nothing is written before that approval. |
| GET | `/api/v1/guidewire/business/runs/{rid}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json | approved_by, at, by, created, ended, error, id, lines, name, params, process, run_approval, status, steps, task | Business Run |
| POST | `/api/v1/guidewire/business/runs/{rid}/stop` | bearer | platform | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | approved_by, at, by, created, ended, error, id, lines, name, params, process, run_approval, status, steps, task | Business Stop |
| PUT | `/api/v1/guidewire/business/settings` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | nonprod, nonprod_why, on, processes, readiness, runs | Business Settings |
| POST | `/api/v1/guidewire/demo-lab` | bearer | platform | none |  | 200 202 401 403 409 422 429 | 200 application/json | job, lab, note, status | Build (or resume) Demo Guidewire for the booth: the lab runner's rules apply (who, the kill switch). |
| POST | `/api/v1/guidewire/discover` | bearer | platform | none |  | 200 401 403 409 429 | 200 application/json | added, centers, cis, map, mode, processes_added, relationships, relationships_added, retired, unavailable, updated | Discover |
| GET | `/api/v1/guidewire/discovery` | bearer | labs | none |  | 200 401 403 404 429 | 200 application/json | apps, at, flavour, groups, mode, not_by_api, offerings, read_only, unavailable | What the last discovery found (read-only): applications and API versions, batch processes, work queues, message queues and integration points, business queues, access, what is not reachable by API,... |
| GET | `/api/v1/guidewire/faults` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | connection, faults | Faults |
| POST | `/api/v1/guidewire/faults/{fid}/{action}` | bearer | platform | none |  | 200 401 403 404 409 422 429 | 200 application/json | job, lab, via | Fault Action |
| GET | `/api/v1/guidewire/guide` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | figures, markdown, missing, sections, video | The sandbox guide (docs/GUIDEWIRE_SANDBOX_GUIDE.md) with its diagrams, and where the video is (guide.py). |
| GET | `/api/v1/guidewire/guided` | bearer | labs; platform | none |  | 200 401 403 429 | 200 application/json | can_allow, can_reset, can_run, connected, demo_ops, kill, note, runs, scenarios | The business view's "Watch an agent fix it": every scenario with its source badge and readiness, the runs. |
| POST | `/api/v1/guidewire/guided` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | after, approval, before, business, decision, earlier, finished_at, grant, id, kind, mode, name, note, scenario, signal, sources, started_at, started_by, status, step, steps, task, trail, verified, wai | Start a guided run {"scenario": id}, one step per click; every write waits for a person's approval. |
| POST | `/api/v1/guidewire/guided/allow-demo` | bearer | platform | none |  | 200 400 401 403 404 409 429 | 200 application/json (not captured) | (not captured) | Allow for this demo: exactly the insider scenario's two operations on the sandbox lab's allow-list (audited). |
| POST | `/api/v1/guidewire/guided/release-earlier` | bearer | platform | none |  | 200 400 401 403 404 409 429 | 200 application/json | readiness, released | Set this alert aside for the demo: release only the earlier alert's pin (no approval waiting). The tenant and the baseline are unchanged; the alert stays visible. |
| POST | `/api/v1/guidewire/guided/reset` | bearer | labs | none |  | 200 400 401 403 404 409 429 | 200 application/json | at, by, cleared, problems, ready, test_user, title | Reset for the next demo (one click, confirmed on the page): only the sandbox lab's own items and the test user. |
| GET | `/api/v1/guidewire/guided/{rid}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json | after, approval, before, business, decision, earlier, finished_at, grant, id, kind, mode, name, note, scenario, signal, sources, started_at, started_by, status, step, steps, task, trail, verified, wai | Guided Run |
| GET | `/api/v1/guidewire/guided/{rid}/proof` | bearer | labs | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Read it from Guidewire now: the affected record, read only (the tenant, or the run's simulated estate). |
| POST | `/api/v1/guidewire/guided/{rid}/{action}` | bearer | platform | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | advance (the next step) or stop. |
| GET | `/api/v1/guidewire/jobs/{jid}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Job |
| POST | `/api/v1/guidewire/monitor` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | at, mode, read, sent, signals, unavailable | Monitor Now |
| GET | `/api/v1/guidewire/operations` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | connector, operations | Operations |
| GET | `/api/v1/guidewire/preflight` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | last, running | Preflight Last |
| POST | `/api/v1/guidewire/preflight` | bearer | labs | none |  | 200 202 401 403 422 429 | 200 application/json | at, by, how, job, lines, paths, ready, seconds, summary, text, within_h | The Event pre-flight: read only, so anyone who may see labs runs it (demo presenters included). |
| POST | `/api/v1/guidewire/reset` | bearer | platform | none |  | 200 401 403 409 429 | 200 application/json | job, reset | Reset All |
| GET | `/api/v1/guidewire/sandbox` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | actions, actions_log, bindings, budget, business_s, capabilities, centers, connections, features, flavour, kill, lab, labs, last_pass, learned_at, mode, operations, pins, poll_s, proposals, rate_per_m | Sandbox Checklist |
| POST | `/api/v1/guidewire/sandbox/admins` | bearer | platform | none |  | 200 400 401 403 409 429 | 200 application/json (not captured) | (not captured) | Sandbox Admins |
| PUT | `/api/v1/guidewire/sandbox/allow` | bearer | platform | handler |  | 200 400 401 403 409 422 429 | 200 application/json (not captured) | (not captured) | Sandbox Allow |
| GET | `/api/v1/guidewire/sandbox/batches` | bearer |  | none |  | 200 400 401 403 409 422 429 | 200 application/json (not captured) | (not captured) | The batch processes of one center, as the sandbox lists them: what a person may ask an extra run of. |
| POST | `/api/v1/guidewire/sandbox/kill` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | kill | Sandbox Kill |
| POST | `/api/v1/guidewire/sandbox/lab` | bearer | platform | none |  | 200 400 401 403 409 429 | 200 application/json (not captured) | (not captured) | Sandbox Lab |
| POST | `/api/v1/guidewire/sandbox/learn` | bearer |  | none |  | 200 400 401 403 409 429 | 200 application/json (not captured) | (not captured) | Sandbox Learn |
| POST | `/api/v1/guidewire/sandbox/read` | bearer |  | handler |  | 200 400 401 403 409 422 429 | 200 application/json (not captured) | (not captured) | {"center", "path", "params"}: one guarded GET on the sandbox (reference data, an API definition) for a platform admin who is not a demo presenter. Nothing is changed; audited. |
| GET | `/api/v1/guidewire/sandbox/report` | bearer | platform | none |  | 200 401 403 404 429 | 200 application/json (not captured) | (not captured) | Sandbox Report |
| POST | `/api/v1/guidewire/sandbox/requests` | bearer |  | handler |  | 200 400 401 403 409 422 429 | 200 application/json (not captured) | (not captured) | {"center", "batch_type", "reason"}: ask for an extra run of a batch process (GWR-SR-012). Nothing is started here: the request becomes a signal on the sandbox lab, its agents ask a person to approv... |
| POST | `/api/v1/guidewire/sandbox/requests/{rid}/cancel` | bearer | platform | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Sandbox Request Cancel |
| PUT | `/api/v1/guidewire/sandbox/settings` | bearer | platform | handler |  | 200 400 401 403 409 422 429 | 200 application/json | actions, actions_log, bindings, budget, business_s, capabilities, centers, connections, features, flavour, kill, lab, labs, last_pass, learned_at, mode, operations, pins, poll_s, proposals, rate_per_m | Sandbox Settings |
| POST | `/api/v1/guidewire/sandbox/test` | bearer |  | handler |  | 200 400 401 403 409 422 429 | 200 application/json (not captured) | (not captured) | Sandbox Test |
| GET | `/api/v1/guidewire/showcase` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | booth, customer_types, entry, headline, mode, mode_words, offerings, personas, problems, subhead, systems, umbrellas, updated, version | Page |
| POST | `/api/v1/guidewire/showcase/actions/{aid}` | bearer | labs | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Run |
| GET | `/api/v1/guidewire/showcase/settings` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | booth_actions, can_change, writes_left, writes_per_hour, writes_used | Get Settings |
| PUT | `/api/v1/guidewire/showcase/settings` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | booth_actions, can_change, writes_left, writes_per_hour, writes_used | Put Settings |
| POST | `/api/v1/guidewire/simulator` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | connection, on | Simulator Switch |
| DELETE | `/sim/guidewire/{path:path}` | bearer | platform | handler |  | 200 401 403 404 429 | 200 application/json (not captured) | (not captured) | The simulator's API for a signed-in platform admin: the console's sign-in stands for the simulator's own credentials. Off (404) unless the simulator is on (a running demo estate lab, CP_GUIDEWIRE_S... |
| GET | `/sim/guidewire/{path:path}` | bearer | platform | none |  | 200 401 403 404 429 | 200 application/json (not captured) | (not captured) | The simulator's API for a signed-in platform admin: the console's sign-in stands for the simulator's own credentials. Off (404) unless the simulator is on (a running demo estate lab, CP_GUIDEWIRE_S... |
| PATCH | `/sim/guidewire/{path:path}` | bearer | platform | handler |  | 200 401 403 404 429 | 200 application/json (not captured) | (not captured) | The simulator's API for a signed-in platform admin: the console's sign-in stands for the simulator's own credentials. Off (404) unless the simulator is on (a running demo estate lab, CP_GUIDEWIRE_S... |
| POST | `/sim/guidewire/{path:path}` | bearer | platform | handler |  | 200 401 403 404 429 | 200 application/json (not captured) | (not captured) | The simulator's API for a signed-in platform admin: the console's sign-in stands for the simulator's own credentials. Off (404) unless the simulator is on (a running demo estate lab, CP_GUIDEWIRE_S... |

## help

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| POST | `/api/v1/help/ask` | bearer | read | handler |  | 200 400 401 403 422 429 | 200 application/json | answer, citations, faq, live, mode, model, ms, question, retrieval, session | Post Ask |
| GET | `/api/v1/help/client-knowledge` | bearer |  | none |  | 200 400 401 403 422 429 | 200 application/json | client, documents, knowledge_href, processing | Get Client Knowledge |
| POST | `/api/v1/help/client-knowledge/ask` | bearer |  | handler |  | 200 400 401 402 403 422 429 | 200 application/json | answer, answer_mode, citations, client, documents, empty, knowledge_href, known, mode, model, note | A question in the panel's "<client> knowledge" mode: answered by the client's Knowledge Ask, never by the help assistant (its index, sessions, cache and log are not used). |
| POST | `/api/v1/help/client-knowledge/feedback` | bearer |  | handler |  | 200 400 401 403 422 429 | 200 application/json | id, passages, replaced, vote | A thumb on a "<client> knowledge" answer: kept with that client's knowledge (clientknowledge/feedback.py), used to move its passages for similar questions; never the help assistant's own feedback o... |
| GET | `/api/v1/help/faq` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | categories, items, q, total | Get Faq |
| GET | `/api/v1/help/knowledge` | bearer | read | none |  | 200 401 403 429 | 200 application/json | documents, formats, max_mb, total | List Knowledge |
| POST | `/api/v1/help/knowledge` | bearer | write_settings | handler |  | 200 400 401 403 413 415 429 | 200 application/json | chars, classification, created_at, filename, fmt, id, permission, personas, roles, sha256, status, tenant_id, title, updated_at, uploaded_by | Add Knowledge |
| DELETE | `/api/v1/help/knowledge/{doc_id}` | bearer | write_settings | none |  | 200 401 403 404 405 422 429 | 200 application/json | deleted | Delete Knowledge |
| GET | `/api/v1/help/knowledge/{doc_id}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | chars, classification, created_at, filename, fmt, id, markdown, permission, personas, roles, sha256, status, tenant_id, title, updated_at, uploaded_by | Get Knowledge |
| GET | `/api/v1/help/rag/eval` | bearer | read | none |  | 200 401 403 429 | 200 application/json | history, latest | Get Rag Eval |
| POST | `/api/v1/help/rag/eval` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | at, configs, default, groups, leaks, missed, ms, negative, positive, questions, suite, version | Post Rag Eval |
| GET | `/api/v1/help/rag/settings` | bearer | read | none |  | 200 401 403 429 | 200 application/json | candidates, context_tokens, enabled, model_rerank_budget_left, rerank, reranker_http, rrf_k, sources, top_k | Get Rag Settings |
| PUT | `/api/v1/help/rag/settings` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | candidates, context_tokens, enabled, model_rerank_budget_left, rerank, reranker_http, rrf_k, sources, top_k | Put Rag Settings |
| GET | `/api/v1/help/sections` | bearer | read | none |  | 200 401 403 429 | 200 application/json | agents, cascade, counts, lenses, network, promotion, sections, tiers | Get Sections |
| DELETE | `/api/v1/help/sessions/{sid}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | deleted | Delete Session |
| GET | `/api/v1/help/settings` | bearer | read | none |  | 200 401 403 429 | 200 application/json | embedding_available, embedding_model, linked_records, page_context, pipeline, retrieval, semantic, start_tier, vectors_cached, vectors_pending | The assistant's switches: page_context, linked_records, semantic (auto \| on \| off), and the retrieval mode. |
| PUT | `/api/v1/help/settings` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | embedding_available, embedding_model, linked_records, page_context, pipeline, retrieval, semantic, start_tier, vectors_cached, vectors_pending | Put Settings |
| GET | `/api/v1/help/status` | bearer | read | none |  | 200 401 403 429 | 200 application/json | aliases, daily_tokens, floor, label, mode, models, rate, retrieval | Get Status |

## hitl

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/hitl/settings` | bearer |  | none |  | 200 401 403 429 | 200 application/json | approval_ttl_h, effective_ttl_h, enabled, escalate_before_h, escalate_to, expiry_alert, remind_after_h | Get Settings |
| PUT | `/api/v1/hitl/settings` | bearer | platform | handler |  | 200 401 403 409 422 429 | 200 application/json | approval_ttl_h, effective_ttl_h, enabled, escalate_before_h, escalate_to, expiry_alert, remind_after_h | Put Settings |
| GET | `/api/v1/hitl/status` | bearer |  | none |  | 200 401 403 429 | 200 application/json | approval_ttl_h, items, lab_durable_waits, settings | Hitl Status |
| POST | `/api/v1/hitl/sweep` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | escalated, expired_alerts, pending, reminded | Sweep Now |
| GET | `/api/v1/routing/records` | bearer | read | none | decision_routing (off: 409 until turned on, client) | 200 401 403 409 422 429 | 200 application/json | enabled, items, routes | List Records |
| POST | `/api/v1/routing/records` | bearer | decide | handler | decision_routing (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, close_comment, closed_at, closed_by, decision_ref, effective_route, effective_route_name, env_id, evidence, evidence_request, id, override, owner, reason, recommendation, recommended_at,  | Recommend |
| GET | `/api/v1/routing/records/{rid}` | bearer | read | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, close_comment, closed_at, closed_by, decision_ref, effective_route, effective_route_name, env_id, evidence, evidence_request, id, override, owner, reason, recommendation, recommended_at,  | Get Record |
| POST | `/api/v1/routing/records/{rid}/close` | bearer | decide | handler | decision_routing (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, close_comment, closed_at, closed_by, decision_ref, effective_route, effective_route_name, env_id, evidence, evidence_request, id, override, owner, reason, recommendation, recommended_at,  | Close |
| POST | `/api/v1/routing/records/{rid}/override` | bearer | decide | handler | decision_routing (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, close_comment, closed_at, closed_by, decision_ref, effective_route, effective_route_name, env_id, evidence, evidence_request, id, override, owner, reason, recommendation, recommended_at,  | Override |
| GET | `/api/v1/routing/settings` | bearer | read | none |  | 200 401 403 429 | 200 application/json | default, routes, workflows | Get Settings |
| PUT | `/api/v1/routing/settings` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | default, routes, workflows | Put Settings |
| POST | `/api/v1/routing/tasks/{tid}/done` | bearer | decide | handler | decision_routing (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, close_comment, closed_at, closed_by, decision_ref, effective_route, effective_route_name, env_id, evidence, evidence_request, id, override, owner, reason, recommendation, recommended_at,  | Task Done |

## hosteddp

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/deployment` | bearer | read | none | hosted_data_plane (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | can_change_model, can_connect, hosted_environment, hosted_region, kinds, model, models, reason, switch, tenant_id, updated_at, updated_by, write_roles | Get Deployment |
| PUT | `/api/v1/clients/{tid}/deployment` | bearer | manage_tenants | handler | hosted_data_plane (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | can_change_model, can_connect, credentials, hosted_environment, hosted_region, kinds, model, models, reason, switch, tenant_id, updated_at, updated_by, write_roles | Put Deployment |
| GET | `/api/v1/clients/{tid}/deployment/connect/{kind}` | bearer | write_settings | none |  | 200 401 403 404 409 422 429 | 200 application/json | fields, kind, notes, principal_set, revoke, steps, summary, title, write_roles, writes_on | Get Connect |
| DELETE | `/api/v1/clients/{tid}/deployment/credentials/{kind}` | bearer | write_settings | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Delete Credentials |
| PUT | `/api/v1/clients/{tid}/deployment/credentials/{kind}` | bearer | write_settings | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | connected, missing, ready, set, updated_at, updated_by, values | Put Credentials |
| POST | `/api/v1/clients/{tid}/deployment/hosted-environment` | bearer | manage_envs; manage_tenants | none |  | 200 401 403 404 409 422 429 | 200 application/json | enrollment_token, expires_in_hours, id, steps | Post Hosted Env |
| PUT | `/api/v1/clients/{tid}/deployment/write-roles/{kind}` | bearer | write_settings | handler | hosted_data_plane (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | can_change_model, can_connect, credentials, hosted_environment, hosted_region, kinds, model, models, reason, switch, tenant_id, updated_at, updated_by, write_roles | Put Write Roles |
| GET | `/dp/v1/hosted/credentials` | data-plane signature |  | none | hosted_data_plane (off: 409 until turned on, client) | 200 304 401 403 409 422 429 | 200 application/json | sealed | Hosted Credentials |

## hosting

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/hosting/aws-notices` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | configured, counts, days, delivery, digest_hour, digest_on, hosted, items, note, on, status, tz | List Notices |
| GET | `/api/v1/hosting/aws-notices/digest-preview` | bearer |  | none |  | 200 401 403 429 | 200 application/json | configured, delivery, digest_hour, digest_on, hosted, important, next_at, noise_count, note, on, recipients, status, subject, text, tz, watch, would_send | Digest Preview |
| GET | `/api/v1/hosting/aws-notices/settings` | bearer |  | none |  | 200 401 403 429 | 200 application/json | configured, delivery, digest_hour, digest_on, hosted, note, on, status, switches, tz | Get Settings |
| POST | `/api/v1/hosting/aws-notices/settings` | bearer |  | handler |  | 200 401 403 422 429 | 200 application/json | configured, delivery, digest_hour, digest_on, hosted, note, on, status, switches, tz | Set Settings |
| GET | `/api/v1/hosting/aws-notices/summary` | bearer |  | none |  | 200 401 403 429 | 200 application/json | configured, days, delivery, digest_hour, digest_on, hosted, important, noise_count, noise_examples, note, on, status, tz, watch, watch_total | The first card on a platform admin's home page. |
| POST | `/api/v1/hosting/aws-notices/{nid}/acknowledge` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | account, acknowledged_at, acknowledged_by, count, first_seen, id, importance, kind, last_seen, lookup, received_at, region, rule, severity, source, title, todo, who, why | Acknowledge |
| GET | `/api/v1/hosting/egress` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | added, base, derived, direct, hosted, mode, models_port, notes, proxy, refused_by_server, removed, report, server | Get Egress |
| PUT | `/api/v1/hosting/egress` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | added, base, derived, direct, hosted, mode, models_port, notes, proxy, refused_by_server, removed, report, server | Put Egress |
| POST | `/api/v1/hosting/egress/refresh` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | added, base, derived, direct, hosted, mode, models_port, notes, proxy, refused_by_server, removed, report, server, written | Refresh Egress |

## housekeeping

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/housekeeping` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | enabled, hour_utc, last, last_daily_at, next_at, root, rules, running, runs | The daily clean-up: its switch and hour, the last runs and what each freed, per kind. |
| POST | `/api/v1/housekeeping` | bearer | platform | handler |  | 200 401 403 409 422 429 | 200 application/json | at, by, dry_run, duration_s, errors, freed_bytes, items, kinds, reason, root | Run the clean-up now. {"dry_run": true} reports what would be freed and removes nothing. |

## identityreset

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/password-reset` | bearer | decide; write_settings | none |  | 200 401 403 404 422 429 | 200 application/json | can, counts, desk, directories, enabled, kinds, mail, open, policy, ready | Overview |
| POST | `/api/v1/clients/{tid}/password-reset/directories` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | caps, config, connector, credentials, enabled, id, kind, last_test, name, priority, role, secrets_set, updated_at, updated_by, vault_secrets, verified | Add Directory |
| DELETE | `/api/v1/clients/{tid}/password-reset/directories/{did}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | deleted | Delete Directory |
| PUT | `/api/v1/clients/{tid}/password-reset/directories/{did}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | caps, config, connector, credentials, enabled, id, kind, last_test, name, priority, role, secrets_set, updated_at, updated_by, vault_secrets, verified | Put Directory |
| POST | `/api/v1/clients/{tid}/password-reset/directories/{did}/test` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | at, detail, kind, ok | Test Directory |
| POST | `/api/v1/clients/{tid}/password-reset/lookup` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | agents_may, directory, errors, found, person_because, user, verify_methods | Lookup |
| PUT | `/api/v1/clients/{tid}/password-reset/policy` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, delivery, email_code, excluded, force_change, link_ttl_minutes, max_failed_verifications, max_requests_per_hour, max_resets_per_day, mode, phone_requires_push, privileged_groups, security_con | Put Policy |
| GET | `/api/v1/clients/{tid}/password-reset/requests` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | requests | List Requests |
| POST | `/api/v1/clients/{tid}/password-reset/requests` | bearer | decide | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | action, approval_by, channel, created_at, delivery, directory_id, display, done_at, id, message, note, number, outcome, requester, sd_key, started_by, state, tenant_id, timeline, updated_at, upn, veri | Start |
| GET | `/api/v1/clients/{tid}/password-reset/requests/{rid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | action, approval_by, channel, created_at, delivery, directory_id, display, done_at, id, note, number, outcome, requester, sd_key, started_by, state, tenant_id, timeline, updated_at, upn, verify_method | Poll |
| POST | `/api/v1/clients/{tid}/password-reset/requests/{rid}/approve` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | action, approval_by, channel, created_at, delivery, directory_id, display, done_at, id, message, note, outcome, requester, sd_key, started_by, state, tenant_id, timeline, updated_at, upn, verify_metho | Approve |
| POST | `/api/v1/clients/{tid}/password-reset/requests/{rid}/cancel` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | action, approval_by, channel, created_at, delivery, directory_id, display, done_at, id, note, outcome, requester, sd_key, started_by, state, tenant_id, timeline, updated_at, upn, verify_method | Cancel |
| POST | `/api/v1/clients/{tid}/password-reset/requests/{rid}/decline` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Decline |
| GET | `/api/v1/password-reset/link/{token}` | self-authenticating |  | none |  | 200 401 404 422 429 | 200 text/html | text | Link Page |
| POST | `/api/v1/password-reset/link/{token}` | self-authenticating |  | handler |  | 200 401 404 422 429 | 200 text/html | text | Link Post |

## intake

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/intake` | bearer |  | none | business_intake (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | can, limits, records, schemas, tenant | Page |
| POST | `/api/v1/clients/{tid}/intake/records` | bearer |  | handler | business_intake (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | asked, check, completeness, created_at, created_by, fields, files, id, messages, missing, next_question, reference, schema, stages, state, submission, submitted_at, updated_at, values | Create |
| DELETE | `/api/v1/clients/{tid}/intake/records/{rid}` | bearer |  | none | business_intake (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | deleted | Remove |
| GET | `/api/v1/clients/{tid}/intake/records/{rid}` | bearer |  | none | business_intake (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | asked, check, completeness, created_at, created_by, fields, files, id, messages, missing, next_question, reference, schema, stages, state, submission, submitted_at, updated_at, values | Record |
| POST | `/api/v1/clients/{tid}/intake/records/{rid}/chat` | bearer |  | handler | business_intake (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | found, how, record, reply | Chat |
| PUT | `/api/v1/clients/{tid}/intake/records/{rid}/fields` | bearer |  | handler | business_intake (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | asked, check, completeness, created_at, created_by, fields, files, id, messages, missing, next_question, reference, schema, stages, state, submission, submitted_at, updated_at, values | Edit |
| POST | `/api/v1/clients/{tid}/intake/records/{rid}/files` | bearer |  | none | business_intake (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json | file, found, how, record | Upload |
| POST | `/api/v1/clients/{tid}/intake/records/{rid}/lookup` | bearer |  | handler | business_intake (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | found, key, record | Lookup |
| POST | `/api/v1/clients/{tid}/intake/records/{rid}/submit` | bearer |  | handler | business_intake (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | asked, check, completeness, created_at, created_by, fields, files, id, messages, missing, next_question, reference, schema, stages, state, submission, submitted_at, updated_at, values | Submit |
| GET | `/api/v1/clients/{tid}/intake/schemas/{sid}` | bearer |  | none | business_intake (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | consent, description, id, lookup, reference_prefix, request_type, required, sections, title, total | Schema |

## integrations

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/integrations` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | file, file_exists, file_problems, items | Overview |
| GET | `/api/v1/integrations/oauth` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | on, providers, redirect_uri | Signing in with OAuth: the switch, the redirect address to register at the provider, each provider's state. |
| PUT | `/api/v1/integrations/oauth` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | on, providers, redirect_uri | The platform switch connector_oauth_signin (audited: integration.oauth.settings). |
| POST | `/api/v1/integrations/oauth/callback` | bearer | platform | handler |  | 200 401 403 409 422 429 | 200 application/json | connected, detail, integration, scope | {"state", "code"} (or "error") from the console's page /integrations/oauth/callback: redeem the code once, for the person who started, and keep the refresh token encrypted (audited: integration.oau... |
| GET | `/api/v1/integrations/primary` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | at, by, effective, intake, jira, label, last_pull, manageengine, mode, notes, options, servicenow, short | The setting, what each value would do with today's keys, and where tickets, CMDB, assets and freezes go now. |
| PUT | `/api/v1/integrations/primary` | bearer | platform | handler |  | 200 400 401 403 409 422 429 | 200 application/json | at, by, effective, intake, jira, label, last_pull, manageengine, mode, notes, options, servicenow, short | {"mode": "auto" \| "builtin" \| "servicenow" \| "jira"}; audited (integrations.primary). |
| POST | `/api/v1/integrations/primary/sync` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | at, by, detail, ok | Read ServiceNow's blackout schedules and scheduled change requests onto the change calendar now (read only). |
| GET | `/api/v1/integrations/resilience` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | active_here, breakers, on, settings | The connector circuit breakers (factory/breaker.py) and their platform switch. |
| PUT | `/api/v1/integrations/resilience` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | active_here, breakers, on, settings | Turn the breakers and read retries on or off for the whole console (audited: integration.resilience). |
| POST | `/api/v1/integrations/{iid}/check-address` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | detail, kind, ok, url | Check the URL only (ServiceNow): an unauthenticated request to the instance, no key sent (Hub.address). |
| POST | `/api/v1/integrations/{iid}/check-rights` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | ServiceNow: read probes of every table the console uses and the roles missing; {"writes": true, "table": "incident"} also asks for an approval of one CIS-TEST create, update and delete, and {"write... |
| POST | `/api/v1/integrations/{iid}/cleanup` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | closed, deleted, detail, ok | Cleanup |
| POST | `/api/v1/integrations/{iid}/cmdb-import` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | held, issues, loaded, ok, passed, read, relationships | ManageEngine ServiceDesk Plus: read its CIs (the CMDB CI types in "ci_types", their API names, else the asset list), check them before load (no name, duplicates, bad IPs, dangling relationships) an... |
| POST | `/api/v1/integrations/{iid}/oauth/start` | bearer | platform | none |  | 200 401 403 404 409 422 429 | 200 application/json | authorize_url, expires_in, integration, redirect_uri | The provider's sign-in address for this person (ServiceNow, ServiceDesk Plus Cloud); valid 10 minutes, once. |
| GET | `/api/v1/integrations/{iid}/records/{kind}/{rid}` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | attachments, gaps, notes, record | ManageEngine ServiceDesk Plus: one request, change or problem with its notes (plain text, newest first) and the list of its attachments (names, sizes and types; never the files). Read only (managee... |
| POST | `/api/v1/integrations/{iid}/test` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | detail, ok | ?profile=default\|fin\|hcm\|scm (Oracle Fusion only): the Test of that login alone (Hub.test_login). |
| POST | `/api/v1/integrations/{iid}/test-ticket` | bearer | platform | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | at, detail, number, ok, status, steps, url | ManageEngine ServiceDesk Plus: Run a test ticket - with SDP_READ_ONLY off, open one CIS-TEST request, add a note, then resolve and close it; each step's result and the request's link come back. Wit... |
| DELETE | `/api/v1/integrations/{iid}/values` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | configured, id, stored_keys | Clear Values |
| PUT | `/api/v1/integrations/{iid}/values` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | configured, id, keys_missing, stored_keys | Set Values |
| GET | `/api/v1/integrations/{iid}/writes` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | items, ops | The front office's first writes: what was asked, its approval and its result, and the operations built. |
| POST | `/api/v1/integrations/{iid}/writes` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval, before, call, detail, read_only, rollback, status, task | Read the record and ask a person for the exact call (audited: frontoffice.write.ask). Nothing is written. |
| POST | `/api/v1/integrations/{iid}/writes/{aid}/run` | bearer | platform | none |  | 200 401 403 404 409 422 429 | 200 application/json | after, approval, approved_by, before, call, detail, status | Make the approved call once (audited: frontoffice.write.run). |

## ipaas

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/ipaas` | bearer | read | none |  | 200 401 403 429 | 200 application/json | actions, adapters, can_decide, can_propose, can_read_live, error_kinds, expiry_days, read_only, status, totals, vendors | Overview |
| GET | `/api/v1/ipaas/actions` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | items | Actions |
| POST | `/api/v1/ipaas/actions` | bearer | platform | handler |  | 200 401 403 404 409 422 429 | 200 application/json | approval_id, cause_fixed, decided_by, enabled, id, key, label, op, reason, requested_at, requested_by, result, source, status, target, task_id, vendor, vendor_name | Propose |
| POST | `/api/v1/ipaas/actions/{aid}/decide` | bearer | decide | handler |  | 200 401 403 404 409 422 429 | 200 application/json | approval_id, cause_fixed, decided_by, enabled, id, key, label, op, reason, requested_at, requested_by, result, source, status, target, task_id, vendor, vendor_name | Decide |
| GET | `/api/v1/ipaas/adapters` | bearer | read | none |  | 200 401 403 429 | 200 application/json | adapters | Adapters |
| POST | `/api/v1/ipaas/simulation/reset` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | reset | Reset |
| POST | `/api/v1/ipaas/{iid}/read` | bearer | platform | none |  | 200 401 403 404 409 422 429 | 200 application/json | deployments, error, executions, expiring, failures, flows, flows_list, gaps, id, name, ok, queues, read_at, retry_target, runtimes, source, targets, top_errors, vendor, window_h, writes | Read Now |

## journey

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/journey/assessments` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | array of values | Assessments |
| POST | `/api/v1/journey/assessments` | bearer | read | handler |  | 200 401 403 404 422 429 | 200 application/json | assessment, plan | Save |
| DELETE | `/api/v1/journey/assessments/{aid}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | deleted | Delete |
| GET | `/api/v1/journey/assessments/{aid}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | assessment, plan | Assessment |
| GET | `/api/v1/journey/assessments/{aid}/export` | bearer | read | none |  | 200 401 403 404 422 429 | 200 text/markdown | file | Export Saved |
| POST | `/api/v1/journey/assessments/{aid}/plan` | bearer | read | handler |  | 200 401 403 404 422 429 | 200 application/json | assessment, plan | Rebuild |
| PUT | `/api/v1/journey/assessments/{aid}/review` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | assessment, plan | Put Review |
| GET | `/api/v1/journey/config` | public |  | none |  | 200 429 | 200 application/json | brand, captcha_required, public_enabled, public_model, public_submit, signup_enabled | Config |
| POST | `/api/v1/journey/export` | bearer |  | handler |  | 200 401 403 422 429 | 200 text/markdown | file | Export |
| POST | `/api/v1/journey/plan` | bearer |  | handler |  | 200 401 403 422 429 | 200 application/json | also_early, answers, autonomy_ceiling, candidate_tasks, discovery, edition, exclusions, first_step, first_tasks, generated_at, later_layers, metrics, mode, narrative, notes, overall, phases, prerequis | Plan |
| POST | `/api/v1/journey/public/submit` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | id, saved | Public Submit |
| GET | `/api/v1/journey/questionnaire` | bearer |  | none |  | 200 401 403 429 | 200 application/json | sections, services, version | Questionnaire |
| GET | `/api/v1/journey/settings` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | daily_budget_usd, max_tokens, model_enabled, public_captcha, public_enabled, public_model, public_submit, tier | Get Settings |
| PUT | `/api/v1/journey/settings` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | daily_budget_usd, max_tokens, model_enabled, public_captcha, public_enabled, public_model, public_submit, tier | Put Settings |

## labs

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/labs` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of values | Every lab, newest first. Each also says (read-only, for the Labs page's tabs) its account's provider, its kind (campaign, story, demo, test or other), the campaign that built it and the story runs... |
| POST | `/api/v1/labs` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | account_id, account_name, approved_at, approved_by, auto_pause_h, blueprint, blueprint_name, cloud_accounts, cost, cost_so_far, created_at, created_by, env_id, error, events, hold_until, hours, id, jo | Create Lab |
| GET | `/api/v1/labs/accounts` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of values | Accounts |
| POST | `/api/v1/labs/accounts` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | auth, budget_month, check, checked_at, config, created_at, created_by, has_secret, id, name, provider, status | Add Account |
| DELETE | `/api/v1/labs/accounts/{aid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | ok | Remove Account |
| PATCH | `/api/v1/labs/accounts/{aid}` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | auth, budget_month, check, checked_at, config, created_at, created_by, has_secret, id, name, provider, status | {"region": "westus2", "name": ..., "budget_month": ...}: the account's default region for new labs, its name or its monthly budget. Audited. |
| POST | `/api/v1/labs/accounts/{aid}/check` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | errors, provider, region, status, warnings | Check Account |
| GET | `/api/v1/labs/accounts/{aid}/quota` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | (empty object) | Quota Status |
| POST | `/api/v1/labs/accounts/{aid}/quota` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | cores, standardDSv5Family | {"region": "westus2", "items": {"cores": 24, "standardDSv5Family": 12}}: ask Azure for more vCPUs. |
| GET | `/api/v1/labs/accounts/{aid}/quota-requests` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Quota Requests |
| GET | `/api/v1/labs/accounts/{aid}/regions` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | allowed, can_edit, denied, group_names, groups, known, provider, reason, updated_at, updated_by, warnings | The cloud account's allowed and denied regions (docs/REGION_GUARDRAILS.md). |
| PUT | `/api/v1/labs/accounts/{aid}/regions` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | allowed, denied, reason, updated_at, updated_by, warnings | {"allowed": ["ap-southeast-1", "ap-*"], "denied": ["us-*"], "reason": "..."}: where labs in this account may build. A platform admin who is not a demo presenter (presenters are refused before this:... |
| GET | `/api/v1/labs/accounts/{aid}/regions/preview` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | accounts, allowed, bad, denied, warnings | ?allowed=ap-*&denied=ap-east-1: which regions this account would offer under the draft rule, before saving (nothing is stored), with the entries refused and the warnings ("unknown region name; chec... |
| POST | `/api/v1/labs/accounts/{aid}/register` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Register |
| GET | `/api/v1/labs/accounts/{aid}/services` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | postgresql, sql | Read-only: whether the subscription may create PostgreSQL Flexible Server and Azure SQL in a region. |
| GET | `/api/v1/labs/accounts/{aid}/vm-sizes` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | Standard_D2als_v6, Standard_D2s_v3 | Read-only: which VM sizes the account's subscription may create in a region. |
| GET | `/api/v1/labs/blueprints` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of agents, available, builds, clouds, cost, coverage, detection, duration_min, faults, high_cost, id, main_only, marketplace, maturity, maturity_note, name, params, proof, provider, real_devices | Blueprints |
| POST | `/api/v1/labs/blueprints/{bid}/estimate` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | admin_only, badge, high, hourly, may_build, simulated, threshold, why | {"params": {...}, "account_id": "..."}: the New lab dialog's figure for the options chosen (the blueprint's cost lines), whether it is a high-cost lab there (never on the simulated account) and whe... |
| GET | `/api/v1/labs/cloud-proof/run/{run_id}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | fault, lab_id, phases, run_id | The cloud's own view around one lab run (controlplane/labs/cloud_proof.py): before, during and after. |
| PUT | `/api/v1/labs/cloud-proof/switch` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | on | Cloud Proof Switch |
| GET | `/api/v1/labs/clouds` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of id, name | The cloud filters' choices (cloud_list), without /meta's look at this machine's tools: the Labs page reads it. |
| PUT | `/api/v1/labs/cloudwatch-watcher/switch` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | on | Cloudwatch Watcher Switch |
| GET | `/api/v1/labs/demo-readiness` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | approvals, at, clients, labs, level, shared, summary, tenant, tenant_name, text | Ready to demo, for a client's labs (?tenant=; empty: the client with the most running labs; *: every client): per lab its state and tear-down, each fault's state, the approvals waiting, the change... |
| GET | `/api/v1/labs/guardrails` | bearer |  | none |  | 200 401 403 429 | 200 application/json | ceiling, hosted, kill, on, setting_on, why | Whether labs may be built on this console and why not, its limits, this month's estimated lab spend, the labs running and the tear-downs due within the hour, which switch keeps builds off and who c... |
| PUT | `/api/v1/labs/guardrails` | bearer | platform | handler |  | 200 401 403 404 409 422 429 | 200 application/json | admin_why, budget_usd, build_why, can_build, can_change, ceiling, due, fix, hosted, identities, kill, month, month_days, month_to_date_usd, off, on, person_why, presenter, running, running_labs, setti | {"on": true, "monthly_budget_usd": 300, "lab_hourly_cap_usd": 3, "max_running": 2, "per_blueprint": 1, "auto_teardown_h": 3, "max_keep_h": 24}: switch lab builds on or off on the hosted console and... |
| GET | `/api/v1/labs/guardrails/identities` | bearer | platform | none |  | 200 401 403 404 409 429 | 200 application/json | hosted | The hosted console's lab identities: per cloud, whether its least-privilege identity passed the check, who it signs in as and why not (identities.py). Platform admins who are not demo presenters. |
| POST | `/api/v1/labs/guardrails/identities/check` | bearer | platform | none |  | 200 401 403 404 409 429 | 200 application/json | can_switch_on, checked_at, checked_by, clouds, hosted, ready, why | Check lab identities: one sign-in and one read per identity, nothing changed in any cloud; the result is kept and audited (labs.identities.check). Lab builds are switched on only after at least one... |
| POST | `/api/v1/labs/guardrails/kill` | bearer | platform | handler |  | 200 401 403 404 409 422 429 | 200 application/json | acted, admin_why, budget_usd, build_why, can_build, can_change, ceiling, due, fix, hosted, identities, kill, month, month_days, month_to_date_usd, off, on, person_why, presenter, running, running_labs | {"on": true, "mode": "teardown" \| "pause", "reason": "..."}: the lab kill switch - no new build or resume, and every lab in a cloud torn down (the typed confirmation bypassed, recorded in the audit... |
| GET | `/api/v1/labs/high-cost` | bearer |  | none |  | 200 401 403 429 | 200 application/json | badge, bounds, can_change, default_usd_hour, may_build, threshold_usd_hour, updated_at, updated_by, why | The hourly figure above which a lab is high cost, the badge, and whether this person may build such a lab. |
| PUT | `/api/v1/labs/high-cost` | bearer | platform | handler |  | 200 401 403 404 409 422 429 | 200 application/json | badge, bounds, can_change, default_usd_hour, may_build, threshold_usd_hour, updated_at, updated_by, why | {"threshold_usd_hour": 1.0}: a platform admin who is not a presenter, after a recent sign-in; audited (labs.high_cost.settings). |
| GET | `/api/v1/labs/hold` | bearer |  | none |  | 200 401 403 429 | 200 application/json | by, hold_until, reason | Hold Get |
| POST | `/api/v1/labs/hold` | bearer | platform | handler |  | 200 401 403 404 409 422 429 | 200 application/json | hold_until, reason | {"until": "2026-10-02T19:00:00Z", "reason": "client demo"} holds automatic tear-down and auto-pause for every lab until then (at most 48 hours ahead); {"until": null} ends the hold. Platform admins... |
| GET | `/api/v1/labs/host` | bearer |  | none |  | 200 401 403 429 | 200 application/json | error, public_ip | Host |
| GET | `/api/v1/labs/jobs/{jid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | action, created_at, finished_at, id, lab_id, log, offset, requested_by, result, started_at, status | Job |
| GET | `/api/v1/labs/meta` | bearer |  | none |  | 200 401 403 429 | 200 application/json | auth, clouds, providers, regions, tooling | Meta |
| GET | `/api/v1/labs/on-demand` | bearer |  | none |  | 200 401 403 429 | 200 application/json | built_before, cache_note, default_hours, full, full_text, hours, products, slots, slots_used | Build your own Guidewire lab (ondemand.py): the products, the hours, the free slots, the build-cache note. |
| POST | `/api/v1/labs/on-demand` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | cache_note, job, lab, on_demand | {"product": "claimcenter" \| "policycenter" \| "billingcenter", "hours": 1 \| 2 \| 4}: create, plan and build a short-lived Guidewire lab of that product for the person asking (ondemand.py). Within eve... |
| GET | `/api/v1/labs/regions` | bearer | read | none |  | 200 401 403 404 409 422 429 | 200 application/json | choices, default, restricted, rules | The regions the New lab form offers for an account (and the client the lab is shown under): only the allowed ones, the first is the default (regionpolicy.choices). |
| DELETE | `/api/v1/labs/{lid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | ok | Delete Lab |
| GET | `/api/v1/labs/{lid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | account_id, account_name, approved_at, approved_by, auto_pause_h, blueprint, blueprint_info, blueprint_name, cloud_accounts, cost, cost_so_far, created_at, created_by, detection, env_id, error, events | Get Lab |
| PATCH | `/api/v1/labs/{lid}` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | account_id, account_name, approved_at, approved_by, auto_pause_h, blueprint, blueprint_name, cloud_accounts, cost, cost_so_far, created_at, created_by, demo_faults, demo_groups, detection, env_id, err | Patch Lab |
| GET | `/api/v1/labs/{lid}/business-impact` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | alarms, clock, detection, fault, fault_name, incident, lab_id, note, service, state, steps | Show the business impact: the story from the fault to the business service (controlplane/labs/business_impact.py). |
| GET | `/api/v1/labs/{lid}/cloud-proof` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | faults, on, proofable | Cloud Proof Lab |
| POST | `/api/v1/labs/{lid}/cloud-proof/{fault}` | bearer |  | none |  | 200 401 403 404 405 409 422 429 | 200 application/json | alarms, items, note, phase, provider, read_at, region, simulated | Read the fault's resources now (the presenter's "read the cloud now"): recorded as a during or after reading. |
| GET | `/api/v1/labs/{lid}/cloudwatch` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | alarms, cost_note, error, lab_id, missing, ready, region, setup, tag | The lab's CloudWatch alarms as CloudWatch reports them now: state, ARN, last state change and its history. |
| POST | `/api/v1/labs/{lid}/cloudwatch` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | created, mode, notes, plan, status | Set up the lab's missing CloudWatch alarms and switch its watcher to CloudWatch: {"approve": true}. Whoever may change the lab (as PATCH /labs/{lid}); audited; recorded on the lab's timeline. |
| GET | `/api/v1/labs/{lid}/demo-readiness` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | at, blueprint, blueprint_name, env_id, href, lab_id, lab_level, level, lines, name, shared, status, summary, tenant_id, text | Ready to demo for one lab (the lab page's card). Read only (demo_ready.py). |
| POST | `/api/v1/labs/{lid}/doctor` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | can_receive, checked_at, compartment, compartment_name, counts, dynamic_group, dynamic_groups, findings, instances, lab, note, policies_read, proven, provider, reads, status, summary, unchecked | Check OCI setup (an OCI lab): whether its instances can take Run Command commands - each instance's state, agent configuration and Run Command plugin, its recent commands, the dynamic groups' match... |
| POST | `/api/v1/labs/{lid}/extend` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | teardown_at | {"hours": 3, "reason": "..."}: move this lab's automatic tear-down to that many hours from now (at most 24). Platform admins who are not demo presenters (both consoles); on the hosted console a rea... |
| POST | `/api/v1/labs/{lid}/faults` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | action, created_at, finished_at, id, lab_id, log, offset, requested_by, result, started_at, status | Inject or reset several faults in one job: {"action": "inject"\|"reset", "faults": [ids] \| ["all"], "scenario": id}. Faults on the same VM share one Run Command; VMs run in parallel. |
| POST | `/api/v1/labs/{lid}/faults/{fault}/{which}` | bearer |  | none |  | 200 401 403 404 405 409 422 429 | 200 application/json | action, created_at, finished_at, id, lab_id, log, offset, requested_by, result, started_at, status | Fault |
| POST | `/api/v1/labs/{lid}/helper` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | arg, command, stderr, stdout, vm | {"command": "snapshot" \| "facts" \| "check" \| "log" \| "containers", "arg": "<check id>"}: one read-only command of the lab's helper on its VM through Run Command (platform admins; audited). No free-... |
| POST | `/api/v1/labs/{lid}/keep` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | account_id, account_name, approved_at, approved_by, auto_pause_h, blueprint, blueprint_name, cloud_accounts, cost, cost_so_far, created_at, created_by, env_id, error, events, hold_until, hours, id, jo | Keep |
| GET | `/api/v1/labs/{lid}/marketplace` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | array of values | Marketplace |
| POST | `/api/v1/labs/{lid}/protect` | bearer | platform | handler |  | 200 401 403 404 409 422 429 | 200 application/json | protected_until, reason | {"until": "2026-10-29T18:00:00Z", "reason": "Guidewire Connections"}: keep this lab for the event until then. Automatic tear-down and auto-pause leave it alone, and only a platform admin who is not... |
| POST | `/api/v1/labs/{lid}/setup` | bearer | platform | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Run a lab's own setup on its VMs now (platform admins; audited), through Run Command, in the background: a Windows lab's setup script from each VM's custom data (Azure) or user data (AWS); the self... |
| GET | `/api/v1/labs/{lid}/spot-price` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | The current spot price of an AWS lab's instance type in its zone (EC2 DescribeSpotPriceHistory, a read), beside the on-demand list price the plan shows: what the lab really costs an hour while runn... |
| POST | `/api/v1/labs/{lid}/tear-down-now` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | job, lab | Tear an on-demand lab down now: its creator, or a platform admin who is not a demo presenter (ondemand.py). |
| GET | `/api/v1/labs/{lid}/twin` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | built, cache_s, edges, error, fixed_fade_s, generated_at, groups, health, health_at, lab, live, mesh, name_prefix, nodes, source, stale, summary, warnings | The lab's digital twin: its resources and how they connect (read from Azure Resource Manager for a built Azure lab, from the blueprint otherwise), with each resource's health from the lab's faults... |
| POST | `/api/v1/labs/{lid}/{action}` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | action, created_at, finished_at, id, lab_id, log, offset, requested_by, result, started_at, status | plan, apply, pause, resume, destroy_plan, destroy, marketplace. apply with {"approve": true, "from_failed": true} runs a stopped build's setup again (LabService.rerun_info): the Terraform stages al... |

## lenses

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/lenses` | bearer | read; write_settings | none |  | 200 401 403 404 422 429 | 200 application/json | can_set_offers, common_pages, lenses, offers, preference | List Lenses |
| GET | `/api/v1/lenses/offers/{tid}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | default_lens, migrated, offers, tenant | Get Offers |
| PUT | `/api/v1/lenses/offers/{tid}` | bearer | write_settings | handler |  | 200 400 401 403 404 422 429 | 200 application/json | default_lens, offers, tenant | Put Offers |
| GET | `/api/v1/lenses/preference` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | client_default, lens, offers, offers_migrated, source, tenant | Get Preference |
| PUT | `/api/v1/lenses/preference` | bearer | read | handler |  | 200 400 401 403 404 422 429 | 200 application/json | client_default, lens, offers, offers_migrated, source, tenant | Put Preference |
| GET | `/api/v1/lenses/{lid}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | coverage_note, figures, for, help, id, layers, more_pages, name, offer, open_groups, pages, promise, start, story, towers | Get Lens |
| GET | `/api/v1/lenses/{lid}/managed-services` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | client_wide, client_wide_note, delivery_models, errors, figures, lens, major, name, scoped_note, sla, tenant, what | Managed services for one lens: SLA clocks and major incidents of the lens's tasks; handover, the CAB and service reviews client-wide; the delivery models; the horizontal layer's own figures. |

## lineage

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/lineage/decision-records/export` | bearer |  | none | decision_record (on, client) | 200 401 403 422 429 | 200 application/json | digest, format, generated_at, generated_by, runs | Export Decision Records |
| GET | `/api/v1/lineage/record` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | changed_by, items, read_by, record, runs | Record Lineage |
| GET | `/api/v1/lineage/runs/{run_id}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | chain, enabled, items, run_id, summary, tenant_id | Run Lineage |
| GET | `/api/v1/lineage/runs/{run_id}/decision-record` | bearer |  | none | decision_record (on, client) | 200 401 403 404 422 429 | 200 application/json | can_export, enabled, format, integrity, records, reviews, run, run_decisions | Run Decision Record |
| GET | `/api/v1/lineage/runs/{run_id}/decision-record/export` | bearer |  | none | decision_record (on, client) | 200 401 403 404 422 429 | 200 application/json | digest, format, generated_at, generated_by, runs | Export Run Decision Record |
| GET | `/api/v1/lineage/settings` | bearer |  | none |  | 200 401 403 429 | 200 application/json | enabled | Get Settings |
| PUT | `/api/v1/lineage/settings` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | enabled | Put Settings |

## m365

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/m365` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | client_id, configured, note, readiness, tenant_id | Status |
| POST | `/api/v1/m365/test` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | detail, ok | Test |

## marketplace

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/platform/marketplace/metering` | bearer | platform | none | marketplace_metering (off: 409 until turned on, platform) | 200 401 403 409 422 429 | 200 application/json | by_status, configured, counters, dimensions, first_start, invalid, missing, on, plan_id, resource_uri_set, rows | Metering Status |
| PUT | `/api/v1/platform/marketplace/metering` | bearer | platform | handler | marketplace_metering (off: 409 until turned on, platform) | 200 401 403 409 422 429 | 200 application/json | by_status, configured, counters, dimensions, invalid, missing, on, plan_id, resource_uri_set, rows | Metering Switch |
| POST | `/api/v1/platform/marketplace/metering/run` | bearer | platform | handler | marketplace_metering (off: 409 until turned on, platform) | 200 401 403 409 422 429 | 200 application/json | skipped | Metering Run |

## mcpserver

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/.well-known/oauth-authorization-server` | public |  | none |  | 200 | 200 application/json | authorization_endpoint, authorization_response_iss_parameter_supported, client_id_metadata_document_supported, code_challenge_methods_supported, grant_types_supported, issuer, registration_endpoint, r | As metadata |
| GET | `/.well-known/oauth-protected-resource` | public |  | none |  | 200 | 200 application/json | authorization_servers, bearer_methods_supported, resource, resource_documentation, resource_name, scopes_supported | Resource metadata |
| GET | `/.well-known/oauth-protected-resource/mcp` | public |  | none |  | 200 | 200 application/json | authorization_servers, bearer_methods_supported, resource, resource_documentation, resource_name, scopes_supported | Resource metadata mcp |
| GET | `/.well-known/oauth-protected-resource/mcp/{tid}` | public |  | none |  | 200 404 | 200 application/json | authorization_servers, bearer_methods_supported, resource, resource_documentation, resource_name, scopes_supported | Resource metadata client |
| GET | `/api/v1/clients/{tid}/mcp-server` | bearer | manage_users; write_settings | none | mcp_server (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | authorization_server, calls, can, cost_today, enabled, endpoint, example_config, example_config_oauth, feature, fingerprint, metadata, month, oauth, personas, prompt, protocol_versions, requests, sett | Card |
| POST | `/api/v1/clients/{tid}/mcp-server/connections/{gid}/revoke` | bearer | manage_users; write_settings | handler |  | 200 401 403 404 422 429 | 200 application/json | grant, revoked | Connection Revoke |
| GET | `/api/v1/clients/{tid}/mcp-server/connector.swagger.json` | bearer |  | none | mcp_server (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | basePath, consumes, definitions, host, info, paths, produces, schemes, securityDefinitions, swagger, tags, x-mcp-server, x-ms-connector-metadata | The client's custom connector for Power Platform and Copilot Studio (Swagger 2.0, connector.py), for the client's admins and the platform's. Built from CP_PUBLIC_URL, never the request's Host heade... |
| POST | `/api/v1/clients/{tid}/mcp-server/oauth-clients` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | client_id, name, redirect_uris, tenant | Client Add |
| DELETE | `/api/v1/clients/{tid}/mcp-server/oauth-clients/{cid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | client_id, status | Client Remove |
| PUT | `/api/v1/clients/{tid}/mcp-server/settings` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | cost_per_day, oauth, oauth_dcr, propose_on_estate, rate_per_min, tools_off | Put Settings |
| POST | `/api/v1/clients/{tid}/mcp-server/tokens/restore` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | revoked, token_ref | Restore |
| POST | `/api/v1/clients/{tid}/mcp-server/tokens/revoke` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | revoked, token_ref | Revoke |
| GET | `/api/v1/mcp-oauth/requests/{rid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | blocked, client, expires_at, note, person, request, scopes, tenant | Consent Get |
| POST | `/api/v1/mcp-oauth/requests/{rid}/decide` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | redirect | Consent Decide |
| POST | `/dp/v1/mcp-proposals/claim` | data-plane signature |  | none |  | 200 401 429 | 200 application/json | items | The client's data plane takes the proposals queued for it (signed); it runs each at Observe and answers. |
| POST | `/dp/v1/mcp-proposals/{pid}/result` | data-plane signature |  | handler |  | 200 400 401 404 429 | 200 application/json | ok | Proposal result |
| POST | `/dp/v1/mcp-requests/claim` | data-plane signature |  | none | mcp_server (off: 409 until turned on, client) | 200 401 409 429 | 200 application/json | items | Claim |
| DELETE | `/mcp` | public (console page or static file) |  | none |  | 200 204 400 401 | 200 application/json (not captured) | (not captured) | Mcp delete |
| GET | `/mcp` | public (console page or static file) |  | none |  | 200 401 405 | 200 application/json (not captured) | (not captured) | Mcp get |
| POST | `/mcp` | public (console page or static file) |  | none |  | 200 202 400 401 413 | 200 application/json | id, jsonrpc, result | Mcp post |
| DELETE | `/mcp/{tid}` | public (console page or static file) |  | none |  | 200 204 400 401 404 | 204 application/json | empty | Mcp delete client |
| GET | `/mcp/{tid}` | public (console page or static file) |  | none |  | 200 401 404 405 | 200 application/json (not captured) | (not captured) | Mcp get client |
| POST | `/mcp/{tid}` | public (console page or static file) |  | none |  | 200 202 400 401 404 413 | 200 application/json | id, jsonrpc, result | Mcp post client |
| GET | `/oauth/authorize` | self-authenticating |  | none |  | 200 302 400 401 | 302 application/json | empty | Authorize |
| POST | `/oauth/register` | self-authenticating |  | handler |  | 200 201 401 | 201 application/json | client_id, client_id_issued_at, client_name, grant_types, redirect_uris, response_types, scope, token_endpoint_auth_method | Register |
| POST | `/oauth/revoke` | self-authenticating |  | none |  | 200 400 401 | 200 application/json | (empty object) | Revoke |
| POST | `/oauth/token` | self-authenticating |  | none |  | 200 400 401 | 200 application/json | access_token, expires_in, refresh_token, scope, token_type | Token |

## mcpservers

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/mcp/connectors` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | connectors | Connectors |
| GET | `/api/v1/mcp/connectors/{cid}/operations` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | connector, operations | Operations |
| GET | `/api/v1/mcp/registry` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | servers | Registry |
| GET | `/api/v1/mcp/servers` | bearer | platform | none |  | 200 401 403 422 429 | 200 application/json | allow_local, allow_stdio, registry, servers | Servers |
| POST | `/api/v1/mcp/servers` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | allow_dcr, allowed, auth, client_id, command, counts, created_at, created_by, enabled, header_name, header_prefix, headers, id, last_test, mapped, name, private_network, rate_per_min, registry_ref, sc | Register |
| DELETE | `/api/v1/mcp/servers/{sid}` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | id, removed | Remove |
| GET | `/api/v1/mcp/servers/{sid}` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | One |
| PATCH | `/api/v1/mcp/servers/{sid}` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Update |
| GET | `/api/v1/mcp/servers/{sid}/calls` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | calls | Calls |
| PUT | `/api/v1/mcp/servers/{sid}/secret` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | id, secret_set | Secret |
| POST | `/api/v1/mcp/servers/{sid}/test` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | detail, held, ok, server, server_info | Test |
| PUT | `/api/v1/mcp/servers/{sid}/tools/{tool}/allowed` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | mapping, tool | Allowed |
| POST | `/api/v1/mcp/servers/{sid}/tools/{tool}/approve` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | mapping, pinned_hash, tool | Approve |
| DELETE | `/api/v1/mcp/servers/{sid}/tools/{tool}/mapping` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Unmap Tool |
| PUT | `/api/v1/mcp/servers/{sid}/tools/{tool}/mapping` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | mapping, pinned_hash, tool | Map Tool |

## memory

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/memory/beads/ready` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | items, note | Beads Ready |
| POST | `/api/v1/memory/beads/sync` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | at, closed_from_console, closed_in_beads, created, errors, ready, skipped, updated | Beads Sync |
| GET | `/api/v1/memory/incidents` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | items | Incidents |
| GET | `/api/v1/memory/precedent-gate` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | below, cases, gate, k, passes, precision_at_5, queries, recall_at_5, version | The precedent retrieval gate on the labelled set (precision.py): precision@5 and recall@5 per query, platform admins. It reads no client's memory. |
| GET | `/api/v1/memory/problems` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | items | Problems |
| GET | `/api/v1/memory/problems/{pid}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | application, ci, closed_at, closed_by, counts, created_at, facts, first_seen, id, known_error, last_seen, narrative, permanent_fix, reopened, root_cause, root_cause_run, runs, seq, status, tenant_id,  | Problem |
| POST | `/api/v1/memory/problems/{pid}/close` | bearer | platform | handler |  | 200 401 403 404 422 429 | 200 application/json | application, ci, closed_at, closed_by, counts, created_at, facts, first_seen, id, known_error, last_seen, narrative, permanent_fix, reopened, root_cause, root_cause_run, runs, seq, status, tenant_id,  | Optional body {"root_cause", "permanent_fix"}: kept on the record (the evidence of the fix). |
| PUT | `/api/v1/memory/settings` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | beads, can_edit, counts, long_context, settings, switches, windows | Save |
| GET | `/api/v1/memory/similar` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | matches, problem | Similar |
| GET | `/api/v1/memory/status` | bearer | read | none |  | 200 401 403 429 | 200 application/json | beads, can_edit, counts, long_context, settings, switches, windows | Status |

## mobile

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/mobile/approvals/{aid}` | bearer | decide; read | none |  | 200 401 403 404 422 429 | 200 application/json | act, agent_plan, autonomy, blast, can_decide, client_name, comment, decided_at, decided_by, delivered_at, dual, env_id, env_name, esign, evidence, expires_at, flavour, id, product, requested_at, revie | Approval |
| GET | `/api/v1/mobile/config` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | approval_ttl_h, auth_mode, can_edit, contact, lock_minutes, push | Config |
| GET | `/api/v1/mobile/homes` | bearer |  | none |  | 200 401 403 429 | 200 application/json | default, homes, personas, role | Get Homes |
| GET | `/api/v1/mobile/homes/{home}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | at, can_decide, home, items, oldest_minutes, waiting_for_others, waiting_for_you | Get Home |
| DELETE | `/api/v1/mobile/push/subscriptions` | bearer |  | handler |  | 200 401 403 422 429 | 200 application/json | removed | Unsubscribe |
| POST | `/api/v1/mobile/push/subscriptions` | bearer |  | handler |  | 200 400 401 403 409 422 429 | 200 application/json | host, id, label, new, public_key | Subscribe |
| POST | `/api/v1/mobile/push/test` | bearer |  | none |  | 200 401 403 409 429 | 200 application/json | delivered, devices | Test Push |
| PUT | `/api/v1/mobile/settings` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | contact, lock_minutes, push | Put Settings |
| GET | `/m` | public (console page or static file) |  | none |  | 200 308 | 308 application/json | empty | M root |
| GET | `/m/icons/{name}` | public (console page or static file) |  | none |  | 200 404 | 200 image/png | file | M icon |
| GET | `/m/manifest.webmanifest` | public (console page or static file) |  | none |  | 200 | 200 application/manifest+json | background_color, categories, description, display, icons, id, lang, name, orientation, scope, short_name, shortcuts, start_url, theme_color | M manifest |
| GET | `/m/sw.js` | public (console page or static file) |  | none |  | 200 | 200 text/javascript | text | M sw |
| GET | `/m/{path:path}` | public (console page or static file) |  | none |  | 200 404 503 | 200 text/html | text | M page |

## models

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/models/azure` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | accounts, defaults, job, manual, models | Azure View |
| POST | `/api/v1/models/azure/delete` | bearer | platform | handler |  | 200 400 401 403 422 429 502 | 200 application/json | detail, ok | Azure Delete |
| POST | `/api/v1/models/azure/deploy` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | detail, request, started_at, status, steps | Azure Deploy |
| GET | `/api/v1/models/batches` | bearer | read | none | model_batch (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | can_manage, jobs, on, processors, tenant | List Jobs |
| GET | `/api/v1/models/batches/{job_id}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | bytes, checks, cost, counts, created_at, created_by, delay_s, detail, finished_at, group_id, id, input_ref, items, kind, model, next_check_at, output_ref, part, parts, provider, provider_id, provider_ | Get Job |
| POST | `/api/v1/models/batches/{job_id}/cancel` | bearer |  | handler |  | 200 400 401 403 404 405 409 422 429 | 200 application/json | bytes, checks, cost, counts, created_at, created_by, delay_s, detail, finished_at, group_id, id, input_ref, kind, model, next_check_at, output_ref, part, parts, provider, provider_id, provider_name, p | Cancel Job |
| POST | `/api/v1/models/batches/{job_id}/check` | bearer |  | handler |  | 200 400 401 403 404 405 409 422 429 | 200 application/json | bytes, checks, cost, counts, created_at, created_by, delay_s, detail, finished_at, group_id, id, input_ref, kind, model, next_check_at, output_ref, part, parts, provider, provider_id, provider_name, p | Check Job |
| GET | `/api/v1/models/calibration` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | bands, can_edit, days, items, min_count, target, tiers, total | Calibration View |
| POST | `/api/v1/models/calibration/apply` | bearer | platform | handler |  | 200 400 401 403 409 422 429 | 200 application/json | agent, before, effective, floor, tier | {"agent": "A01" \| "" (the tier floor for all agents), "tier": "T1", "floor": 0.7}: a person applies the suggested floor shown on the Calibration tab (checked against the suggestion now). |
| GET | `/api/v1/models/cascade` | bearer | read | none |  | 200 401 403 429 | 200 application/json | agents, can_edit, defaults, effective, range, stored, switches | Cascade View |
| PUT | `/api/v1/models/cascade` | bearer | platform | handler |  | 200 202 400 401 403 422 429 | 200 application/json | agents, can_edit, defaults, effective, range, stored, switches | {"floors": {"T1": 0.8}, "agents": {"A01": {"T1": 0.85}}, "max_escalations": 2, "start_at_top": {...}, "shadow": {"A01": 0.1}, "calibration": {"target": 0.9, "min_count": 30}}; null puts a value bac... |
| POST | `/api/v1/models/cascade/reset` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | agents, can_edit, defaults, effective, range, stored, switches | Cascade Reset |
| GET | `/api/v1/models/clients` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | items, providers | Clients |
| PUT | `/api/v1/models/clients/{tid}` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | explicit, geo, reasons, regulated, tenant, third_party, vertex | Client Switch |
| GET | `/api/v1/models/coverage` | bearer | read | none |  | 200 401 403 429 | 200 application/json | any, live, model_backed, summary | Coverage |
| GET | `/api/v1/models/finops` | bearer |  | none |  | 200 400 401 403 429 | 200 application/json | alerts, budgets, can_edit, cascade, dims, filters, forecast, gateway_budget, groups, illustrative, me, metric, metrics, options, range, seen, totals, trend | View |
| GET | `/api/v1/models/finops/budgets` | bearer |  | none |  | 200 401 403 429 | 200 application/json | alerts, can_edit, gateway_budget, items | Budgets |
| POST | `/api/v1/models/finops/budgets` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | at, by, forecast, forecast_pct, id, level, name, pct, period, period_key, ref, scope, spent, usd | Budget Save |
| DELETE | `/api/v1/models/finops/budgets/{bid}` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | deleted | Budget Delete |
| GET | `/api/v1/models/finops/calls` | bearer |  | none |  | 200 400 401 403 429 | 200 application/json | illustrative, items, page, pages, people, size, total | One page of calls within what the caller may see; a demo presenter never sees who made them. |
| GET | `/api/v1/models/finops/cascade` | bearer |  | none |  | 200 400 401 403 429 | 200 application/json | all_t3_cost, cost, escalated, escalation_rate, hops, moves, saved, saved_share, steps, t3_price, tiers | Cascade |
| GET | `/api/v1/models/finops/forecast` | bearer |  | none |  | 200 400 401 403 429 | 200 application/json | basis, days_in_month, days_left, forecast, last_month, month, mtd, rate_per_day | Forecast |
| GET | `/api/v1/models/finops/groups` | bearer |  | none |  | 200 400 401 403 429 | 200 application/json | by, groups, items, label, other, runs_overlap, sort, total | Groups |
| GET | `/api/v1/models/finops/groups.csv` | bearer |  | none |  | 200 400 401 403 429 | 200 text/csv | file | Groups Csv |
| GET | `/api/v1/models/finops/ledger.csv` | bearer |  | none |  | 200 400 401 403 429 | 200 text/csv | file | Ledger Csv |
| GET | `/api/v1/models/gateway` | bearer | read | none |  | 200 401 403 429 | 200 application/json | agents, aliases, aws_accounts, backend, budget, can_edit, cascade, cascade_now, defaults, detail, efforts, enabled, environments, key, last_test, litellm, log, mode, modes, older_aliases, open_models, | Gateway Status |
| PUT | `/api/v1/models/gateway` | bearer | platform | handler |  | 200 202 400 401 403 422 429 | 202 application/json | held, id, kind, message, report, summary | Gateway Settings |
| GET | `/api/v1/models/gateway/logs` | bearer | platform | none |  | 200 401 403 422 429 | 200 application/json | lines | Gateway Logs |
| POST | `/api/v1/models/gateway/start` | bearer | platform | none |  | 200 401 403 409 429 | 200 application/json | backend, detail, enabled, key, last_test, litellm, log, mode, pid, restarts, started_at, state, url, warm | Gateway Start |
| POST | `/api/v1/models/gateway/stop` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | backend, detail, enabled, key, last_test, litellm, log, mode, pid, restarts, started_at, state, url, warm | Gateway Stop |
| POST | `/api/v1/models/gateway/test` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | aliases, at, detail, ok | Gateway Test |
| POST | `/api/v1/models/gateway/test/{alias}` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | alias, at, detail, ok | One short prompt through the gateway under one tier alias (a few tokens). |
| GET | `/api/v1/models/local` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | catalogue, default_url, detail, install, job, machine, mode, models, num_ctx, recommend, team_hosts, up, url, using, version, vllm_url | Local View |
| POST | `/api/v1/models/local/pull` | bearer | platform | handler |  | 200 400 401 403 409 422 429 | 200 application/json | completed, detail, model, percent, phase, started_at, status, total, url | {"model": "qwen3:4b"}: Ollama downloads the model (gigabytes; no charge). Followed on GET /local (job). |
| POST | `/api/v1/models/local/pull/cancel` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | cancelled, job | Local Pull Cancel |
| POST | `/api/v1/models/local/team-host` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | backend, detail, enabled, key, labs, last_test, litellm, log, mode, pid, restarts, started_at, state, url, warm | {"lab_id"}: point the Ollama (or vLLM) URL at a small model host lab's forwarded address on this machine. A vLLM host also becomes t1-slm (hosted_vllm/<served model>), the previous model kept as it... |
| POST | `/api/v1/models/local/test` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | at, detail, model, ok, via | {"model": "qwen3:4b"}: one short prompt to the model on this machine, directly (no gateway, no tier). |
| GET | `/api/v1/models/open` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | aliases, blocked_for, last_check, mode, models, notes, openrouter, ready, why_not | Open Models |
| POST | `/api/v1/models/openrouter/check` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | at, blocked_for, call, detail, listed, model, ok, presets | {"model": "qwen/qwen3-32b"}: OpenRouter's model list (which presets it has, their prices) and one tiny completion on that model (a fraction of a cent). |
| GET | `/api/v1/models/playground` | bearer |  | none | prompt_playground (on, platform) | 200 401 403 429 | 200 application/json | gateway, on, prompts, tiers | View |
| GET | `/api/v1/models/playground/prompts/{pid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | id, meta, parts, ref, version | Prompt |
| POST | `/api/v1/models/playground/run` | bearer |  | handler | prompt_playground (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | client, client_rules, data, part, prompt, results | Run |
| PUT | `/api/v1/models/playground/settings` | bearer |  | handler | prompt_playground (on, platform) | 200 401 403 422 429 | 200 application/json | on | Settings |
| GET | `/api/v1/models/providers/{pid}/models` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | detail, models, provider, source | Provider Models |
| POST | `/api/v1/models/providers/{pid}/test` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | at, detail, models, ok, provider | Provider Test |
| GET | `/api/v1/models/usage` | bearer | platform; read | none |  | 200 401 403 422 429 | 200 application/json | budget, by_day, by_provider, days, errors, items, total_calls, total_cost | Usage |
| POST | `/api/v1/models/use` | bearer | platform | handler |  | 200 202 400 401 403 422 429 | 202 application/json | held, id, kind, message, report, summary | {"alias": "t1-slm", "model": "ollama_chat/qwen3:4b", "keep_previous": true}: one click from the Local model and Open models tabs. Restarts a running gateway with the new route. |

## msp

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/managed-services` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | can, carry, checklist, items, overview, reviews, risks, state, tenant | Tab |
| PATCH | `/api/v1/clients/{tid}/managed-services/audit-findings/{fid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | audit_id, closed_at, control_id, created_at, created_by, csi_id, domain, domain_name, due, id, overdue, owner, problem_id, severity, status, status_name, title, updated_at | Audit Finding Update |
| POST | `/api/v1/clients/{tid}/managed-services/audit-findings/{fid}/csi` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | csi_id, finding | Audit Finding Csi |
| POST | `/api/v1/clients/{tid}/managed-services/audit-findings/{fid}/problem` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | finding, problem_id | Audit Finding Problem |
| GET | `/api/v1/clients/{tid}/managed-services/audits` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | audits, can, domains, findings, frequencies, plans, severities, statuses, summary | Audits |
| POST | `/api/v1/clients/{tid}/managed-services/audits` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | answered, completed_at, completed_by, controls, controls_total, counts, domain, domain_name, findings, id, live_score, plan_id, score, started_at, started_by, status, title, trend | Audit Start |
| GET | `/api/v1/clients/{tid}/managed-services/audits/checklists` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | domains, frameworks | Audit Checklists |
| POST | `/api/v1/clients/{tid}/managed-services/audits/plans` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 500 | 200 application/json | active, domain, domain_name, exclude, extra, frequency, frequency_name, id, next_due, overdue, owner, title, updated_at, updated_by | Audit Plan Add |
| PATCH | `/api/v1/clients/{tid}/managed-services/audits/plans/{pid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | active, domain, domain_name, exclude, extra, frequency, frequency_name, id, next_due, overdue, owner, title, updated_at, updated_by | Audit Plan Update |
| GET | `/api/v1/clients/{tid}/managed-services/audits/{aid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | answered, can, completed_at, completed_by, controls, controls_total, counts, domain, domain_name, findings, id, live_score, plan_id, score, started_at, started_by, status, title, trend | Audit Get |
| POST | `/api/v1/clients/{tid}/managed-services/audits/{aid}/complete` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | answered, completed_at, completed_by, controls, controls_total, counts, domain, domain_name, findings, id, live_score, plan_id, score, started_at, started_by, status, title, trend | Audit Complete |
| PUT | `/api/v1/clients/{tid}/managed-services/audits/{aid}/controls/{cid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | answered, completed_at, completed_by, controls, controls_total, counts, domain, domain_name, findings, id, live_score, plan_id, score, started_at, started_by, status, title, trend | Audit Record |
| GET | `/api/v1/clients/{tid}/managed-services/audits/{aid}/controls/{cid}/platform` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | available, lines, link, source, suggest, title, why | Audit Platform |
| POST | `/api/v1/clients/{tid}/managed-services/audits/{aid}/findings` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | audit_id, closed_at, control_id, created_at, created_by, csi_id, domain, domain_name, due, id, overdue, owner, problem_id, severity, status, status_name, title, updated_at | Audit Finding Add |
| GET | `/api/v1/clients/{tid}/managed-services/baselines` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | baselines, can, default, has_study, metrics, periods, steady | Baselines |
| POST | `/api/v1/clients/{tid}/managed-services/baselines` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, figures, id, name, note, pack_default, period_end, period_start, services, source, towers, trigger | Baseline Freeze |
| GET | `/api/v1/clients/{tid}/managed-services/baselines/{bid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, figures, id, name, note, pack_default, period_end, period_start, services, source, towers, trigger | Baseline Get |
| PATCH | `/api/v1/clients/{tid}/managed-services/baselines/{bid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, figures, id, name, note, pack_default, period_end, period_start, services, source, towers, trigger | Baseline Update |
| GET | `/api/v1/clients/{tid}/managed-services/baselines/{bid}/variance` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | baseline, definitions, partial, period, period_end, period_start, rows, services, towers | Baseline Variance |
| POST | `/api/v1/clients/{tid}/managed-services/carry/knowledge` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | already, answers, drafts | Carry Knowledge |
| POST | `/api/v1/clients/{tid}/managed-services/carry/risks` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | added, already | Carry Risks |
| PUT | `/api/v1/clients/{tid}/managed-services/checklist/{item}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | at, by, done, note | Checklist |
| GET | `/api/v1/clients/{tid}/managed-services/comms-templates` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | can, channels, history, recent, templates, version | Comms Templates |
| DELETE | `/api/v1/clients/{tid}/managed-services/comms-templates/{tpl}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | audience, body, context, context_name, customised, default_body, default_subject, fields, id, name, stage, subject, updated_at, updated_by | Comms Template Reset |
| PUT | `/api/v1/clients/{tid}/managed-services/comms-templates/{tpl}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | audience, body, context, context_name, customised, default_body, default_subject, fields, id, name, stage, subject, updated_at, updated_by | Comms Template Edit |
| POST | `/api/v1/clients/{tid}/managed-services/comms-templates/{tpl}/preview` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | html, missing, subject, template, text | Comms Template Preview |
| POST | `/api/v1/clients/{tid}/managed-services/comms-templates/{tpl}/send` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | id, results, sent_to | Comms Template Send |
| GET | `/api/v1/clients/{tid}/managed-services/dr` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | can, drill_types, drills, fallback, phases, plans, readiness, strategies, tiers | Dr |
| PATCH | `/api/v1/clients/{tid}/managed-services/dr/drills/{did}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | achieved_rpo_min, achieved_rto_min, created_by, done_at, id, issues, plan_id, result, result_name, rpo_met, rpo_target, rto_met, rto_target, scheduled_for, service_name, signed_off_at, signed_off_by,  | Dr Drill Update |
| POST | `/api/v1/clients/{tid}/managed-services/dr/drills/{did}/signoff` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | achieved_rpo_min, achieved_rto_min, created_by, done_at, id, issues, plan_id, result, result_name, rpo_met, rpo_target, rto_met, rto_target, scheduled_for, service_name, signed_off_at, signed_off_by,  | Dr Drill Signoff |
| POST | `/api/v1/clients/{tid}/managed-services/dr/plans` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | active, dependencies, dr_site, drills, id, in_cmdb, notes, owners, primary_site, readiness, readiness_name, recent_days, rpo_min, rto_min, service_id, service_name, simulations, steps, strategy, strat | Dr Plan Add |
| GET | `/api/v1/clients/{tid}/managed-services/dr/plans/{pid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | active, can, dependencies, dr_site, drills, id, in_cmdb, notes, owners, primary_site, readiness, readiness_name, recent_days, rpo_min, rto_min, service_id, service_name, simulations, steps, strategy,  | Dr Plan |
| PATCH | `/api/v1/clients/{tid}/managed-services/dr/plans/{pid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | active, dependencies, dr_site, drills, id, in_cmdb, notes, owners, primary_site, readiness, readiness_name, recent_days, rpo_min, rto_min, service_id, service_name, simulations, steps, strategy, strat | Dr Plan Update |
| POST | `/api/v1/clients/{tid}/managed-services/dr/plans/{pid}/drills` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | achieved_rpo_min, achieved_rto_min, created_by, done_at, id, issues, plan_id, result, result_name, rpo_met, rpo_target, rto_met, rto_target, scheduled_for, service_name, signed_off_at, signed_off_by,  | Dr Drill Add |
| POST | `/api/v1/clients/{tid}/managed-services/dr/plans/{pid}/simulate` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | drill, job | Dr Simulate |
| GET | `/api/v1/clients/{tid}/managed-services/escalation` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | at, can, channels, contact_keys, last_saved, lines, notes, on_call, priorities, rows, teams, towers, value | Escalation |
| PUT | `/api/v1/clients/{tid}/managed-services/escalation` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | at, channels, contact_keys, last_saved, lines, notes, on_call, priorities, rows, teams, towers, value | Escalation Save |
| GET | `/api/v1/clients/{tid}/managed-services/escalation/history` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | versions | Escalation History |
| GET | `/api/v1/clients/{tid}/managed-services/escalation/lookup` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | row | Escalation Lookup |
| GET | `/api/v1/clients/{tid}/managed-services/knowledge-base` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | items, total | Knowledge Base |
| GET | `/api/v1/clients/{tid}/managed-services/raci` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | can, letters, matrix, rules, saved, templates, towers, updated_at, updated_by, version | Raci |
| PUT | `/api/v1/clients/{tid}/managed-services/raci` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | letters, matrix, rules, saved, templates, towers, updated_at, updated_by, version | Raci Save |
| GET | `/api/v1/clients/{tid}/managed-services/raci.csv` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/csv | file | Raci Csv |
| GET | `/api/v1/clients/{tid}/managed-services/raci.xlsx` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | file | Raci Xlsx |
| GET | `/api/v1/clients/{tid}/managed-services/raci/history` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | versions | Raci History |
| GET | `/api/v1/clients/{tid}/managed-services/raci/history/{ver}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | changes, note, saved_at, saved_by, value, version | Raci Version |
| POST | `/api/v1/clients/{tid}/managed-services/raci/history/{ver}/restore` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | letters, matrix, rules, saved, templates, towers, updated_at, updated_by, version | Raci Restore |
| POST | `/api/v1/clients/{tid}/managed-services/raci/template` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | letters, matrix, rules, saved, templates, towers, updated_at, updated_by, version | Raci Template |
| GET | `/api/v1/clients/{tid}/managed-services/reviews` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | meetings, months, quarters | Reviews |
| POST | `/api/v1/clients/{tid}/managed-services/reviews/meetings` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | attendees, created_at, created_by, date, id, kind, notes, period, status, updated_at, updated_by | Meeting Add |
| PATCH | `/api/v1/clients/{tid}/managed-services/reviews/meetings/{mid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | attendees, created_at, created_by, date, id, kind, notes, period, status, updated_at, updated_by | Meeting Update |
| GET | `/api/v1/clients/{tid}/managed-services/reviews/{period}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | automation, baseline, changes, client, credits, csi, drivers, end, generated_at, kind, knowledge, meetings, partial, period, preventive, problems, register, risks, sla, start, steady, summary, team, t | Review |
| GET | `/api/v1/clients/{tid}/managed-services/reviews/{period}.docx` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/vnd.openxmlformats-officedocument.wordprocessingml.document | file | The pack as a Word document on A4. |
| GET | `/api/v1/clients/{tid}/managed-services/reviews/{period}.html` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/html | file | The pack as one printable page: inline styles only, no script, nothing loaded from elsewhere. |
| GET | `/api/v1/clients/{tid}/managed-services/reviews/{period}.md` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/markdown | file | Review Md |
| GET | `/api/v1/clients/{tid}/managed-services/reviews/{period}.pptx` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/vnd.openxmlformats-officedocument.presentationml.presentation | file | The pack as a short deck: 16:9, editable tables, bar charts as shapes. |
| GET | `/api/v1/clients/{tid}/managed-services/reviews/{period}.xlsx` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | file | Review Xlsx |
| GET | `/api/v1/clients/{tid}/managed-services/risk-signals` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | at, checked, note, signals | Risk Signals |
| GET | `/api/v1/clients/{tid}/managed-services/risks` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | risks | Risks |
| POST | `/api/v1/clients/{tid}/managed-services/risks` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, id, mitigation, origin, owner, severity, source_ref, status, text, tower, tower_name, updated_at, updated_by | Risk Add |
| PATCH | `/api/v1/clients/{tid}/managed-services/risks/{rid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, id, mitigation, origin, owner, severity, source_ref, status, text, tower, tower_name, updated_at, updated_by | Risk Update |
| GET | `/api/v1/clients/{tid}/managed-services/service-health` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | can, contrast, counts, fallback, month, names, notes, services | Service Health |
| GET | `/api/v1/clients/{tid}/managed-services/service-health/availability` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | basis, estimate, month, partial, services | Service Availability |
| GET | `/api/v1/clients/{tid}/managed-services/service-health/{sid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | criticality, id, impact, incidents, last_30_days, name, names, reasons, shared, status, status_name, timeline, timeline_days, tree, tree_cut | Service Detail |
| POST | `/api/v1/clients/{tid}/managed-services/steady/start` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | baseline, since, skipped, started | Steady Start |
| POST | `/api/v1/clients/{tid}/managed-services/steady/stop` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | stopped | Steady Stop |
| GET | `/api/v1/clients/{tid}/managed-services/team` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | at, by, calendar, can, definitions, end, groups, kind, partial, period, periods, settings, skills, sources, start, study, tenant, total, trend, unmatched | Team |
| POST | `/api/v1/clients/{tid}/managed-services/team/import/{kind}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | added, changed, dry_run, first, kind, last, ok, refusals, refused, rows | Import Csv |
| GET | `/api/v1/clients/{tid}/managed-services/team/imports` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | imports | Import Log |
| DELETE | `/api/v1/clients/{tid}/managed-services/team/imports/{bid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | batch, tickets, time_rows | Import Delete |
| GET | `/api/v1/clients/{tid}/managed-services/team/people` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | end, note, over_pct, partial, people, period, rank_people, start, under_pct | People |
| POST | `/api/v1/clients/{tid}/managed-services/team/purge` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | before, tickets, time_rows | Purge |
| GET | `/api/v1/clients/{tid}/managed-services/team/report/{period}.csv` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/csv | file | Report Csv |
| GET | `/api/v1/clients/{tid}/managed-services/team/report/{period}.html` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/html | file | Report Html |
| GET | `/api/v1/clients/{tid}/managed-services/team/report/{period}.xlsx` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | file | Report Xlsx |
| GET | `/api/v1/clients/{tid}/managed-services/team/roster` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | can, categories, people, shifts, towers | Roster |
| POST | `/api/v1/clients/{tid}/managed-services/team/roster` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | aliases, email, end, hours_week, id, name, pkey, role, shift, source, start, team, tower, updated_at, updated_by | Roster Add |
| POST | `/api/v1/clients/{tid}/managed-services/team/roster/seed` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | added, already | Roster Seed |
| DELETE | `/api/v1/clients/{tid}/managed-services/team/roster/{rid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | removed, time_rows_deleted | Roster Remove |
| PATCH | `/api/v1/clients/{tid}/managed-services/team/roster/{rid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | aliases, email, end, hours_week, id, name, pkey, role, shift, source, start, team, tower, updated_at, updated_by | Roster Update |
| PUT | `/api/v1/clients/{tid}/managed-services/team/settings` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | min_group, over_pct, productive, rank_people, retention_months, teams, under_pct | Put Settings |
| POST | `/api/v1/clients/{tid}/managed-services/team/sync` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 502 | 200 application/json | at, batch, notes, since, skipped, skipped_why, system, tickets, tickets_added, tickets_updated, time_rows, until | Sync |
| GET | `/api/v1/clients/{tid}/managed-services/war-rooms` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | cadence, can, can_open, priorities, rooms | War Rooms |
| POST | `/api/v1/clients/{tid}/managed-services/war-rooms` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, checklist, contacts, kinds, mi, progress, role_names, roles, sla, stakeholders, timeline, updates, war_room | War Room Open |
| GET | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, can, checklist, contacts, kinds, mi, progress, role_names, roles, sla, stakeholders, timeline, updates, war_room | War Room |
| PATCH | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, checklist, contacts, kinds, mi, progress, role_names, roles, sla, stakeholders, timeline, updates, war_room | War Room Update |
| PUT | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}/checklist/{item}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, checklist, contacts, kinds, mi, progress, role_names, roles, sla, stakeholders, timeline, updates, war_room | War Room Check |
| POST | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}/close` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, checklist, contacts, kinds, mi, progress, role_names, roles, sla, stakeholders, timeline, updates, war_room | War Room Close |
| POST | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}/entries` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, checklist, contacts, kinds, mi, progress, role_names, roles, sla, stakeholders, timeline, updates, war_room | War Room Entry |
| POST | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}/entries/{eid}/done` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, checklist, contacts, kinds, mi, progress, role_names, roles, sla, stakeholders, timeline, updates, war_room | War Room Action Done |
| POST | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}/page` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, checklist, contacts, kinds, mi, progress, role_names, roles, sla, stakeholders, timeline, updates, war_room | War Room Page |
| POST | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}/page/ack` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, checklist, contacts, kinds, mi, progress, role_names, roles, sla, stakeholders, timeline, updates, war_room | War Room Page Ack |
| POST | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}/resolve` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, checklist, contacts, kinds, mi, progress, role_names, roles, sla, stakeholders, timeline, updates, war_room | War Room Resolve |
| POST | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}/roles` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, checklist, contacts, kinds, mi, progress, role_names, roles, sla, stakeholders, timeline, updates, war_room | War Room Role |
| POST | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}/runs` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, checklist, contacts, kinds, mi, progress, role_names, roles, sla, stakeholders, timeline, updates, war_room | War Room Link |
| POST | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}/update/preview` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | html, missing, subject, template, text | War Room Preview |
| POST | `/api/v1/clients/{tid}/managed-services/war-rooms/{mi}/update/send` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | id, results, sent_to | War Room Send |
| GET | `/api/v1/msp` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | at, cab_open, cab_undecided, channels, csi, handover_last, handovers_waiting, help_knowledge, kb, loop, major_open, major_overdue, pages_open, problem_candidates, sla, tenant | Overview |
| GET | `/api/v1/msp/cab` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of values | Cabs |
| POST | `/api/v1/msp/cab` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | agenda, created_at, created_by, decisions, horizon_days, id, meets_at, minutes, seq, state, status, tenant_id, updated_at | Cab Open |
| GET | `/api/v1/msp/cab/agenda` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | conflicts, end, for_information, items, note, start | Cab Agenda |
| GET | `/api/v1/msp/cab/{cid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | agenda, created_at, created_by, decisions, horizon_days, id, meets_at, minutes, seq, state, status, tenant_id, updated_at | Cab |
| POST | `/api/v1/msp/cab/{cid}/close` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | agenda, created_at, created_by, decisions, horizon_days, id, meets_at, minutes, seq, state, status, tenant_id, updated_at | Cab Close |
| POST | `/api/v1/msp/cab/{cid}/decide` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | agenda, created_at, created_by, decisions, horizon_days, id, meets_at, minutes, seq, state, status, tenant_id, updated_at | Cab Decide |
| GET | `/api/v1/msp/config` | bearer | write_settings | none |  | 200 401 403 422 429 | 200 application/json | calendars, can_edit, desk, escalation, ola, rotas, settings, shifts, sla | Get Config |
| PUT | `/api/v1/msp/config/{kind}` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | comms_every_min, csi_min_hours, kb_review_days, kb_stale_days, recurrence, recurrence_days, sla_alerts | Put Config |
| GET | `/api/v1/msp/csi` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | items, summary | Csi |
| POST | `/api/v1/msp/csi` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | benefit, created_at, created_by, detail, due, fingerprint, history, id, owner, priority, seq, source, source_ref, status, tenant_id, title, updated_at | Csi Add |
| POST | `/api/v1/msp/csi/scan` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | by_source, created, found, skipped | Csi Scan |
| PATCH | `/api/v1/msp/csi/{cid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | benefit, created_at, created_by, detail, due, fingerprint, history, id, owner, priority, seq, source, source_ref, status, tenant_id, title, updated_at | Csi Update |
| GET | `/api/v1/msp/handovers` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of values | Handovers |
| POST | `/api/v1/msp/handovers` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | ack_note, acked_at, acked_by, created_at, created_by, id, incoming_lead, markdown, notes, outgoing_lead, report, sent, seq, shift, shift_end, shift_start, status, team, team_name, tenant_id, updated_a | Build Handover |
| GET | `/api/v1/msp/handovers/{hid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | ack_note, acked_at, acked_by, created_at, created_by, id, incoming_lead, markdown, notes, outgoing_lead, report, sent, seq, shift, shift_end, shift_start, status, team, team_name, tenant_id, updated_a | Handover |
| GET | `/api/v1/msp/handovers/{hid}.md` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/markdown | file | Handover Md |
| POST | `/api/v1/msp/handovers/{hid}/ack` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | ack_note, acked_at, acked_by, created_at, created_by, id, incoming_lead, markdown, notes, outgoing_lead, report, sent, seq, shift, shift_end, shift_start, status, team, team_name, tenant_id, updated_a | Ack Handover |
| POST | `/api/v1/msp/handovers/{hid}/send` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | ack_note, acked_at, acked_by, created_at, created_by, id, incoming_lead, markdown, notes, outgoing_lead, report, sent, seq, shift, shift_end, shift_start, status, team, team_name, tenant_id, updated_a | Send Handover |
| GET | `/api/v1/msp/knowledge` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | articles, help | Knowledge |
| POST | `/api/v1/msp/knowledge` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | author, body, ci, created_at, fingerprint, help_doc, history, id, last_used_at, published_at, retired_reason, review_due, reviewer, seq, source, source_ref, status, tags, task_id, tenant_id, title, up | Knowledge Add |
| POST | `/api/v1/msp/knowledge/drafts` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created, groups | Knowledge Drafts |
| GET | `/api/v1/msp/knowledge/search` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of values | Knowledge Search |
| GET | `/api/v1/msp/knowledge/{aid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | author, body, ci, created_at, fingerprint, help_doc, history, id, last_used_at, published_at, retired_reason, review_due, reviewer, seq, source, source_ref, status, tags, task_id, tenant_id, title, up | Article |
| PATCH | `/api/v1/msp/knowledge/{aid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | author, body, ci, created_at, fingerprint, help_doc, history, id, last_used_at, published_at, retired_reason, review_due, reviewer, seq, source, source_ref, status, tags, task_id, tenant_id, title, up | Article Edit |
| POST | `/api/v1/msp/knowledge/{aid}/{action}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | author, body, ci, created_at, fingerprint, help_doc, history, id, last_used_at, published_at, retired_reason, review_due, reviewer, seq, source, source_ref, status, tags, task_id, tenant_id, title, up | Article Action |
| POST | `/api/v1/msp/known-errors/{kid}/retire` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | ci, created_at, created_by, id, kb_id, permanent_fix, problem_id, root_cause, seq, status, symptoms, task_id, tenant_id, title, updated_at, workaround | Retire Known Error |
| GET | `/api/v1/msp/major` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of values | Majors |
| POST | `/api/v1/msp/major` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | bridge, cis, client, comms, created_by, due, duration_s, evh_incident_id, has_pir, id, lab_ids, msp, next_update_at, opened_at, pir, resolution, resolved_at, seq, services, severity, source, status, s | Declare |
| GET | `/api/v1/msp/major/{mid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | bridge, cis, client, comms, created_by, due, duration_s, evh_incident_id, has_pir, id, lab_ids, msp, next_update_at, opened_at, pir, resolution, resolved_at, seq, services, severity, source, status, s | Major |
| POST | `/api/v1/msp/major/{mid}/drafts` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, id, kind, result, sent_at, sent_by, sent_to, stage, text | Draft |
| POST | `/api/v1/msp/major/{mid}/drafts/{did}/send` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, created_by, id, kind, result, sent_at, sent_by, sent_to, stage, text | Send Draft |
| POST | `/api/v1/msp/major/{mid}/notes` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | at, by, text | Mi Note |
| POST | `/api/v1/msp/major/{mid}/problem` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | csi, existing, problem_id | Mi Problem |
| POST | `/api/v1/msp/major/{mid}/resolve` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | bridge, cis, client, comms, created_by, due, duration_s, evh_incident_id, has_pir, id, lab_ids, msp, next_update_at, opened_at, pir, resolution, resolved_at, seq, services, severity, source, status, s | Mi Resolve |
| POST | `/api/v1/msp/major/{mid}/roster` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | array of by, contact, joined_at, left_at, name, role | Roster |
| PUT | `/api/v1/msp/major/{mid}/stakeholders` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | array of string | Mi Stakeholders |
| GET | `/api/v1/msp/oncall` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | channels, matrix, teams | Oncall |
| GET | `/api/v1/msp/pages` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of values | Pages |
| POST | `/api/v1/msp/pages` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | acked_at, acked_by, created_at, created_by, id, level, levels, next_at, notified, priority, seq, service, source, source_ref, status, summary, tenant_id, updated_at | Page |
| POST | `/api/v1/msp/pages/{pid}/{action}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | acked_at, acked_by, created_at, created_by, id, level, levels, next_at, notified, priority, seq, service, source, source_ref, status, summary, tenant_id, updated_at | Page Action |
| GET | `/api/v1/msp/problems` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | candidates, known_errors, problems | Problems |
| POST | `/api/v1/msp/problems/promote` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | candidate, problem_id | Promote |
| POST | `/api/v1/msp/problems/{pid}/known-error` | bearer |  | handler |  | 200 400 401 403 404 405 409 422 429 | 200 application/json | ci, created_at, created_by, id, kb_id, permanent_fix, problem_id, root_cause, seq, status, symptoms, task_id, tenant_id, title, updated_at, workaround | Known Error |
| GET | `/api/v1/msp/problems/{pid}/rca` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Rca |
| POST | `/api/v1/msp/problems/{pid}/rca` | bearer |  | none |  | 200 400 401 403 404 405 409 422 429 | 200 application/json | created_at, drafted_by, facts, fishbone, five_whys, problem_id, review_note, reviewed_at, reviewed_by, status, summary, tenant_id, updated_at | Rca Draft |
| POST | `/api/v1/msp/problems/{pid}/rca/review` | bearer |  | handler |  | 200 400 401 403 404 405 409 422 429 | 200 application/json | created_at, drafted_by, facts, fishbone, five_whys, problem_id, review_note, reviewed_at, reviewed_by, status, summary, tenant_id, updated_at | Rca Review |
| GET | `/api/v1/msp/reviews` | bearer | read | none |  | 200 401 403 429 | 200 application/json | months | Review Months |
| GET | `/api/v1/msp/reviews/{month}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | automation, changes, client, credits, csi, drivers, end, generated_at, month, partial, problems, risks, sla, start, summary, tenant, volumes | Review |
| GET | `/api/v1/msp/reviews/{month}.md` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/markdown | file | Review Md |
| GET | `/api/v1/msp/reviews/{month}.xlsx` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | file | Review Xlsx |
| GET | `/api/v1/msp/sla` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | assumptions, at, credits, end, missed, name, ola, overall, priorities, start, tenant | Sla |
| GET | `/api/v1/msp/sla/open` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | array of values | Sla Open |
| GET | `/api/v1/msp/standard-changes` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of values | Std Changes |
| POST | `/api/v1/msp/standard-changes/apply` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | risk, status, template, window_id | Std Apply |
| POST | `/api/v1/msp/standard-changes/propose` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | groups, proposed | Std Propose |
| POST | `/api/v1/msp/standard-changes/{sid}/{action}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | approved_at, approved_by, created_at, created_by, evidence, id, match, seq, status, tenant_id, title, updated_at, uses | Std Set |
| POST | `/api/v1/msp/tick` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | at, handovers, knowledge, majors, pages, sla_alerts, team_retention | Tick |

## netops

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/netops/labs` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of values | Labs |
| POST | `/api/v1/netops/labs/{lid}/automations` | bearer |  | handler |  | 200 401 403 404 405 409 422 429 | 200 application/json | lab, runs | The team automations against the lab's routers now (live through the tools VM when it can, else simulated). |
| GET | `/api/v1/netops/labs/{lid}/cisco-plan` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Cisco Plan |
| POST | `/api/v1/netops/labs/{lid}/cisco-plan` | bearer |  | none |  | 200 401 403 404 405 409 422 429 | 200 application/json | lab, plan, recorded | Terms accepted outside the console (portal, CLI): record the plan they cover so the routers stage can build. Nothing is accepted here; the Labs page's Marketplace action accepts terms. |
| POST | `/api/v1/netops/labs/{lid}/diagnose` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | A fixed, read-only reachability check from the lab's tools VM to its routers (addresses, routes, ping, TCP 22). No input reaches the VM. fix=probe-route first moves the probe address off the LAN ro... |
| GET | `/api/v1/netops/labs/{lid}/sequence` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | (empty object) | Get Sequence |
| POST | `/api/v1/netops/labs/{lid}/sequence` | bearer |  | handler |  | 200 401 403 404 405 409 422 429 | 200 application/json | current, finished_at, lab, name, scenario, simulated_lab, started_at, status, steps | Start Sequence |
| POST | `/api/v1/netops/labs/{lid}/sequence/stop` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Stop Sequence |
| GET | `/api/v1/netops/usecases` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | blueprint, cloud, counts, scenarios, sequence, sheets, total, usecases | Usecases |
| POST | `/api/v1/netops/usecases/{uc_id}/simulate` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | act, mode, outcome, run_id, stages, task, usecase | Simulate |

## nettwin

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/netops/labs/{lid}/twin` | bearer |  | none | network_twin (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | bgp, cloud, fidelity, fix_preview, flows, has_baseline, intents, lab, meta, neighbours, ospf, path_checks, proofs, root_cause, routes, simulated, snapshot, snapshots, state_source, summary, topology,  | Twin |
| POST | `/api/v1/netops/labs/{lid}/twin/attack` | bearer |  | handler | network_twin (on, platform) | 200 400 401 403 404 405 409 422 429 | 200 application/json | count, devices, dst, engine, label, port, protected, proto, proved, snapshot, verdict, zones | Can anything in these zones reach dst? zones: ids from GET twin's `zones`; sources: CIDRs as one more zone. |
| GET | `/api/v1/netops/labs/{lid}/twin/diff` | bearer |  | none | network_twin (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | a, b, bgp, cloud, config, count, devices, flows, interfaces, ospf, routes, tunnels | Diff |
| GET | `/api/v1/netops/labs/{lid}/twin/hygiene` | bearer |  | none | network_twin (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | engine, label, loops, proved, snapshot, unreachable_lines, verdict | Hygiene |
| POST | `/api/v1/netops/labs/{lid}/twin/impact` | bearer |  | handler | network_twin (on, platform) | 200 400 401 403 404 405 409 422 429 | 200 application/json | applied, backend, backend_note, control_plane, fidelity, flows, state_source, summary, verdict | Impact |
| GET | `/api/v1/netops/labs/{lid}/twin/intents` | bearer |  | none | network_twin (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | examples, names, policies | The lab's intent policies with the result of the last check (each snapshot checks them), the names a policy may use, and examples. |
| POST | `/api/v1/netops/labs/{lid}/twin/intents` | bearer |  | handler | network_twin (on, platform) | 200 400 401 403 404 405 409 422 429 | 200 application/json | alert, checked_at, created_at, created_by, detail, enabled, id, lab_id, now, reads_as, status, text | Intents Add |
| POST | `/api/v1/netops/labs/{lid}/twin/intents/preview` | bearer |  | handler | network_twin (on, platform) | 200 400 401 403 404 405 409 422 429 | 200 application/json | broken_at, checked, pairs, path, reads_as, reason, status, text, trace | How the twin reads a policy and whether it holds now, without keeping it. |
| DELETE | `/api/v1/netops/labs/{lid}/twin/intents/{iid}` | bearer |  | none | network_twin (on, platform) | 200 401 403 404 405 409 422 429 | 200 application/json | deleted | Intents Delete |
| PUT | `/api/v1/netops/labs/{lid}/twin/intents/{iid}` | bearer |  | handler | network_twin (on, platform) | 200 400 401 403 404 405 409 422 429 | 200 application/json | alert, checked_at, created_at, created_by, detail, enabled, id, lab_id, status, text | Intents Switch |
| POST | `/api/v1/netops/labs/{lid}/twin/path` | bearer |  | handler | network_twin (on, platform) | 200 400 401 403 404 405 409 422 429 | 200 application/json | backend, backend_note, blocked_at, cloud, devices, dst, firewall, hops, kind, nat, path, port, proto, reachable, reason, src, state_source, verdict, via_tunnel | Path |
| POST | `/api/v1/netops/labs/{lid}/twin/paths` | bearer |  | handler | network_twin (on, platform) | 200 400 401 403 404 405 409 422 429 | 200 application/json | delivered, devices, dropped, dst, engine, label, paths, port, proto, proved, snapshot, src, start, verdict | Every path a packet from src to dst can take: Batfish's reachability with all traces, or the tracer's one path. |
| GET | `/api/v1/netops/labs/{lid}/twin/schedule` | bearer |  | none | network_twin (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | every_min, last_error, last_outcome, last_run, last_snapshot, next_due, on, platform_on, reads, running | Schedule Get |
| PUT | `/api/v1/netops/labs/{lid}/twin/schedule` | bearer |  | handler | network_twin (on, platform) | 200 400 401 403 404 405 409 422 429 | 200 application/json | every_min, last_error, last_outcome, last_run, last_snapshot, next_due, on, platform_on, reads, running | Switch a lab's schedule on or off, or change how often it reads (5 to 1440 minutes). Audited. |
| GET | `/api/v1/netops/labs/{lid}/twin/snapshots` | bearer |  | none | network_twin (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | array of actor, baseline, id, lab_id, label, source, summary, taken_at | Snapshots |
| POST | `/api/v1/netops/labs/{lid}/twin/snapshots` | bearer |  | handler | network_twin (on, platform) | 200 401 403 404 405 409 422 429 | 200 application/json | actor, baseline, id, intents, lab_id, label, overlay, raw, source, summary, taken_at | Take |
| PUT | `/api/v1/netops/labs/{lid}/twin/snapshots/{sid}/baseline` | bearer |  | none | network_twin (on, platform) | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Make Baseline |
| GET | `/api/v1/netops/labs/{lid}/twin/snapshots/{sid}/raw` | bearer |  | none | network_twin (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | aws, kind, lab, note, outputs, router_instances, routers, taken_at, vpc_id | What a snapshot read, as kept (secrets were masked on the tools VM): saved into samples/, it replaces a composed sample with a captured one. |
| GET | `/api/v1/netops/labs/{lid}/twin/timeline` | bearer |  | none | network_twin (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | timeline | The snapshots newest first, each with what changed since the one before (kept when it was taken), its flows and its policies: the diff timeline. Open one pair with GET .../twin/diff?a=<since>&b=<id>. |
| GET | `/api/v1/netops/twin/tools` | bearer |  | none |  | 200 401 403 429 | 200 application/json | instructions, tools | The network twin's read-only tools, as MCP's tools/list gives them. |
| POST | `/api/v1/netops/twin/tools/call` | bearer |  | handler | network_twin (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | content, isError | One tools/call ({name, arguments}): the same checks and answers as the card's routes, as MCP's CallToolResult. A refusal the caller can correct (a bad argument, no such lab or snapshot, the switch... |

## observability

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/observability` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | event_hub, issues, labs, pane, poll_every_s, race, recent, sources | Overview |
| POST | `/api/v1/observability/cloudwatch/logs` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 502 | 200 application/json | fields, limit, minutes, query_id, region, rows, statistics, status | Cloudwatch Logs |
| GET | `/api/v1/observability/cloudwatch/metrics` | bearer | labs | none |  | 200 400 401 403 404 409 422 429 502 | 200 application/json | alarm, history, issue, minutes, namespace, region, resource, series | Cloudwatch Metrics |
| GET | `/api/v1/observability/issues` | bearer | labs | none |  | 200 401 403 422 429 | 200 application/json | array of values | Issues |
| GET | `/api/v1/observability/jobs/{jid}` | bearer | labs | none |  | 200 401 403 404 409 422 429 | 200 application/json | action, created_at, finished_at, id, lab_id, log, offset, requested_by, result, started_at, status | Job |
| PUT | `/api/v1/observability/labs/{lid}/lead` | bearer | labs | handler |  | 200 401 403 404 405 409 422 429 | 200 application/json | lab_id, lead | Lead |
| DELETE | `/api/v1/observability/labs/{lid}/newrelic` | bearer | labs | none |  | 200 401 403 404 405 409 422 429 | 200 application/json | action, created_at, finished_at, id, lab_id, log, offset, requested_by, result, started_at, status | Disconnect |
| POST | `/api/v1/observability/labs/{lid}/newrelic` | bearer | labs | none |  | 200 401 403 404 405 409 422 429 | 200 application/json | action, created_at, finished_at, id, lab_id, log, offset, requested_by, result, started_at, status | Connect |
| GET | `/api/v1/observability/pane` | bearer | labs | none |  | 200 401 403 422 429 | 200 application/json | cloud, clouds, items, state | Pane |
| POST | `/api/v1/observability/poll` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | azure-monitor, cloudwatch | Poll |
| GET | `/api/v1/observability/race` | bearer | labs | none |  | 200 401 403 422 429 | 200 application/json | array of values | Race |
| GET | `/api/v1/observability/sources` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | array of configured, connector, event_source, id, keys, keys_missing, keys_set, last_poll, name, open, region, secret_keys, seen, signup, status, stored_keys, used_for | Sources |
| DELETE | `/api/v1/observability/sources/{iid}/keys` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | configured, id, stored_keys | Clear Keys |
| PUT | `/api/v1/observability/sources/{iid}/keys` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | configured, id, keys_missing, stored_keys | Set Keys |
| POST | `/api/v1/observability/sources/{iid}/test` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | detail, ok | Test |

## offerings

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/offerings` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can_manage, offerings, on, switch | Offerings |
| GET | `/api/v1/clients/{tid}/offerings/{oid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | app, can_manage, content, content_source, id, limits, name | Offering |
| GET | `/api/v1/clients/{tid}/offerings/{oid}/app` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 text/html | text | App |
| POST | `/api/v1/clients/{tid}/offerings/{oid}/app-link` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | expires_in, url | App Link |
| DELETE | `/api/v1/clients/{tid}/offerings/{oid}/bundle` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | removed | Bundle Remove |
| PUT | `/api/v1/clients/{tid}/offerings/{oid}/bundle` | bearer |  | none |  | 200 400 401 403 404 413 422 429 | 200 application/json | name, saved, sha256, size | Bundle Put |
| DELETE | `/api/v1/clients/{tid}/offerings/{oid}/content` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | reset | Content Reset |
| PUT | `/api/v1/clients/{tid}/offerings/{oid}/content` | bearer |  | none |  | 200 400 401 403 404 413 422 429 | 200 application/json | agents, format, moments, saved, sections, tiers | Content Put |

## patching

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/patching` | bearer | decide; labs; write_settings | none |  | 200 401 403 404 409 422 429 | 200 application/json | backup_methods, can, defaults, emergencies, lifecycle_checked, sla, sources, switches | View |
| GET | `/api/v1/clients/{tid}/patching/campaigns` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | campaigns | Campaigns |
| POST | `/api/v1/clients/{tid}/patching/campaigns` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 502 | 200 application/json (not captured) | (not captured) | Create |
| GET | `/api/v1/clients/{tid}/patching/campaigns/{cid}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Campaign |
| POST | `/api/v1/clients/{tid}/patching/campaigns/{cid}/cancel` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Cancel |
| GET | `/api/v1/clients/{tid}/patching/campaigns/{cid}/evidence.csv` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Evidence |
| POST | `/api/v1/clients/{tid}/patching/campaigns/{cid}/halt` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Halt |
| POST | `/api/v1/clients/{tid}/patching/campaigns/{cid}/resume` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Resume |
| POST | `/api/v1/clients/{tid}/patching/campaigns/{cid}/rollback` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Rollback |
| POST | `/api/v1/clients/{tid}/patching/campaigns/{cid}/start` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Start |
| POST | `/api/v1/clients/{tid}/patching/campaigns/{cid}/submit` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Submit |
| GET | `/api/v1/clients/{tid}/patching/config` | bearer |  | none |  | 200 400 401 403 404 409 422 429 502 | 200 application/json | accounts, baselines, patch_groups, proposed, source, windows | Config |
| POST | `/api/v1/clients/{tid}/patching/emergency` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 502 | 200 application/json (not captured) | (not captured) | The fast track: an emergency campaign for one CVE across the estate, made and submitted in one step. |
| GET | `/api/v1/clients/{tid}/patching/estate` | bearer |  | none |  | 200 400 401 403 404 409 422 429 502 | 200 application/json | environments, os, rows, total | Estate |
| GET | `/api/v1/clients/{tid}/patching/reports/compliance` | bearer |  | none |  | 200 400 401 403 404 409 422 429 502 | 200 application/json | as_of, by_account, by_environment, by_os, by_patch_group, exceptions, exceptions_total, kind, month, rows, simulated, sla, source, stale_days, totals | Compliance |
| GET | `/api/v1/clients/{tid}/patching/reports/compliance.csv` | bearer |  | none |  | 200 400 401 403 404 409 422 429 502 | 200 text/csv | file | Compliance Csv |
| GET | `/api/v1/clients/{tid}/patching/reports/os` | bearer |  | none |  | 200 400 401 403 404 409 422 429 502 | 200 application/json | as_of, families, kind, lifecycle, noncompliant, noncompliant_total, rows, simulated, source, totals | Os Currency |
| GET | `/api/v1/clients/{tid}/patching/reports/os.csv` | bearer |  | none |  | 200 400 401 403 404 409 422 429 502 | 200 text/csv | file | Os Csv |
| POST | `/api/v1/clients/{tid}/patching/reports/save` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 502 | 200 application/json | id, kind, month | Save Report |
| GET | `/api/v1/clients/{tid}/patching/reports/saved` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | reports | Saved |
| POST | `/api/v1/clients/{tid}/patching/sim/reset` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | reset | Sim Reset |

## pins

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/me/pins` | bearer | read | none | pinned_pages (on, client) | 200 401 403 429 | 200 application/json | hidden, max, on, pins | Get Pins |
| PATCH | `/api/v1/me/pins` | bearer | read | handler | pinned_pages (on, client) | 200 400 401 403 409 422 429 | 200 application/json (not captured) | (not captured) | Patch Pins |
| POST | `/api/v1/me/pins` | bearer | read | handler | pinned_pages (on, client) | 200 400 401 403 409 422 429 | 200 application/json | created_at, href, id, name, position, tenant | Post Pin |
| DELETE | `/api/v1/me/pins/{pid}` | bearer | read | none | pinned_pages (on, client) | 200 401 403 404 409 422 429 | 200 application/json | removed | Delete Pin |
| PATCH | `/api/v1/me/pins/{pid}` | bearer | read | handler | pinned_pages (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | created_at, href, id, name, position, tenant | Patch Pin |

## pipelines

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/pipelines` | bearer | decide | none |  | 200 401 403 404 409 422 429 | 200 application/json | can_control, pipelines, runs | Page |
| GET | `/api/v1/clients/{tid}/pipelines/runs/{rid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Run |
| POST | `/api/v1/clients/{tid}/pipelines/runs/{rid}/cancel` | bearer |  | handler |  | 200 202 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Cancel |
| POST | `/api/v1/clients/{tid}/pipelines/runs/{rid}/rerun-agent` | bearer |  | handler |  | 200 202 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Rerun Agent |
| POST | `/api/v1/clients/{tid}/pipelines/runs/{rid}/rerun-stage` | bearer |  | handler |  | 200 202 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Rerun Stage |
| GET | `/api/v1/clients/{tid}/pipelines/runs/{rid}/trace` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Trace |
| POST | `/api/v1/clients/{tid}/pipelines/{pid}/runs` | bearer |  | none |  | 200 202 400 401 403 404 409 422 429 | 200 application/json | agents_done, agents_total, cancel_requested, created_at, current_stage, duration_ms, ended_at, history, live, percent, pipeline_id, pipeline_name, run_id, schema_version, stages, started_at, started_b | Start |

## platform_switches

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/platform/switches` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | switches | List Switches |
| PUT | `/api/v1/platform/switches/{key}` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Put Switch |

## platformlab

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/platform-lab/checks` | bearer |  | none |  | 200 401 403 429 | 200 application/json | blueprint, checks, tasks, towers | Checks |
| GET | `/api/v1/platform-lab/stand-ins` | bearer |  | none |  | 200 401 403 429 | 200 application/json | connectors | Stand Ins |

## pocscore

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/poc-scorecard` | bearer |  | none | observe_only (off: 409 until turned on, client); poc_scorecard (on, client) | 200 400 401 403 404 409 422 429 503 | 200 application/json | can, levels, limits, mode, rows, scorecard, scoring, streams, tenant, total_rows | Page |
| GET | `/api/v1/clients/{tid}/poc-scorecard/export.csv` | bearer |  | none | poc_scorecard (on, client) | 200 400 401 403 404 409 422 429 503 | 200 text/csv | file | Export Csv |
| GET | `/api/v1/clients/{tid}/poc-scorecard/rows` | bearer |  | none | poc_scorecard (on, client) | 200 400 401 403 404 409 422 429 503 | 200 application/json | rows, scoring, total, truncated | List Rows |
| GET | `/api/v1/clients/{tid}/poc-scorecard/summary.html` | bearer |  | none | poc_scorecard (on, client) | 200 400 401 403 404 409 422 429 503 | 200 text/html | file | Summary Html |
| GET | `/api/v1/clients/{tid}/poc-scorecard/summary.json` | bearer |  | none | poc_scorecard (on, client) | 200 400 401 403 404 409 422 429 503 | 200 application/json | by_level, by_stream, client, company, prepared_by, range, rules, totals, truncated, weeks, wrong | Summary Json |
| POST | `/api/v1/clients/{tid}/poc-scorecard/tickets` | bearer |  | handler | poc_scorecard (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Ticket |
| POST | `/api/v1/clients/{tid}/poc-scorecard/verdicts` | bearer |  | handler | poc_scorecard (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Post Verdict |

## sandboxes

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/approvals/elsewhere` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | clients, count, live | Approvals Elsewhere |
| GET | `/api/v1/live-labs/approvals` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | console, count, items, note | Live Approvals |
| GET | `/api/v1/live-labs/jobs` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json | recent, running | Live Jobs |
| GET | `/api/v1/live-labs/jobs/{jid}` | bearer | labs; platform | none |  | 200 401 403 404 422 429 | 200 application/json | action, answered, area, budget_s, by, calls, cancel_by, counts, created_at, error, error_kind, finished_at, id, idem, key, kind, label, live_system, probing, run, seconds, stage, stage_at, started_s,  | One live job: anyone who may open the live labs can watch it (a demo presenter too); the result of a read that names the vendor's values (Find values, Check rights) is for platform admins. |
| POST | `/api/v1/live-labs/preflight/{system}` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json | at, how, job, lines, name, ready, seconds, summary, system, text | The demo pre-flight in one go (preflight.py): the login works, the rights are there, the sandbox lab runs, the write switches are off, approved actions are on, no other run is open, the kill switch... |
| GET | `/api/v1/live-labs/process-map` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json | lanes, maps, open, runs, system, words | Process Maps |
| GET | `/api/v1/live-labs/process-map/approvals/{aid}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Approval Place |
| GET | `/api/v1/live-labs/process-map/preview` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json | map, run_approval, scenario, scenarios, system, words | Process Map Preview |
| GET | `/api/v1/live-labs/process-map/runs/{rid}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Process Map |
| GET | `/api/v1/live-labs/readiness` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | hosted, systems | Live Readiness |
| GET | `/api/v1/live-labs/readiness/{system}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json | asks, done, hosted, items, missing, name, ready, scenarios, summary, system, text, who | Live Readiness One |
| GET | `/api/v1/sandboxes` | bearer | labs | none |  | 200 401 403 404 429 | 200 application/json | systems | Overview |
| GET | `/api/v1/sandboxes/identity/live` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | asks, cleanup, core_tasks, id, joiners_today, kill, name, proof, readiness, rights, roles, runs, setting_words, settings, systems, tasks, what, write_gates, writes | Live |
| POST | `/api/v1/sandboxes/identity/live/check` | bearer |  | none |  | 200 400 401 403 422 429 | 200 application/json | at, how, job, readiness | Live Check |
| POST | `/api/v1/sandboxes/identity/live/kill` | bearer | platform | handler |  | 200 401 403 422 429 | 200 application/json | kill | Live Kill |
| GET | `/api/v1/sandboxes/identity/live/runs/{rid}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Live Run |
| POST | `/api/v1/sandboxes/identity/live/runs/{rid}/{action}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Live Action |
| PUT | `/api/v1/sandboxes/identity/live/settings` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | asks, cleanup, core_tasks, id, joiners_today, kill, name, proof, readiness, rights, roles, runs, setting_words, settings, systems, tasks, what, write_gates, writes | Live Settings |
| POST | `/api/v1/sandboxes/identity/live/simulate` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approvals, asked, at, bundle, by, event, evidence, finished_at, fusion, hex, id, kept, lab, left, name, note, notes, person, phase, proof, proposal, sf, state, status, systems | Live Simulate |
| POST | `/api/v1/sandboxes/identity/live/start` | bearer |  | handler |  | 200 400 401 403 409 422 429 | 200 application/json (not captured) | (not captured) | Live Start |
| GET | `/api/v1/sandboxes/oracle-fsm/demo` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | scenarios | The Field Service demo scenarios on the simulated twin (ofstwin.py). |
| POST | `/api/v1/sandboxes/oracle-fsm/demo/{sid}/simulate` | bearer | labs | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | after, applied, at, before, business, events, failed, kind, kpis, level, live, mode, name, note, other_signals, plans, proof, proposals, read, scenario, signals, stream, tasks, unavailable, verified | Run one scenario on the twin: its signals, events, proposals and plans. Nothing real is read or written. |
| GET | `/api/v1/sandboxes/oracle-fsm/guided` | bearer | labs; platform | none |  | 200 401 403 404 429 | 200 application/json | can_run, connected, gates, kill, note, read_only, runs, scenarios | Every scenario for the business view (plain words, its data sources, live readiness and record), the gates (kill switch, read-only) and the guided runs. |
| POST | `/api/v1/sandboxes/oracle-fsm/guided` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | after, approval, before, business, decision, finished_at, id, kind, kpis, mode, name, note, scenario, signals, sources, started_at, started_by, status, step, steps, task, trail, verified, waiting_for | Start a guided run {"scenario": id} on the safe copy, one step per click; every write waits for a person's approval (the same runners as the live runs: a platform admin or a demo presenter). |
| GET | `/api/v1/sandboxes/oracle-fsm/guided/{rid}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json | after, approval, before, business, decision, finished_at, id, kind, kpis, mode, name, note, scenario, signals, sources, started_at, started_by, status, step, steps, task, trail, verified, waiting_for | Ofs Guided Run |
| GET | `/api/v1/sandboxes/oracle-fsm/guided/{rid}/proof` | bearer | labs | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | calls, from, note, read_at, records, run | The affected records read now from the run's safe copy (read only), as a live run's proof read. |
| POST | `/api/v1/sandboxes/oracle-fsm/guided/{rid}/{action}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | advance (the next step: an approved write once, or a read of the safe copy) or stop (the safe copy discarded). |
| GET | `/api/v1/sandboxes/oracle-fsm/live` | bearer | labs | none |  | 200 401 403 404 429 | 200 application/json | runs, scenarios | The live scenarios (ready, or what stops each one) and the runs with their steps and evidence (ofslive.py). |
| POST | `/api/v1/sandboxes/oracle-fsm/live` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Start a live scenario {"scenario": id} (a platform admin or a demo presenter): a check reads now; a run asks for its approval and writes nothing before a person approves. |
| GET | `/api/v1/sandboxes/oracle-fsm/live-setup` | bearer | labs; platform | none |  | 200 401 403 404 429 | 200 application/json | blockers, can_run, can_setup, connected, connection_href, job, learned_at, note, ready, rule_text, rules, scenarios, steps, test | The Go live with Oracle Field Service card: connection, Learn the API, the parts rules and the live scenarios, each with what is missing and the one thing that fixes it. Read from settings only (no... |
| PUT | `/api/v1/sandboxes/oracle-fsm/live-setup/rules` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | rules | Save the live parts rules (parts_monitor, live_technician, live_inventory_type, live_labour_type, billing_type_property); any other key is refused. Audited. |
| POST | `/api/v1/sandboxes/oracle-fsm/live-setup/values` | bearer | platform | none |  | 200 400 401 403 404 409 429 | 200 application/json (not captured) | (not captured) | Read only: the pod's inventory types, technicians and activity properties for the parts rules' pick-lists. |
| GET | `/api/v1/sandboxes/oracle-fsm/live/{rid}/proof` | bearer | labs | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Oracle's own answer for the run's activities, read now from Field Service (read only). |
| POST | `/api/v1/sandboxes/oracle-fsm/live/{rid}/{action}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | advance (the next steps: an approved write runs once, a read is made; `steps`: at most this many, 1 for the guided demo's one step per click) or stop (to the clean-up, which asks for its approval w... |
| GET | `/api/v1/sandboxes/oracle-fsm/scenarios` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | note, scenarios | Every Field Service scenario in plain words, for mapping a desk's ticket patterns to them (the client brief): id, title, issue, stream, level, autonomy, task, kind (fix or proposal), live (a live r... |
| GET | `/api/v1/sandboxes/oracle/demo` | bearer | labs | none |  | 200 401 403 404 429 | 200 application/json | eval_cases, proof, scenarios, staged | Or Demo |
| POST | `/api/v1/sandboxes/oracle/demo/{sid}/{action}` | bearer | labs; platform | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | at, events, lab, name, note, other_signals, plans, proof, proposals, read, scenario, sent, signals, tasks, unavailable, via, writes | simulate, clear (the twin) and request answer at once; stage and remove call Fusion and run as background jobs (the result when the job ended within ?wait= seconds, else 202 and the job to poll; ?i... |
| GET | `/api/v1/sandboxes/oracle/live` | bearer | labs | none |  | 200 401 403 404 429 | 200 application/json | act_gates, allow_hold_release, check_hours, run_approval, runs, scenarios, settings, write_gates | The live scenarios (what stops each one now, its settings, what it writes and how it is cleaned up), the runs with their timelines and the checks' last reports. |
| POST | `/api/v1/sandboxes/oracle/live/discover` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | live, saved | Find values (a platform admin who is not a demo presenter): reads the pod's ledger, data access set, account, business unit, supplier, site and distribution as the login the live writes use, read o... |
| GET | `/api/v1/sandboxes/oracle/live/runs/{rid}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Or Live Run |
| POST | `/api/v1/sandboxes/oracle/live/runs/{rid}/{action}` | bearer |  | handler |  | 200 202 400 401 403 404 422 429 | 202 application/json | job, poll, running | continue (the next step: an approved write runs once, a read of Fusion is made), stop (to the clean-up), or choose {"choice": "release" \| "cancel"} (the invoice's fix: asks for approval again). Bac... |
| POST | `/api/v1/sandboxes/oracle/live/{lid}/start` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Start a live scenario (a platform admin who is not a demo presenter): a check reads now; an end-to-end run files its staging approval and writes nothing before a person approves. A background job (... |
| POST | `/api/v1/sandboxes/salesforce/baseline` | bearer | platform | none |  | 200 400 401 403 404 409 429 | 200 application/json (not captured) | (not captured) | Sf Baseline |
| GET | `/api/v1/sandboxes/salesforce/cpq` | bearer | labs | none |  | 200 401 403 404 429 | 200 application/json | eval_cases, info, lab, proof, scenarios, scope | The Salesforce CPQ scenarios (docs/SALESFORCE_CPQ_LABS.md): proof labels, readiness and the staged runs. |
| POST | `/api/v1/sandboxes/salesforce/cpq/{sid}/{action}` | bearer | labs; platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | at, events, lab, name, note, other_signals, plans, proof, proposals, read, scenario, sent, signals, tasks, unavailable, via, writes | simulate and clear (the twin) and request answer at once; stage, detect, verify and remove read or write the org and run as background jobs (the result when the job ended within ?wait= seconds, els... |
| GET | `/api/v1/sandboxes/salesforce/demo` | bearer | labs | none |  | 200 401 403 404 429 | 200 application/json | scenarios, staged | Sf Demo |
| POST | `/api/v1/sandboxes/salesforce/demo/{sid}/{action}` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | request files the staging approval (at once); stage and remove run as background jobs (the result when the job ended within ?wait= seconds, else 202 and the job to poll; ?idem= a token per click). |
| GET | `/api/v1/sandboxes/salesforce/live` | bearer | labs | none |  | 200 401 403 404 429 | 200 application/json | act_gates, asks, org, rights, run_approval, runs, scenarios, settings, skipped, write_gates | The Salesforce live scenarios (what stops each one now, its settings, what it writes and how it is cleaned up, what to ask the administrator for), the runs with their timelines, and the scenario sk... |
| POST | `/api/v1/sandboxes/salesforce/live/discover` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | live, saved | Find values and Check rights (a platform admin who is not a demo presenter): the standard price book, the CIS-DEMO product, account and user, the approver and the delegate proposed with where each... |
| GET | `/api/v1/sandboxes/salesforce/live/runs/{rid}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Sf Live Run |
| POST | `/api/v1/sandboxes/salesforce/live/runs/{rid}/{action}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | continue (the next step: an approved write runs once, a read of Salesforce is made), stop (to the clean-up), or choose {"choice": "reassign" \| "approve"} (the approval run's fix: asks for approval... |
| POST | `/api/v1/sandboxes/salesforce/live/{lid}/start` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Start a live scenario (a platform admin who is not a demo presenter): its staging approval is filed; nothing is written before a person approves. A background job (livejobs.py). |
| POST | `/api/v1/sandboxes/salesforce/suspect` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | suspects | Sf Suspect |
| GET | `/api/v1/sandboxes/{system}` | bearer | labs; platform | none |  | 200 401 403 404 422 429 | 200 application/json | actions, actions_log, admin_request, area_names, areas, baseline, bindings, budget, business_s, capabilities, connections, cpq, features, job, kill, lab, labs, last_pass, learned_at, live, mode, monit | Checklist |
| GET | `/api/v1/sandboxes/{system}/admin-request` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 text/plain | file | What to ask the Salesforce or Oracle administrator for, from the endpoints learned as refused (JSON, or ?format=text: the text to send). |
| PUT | `/api/v1/sandboxes/{system}/allow` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | allow, lab_id | Allow |
| GET | `/api/v1/sandboxes/{system}/jobs` | bearer | labs; platform | none |  | 200 401 403 404 422 429 | 200 application/json | current, recent | The running job (or the one that just ended) and the recent ones: anyone who may open the page can watch. |
| GET | `/api/v1/sandboxes/{system}/jobs/{jid}` | bearer | labs; platform | none |  | 200 401 403 404 422 429 | 200 application/json | answered, area, budget_s, by, calls, cancel_by, counts, created_at, error, error_kind, finished_at, id, kind, label, probing, seconds, stage, status, system, total, used_s | Job |
| POST | `/api/v1/sandboxes/{system}/jobs/{jid}/cancel` | bearer |  | none |  | 200 401 403 404 405 422 429 | 200 application/json | answered, area, budget_s, by, calls, cancel_by, counts, created_at, error, error_kind, finished_at, id, kind, label, probing, seconds, stage, status, system, total, used_s | Cancel Job |
| POST | `/api/v1/sandboxes/{system}/kill` | bearer | platform | handler |  | 200 401 403 404 422 429 | 200 application/json | kill | Kill |
| POST | `/api/v1/sandboxes/{system}/lab` | bearer | platform | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | lab, status | Lab |
| POST | `/api/v1/sandboxes/{system}/learn` | bearer |  | none |  | 200 202 400 401 403 404 409 422 429 | 202 application/json | job, running | Learn |
| POST | `/api/v1/sandboxes/{system}/monitor` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | at, job, mode, signals | Read now, as a background job on a slow vendor (livejobs.py). |
| POST | `/api/v1/sandboxes/{system}/recheck` | bearer |  | handler |  | 200 202 400 401 403 404 409 422 429 | 200 application/json | at, errors, job, rechecked, results, still_refused | Recheck |
| GET | `/api/v1/sandboxes/{system}/report` | bearer | platform | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Report |
| PUT | `/api/v1/sandboxes/{system}/settings` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | actions, actions_log, admin_request, area_names, areas, baseline, bindings, budget, business_s, capabilities, connections, cpq, features, kill, lab, labs, last_pass, learned_at, live, mode, monitor, n | Settings |
| POST | `/api/v1/sandboxes/{system}/test` | bearer |  | handler |  | 200 202 400 401 403 404 409 422 429 | 200 application/json | area, job, rows | Test |

## separation

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/separation/projects` | bearer | read | none | network_separation (on, platform) | 200 401 403 409 422 429 | 200 application/json | projects | Projects |
| POST | `/api/v1/separation/projects` | bearer |  | handler | network_separation (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | can, dashboard, lessons, programme, project, sites, waves | Create |
| DELETE | `/api/v1/separation/projects/{pid}` | bearer |  | none | network_separation (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | ok | Delete Project |
| GET | `/api/v1/separation/projects/{pid}` | bearer |  | none | network_separation (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | can, dashboard, lessons, programme, project, sites, waves | Get Project |
| PUT | `/api/v1/separation/projects/{pid}/lab` | bearer |  | handler | network_separation (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Attach Lab |
| POST | `/api/v1/separation/projects/{pid}/lab/plan` | bearer |  | handler | network_separation (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Create the separation lab and run its plan (the Labs API): nothing is built until a person approves the plan and its cost on the Labs page. |
| POST | `/api/v1/separation/projects/{pid}/lessons` | bearer |  | handler | network_separation (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | lessons | Lessons |
| GET | `/api/v1/separation/projects/{pid}/sites` | bearer |  | none | network_separation (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | sites | Sites |
| POST | `/api/v1/separation/projects/{pid}/sites/import` | bearer |  | handler | network_separation (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | can, dashboard, lessons, programme, project, sites, waves | Import Sites |
| PUT | `/api/v1/separation/projects/{pid}/sites/{code}` | bearer |  | handler | network_separation (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | ok | Site Status |
| PUT | `/api/v1/separation/projects/{pid}/state` | bearer |  | handler | network_separation (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | can, dashboard, lessons, programme, project, sites, waves | State |
| GET | `/api/v1/separation/projects/{pid}/waves/{wid}` | bearer |  | none | network_separation (on, platform) | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Wave |
| POST | `/api/v1/separation/projects/{pid}/waves/{wid}/apply` | bearer |  | none | network_separation (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | applied_in_lab, can, changeset, firewall_mode, history, lab, pack, project_lab, proposals, report, signoff, sites, snapshot, transaction, transactions, verification, wave | Apply |
| POST | `/api/v1/separation/projects/{pid}/waves/{wid}/pack` | bearer |  | none | network_separation (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | filename, pack, text | Make Pack |
| POST | `/api/v1/separation/projects/{pid}/waves/{wid}/proposals/{prid}` | bearer |  | handler | network_separation (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | applied_in_lab, can, changeset, firewall_mode, history, lab, pack, project_lab, proposals, report, signoff, sites, snapshot, transaction, transactions, verification, wave | Proposal |
| POST | `/api/v1/separation/projects/{pid}/waves/{wid}/servicenow` | bearer |  | none | network_separation (on, platform) | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | The pack as a normal change in the client's ServiceNow, when it is connected (idempotent on the pack's version). |
| POST | `/api/v1/separation/projects/{pid}/waves/{wid}/signoff` | bearer |  | handler | network_separation (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | applied_in_lab, can, changeset, firewall_mode, history, lab, pack, project_lab, proposals, report, signoff, sites, snapshot, transaction, transactions, verification, wave | Signoff |
| POST | `/api/v1/separation/projects/{pid}/waves/{wid}/snapshot` | bearer |  | none | network_separation (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | applied_in_lab, can, changeset, firewall_mode, history, lab, pack, project_lab, proposals, report, signoff, sites, snapshot, transaction, transactions, verification, wave | Snapshot |
| POST | `/api/v1/separation/projects/{pid}/waves/{wid}/transaction` | bearer |  | handler | network_separation (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | applied_in_lab, can, changeset, firewall_mode, history, lab, pack, project_lab, proposals, report, signoff, sites, snapshot, transaction, transactions, verification, wave | The wave's change set as one transaction on the twin's copy of each device (simulated driver), with an optional demo failure: {fail_device?, fail_step? (lock\|candidate\|validate\|commit\|verify), no_c... |
| POST | `/api/v1/separation/projects/{pid}/waves/{wid}/twin` | bearer |  | none | network_separation (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | applied_in_lab, can, changeset, firewall_mode, history, lab, pack, project_lab, proposals, report, signoff, sites, snapshot, transaction, transactions, verification, wave | Twin |
| POST | `/api/v1/separation/projects/{pid}/waves/{wid}/verify` | bearer |  | none | network_separation (on, platform) | 200 401 403 404 409 422 429 | 200 application/json | applied_in_lab, can, changeset, firewall_mode, history, lab, pack, project_lab, proposals, report, signoff, sites, snapshot, transaction, transactions, verification, wave | Verify |
| GET | `/api/v1/separation/simulated` | bearer |  | none | separation_twin_sim (on, platform) | 200 400 401 403 409 422 429 | 200 application/json | before, can, categories, companies, devices, engine, firewall_label, flows, focus, inventory, label, more_sites, name, phases, shared_sites, sites, summary, tenant, waves | Get Sim |
| GET | `/api/v1/separation/simulated/devices/{name}` | bearer |  | none | separation_twin_sim (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | added, label, lines, meta, name, phase, removed, simulated | Get Device |
| GET | `/api/v1/separation/simulated/devices/{name}/yang` | bearer |  | none | separation_twin_sim (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | changed, cli, label, name, netconf_xml, os, phase, rendered_ios, simulated, version, yang | Get Device Yang |
| GET | `/api/v1/separation/simulated/phases/{p}` | bearer |  | none | separation_twin_sim (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | counts, flows, ip_plan, mistakes, name, phase, risks_today, topology | Get Phase |
| GET | `/api/v1/separation/simulated/proof` | bearer |  | none | separation_twin_sim (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | count, devices, engine, label, note, phase, proved, scope, vendors, verdict, zones | Can anything of the other company, or the internet, reach the protected servers in this phase? |
| POST | `/api/v1/separation/simulated/reset` | bearer |  | handler | separation_twin_sim (on, platform) | 200 400 401 403 409 422 429 | 200 application/json | before, can, categories, companies, devices, engine, firewall_label, flows, focus, inventory, label, more_sites, name, phases, shared_sites, sites, summary, tenant, waves | Reset |
| POST | `/api/v1/separation/simulated/waves/{n}/approve` | bearer |  | handler | separation_twin_sim (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | before, can, categories, companies, devices, engine, firewall_label, flows, focus, inventory, label, more_sites, name, phases, shared_sites, sites, summary, tenant, waves | Approve |
| POST | `/api/v1/separation/simulated/waves/{n}/predict` | bearer |  | handler | separation_twin_sim (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | before, can, categories, companies, devices, engine, firewall_label, flows, focus, inventory, label, more_sites, name, phases, shared_sites, sites, summary, tenant, waves | Predict |
| POST | `/api/v1/separation/simulated/waves/{n}/proposals/{fid}` | bearer |  | handler | separation_twin_sim (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | before, can, categories, companies, devices, engine, firewall_label, flows, focus, inventory, label, more_sites, name, phases, shared_sites, sites, summary, tenant, waves | Decide |
| POST | `/api/v1/separation/simulated/waves/{n}/transaction` | bearer |  | handler | separation_twin_sim (on, platform) | 200 400 401 403 404 409 422 429 | 200 application/json | before, can, categories, companies, devices, engine, firewall_label, flows, focus, inventory, label, more_sites, name, phases, shared_sites, sites, summary, tenant, transaction, waves | The wave's change set as one transaction (simulated driver); validate checks syntax and the twin's prediction of the candidate estate. A demo can make one device fail (fail_device, fail_step) or ho... |
| GET | `/api/v1/separation/template` | bearer | read | none | network_separation (on, platform) | 200 401 403 409 429 | 200 application/json | id, lab, name, proof, steps, summary, tsa, waves_note, workstreams | Get Template |

## servicedesk

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/servicedesk` | bearer |  | none |  | 200 401 403 429 | 200 application/json | aws_opscenter, bounced, by_cloud, channels, configured, counts, csat, enabled, kb_tenant, kpis, lab, labs, levels, model_consent, model_gateway, no_reply_hours, notices, opscenter, phone_line, phone_l | Status |
| GET | `/api/v1/servicedesk/catalogue` | bearer | labs | none |  | 200 401 403 409 429 | 200 application/json | built_in, choices, items | Catalogue |
| POST | `/api/v1/servicedesk/catalogue` | bearer | labs | handler |  | 200 400 401 403 409 422 429 | 200 application/json | built_in, items | Catalogue Save |
| POST | `/api/v1/servicedesk/catalogue/reset` | bearer | labs | none |  | 200 401 403 409 429 | 200 application/json | built_in, items | Catalogue Reset |
| GET | `/api/v1/servicedesk/channels` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | channels, endpoints, mail_subscription, messaging_on, on, ses_subscribed, twilio | The live two-way channels: ready or the keys missing (names only), the addresses to give each service, and the Graph subscription. Platform admins. |
| POST | `/api/v1/servicedesk/chat` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json | key, level, priority, route, state, suggest, task | {"text": "I am locked out", "requester": "Ava"}: a request from the console's self-service chat. Raised in JSM when it is connected, classified and worked at once; the answer appears in the convers... |
| GET | `/api/v1/servicedesk/chat/{key}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | approval_id, channel, ci_id, ci_name, classified_by, closure, cloud, csat, csat_note, demo, detail, duplicate_of, escalations, expected, impact, jsm, kb, kb_title, key, lab, lab_id, lab_name, level, o | Conversation |
| POST | `/api/v1/servicedesk/chat/{key}` | bearer | labs | handler |  | 200 400 401 403 404 422 429 | 200 application/json | approval_id, channel, ci_id, ci_name, classified_by, closure, cloud, csat, csat_note, demo, detail, duplicate_of, escalations, expected, impact, jsm, kb, kb_title, key, lab, lab_id, lab_name, level, o | {"text"}: the requester writes again in their request's conversation (the self-service chat). On a finished request, "it is still not working" reopens it for a person. |
| GET | `/api/v1/servicedesk/demo` | bearer | labs | none |  | 200 400 401 403 422 429 | 200 application/json | items, labs, set, sets | Demo Plan |
| POST | `/api/v1/servicedesk/demo` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json | count, created, jsm, keys, labs, set | Demo |
| POST | `/api/v1/servicedesk/demo/cleanup` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json | approvals, dry_run, notices, requests, rooms, scope | {"scope": "demo" \| "all_open", "dry_run": bool}: reset the desk before a demo. The requests in scope close quietly (no answer on their channel, nothing written to the ITSM tool) and their pending a... |
| POST | `/api/v1/servicedesk/enable` | bearer | labs | handler |  | 200 401 403 422 429 | 200 application/json | aws_opscenter, bounced, by_cloud, channels, configured, counts, csat, enabled, kb_tenant, kpis, lab, labs, levels, model_consent, model_gateway, no_reply_hours, notices, opscenter, phone_line, phone_l | Enable |
| GET | `/api/v1/servicedesk/experience` | bearer |  | none |  | 200 401 403 409 422 429 | 200 application/json | band, by_channel, by_route, days, finished, notices, on, part_names, parts, resolution, score, scored, sentiment, targets, trend, unhappy, weights | [estate] The desk's experience figures for a manager (experience.py). 409 when service_desk_experience is off. |
| POST | `/api/v1/servicedesk/experience/targets` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json | effort, first_fix, rating, score, sentiment, sla | {"score": 80, "rating": 80, ...}: a manager's targets for the experience score and its parts (audited). |
| GET | `/api/v1/servicedesk/knowledge` | bearer | labs | none |  | 200 401 403 409 429 | 200 application/json | articles, gaps, imported, tenant | The desk's knowledge: built-in and imported articles with how often they helped, and the client it answers for. |
| GET | `/api/v1/servicedesk/knowledge/drafts` | bearer | labs | none |  | 200 401 403 409 422 429 | 200 application/json | drafts, gaps | Drafts |
| POST | `/api/v1/servicedesk/knowledge/drafts/sweep` | bearer | labs | none |  | 200 401 403 409 429 | 200 application/json | groups, made | Drafts Sweep |
| POST | `/api/v1/servicedesk/knowledge/drafts/{did}` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | article_id, body, by, closed_gaps, created_at, decided_at, decided_by, id, keys, prompt, reason, state, task, tenant, title, topic | Drafts Edit |
| POST | `/api/v1/servicedesk/knowledge/drafts/{did}/publish` | bearer | labs | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | article_id, body, by, closed_gaps, created_at, decided_at, decided_by, id, keys, prompt, reason, state, task, tenant, title, topic | Drafts Publish |
| POST | `/api/v1/servicedesk/knowledge/drafts/{did}/reject` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | article_id, body, by, closed_gaps, created_at, decided_at, decided_by, id, keys, prompt, reason, state, task, tenant, title, topic | Drafts Reject |
| GET | `/api/v1/servicedesk/knowledge/gaps` | bearer | labs | none |  | 200 401 403 409 422 429 | 200 application/json | closed, days, gaps, total | Questions knowledge did not answer, or answered without helping, grouped by topic (the gap list). |
| POST | `/api/v1/servicedesk/knowledge/import` | bearer | labs | handler |  | 200 400 401 403 409 422 429 502 | 200 application/json | new, read, source, tenant, updated | {"source": "servicenow"\|"jsm", "query", "limit"}: read published articles from the client's knowledge base through its connector (read only) into the desk's knowledge, for the desk's client (kb_ten... |
| GET | `/api/v1/servicedesk/knowledge/review` | bearer | labs | none |  | 200 401 403 409 429 | 200 application/json | articles | Knowledge Review |
| POST | `/api/v1/servicedesk/knowledge/search` | bearer | labs | handler |  | 200 401 403 409 422 429 | 200 application/json | hits | {"text"}: what the desk would cite for a question (articles and past resolved requests), best first. |
| POST | `/api/v1/servicedesk/mail/graph` | self-authenticating |  | none |  | 200 400 401 413 422 429 503 | 200 text/plain | text | Public, for the Microsoft Graph subscription: the validation handshake (the token echoed as plain text), then change notifications carrying the subscription's clientState; the console reads each ne... |
| POST | `/api/v1/servicedesk/mail/ses` | self-authenticating |  | none |  | 200 401 413 429 503 | 200 application/json | confirmed, ok | Public, for the SNS topic SES receiving writes to: every message verified by its SNS signature. |
| POST | `/api/v1/servicedesk/mail/subscribe` | bearer | labs | handler |  | 200 400 401 403 422 429 502 | 200 application/json | at, expires, id | {"url"}: make or renew the Graph subscription to new mail in the desk's mailbox (platform admins; audited). |
| GET | `/api/v1/servicedesk/mine` | bearer |  | none |  | 200 401 403 409 429 | 200 application/json | email, requests | Mine |
| POST | `/api/v1/servicedesk/mine` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | can_rate, channel, csat, due, helpful_asked, key, lang, messages, open, order, priority, resolved_at, seen_at, sla_state, state, state_words, steps, summary | Mine Raise |
| GET | `/api/v1/servicedesk/mine/{key}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | can_rate, channel, csat, due, helpful_asked, key, lang, messages, open, order, priority, resolved_at, seen_at, sla_state, state, state_words, steps, summary | Mine One |
| POST | `/api/v1/servicedesk/mine/{key}/rate` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Mine Rate |
| POST | `/api/v1/servicedesk/mine/{key}/reply` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | can_rate, channel, csat, due, helpful_asked, key, lang, messages, open, order, priority, resolved_at, seen_at, sla_state, state, state_words, steps, summary | Mine Reply |
| GET | `/api/v1/servicedesk/model` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | alias, consent, features, last_call, model, reachable, route | The Settings card's "Model gateway" line (modelroute.py): reachable through the AI gateway on LiteLLM or why not, the model in use, the last call's latency and time (never its text), the switches a... |
| POST | `/api/v1/servicedesk/model/test` | bearer | labs | none |  | 200 400 401 403 429 | 200 application/json | at, detail, health, ok | "Test the model": one harmless fixed prompt (models.test) through the desk's route; audited with the result. |
| GET | `/api/v1/servicedesk/mywork` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | counts, mine, steps, unassigned, waiting_for_requester | Mywork |
| GET | `/api/v1/servicedesk/notices` | bearer | labs | none |  | 200 401 403 409 429 | 200 application/json | active, figures, notices | The notices, newest first, and their figures. Platform admins (labs). |
| POST | `/api/v1/servicedesk/notices` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | audience, ci_ids, created_at, created_by, id, linked, linked_n, notified, origin, origin_ref, published_at, published_by, resolution, resolved_at, service, state, text, title, told, told_on_request, w | {"title", "text", "service", "words": [...], "ci_ids": [...], "audience": [{name, channel, address}], "publish"} or {"from_request": key, "publish"}: a notice (a draft unless publish is true). |
| POST | `/api/v1/servicedesk/notices/{nid}/cancel` | bearer | labs | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | audience, ci_ids, created_at, created_by, id, linked, linked_n, notified, origin, origin_ref, published_at, published_by, resolution, resolved_at, service, state, text, title, told, told_on_request, w | Notices Cancel |
| POST | `/api/v1/servicedesk/notices/{nid}/publish` | bearer | labs | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | audience, ci_ids, created_at, created_by, id, linked, linked_n, notified, origin, origin_ref, published_at, published_by, resolution, resolved_at, service, state, text, title, told, told_on_request, w | Notices Publish |
| POST | `/api/v1/servicedesk/notices/{nid}/resolve` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | audience, ci_ids, created_at, created_by, id, linked, linked_n, notified, origin, origin_ref, published_at, published_by, resolution, resolved_at, service, state, text, title, told, told_on_request, w | Notices Resolve |
| POST | `/api/v1/servicedesk/orders` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, channel, ci_id, ci_name, classified_by, closure, cloud, csat, csat_note, demo, detail, duplicate_of, escalations, expected, impact, jsm, kb, kb_title, key, lab, lab_id, lab_name, level, o | Order |
| POST | `/api/v1/servicedesk/orders/{key}/steps/{step}/done` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approval_id, channel, ci_id, ci_name, classified_by, closure, cloud, csat, csat_note, demo, detail, duplicate_of, escalations, expected, impact, jsm, kb, kb_title, key, lab, lab_id, lab_name, level, o | Order Step Done |
| GET | `/api/v1/servicedesk/performance` | bearer |  | none |  | 200 401 403 409 422 429 | 200 application/json | agents, backlog, by_channel, by_priority, data_label, days, demo_requests, finished, first_answer, first_contact, now, on, open, people, policies, received, reopened, resolve, streams, trend, who_reso | [estate] The desk's measured performance over the last `days` days (1-90) and the open backlog. |
| GET | `/api/v1/servicedesk/performance.csv` | bearer |  | none |  | 200 401 403 409 422 429 | 200 text/csv | file | [estate] One line per request with its measures, for a spreadsheet. |
| GET | `/api/v1/servicedesk/phone` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | callers, enabled, lines, menu | The phone line: each running voice desk lab's number and calls today, the caller map, and what each menu choice would do now (the route, the lab, and whether the agents act without a person). |
| POST | `/api/v1/servicedesk/phone/poll` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | ran, reason | Read the voice desk labs' tables now (new calls raised, progress written back), even while the intake is off. |
| POST | `/api/v1/servicedesk/poll` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | lab, labs, processed, ran, resolved | Poll |
| GET | `/api/v1/servicedesk/portal/home` | bearer |  | none |  | 200 401 403 409 429 | 200 application/json | articles, catalogue, channels, email, name, notices | Home |
| POST | `/api/v1/servicedesk/portal/orders` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | key, state | Order |
| GET | `/api/v1/servicedesk/portal/requests/{key}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | One |
| GET | `/api/v1/servicedesk/privacy` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | database, kept_here, models, outside, redaction, region, retention | Where the desk's data is kept and where it goes; redaction and retention (platform admins). |
| POST | `/api/v1/servicedesk/privacy` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json | database, kept_here, models, outside, redaction, region, retention | {"retention_days": n \| null}: keep the words of finished requests n days (7-3650), or keep them (audited). |
| GET | `/api/v1/servicedesk/problems` | bearer | labs | none |  | 200 401 403 409 422 429 | 200 application/json | problems | Problems |
| POST | `/api/v1/servicedesk/problems/sweep` | bearer | labs | none |  | 200 401 403 409 429 | 200 application/json | grew, made | Problems Sweep |
| POST | `/api/v1/servicedesk/problems/{pid}/dismiss` | bearer | labs | handler |  | 200 400 401 403 404 405 409 422 429 | 200 application/json | ci_id, ci_name, decided_at, decided_by, first_at, id, keys, last_at, people, reason, reopened, request_key, state, task, title | Problems Dismiss |
| POST | `/api/v1/servicedesk/problems/{pid}/raise` | bearer | labs | handler |  | 200 400 401 403 404 405 409 422 429 | 200 application/json | ci_id, ci_name, decided_at, decided_by, first_at, id, keys, last_at, people, reason, reopened, request, request_key, state, task, title | Problems Raise |
| GET | `/api/v1/servicedesk/replies` | bearer | labs | none |  | 200 401 403 409 429 | 200 application/json | built_in, replies | Replies |
| POST | `/api/v1/servicedesk/replies` | bearer | labs | handler |  | 200 400 401 403 409 422 429 | 200 application/json | built_in, replies | Replies Save |
| POST | `/api/v1/servicedesk/requests` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json | key, level, priority, route, state, suggest, task | A request logged in the console on any channel: a phone call taken by a desk agent, an e-mail, a portal form. Raised in JSM when it is connected; the same record and route as every other request. |
| GET | `/api/v1/servicedesk/requests/{key}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | approval_id, channel, ci_id, ci_name, classified_by, closure, cloud, csat, csat_note, demo, detail, duplicate_of, escalations, expected, impact, jsm, kb, kb_title, key, lab, lab_id, lab_name, level, o | One Request |
| GET | `/api/v1/servicedesk/requests/{key}/assist` | bearer | labs | none |  | 200 401 403 404 409 422 429 | 200 application/json | by, done, feeling, frustrated, impact, key, knowledge, lines, next, replies, similar | Request Assist |
| POST | `/api/v1/servicedesk/requests/{key}/close` | bearer | labs | handler |  | 200 400 401 403 404 422 429 | 200 application/json | approval_id, channel, ci_id, ci_name, classified_by, closure, cloud, csat, csat_note, demo, detail, duplicate_of, escalations, expected, impact, jsm, kb, kb_title, key, lab, lab_id, lab_name, level, o | Close |
| POST | `/api/v1/servicedesk/requests/{key}/handback` | bearer | labs | handler |  | 200 400 401 403 404 422 429 | 200 application/json | approval_id, channel, ci_id, ci_name, classified_by, closure, cloud, csat, csat_note, demo, detail, duplicate_of, escalations, expected, impact, jsm, kb, kb_title, key, lab, lab_id, lab_name, level, o | Handback |
| POST | `/api/v1/servicedesk/requests/{key}/helpful` | bearer | labs | handler |  | 200 400 401 403 404 422 429 | 200 application/json | approval_id, channel, ci_id, ci_name, classified_by, closure, cloud, csat, csat_note, demo, detail, duplicate_of, escalations, expected, impact, jsm, kb, kb_title, key, lab, lab_id, lab_name, level, o | {"helpful": true\|false, "note"}: the requester's answer to "Was this helpful?" on a knowledge answer. |
| POST | `/api/v1/servicedesk/requests/{key}/rate` | bearer | labs | handler |  | 200 400 401 403 404 422 429 | 200 application/json | approval_id, channel, ci_id, ci_name, classified_by, closure, cloud, csat, csat_note, demo, detail, duplicate_of, escalations, expected, impact, jsm, kb, kb_title, key, lab, lab_id, lab_name, level, o | Rate |
| POST | `/api/v1/servicedesk/requests/{key}/reply` | bearer | labs | handler |  | 200 400 401 403 404 422 429 | 200 application/json | approval_id, channel, ci_id, ci_name, classified_by, closure, cloud, csat, csat_note, demo, detail, duplicate_of, escalations, expected, impact, jsm, kb, kb_title, key, lab, lab_id, lab_name, level, o | {"text"} or {"draft_id"}: a person writes to the requester on the request's own channel (or sends an agents' suggestion as it is). |
| POST | `/api/v1/servicedesk/requests/{key}/takeover` | bearer | labs | handler |  | 200 400 401 403 404 422 429 | 200 application/json | approval_id, channel, ci_id, ci_name, classified_by, closure, cloud, csat, csat_note, demo, detail, duplicate_of, escalations, expected, impact, jsm, kb, kb_title, key, lab, lab_id, lab_name, level, o | A person takes the conversation over: the agents' messages wait as suggestions; the person answers in the thread. |
| GET | `/api/v1/servicedesk/routing-words` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | changed, client, tasks | Routing Words |
| POST | `/api/v1/servicedesk/routing-words` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json | changed, client, tasks | Routing Words Save |
| POST | `/api/v1/servicedesk/routing-words/reset` | bearer | labs | handler |  | 200 401 403 422 429 | 200 application/json | changed, client, tasks | Routing Words Reset |
| POST | `/api/v1/servicedesk/servicenow/inbound` | self-authenticating |  | handler |  | 200 401 413 429 503 | 200 application/json (not captured) | (not captured) | Public, for the ServiceNow Business Rule (docs/SERVICENOW.md): {"table": "incident" \| "sc_req_item", "sys_id"}, signed with SNOW_WEBHOOK_SECRET. The console reads the record itself; the call only s... |
| POST | `/api/v1/servicedesk/servicenow/poll` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | ran, reason | Read ServiceNow now: the incidents and requested items assigned to the intake's group that changed since the last read (every active one on the first read) become requests, one per record. |
| POST | `/api/v1/servicedesk/settings` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json | aws_opscenter, bounced, by_cloud, channels, configured, counts, csat, enabled, kb_tenant, kpis, lab, labs, levels, model_consent, model_gateway, no_reply_hours, notices, opscenter, phone_line, phone_l | {"aws_opscenter": true}: requests routed to a lab on a real AWS account are mirrored as OpsItems in AWS Systems Manager OpsCenter (off by default). {"voice_callers": {"+12065550100": {"name": "Ava"... |
| GET | `/api/v1/servicedesk/sla` | bearer | labs | none |  | 200 401 403 409 429 | 200 application/json | policies, priorities | The SLA policies: the default and one per client at most (platform admins). |
| POST | `/api/v1/servicedesk/sla` | bearer | labs | handler |  | 200 400 401 403 409 422 429 | 200 application/json | policies | {"policies": [...]}: save the SLA policies (validated; audited). New requests use them. |
| POST | `/api/v1/servicedesk/slack` | bearer | labs | handler |  | 200 401 403 422 429 | 200 application/json | aws_opscenter, bounced, by_cloud, channels, configured, counts, csat, enabled, kb_tenant, kpis, lab, labs, levels, model_consent, model_gateway, no_reply_hours, notices, opscenter, phone_line, phone_l | {"on": true}: read the Slack channel (SLACK_CHANNEL) for help requests from now on, and answer in each thread. |
| POST | `/api/v1/servicedesk/slack/events` | self-authenticating |  | none |  | 200 401 413 429 503 | 200 application/json | challenge | Public, for Slack's Events API: signed with SLACK_SIGNING_SECRET (channels.py). A reply in a request's thread is the requester writing again; a new message in the help channel is a new request whil... |
| GET | `/api/v1/servicedesk/status` | bearer |  | none |  | 200 401 403 429 | 200 application/json | all_clear, items, swarming | [estate] What is wrong now, in the words people use: open swarms and notices, and those fixed in the last day. Platform admins see everything; a client's reader sees that client's swarms only. |
| GET | `/api/v1/servicedesk/swarms` | bearer | labs | none |  | 200 401 403 409 429 | 200 application/json | figures, settings, swarms | Swarms List |
| POST | `/api/v1/servicedesk/swarms` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | affected, closed_at, closed_by, events, groups, id, incident_id, notice_id, opened_at, opened_by, pending, requests, resolution, room, severity, source, source_ref, state, summary, tenant_id, title | Swarms Open |
| POST | `/api/v1/servicedesk/swarms/settings` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | incident_cis, incident_events, incident_people, min_people, room | Swarms Settings |
| POST | `/api/v1/servicedesk/swarms/sweep` | bearer | labs | none |  | 200 401 403 409 429 | 200 application/json | opened | Swarms Sweep |
| GET | `/api/v1/servicedesk/swarms/{sid}` | bearer | labs | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | affected, closed_at, closed_by, events, groups, id, incident_id, notice_id, opened_at, opened_by, pending, requests, resolution, room, severity, source, source_ref, state, summary, tenant_id, title | Swarms One |
| POST | `/api/v1/servicedesk/swarms/{sid}/actions/{eid}/approve` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Swarms Approve |
| POST | `/api/v1/servicedesk/swarms/{sid}/actions/{eid}/decline` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Swarms Decline |
| GET | `/api/v1/servicedesk/swarms/{sid}/catchup` | bearer | labs | none |  | 200 401 403 404 409 422 429 | 200 application/json | decided, findings, id, last_status, last_status_at, lines, next, waiting | Swarm Catchup |
| POST | `/api/v1/servicedesk/swarms/{sid}/close` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | affected, closed_at, closed_by, events, groups, id, incident_id, notice_id, opened_at, opened_by, pending, requests, resolution, room, severity, source, source_ref, state, summary, tenant_id, title | Swarms Close |
| POST | `/api/v1/servicedesk/swarms/{sid}/post` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Swarms Post |
| POST | `/api/v1/servicedesk/swarms/{sid}/status` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Swarms Status |
| POST | `/api/v1/servicedesk/switches` | bearer | labs | handler |  | 200 401 403 422 429 | 200 application/json | assist, assist_model, bounce, catalogue, clarify, experience, kb_drafts, kb_drafts_model, knowledge, languages, messaging, needs_solving, notices, performance, portal, priority_writeback, problems, re | {"notices": bool, "experience": bool, ...}: the desk's platform switches (switches.py KEYS). Platform admins; audited. |
| POST | `/api/v1/servicedesk/teams/messages` | self-authenticating |  | none |  | 200 400 401 413 429 503 | 200 application/json | ok | Public, the desk's Teams bot messaging endpoint: a Bot Framework token checked before anything is read. |
| GET | `/api/v1/servicedesk/telemetry` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | figures, ingest_path, issues, on, readers, rules, scenarios, signals, token_header, token_set | Tel State |
| POST | `/api/v1/servicedesk/telemetry/ingest` | self-authenticating |  | handler |  | 200 400 401 409 413 422 429 | 200 application/json | accepted, by, issues, resolved | Tel Ingest |
| POST | `/api/v1/servicedesk/telemetry/simulate` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json | accepted, device, healthy, issues, resolved, rule, scenario, simulated, user, user_email | Tel Simulate |
| POST | `/api/v1/servicedesk/twilio/inbound` | self-authenticating |  | handler |  | 200 400 401 413 429 503 | 200 application/xml | text | Public, for Twilio (SMS and WhatsApp): signed with the account's auth token (messaging.py). |
| GET | `/api/v1/servicedesk/vips` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | clients, raise | Each client's VIP list ("" the provider's own desk) and whether a VIP's request is raised one priority step. |
| POST | `/api/v1/servicedesk/vips` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json | clients, raise | {"client", "people": [{"who": e-mail or name, "title"}]}: replace that client's list ([] clears it). {"raise": bool}: a VIP's new request is raised one priority step (off by default). Audited. |
| GET | `/api/v1/servicedesk/voice` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | agent, callers, configured, desk_on, intents, last_read, limits, links, llms, read_error, ready, relay, voices, why | Voice State |
| POST | `/api/v1/servicedesk/voice/agent` | bearer | labs | none |  | 200 400 401 403 429 | 200 application/json (not captured) | (not captured) | Voice Agent |
| GET | `/api/v1/servicedesk/voice/calls` | bearer | labs | none |  | 200 401 403 422 429 | 200 application/json | calls | Voice Calls |
| GET | `/api/v1/servicedesk/voice/calls/{conversation_id}` | bearer | labs | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Voice Call |
| POST | `/api/v1/servicedesk/voice/phone` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json (not captured) | (not captured) | Voice Phone |
| GET | `/api/v1/servicedesk/voice/preview` | bearer | labs | none |  | 200 401 403 429 | 200 application/json | agent, tools | Voice Preview |
| POST | `/api/v1/servicedesk/voice/settings` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json | agent, callers, configured, desk_on, intents, last_read, limits, links, llms, read_error, ready, relay, voices, why | Voice Settings |
| POST | `/api/v1/servicedesk/voice/simulate` | bearer | labs | handler |  | 200 400 401 403 422 429 | 200 application/json | agent, call_id, choice, final, intent, key, say, simulated, status, ticket, ticket_spoken, version | {"caller": "+12065550101", "name", "said": "my laptop will not connect to the VPN", "choice": "0".."5"}: a call raised on the phone channel; answers the call id, the request and what the caller hea... |
| GET | `/api/v1/servicedesk/voice/simulate/{call_id}` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | What the simulated caller hears now (the relay's status answer), as the request moves on. |
| GET | `/api/v1/servicedesk/voice/speech` | bearer | labs | none |  | 200 401 403 422 429 | 200 application/json | data_region, detail, name, region, service, state, switch | Voice Speech |
| POST | `/api/v1/servicedesk/voice/speech/say` | bearer | labs | handler |  | 200 400 401 403 409 422 429 | 200 audio/mpeg | file | Voice Speech Say |
| POST | `/api/v1/servicedesk/voice/speech/transcribe` | bearer | labs | handler |  | 200 400 401 403 409 415 422 429 | 200 application/json | phrases, redacted, region, seconds, text | Voice Speech Transcribe |
| GET | `/api/v1/servicedesk/voice/voices` | bearer | labs | none |  | 200 400 401 403 429 | 200 application/json (not captured) | (not captured) | Voice Voices |

## skilloverlays

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/skill-overlays` | bearer |  | none | skill_overlays (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | agents, can, enabled, feature, limits, settings, tenant | Page |
| PUT | `/api/v1/clients/{tid}/skill-overlays/settings` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | min_schema_ok, min_shadow, shadow_rate, updated_at, updated_by | Put Settings |
| GET | `/api/v1/clients/{tid}/skill-overlays/{agent}` | bearer |  | none | skill_overlays (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | agent, can, changelog, current, enabled, evals, live, mission, name, open, reach, shadow, versions | Agent Page |
| GET | `/api/v1/clients/{tid}/skill-overlays/{agent}/diff` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | added, agent, from, lines, removed, to | Get Diff |
| PUT | `/api/v1/clients/{tid}/skill-overlays/{agent}/draft` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | agent, authors, based_on, change, created_at, created_by, end_reason, ended_at, ended_by, evals, id, live_at, live_by, ref, review_note, reviewed_at, reviewed_by, screen, sha256, shadow, source, sourc | Put Draft |
| POST | `/api/v1/clients/{tid}/skill-overlays/{agent}/propose` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | agent, authors, based_on, change, created_at, created_by, end_reason, ended_at, ended_by, evals, id, live_at, live_by, ref, review_note, reviewed_at, reviewed_by, screen, sha256, shadow, source, sourc | Propose |
| POST | `/api/v1/clients/{tid}/skill-overlays/{agent}/rollback` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | agent, changelog, live, shadow, versions | Rollback |
| GET | `/api/v1/clients/{tid}/skill-overlays/{agent}/versions/{v}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | agent, authors, based_on, change, created_at, created_by, end_reason, ended_at, ended_by, evals, id, live_at, live_by, ref, review_note, reviewed_at, reviewed_by, screen, sha256, shadow, source, sourc | Get Version |
| POST | `/api/v1/clients/{tid}/skill-overlays/{agent}/versions/{v}/discard` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | agent, authors, based_on, change, created_at, created_by, end_reason, ended_at, ended_by, evals, id, live_at, live_by, ref, review_note, reviewed_at, reviewed_by, screen, sha256, shadow, source, sourc | Discard |
| POST | `/api/v1/clients/{tid}/skill-overlays/{agent}/versions/{v}/evaluate` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Evaluate |
| POST | `/api/v1/clients/{tid}/skill-overlays/{agent}/versions/{v}/promote` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | agent, authors, based_on, change, created_at, created_by, end_reason, ended_at, ended_by, evals, id, live_at, live_by, ref, review_note, reviewed_at, reviewed_by, screen, sha256, shadow, source, sourc | Promote |
| POST | `/api/v1/clients/{tid}/skill-overlays/{agent}/versions/{v}/review` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | agent, authors, based_on, change, created_at, created_by, end_reason, ended_at, ended_by, evals, id, live_at, live_by, ref, review_note, reviewed_at, reviewed_by, screen, sha256, shadow, source, sourc | Review |
| POST | `/api/v1/clients/{tid}/skill-overlays/{agent}/versions/{v}/submit` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | agent, authors, based_on, change, created_at, created_by, end_reason, ended_at, ended_by, evals, id, live_at, live_by, ref, review_note, reviewed_at, reviewed_by, screen, sha256, shadow, source, sourc | Submit |
| POST | `/api/v1/clients/{tid}/skill-overlays/{agent}/versions/{v}/withdraw` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | agent, authors, based_on, change, created_at, created_by, end_reason, ended_at, ended_by, evals, id, live_at, live_by, ref, review_note, reviewed_at, reviewed_by, screen, sha256, shadow, source, sourc | Withdraw |

## snowapp

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/servicenow-app` | bearer |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | app_name, client, credentials, installer, installer_switch, on, outbox_waiting, push_errors, reach, records, roles, scope, servicenow, settings, switch, update_set, users | Card |
| POST | `/api/v1/clients/{tid}/servicenow-app/credentials` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | fingerprint, instance, key_id, secret, shown_once | New Credential |
| DELETE | `/api/v1/clients/{tid}/servicenow-app/credentials/{kid}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | key_id, status | Revoke Credential |
| POST | `/api/v1/clients/{tid}/servicenow-app/credentials/{kid}/rotate` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | fingerprint, instance, key_id, secret, shown_once | Rotate Credential |
| POST | `/api/v1/clients/{tid}/servicenow-app/install` | bearer |  | handler | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Install |
| PUT | `/api/v1/clients/{tid}/servicenow-app/settings` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | assignment_group, auto_diagnose, map_by_email, push_notes | Put Settings |
| POST | `/api/v1/clients/{tid}/servicenow-app/sync` | bearer |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | answers, changed, checked, errors, linked, noted, pushed | Sync |
| POST | `/api/v1/clients/{tid}/servicenow-app/users` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Map User |
| DELETE | `/api/v1/clients/{tid}/servicenow-app/users/{snow_user}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Unmap User |
| GET | `/api/v1/servicenow-app/update-set` | bearer | read | none |  | 200 401 403 429 | 200 application/xml | file | Update Set |
| GET | `/api/v1/snow-app/agents` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Live Agents |
| POST | `/api/v1/snow-app/agents/autonomy-request` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Live Autonomy Request |
| GET | `/api/v1/snow-app/approvals` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Approvals |
| POST | `/api/v1/snow-app/approvals/{aid}/decide` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Decide |
| GET | `/api/v1/snow-app/catalogue` | self-authenticating |  | none |  | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Catalogue |
| POST | `/api/v1/snow-app/catalogue/{task}/request` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Catalogue Request |
| GET | `/api/v1/snow-app/changes` | self-authenticating |  | none |  | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Changes |
| GET | `/api/v1/snow-app/drills` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Live Drills |
| POST | `/api/v1/snow-app/drills` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Live Drill Request |
| GET | `/api/v1/snow-app/estate` | self-authenticating |  | none |  | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Estate |
| GET | `/api/v1/snow-app/estate/{ci_id}` | self-authenticating |  | none |  | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Estate Ci |
| GET | `/api/v1/snow-app/estate/{ci_id}/metrics` | self-authenticating |  | none |  | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Live Ci Metrics |
| GET | `/api/v1/snow-app/events` | self-authenticating |  | none |  | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Live Events |
| GET | `/api/v1/snow-app/events/{eid}` | self-authenticating |  | none |  | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Live Event |
| GET | `/api/v1/snow-app/feed` | self-authenticating |  | none |  | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Feed |
| GET | `/api/v1/snow-app/home` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Home |
| GET | `/api/v1/snow-app/knowledge` | self-authenticating |  | none |  | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Knowledge |
| GET | `/api/v1/snow-app/notifications` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Notifications |
| GET | `/api/v1/snow-app/overview` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Overview |
| GET | `/api/v1/snow-app/patterns` | self-authenticating |  | none |  | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Patterns |
| POST | `/api/v1/snow-app/patterns/{pid}/raise-problem` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Raise Problem |
| GET | `/api/v1/snow-app/ping` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 409 413 429 | 200 application/json | client, key_id, ok, on | Ping |
| POST | `/api/v1/snow-app/records/event` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 429 | 200 application/json (not captured) | (not captured) | Record Event |
| GET | `/api/v1/snow-app/records/{table}/{ref}/analysis` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Analysis |
| POST | `/api/v1/snow-app/records/{table}/{ref}/ask` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Ask |
| POST | `/api/v1/snow-app/records/{table}/{ref}/diagnose` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Diagnose |
| POST | `/api/v1/snow-app/records/{table}/{ref}/escalate` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Escalate |
| POST | `/api/v1/snow-app/records/{table}/{ref}/propose-fix` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Propose Fix |
| GET | `/api/v1/snow-app/records/{table}/{ref}/timeline` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Timeline |
| GET | `/api/v1/snow-app/runs/{run_id}` | self-authenticating |  | none |  | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Run |
| GET | `/api/v1/snow-app/work` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 409 413 429 | 200 application/json (not captured) | (not captured) | Work |
| GET | `/api/v1/snow-app/work/{key}` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Work Item |
| POST | `/api/v1/snow-app/work/{key}/ask` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Work Ask |
| POST | `/api/v1/snow-app/work/{key}/escalate` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Work Escalate |
| GET | `/api/v1/snow-app/work/{key}/report` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Live Report |
| POST | `/api/v1/snow-app/work/{key}/report/post` | self-authenticating |  | none | servicenow_app_channel (off: 409 until turned on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json (not captured) | (not captured) | Live Report Post |

## srekpi

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/sre-kpis` | bearer |  | none | sre_kpis (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | can, gateway, kpis, limits, settings, tenant, uploads | Page |
| GET | `/api/v1/clients/{tid}/sre-kpis/kpis` | bearer |  | none | sre_kpis (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | available, filters, headlines, notes, options, paging, range, settings, tickets, tiles | Kpis |
| GET | `/api/v1/clients/{tid}/sre-kpis/report.html` | bearer |  | none | sre_kpis (on, client) | 200 400 401 403 404 409 422 429 | 200 text/html | file | Report Html |
| GET | `/api/v1/clients/{tid}/sre-kpis/report.xlsx` | bearer |  | none | sre_kpis (on, client) | 200 400 401 403 404 409 422 429 | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | file | Report Xlsx |
| GET | `/api/v1/clients/{tid}/sre-kpis/settings` | bearer |  | none | sre_kpis (on, client) | 200 401 403 404 409 422 429 | 200 application/json | ack_targets_min, ageing_days, business_hours, paged_priorities, resolve_targets_h, timezone, transient_min, updated_at, updated_by | Get Settings |
| PUT | `/api/v1/clients/{tid}/sre-kpis/settings` | bearer |  | handler | sre_kpis (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | ack_targets_min, ageing_days, business_hours, paged_priorities, resolve_targets_h, timezone, transient_min, updated_at, updated_by | Put Settings |
| GET | `/api/v1/clients/{tid}/sre-kpis/uploads` | bearer |  | none | sre_kpis (on, client) | 200 401 403 404 409 422 429 | 200 application/json | uploads | List Uploads |
| POST | `/api/v1/clients/{tid}/sre-kpis/uploads` | bearer |  | none | sre_kpis (on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json | bu, bytes, columns, created_at, created_by, filename, first_at, id, kind, last_at, notes, rows, skipped, tz | Upload |
| DELETE | `/api/v1/clients/{tid}/sre-kpis/uploads/{uid}` | bearer |  | none | sre_kpis (on, client) | 200 401 403 404 409 422 429 | 200 application/json | deleted | Delete Upload |

## stores

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| POST | `/api/v1/stores/copilot` | bearer |  | handler | intelligent_stores_module (on, client) | 200 401 403 404 409 422 429 | 200 application/json | answer, as_of, decisions, question, sources, suggested | Copilot |
| GET | `/api/v1/stores/decisions/{did}` | bearer |  | none | intelligent_stores_module (on, client) | 200 401 403 404 409 422 429 | 200 application/json | decision, state | Decision |
| POST | `/api/v1/stores/decisions/{did}/propose` | bearer |  | none | intelligent_stores_module (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | proposal | Propose |
| DELETE | `/api/v1/stores/pack` | bearer |  | none | intelligent_stores_module (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | removed | Pack Delete |
| GET | `/api/v1/stores/pack` | bearer |  | none | intelligent_stores_module (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | extracts, limits, may, pack | Pack Get |
| PUT | `/api/v1/stores/pack` | bearer |  | handler | intelligent_stores_module (on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json | info, saved, sha256, store_id | Pack Put |
| GET | `/api/v1/stores/pack/template` | bearer |  | none |  | 200 401 403 429 | 200 application/json | note, profile, systems, zone_kinds | Pack Template |
| GET | `/api/v1/stores/replay` | bearer |  | none | intelligent_stores_module (on, client) | 200 401 403 404 409 422 429 | 200 application/json | at, clock, decisions, moments, source, state, week | Replay |
| GET | `/api/v1/stores/settings` | bearer |  | none | intelligent_stores_module (on, client) | 200 401 403 404 409 422 429 | 200 application/json | demo, may_change, scope, settings | Settings Get |
| PUT | `/api/v1/stores/settings` | bearer |  | handler | intelligent_stores_module (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | demo, may_change, scope, settings | Settings Put |
| GET | `/api/v1/stores/status` | bearer |  | none | intelligent_stores_module (on, client) | 200 401 403 404 409 422 429 | 200 application/json | agents, clock, data_label, decisions, energy, extracts, may, pack, profile, scope, source, store, summary, switches | Status |
| GET | `/api/v1/stores/twin` | bearer |  | none | intelligent_stores_module (on, client) | 200 401 403 404 409 422 429 | 200 application/json | layout, library, may, source, store_id, twin, versions, zone_links | Twin |
| POST | `/api/v1/stores/twin` | bearer |  | handler | intelligent_stores_module (on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json | changes, floor_id, version | Twin Save |
| POST | `/api/v1/stores/twin/import` | bearer |  | handler | intelligent_stores_module (on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json | kept, layout | Twin Import |
| POST | `/api/v1/stores/twin/link` | bearer |  | handler | intelligent_stores_module (on, client) | 200 401 403 404 409 422 429 | 200 application/json | link | The store uses another Digital Twin floor of the same scope (store design and the replay's overlays). |
| POST | `/api/v1/stores/twin/scale` | bearer |  | handler | intelligent_stores_module (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | layout | Twin Scale |

## stories

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/stories` | bearer |  | none |  | 200 401 403 429 | 200 application/json | dir, errors, settings, stories | Stories |
| GET | `/api/v1/stories/major` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of values | Majors |
| GET | `/api/v1/stories/major/{mid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | bridge, cis, comms, created_by, duration_s, evh_incident_id, has_pir, id, lab_ids, next_update_at, opened_at, pir, resolution, resolved_at, seq, services, severity, source, status, story_run_id, title | Major |
| GET | `/api/v1/stories/major/{mid}/pir.md` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/markdown | file | Major Pir |
| POST | `/api/v1/stories/major/{mid}/resolve` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Major Resolve |
| GET | `/api/v1/stories/runs` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of values | Runs |
| GET | `/api/v1/stories/runs/{rid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | approvals, autopilot, duration_s, elapsed_s, envs, finished_at, id, incidents, labs, major, phase, pir, progress, result, running_here, runs, score, speed, started_at, started_by, status, stop_reason, | Run |
| POST | `/api/v1/stories/runs/{rid}/approve` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Approve |
| GET | `/api/v1/stories/runs/{rid}/pir.md` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/markdown | file | Run Pir |
| GET | `/api/v1/stories/runs/{rid}/result` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | id, result, score, status, story, story_id, story_name | Result |
| POST | `/api/v1/stories/runs/{rid}/stop` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | approvals, autopilot, duration_s, elapsed_s, envs, finished_at, id, incidents, labs, major, phase, pir, progress, result, running_here, runs, score, speed, started_at, started_by, status, stop_reason, | Stop |
| GET | `/api/v1/stories/settings` | bearer |  | none |  | 200 401 403 429 | 200 application/json | detect_full_s, major_auto, major_critical_service, major_min_symptoms, story_update_every_min, update_every_min | Get Settings |
| PUT | `/api/v1/stories/settings` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | detect_full_s, major_auto, major_critical_service, major_min_symptoms, story_update_every_min, update_every_min | Put Settings |
| GET | `/api/v1/stories/{sid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | change_windows, counts, difficulty, duration_min, file, generated, id, lab_status, labs, major_incident, name, ready, runs, summary, tickets, tower_names, towers, truth, weights | Story |
| POST | `/api/v1/stories/{sid}/start` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | approvals, autopilot, duration_s, elapsed_s, envs, finished_at, id, incidents, labs, major, phase, pir, progress, result, running_here, runs, score, speed, started_at, started_by, status, stop_reason, | Start |

## syncguard

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/sync-guard` | bearer |  | none | sync_guard (on, client) | 200 401 403 404 409 422 429 | 200 application/json | key_aliases, limits, on, sources | View |
| POST | `/api/v1/clients/{tid}/sync-guard/compare` | bearer |  | handler | sync_guard (on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json | counts, differ, duplicates, fields, in_step, key, labels, only_left, only_right, truncated | Compare |

## tickets

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| POST | `/api/v1/tickets/analyse` | bearer |  | none |  | 200 400 401 403 404 413 429 | 200 application/json | report, report_id, xlsx | Analyse Upload |
| GET | `/api/v1/tickets/client-demos` | bearer |  | none |  | 200 401 403 429 | 200 application/json | clients, field_service | The studies this person may present as a client demo (Start here > Demo path > Client study demo), by client: the person's own client's, or every client's for a platform admin or a demo presenter.... |
| GET | `/api/v1/tickets/clouds` | bearer |  | none |  | 200 401 403 429 | 200 application/json | clouds, default, simulated_accounts | The clouds a plan can be for: the default, and per cloud its accounts and lab blueprints (one query, one look at the cached blueprints). |
| GET | `/api/v1/tickets/inbox` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | files, folder | The files waiting in the import folder (platform admins): names, sizes and times only. |
| POST | `/api/v1/tickets/inbox/study` | bearer | platform | handler |  | 200 400 401 403 404 409 413 422 429 | 200 application/json | job, poll | Study a file from the import folder for a client (platform admins): {"file": name, "tenant": client id, optional "sheets", "mapping", "months"}. The file leaves the folder at once (moved to the pri... |
| GET | `/api/v1/tickets/jobs/{jid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | bytes, created_at, elapsed_s, error, eta_s, finished_at, id, isolated, kind, label, limit_s, memory, memory_line, notice, owner, pct, projected_s, result_id, seconds, stage, started_at, status, tenant | Job |
| POST | `/api/v1/tickets/jobs/{jid}/cancel` | bearer |  | none |  | 200 401 403 404 405 422 429 | 200 application/json | bytes, created_at, elapsed_s, error, eta_s, finished_at, id, isolated, kind, label, limit_s, notice, owner, pct, projected_s, result_id, seconds, stage, started_at, status, tenant_id, via | Stop a waiting or running study: its owner, or a platform admin. |
| GET | `/api/v1/tickets/plans` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of values | Plans |
| DELETE | `/api/v1/tickets/plans/{pid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | deleted | Delete Plan |
| GET | `/api/v1/tickets/plans/{pid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | approved_at, approved_by, created_at, id, kind, labs, owner, plan, source, status, story_id, study_id, tenant_id, title, updated_at | Plan |
| POST | `/api/v1/tickets/plans/{pid}/approve` | bearer | labs | handler |  | 200 401 403 404 409 422 429 | 200 application/json | approved_at, approved_by, created_at, id, kind, labs, owner, plan, source, status, story_id, study_id, tenant_id, title, updated_at | A platform admin approves the plan: its labs may then be created (each still needs its cost approved). |
| GET | `/api/v1/tickets/plans/{pid}/crm-demo.html` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/html | file | The CRM and CPQ plan and a run's summary as a printable page, for the client (numbers and labels only). |
| GET | `/api/v1/tickets/plans/{pid}/crm-demo.md` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/markdown | file | The CRM and CPQ plan and a run's summary as Markdown, for the client (numbers and labels only). |
| GET | `/api/v1/tickets/plans/{pid}/crm-runs` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Plan Crm Runs |
| POST | `/api/v1/tickets/plans/{pid}/crm-runs` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json | plan_id, run | Plan Crm Run |
| GET | `/api/v1/tickets/plans/{pid}/crm-runs/{rid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | at, by, finished_at, id, kind, live_allowed, plan_id, sandbox_mode, stage_pick, started_at, status, steps, study_id, summary | Plan Crm Run View |
| GET | `/api/v1/tickets/plans/{pid}/erp-demo.html` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The ERP plan and a run's summary as a printable page, for the client (numbers and labels only). |
| GET | `/api/v1/tickets/plans/{pid}/erp-demo.md` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The ERP plan and a run's summary as Markdown, for the client (numbers and labels only). |
| GET | `/api/v1/tickets/plans/{pid}/erp-runs` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Plan Erp Runs |
| POST | `/api/v1/tickets/plans/{pid}/erp-runs` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Plan Erp Run |
| GET | `/api/v1/tickets/plans/{pid}/erp-runs/{rid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | at, by, finished_at, id, live_allowed, live_pick, plan_id, sandbox_mode, started_at, status, steps, study_id, summary | Plan Erp Run View |
| GET | `/api/v1/tickets/plans/{pid}/families.html` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The plan's families and demo order as a printable page (self-contained HTML), for the client team. |
| GET | `/api/v1/tickets/plans/{pid}/families.md` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The plan's families and demo order as Markdown, for the client team. |
| GET | `/api/v1/tickets/plans/{pid}/fsm-demo.html` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The field service plan and a run's summary as a printable page, for the client (numbers and labels only). |
| GET | `/api/v1/tickets/plans/{pid}/fsm-demo.md` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The field service plan and a run's summary as Markdown, for the client (numbers and labels only). |
| GET | `/api/v1/tickets/plans/{pid}/fsm-runs` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Plan Fsm Runs |
| POST | `/api/v1/tickets/plans/{pid}/fsm-runs` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Plan Fsm Run |
| GET | `/api/v1/tickets/plans/{pid}/fsm-runs/{rid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Plan Fsm Run View |
| POST | `/api/v1/tickets/plans/{pid}/labs` | bearer | labs | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | faults, lab, next | Create one of the plan's labs as a draft (Labs service). Platform admins only, after the plan is approved; the lab's cost is then planned and approved on the Labs page before anything is built. |
| GET | `/api/v1/tickets/plans/{pid}/replay` | bearer | labs | none |  | 200 401 403 404 422 429 | 200 application/json | items | Replay |
| POST | `/api/v1/tickets/plans/{pid}/replay` | bearer | labs | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Raise the plan's replay tickets in the service desk, one by one, on their channels. |
| POST | `/api/v1/tickets/plans/{pid}/story` | bearer | platform | none |  | 200 401 403 404 409 422 429 | 200 application/json | labs, start, story_id | Install the plan's generated story beside the stories (var/stories, never the repository). |
| GET | `/api/v1/tickets/plans/{pid}/story.yaml` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/yaml | file | Plan Story |
| GET | `/api/v1/tickets/plans/{pid}/tour` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | brief, checklist, client, figures, finish, generated_at, labs, minutes, notes, plan, stops, story, study | Tour |
| GET | `/api/v1/tickets/reports/{report_id}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | autonomy, data_quality, effort_released, generated_at, matching, privacy, read, report_id, source, tasks_all, top_tasks, totals, unmatched | Report Json |
| GET | `/api/v1/tickets/reports/{report_id}.xlsx` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | file | Report Xlsx |
| POST | `/api/v1/tickets/sheets` | bearer |  | none |  | 200 400 401 403 413 429 | 200 application/json | bytes, file, format, recommended, sheets, upload, upload_kept_s | The upload's sheets with their scores, kinds and recommended sheets (samples only). The file is kept for an hour under "upload", so the study starts from it without the browser sending it again. |
| GET | `/api/v1/tickets/studies` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of values | Studies |
| POST | `/api/v1/tickets/studies` | bearer |  | none |  | 200 400 401 403 404 410 413 429 | 200 application/json | job, poll | Start Study |
| DELETE | `/api/v1/tickets/studies/{sid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Delete a study (its client's admins and platform admins): from memory and from the saved studies, and its share of the ticket essence with it (controlplane/essence). Plans saved from it stay (aggre... |
| GET | `/api/v1/tickets/studies/{sid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | combined, essence_feed, estate, generated_at, insights, performance, plan, preventive_feed, privacy, read, reports, source, study_id, style | Study |
| GET | `/api/v1/tickets/studies/{sid}.md` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/markdown | file | Study Md |
| GET | `/api/v1/tickets/studies/{sid}.xlsx` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | file | Study Xlsx |
| POST | `/api/v1/tickets/studies/{sid}/ask` | bearer |  | handler | ticket_model_steps (off: 409 until turned on, client) | 200 400 401 403 404 409 410 422 429 | 200 application/json | answer, basis, by, dims, matched, model, note, query, question, read_as, table, unit, value | Ask |
| GET | `/api/v1/tickets/studies/{sid}/client-demo` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | blocks, checklist, client, close_min, finish, generated_at, minutes, notes, open_min, plans, proof_notes, proofs, real, steps, stops, study, target | The study's client demo: its families, ERP and CRM scenarios in order, each on its best proof, the stops of the demo path and the checklist (clientdemo.py). Computed now from the study's client's o... |
| GET | `/api/v1/tickets/studies/{sid}/client-demo.html` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/html | file | The client demo's run sheet as a printable page (numbers and labels only). |
| GET | `/api/v1/tickets/studies/{sid}/client-demo.md` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/markdown | file | The client demo's run sheet as Markdown (numbers and labels only). |
| POST | `/api/v1/tickets/studies/{sid}/client-demo/stage` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | crm, erp, fsm | Stage the client demo's runs before the demo: the study's ERP and CRM plans (saved now when there are none) run once each, as Run this demo would ({"erp_live": [...], "crm_stage": [...]}: the scena... |
| POST | `/api/v1/tickets/studies/{sid}/columns` | bearer |  | handler | ticket_model_steps (off: 409 until turned on, client) | 200 400 401 403 404 409 410 422 429 | 200 application/json | categories, columns, generated_at, model, plan, risks, rows, sample, summary | Columns Run |
| POST | `/api/v1/tickets/studies/{sid}/columns/estimate` | bearer |  | handler | ticket_model_steps (off: 409 until turned on, client) | 200 400 401 403 404 409 410 422 429 | 200 application/json | max_rows, method, model, model_state, of, rows, study_tickets | Columns Estimate |
| POST | `/api/v1/tickets/studies/{sid}/compare-read` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | This study's read against another console's read of the same export: the body is that console's read figures (GET .../read-figures there) or its whole study. Every figure side by side (a: this cons... |
| GET | `/api/v1/tickets/studies/{sid}/crm-plan` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | actions, coverage, crm_families, features, kind, labs, notes, sandbox_mode, system | The study's CRM and quote-to-cash families and the Salesforce CPQ scenarios that demonstrate them; not saved. |
| GET | `/api/v1/tickets/studies/{sid}/crm-runs` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | plan_id, runs | The study's saved CRM and CPQ demo plan (for its client) and its runs, newest first. |
| POST | `/api/v1/tickets/studies/{sid}/crm-runs` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | plan_id, run | Run this demo from the study: the client's saved CRM plan (saved now when there is none), its scenarios queued. |
| GET | `/api/v1/tickets/studies/{sid}/enrich` | bearer |  | none | ticket_model_steps (off: 409 until turned on, client) | 200 401 403 404 409 422 429 | 200 application/json | columns, dims, kinds, labels, max_columns, max_rows, model, patterns, presets, queries, rca, sheets, source, switches | Enrich State |
| GET | `/api/v1/tickets/studies/{sid}/erp-plan` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The study's ERP families and the Oracle sandbox scenarios that demonstrate them; not saved. |
| GET | `/api/v1/tickets/studies/{sid}/erp-runs` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The study's saved ERP demo plan (for its client) and its runs, newest first. |
| POST | `/api/v1/tickets/studies/{sid}/erp-runs` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Run this demo from the study: the client's saved ERP plan (saved now when there is none), its scenarios queued. |
| GET | `/api/v1/tickets/studies/{sid}/families` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The study's service-desk families for one cloud, with their lab faults and a demo order; not saved. |
| GET | `/api/v1/tickets/studies/{sid}/fsm-plan` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The study's field service issues ranked by tickets and the Field Service twin's scenarios that fix them; not saved. |
| GET | `/api/v1/tickets/studies/{sid}/fsm-runs` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The study's saved field service plan (for its client), its runs newest first and each scenario's newest step. |
| POST | `/api/v1/tickets/studies/{sid}/fsm-runs` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Run the field service demo from the study: the client's saved plan (saved now when there is none). |
| GET | `/api/v1/tickets/studies/{sid}/plan` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The study's demo plan for one cloud, not saved (the plan form shows it as the cloud is chosen). |
| POST | `/api/v1/tickets/studies/{sid}/plans` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | approved_at, approved_by, created_at, id, kind, labs, owner, plan, source, status, story_id, study_id, tenant_id, title, updated_at | Save Plan |
| POST | `/api/v1/tickets/studies/{sid}/rca` | bearer |  | handler | ticket_model_steps (off: 409 until turned on, client) | 200 400 401 403 404 409 410 422 429 | 200 application/json | by, confidence, contributing_factors, dropped, evidence, generated_at, pattern, prevention, probable_cause, resolution_steps, summary, unknowns | Root Cause |
| GET | `/api/v1/tickets/studies/{sid}/read-figures` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | The study's read figures (compare.py): per sheet the lines, records, skipped records and why, dates read, duplicate ids and matches; counts and settings only, never a ticket's text. Download it on... |
| POST | `/api/v1/tickets/studies/{sid}/reread` | bearer |  | handler |  | 200 400 401 403 404 410 422 429 | 200 application/json (not captured) | (not captured) | Read a study again from its kept upload with the current reader: {"date_order": "auto"\|"dmy"\|"mdy"} (default: the order it was studied with). The study keeps its id (its links, plans and brief stay... |
| GET | `/api/v1/tickets/studies/{sid}/runbook` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | approvals, can, client, generated_at, hosted, live, minutes, notes, preflight, proof_notes, runbook_id, simulated, steps, study, target | The study's client demo runbook for its client, computed now (runbook.py). |
| GET | `/api/v1/tickets/studies/{sid}/runbook/evidence` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | generated_at, proof_notes, runbook, steps, study_at, summary, title | The runbook's evidence pack (figures only). |
| GET | `/api/v1/tickets/studies/{sid}/runbook/evidence.html` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/html | file | The runbook's evidence pack as a printable page. |
| GET | `/api/v1/tickets/studies/{sid}/runbook/evidence.md` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/markdown | file | The runbook's evidence pack as Markdown. |
| POST | `/api/v1/tickets/studies/{sid}/runbook/preflight` | bearer | labs; platform | none |  | 200 401 403 404 422 429 | 200 application/json | at, by, jobs, live, runbook, steps, summary, systems, total | Pre-flight all steps: the live readiness (readiness.py) of every live step at once, kept with the runbook; for a platform admin who is not a presenter also the deeper pre-flight of each system the... |
| POST | `/api/v1/tickets/studies/{sid}/runbook/steps/{step_id}/start` | bearer |  | handler |  | 200 202 400 401 403 404 409 422 429 | 200 application/json | href, launch, runbook_id | Start one step: its live run (LIVE, a platform admin) or its simulated twin ({"simulate": true}); answers with the run's page. Presenters replay; they do not start steps. |
| DELETE | `/api/v1/tickets/studies/{sid}/source` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | deleted | Delete the study's kept upload now (the study itself stays). |
| GET | `/api/v1/tickets/studies/{sid}/source` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Whether the study's upload is still kept for a re-read: its file name, size, until when, the options it was studied with (never its path or contents). |
| GET | `/api/v1/tickets/tours` | bearer | read | none |  | 200 401 403 429 | 200 application/json | clients, minutes | The clients this person may present, with their tickets-to-lab plans (newest first): only clients with a ticket study the console still holds. |

## towers

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/towers` | bearer | read | none |  | 200 401 403 429 | 200 application/json | days, demo, maturity, outcomes, personas, stages, status_note, towers | Towers |
| GET | `/api/v1/towers/{slug}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json | catalogue_name, control, control_groups, days, deeper, demo, demo_data, focus, headline, icon, id, labs, lead, maturity, maturity_name, maturity_what, name, neighbours, outcomes, problems, proof, run, | Tower |

## transition

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/transition` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | alerts, can, counts, jobs, knowledge, parties, phases, programme, rag, readiness, sample_client, sample_possible, tenant, timeline, towers, trend | Overview |
| PUT | `/api/v1/clients/{tid}/transition` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | built_at, built_by, created_at, end_date, id, mode, model, rev, route, signoff_separate, start_date, status, tenant_id, updated_at, updated_by | Save Programme |
| GET | `/api/v1/clients/{tid}/transition/answers` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, changed, default, formula, questions, sources | Per question with candidate answers: how many, their sources in rank order and the one accepted. ?tower= one tower ("whole": the whole transition's), ?gaps=true the open and asked questions only. |
| POST | `/api/v1/clients/{tid}/transition/answers/settle` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | sync | The KT questions answered from the articles as they are now (after a batch of uploads); audited. |
| GET | `/api/v1/clients/{tid}/transition/answers/sources` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, changed, default, formula, sources, upload | The client's sources in order with their weights and articles, and what an upload takes. |
| PUT | `/api/v1/clients/{tid}/transition/answers/sources` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | changed, default, formula, sources, sync | {"sources": [{"source", "weight"}, ...]}: the order and weights of the sources (the transition manager; the client's admins and platform admins). Audited with the order before and after; the questi... |
| GET | `/api/v1/clients/{tid}/transition/answers/{qid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Question Answers |
| POST | `/api/v1/clients/{tid}/transition/answers/{qid}/merge` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The merged draft ("best of all sources"): nothing is kept until a person accepts it. Audited (counts). |
| POST | `/api/v1/clients/{tid}/transition/answers/{qid}/merge/accept` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | {"sentences": [{"text", "doc_id"}], "mode", "route", "model"}: the merged answer a person accepts (each sentence citing one of the question's answers) becomes the question's answer, marked derived.... |
| POST | `/api/v1/clients/{tid}/transition/answers/{qid}/vote` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | {"doc_id", "vote": 1 \| -1 \| 0, "comment"}: anyone who can read the transition (never a demo presenter); one vote per person per candidate (0 takes it back). Audited. |
| POST | `/api/v1/clients/{tid}/transition/answers/{qid}/{action}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | {"doc_id", "note"}: pick (the answer used), unpick, drop (hidden, kept in the history), restore, link (another article of the client, to this question) or unlink. A tower lead (contribute_transitio... |
| GET | `/api/v1/clients/{tid}/transition/articles` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | articles, can, counts, issues, statuses, tasks, unmatched, without | The client's knowledge articles with the issues each is linked to and why, the ones linked to nothing, the issues without one, and what is linked to each task (the Knowledge transfer and Handover v... |
| POST | `/api/v1/clients/{tid}/transition/articles/apply` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | counts, sync | Match the client's articles again and answer the KT questions from them now (no full build); audited. |
| POST | `/api/v1/clients/{tid}/transition/articles/upload` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | multipart, field "file" (one or more; the Knowledge tab's limits), form fields "source" (client, incumbent, ours or ai), "owner", "date" (YYYY-MM-DD), "replace" (1, the default: an article replaces... |
| GET | `/api/v1/clients/{tid}/transition/articles/{doc_id}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | One article as Markdown (rebuilt from its passages) with its status, owner and the issues it is linked to. |
| PATCH | `/api/v1/clients/{tid}/transition/articles/{doc_id}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | {"status": "validated" \| "draft", "owner"}: validated in KT (who and when are recorded) turns the article's answers into checked ones; back to draft makes them drafts again. Audited. |
| GET | `/api/v1/clients/{tid}/transition/articles/{doc_id}/download` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The article as a Markdown file (with its front matter), rebuilt from its passages; audited. |
| POST | `/api/v1/clients/{tid}/transition/articles/{doc_id}/links` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | {"task_row"}: the article linked to this issue by hand (a person's link comes first); audited. |
| DELETE | `/api/v1/clients/{tid}/transition/articles/{doc_id}/links/{task_row}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | The article taken off this issue by hand: kept off on every rebuild; its answers there go back to open. Audited. |
| PATCH | `/api/v1/clients/{tid}/transition/articles/{doc_id}/source` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | {"source", "date", "owner"}: an article's source (client, incumbent or ai; ours only through the upload, which strips another account's details), its date ("" for none) and owner. Audited; the ques... |
| GET | `/api/v1/clients/{tid}/transition/banks` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | accept, banks, batch_files, batch_mb, can, max_files, max_import, max_mb, max_questions, readers, request_files, sources | List Banks |
| GET | `/api/v1/clients/{tid}/transition/banks/articles` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | linked, total, towers | The knowledge articles the transition still needs, per tower (the bank questions no article covers). |
| POST | `/api/v1/clients/{tid}/transition/banks/import` | bearer |  | handler |  | 200 400 401 403 404 409 410 422 429 | 200 application/json | bank, counts | {"token", "skip"} after a preview, or the files themselves (multipart, form fields "skip" and "source"). |
| POST | `/api/v1/clients/{tid}/transition/banks/preview` | bearer |  | none |  | 200 400 401 403 404 410 422 429 | 200 application/json | batch, counts, files, items, readers, source, token, towers | The files read, stripped and mapped, nothing saved: the token imports exactly these files (for an hour, the same person), or takes the next batch of the same bank (form field "token"). |
| GET | `/api/v1/clients/{tid}/transition/banks/questions` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | kb_required, questions, shown, sources, total | Bank Questions |
| DELETE | `/api/v1/clients/{tid}/transition/banks/{bank}` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json | bank, kept, kept_by, note, removed | Remove Bank |
| GET | `/api/v1/clients/{tid}/transition/baselines` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | baselines, can, max | List Baselines |
| POST | `/api/v1/clients/{tid}/transition/baselines` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | current, end_date, id, n, name, rows, start_date | Make Baseline |
| GET | `/api/v1/clients/{tid}/transition/baselines/{bid}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, created_by, current, end_date, id, intact, n, name, note, plan, rows, start_date | One Baseline |
| POST | `/api/v1/clients/{tid}/transition/baselines/{bid}/current` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | id, n, name | Current Baseline |
| POST | `/api/v1/clients/{tid}/transition/build` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | job | -> {"job"}. body {"budget_s"}: a shorter time budget than the console's (build.BUDGET_S), never a longer one. |
| GET | `/api/v1/clients/{tid}/transition/criteria` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | criteria, metrics, phases | Criteria |
| POST | `/api/v1/clients/{tid}/transition/criteria` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | id | Add Criterion |
| POST | `/api/v1/clients/{tid}/transition/criteria/agree` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | agreed | Agree |
| PATCH | `/api/v1/clients/{tid}/transition/criteria/{cid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | id | Patch Criterion |
| GET | `/api/v1/clients/{tid}/transition/evidence` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | baseline, evidence, itsm, jobs, phases, trend | Evidence |
| POST | `/api/v1/clients/{tid}/transition/evidence` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created_at, created_by, id, matched, needed_incumbent, note, phase, sla_tickets, source, tenant_id, tickets, tower, week, within_sla | Add Evidence |
| DELETE | `/api/v1/clients/{tid}/transition/evidence/{rid}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | removed | Remove Evidence |
| GET | `/api/v1/clients/{tid}/transition/gantt` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | baseline, baselines, can, dated, end, phases, programme, rows, start, today | Gantt |
| PATCH | `/api/v1/clients/{tid}/transition/gantt/dates` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | from, key, kind, to | Gantt Dates |
| GET | `/api/v1/clients/{tid}/transition/gates` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, current, gates, measures, programme, signoffs, today, towers, units, waves, waves_active | Gates |
| PUT | `/api/v1/clients/{tid}/transition/gates/waves` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | waves | Put Waves |
| PATCH | `/api/v1/clients/{tid}/transition/gates/{gate}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | advance, approver, by_wave, criteria_config, customised, date, dates, id, kpis_config, name, next_name, next_phase, owner, per_wave, phase_names, phases, scopes, status, status_name, updated_at, updat | Configure |
| POST | `/api/v1/clients/{tid}/transition/gates/{gate}/approve` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | gate, id, moved, status, wave | Approve |
| PUT | `/api/v1/clients/{tid}/transition/gates/{gate}/checks/{cid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | gate, item, kind, value, wave | A check the console cannot measure, confirmed (true) or marked not met (false), with its evidence. |
| PUT | `/api/v1/clients/{tid}/transition/gates/{gate}/kpis/{kpi}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | gate, item, kind, value, wave | A KPI's value for the gate (and wave), with its evidence; who entered it and when are kept. |
| POST | `/api/v1/clients/{tid}/transition/gates/{gate}/reject` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | gate, id, moved, status, wave | Reject |
| POST | `/api/v1/clients/{tid}/transition/gates/{gate}/request` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | gate, id, snapshot, status, wave | Ask |
| POST | `/api/v1/clients/{tid}/transition/gates/{gate}/withdraw` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | id, status | Withdraw |
| GET | `/api/v1/clients/{tid}/transition/handover` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | catalogue, levels, out_of_scope, owners, states, towers | Handover |
| GET | `/api/v1/clients/{tid}/transition/insights` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | built, tools | Insights |
| GET | `/api/v1/clients/{tid}/transition/jobs/{jid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | created_at, error, finished_at, id, kind, label, owner, pct, result, seconds, stage, started_at, status, tenant_id | Job |
| GET | `/api/v1/clients/{tid}/transition/kt` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | coverage, kb, kb_required, session_questions, sessions, tasks, totals, tower, tower_questions, towers | Kt |
| POST | `/api/v1/clients/{tid}/transition/kt/asked` | bearer |  | handler |  | 200 401 403 404 422 429 | 200 application/json | asked | A gap session was sent to (or held with) the incumbent: its open questions become "asked". |
| GET | `/api/v1/clients/{tid}/transition/kt/gaps` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | can, counts, gaps, owners, priorities, shown, today, total, towers | Gaps |
| GET | `/api/v1/clients/{tid}/transition/kt/gaps.csv` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 text/csv | file | Gaps Csv |
| POST | `/api/v1/clients/{tid}/transition/kt/gaps/assign` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | changed | The same owner, due date or priority on several gaps (contributors too). |
| GET | `/api/v1/clients/{tid}/transition/kt/questionnaire.xlsx` | bearer |  | none |  | 200 401 403 404 422 429 503 | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | file | The KT questionnaire as an Excel workbook (ktexcel.py): every question with its answer, status, owner, dates and a link to the knowledge article behind the answer (audited). |
| POST | `/api/v1/clients/{tid}/transition/kt/questions` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | answer, answered_at, answered_by, cites, id, origin, status, task_row, text, tower | Add Question |
| PATCH | `/api/v1/clients/{tid}/transition/kt/questions/{qid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | answer, answered_at, answered_by, cites, gap, id, origin, session, status, task_row, text, tower | {"status", "answer"} answers, checks or drops it; {"owner", "due", "priority", "notes"} are the gap's details (contributors too); {"text", "tower", "task_row"} change the question itself (the manag... |
| GET | `/api/v1/clients/{tid}/transition/kt/sessions` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | can, counts, free_by_tower, free_gaps, session_questions, sessions, statuses, total, towers | Schedule |
| POST | `/api/v1/clients/{tid}/transition/kt/sessions` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | attendees, counts, created_at, created_by, date, facilitator, id, late, minutes, notes, origin, owner, questions, start, status, title, tower, tower_name, updated_at, updated_by | Add Session |
| POST | `/api/v1/clients/{tid}/transition/kt/sessions/suggest` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | created, ids, limited, towers | Suggest |
| DELETE | `/api/v1/clients/{tid}/transition/kt/sessions/{sid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | removed | Remove Session |
| PATCH | `/api/v1/clients/{tid}/transition/kt/sessions/{sid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | asked, attendees, counts, created_at, created_by, date, facilitator, id, late, minutes, notes, origin, owner, questions, start, status, title, tower, tower_name, updated_at, updated_by | A contributor may mark a session held and write its notes; everything else is the managers'. |
| GET | `/api/v1/clients/{tid}/transition/method` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | criteria, levels, metrics, parties, phases, raci, tools | Method |
| GET | `/api/v1/clients/{tid}/transition/monitoring` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | access, integrations, itsm, towers | Monitoring |
| POST | `/api/v1/clients/{tid}/transition/monitoring/alerts` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Add Alerts |
| POST | `/api/v1/clients/{tid}/transition/monitoring/check` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | connected, tools | Whether the towers' tools that are console integrations are connected now (the console's own state; no call is made to the tools). |
| POST | `/api/v1/clients/{tid}/transition/monitoring/tools` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Add Tool |
| DELETE | `/api/v1/clients/{tid}/transition/monitoring/{rid}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Remove Monitoring |
| PATCH | `/api/v1/clients/{tid}/transition/monitoring/{rid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Patch Tool |
| GET | `/api/v1/clients/{tid}/transition/pack.html` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/html | file | The status pack as one printable page: inline styles only, no script, nothing loaded from elsewhere. |
| GET | `/api/v1/clients/{tid}/transition/plan` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | end_date, items, parties, start_date, timeline, towers, weeks | Plan |
| POST | `/api/v1/clients/{tid}/transition/plan` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | due, edited, id, key, ord, origin, owner, party, phase, start, status, tenant_id, title, tower, updated_at, updated_by, uses, week | Add Plan |
| GET | `/api/v1/clients/{tid}/transition/plan-import` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | accept, can, formats, max_items, max_mb, max_rows | Import Info |
| POST | `/api/v1/clients/{tid}/transition/plan-import/apply` | bearer |  | handler |  | 200 400 401 403 404 409 410 422 429 | 200 application/json | counts, file, programme_made | Import Apply |
| POST | `/api/v1/clients/{tid}/transition/plan-import/preview` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | counts, empty, file, new_programme, programme, rows, token, unread, warnings | One file read and mapped onto the plan; nothing saved. The token applies exactly this file (an hour, the same person). |
| DELETE | `/api/v1/clients/{tid}/transition/plan/{rid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | removed | A plan item removed; a generated one is not added again by the next build. |
| PATCH | `/api/v1/clients/{tid}/transition/plan/{rid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | due, edited, id, key, ord, origin, owner, party, phase, start, status, tenant_id, title, tower, updated_at, updated_by, uses, week | {"status"} (contributors too); {"title", "owner", "week", "party", "start", "due"} (the managers). A build keeps the fields a person changed (ktwork.kept). |
| GET | `/api/v1/clients/{tid}/transition/preview` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | budget_s, built_at, documents, estimate_s, fits, kb, limits, model, notes, passages, questions, seconds, tasks, tickets, towers, with_passages | The dry run (build.preview): what a build would read and skip, the towers, questions and model calls it would make, against the time budget. Nothing is saved, the model is not called; anyone who ca... |
| GET | `/api/v1/clients/{tid}/transition/report.md` | bearer |  | none |  | 200 401 403 404 422 429 | 200 text/markdown | file | Report Md |
| GET | `/api/v1/clients/{tid}/transition/risks` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | kinds, risks | Risks |
| POST | `/api/v1/clients/{tid}/transition/risks` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | cites, created_at, id, key, kind, mitigation, origin, owner, severity, status, tenant_id, text, tower, updated_at, updated_by | Add Risk |
| PATCH | `/api/v1/clients/{tid}/transition/risks/{rid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | cites, created_at, id, key, kind, mitigation, origin, owner, severity, status, tenant_id, text, tower, updated_at, updated_by | Patch Risk |
| POST | `/api/v1/clients/{tid}/transition/sample` | bearer | platform | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | job | A sample programme on one of the console's fictitious demo clients (sample.py). Platform admins only (never a presenter); refused on every other client. Replacing an existing transition is asked fo... |
| GET | `/api/v1/clients/{tid}/transition/signoffs` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | separate, signoffs, towers | Signoffs |
| POST | `/api/v1/clients/{tid}/transition/signoffs` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Ask Signoff |
| GET | `/api/v1/clients/{tid}/transition/sources` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | alerts, alerts_query, available, incumbent, integration, kb, last_result, last_sync, linked, query, table, towers, us | Sources |
| PUT | `/api/v1/clients/{tid}/transition/sources` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | alerts, alerts_query, incumbent, integration, last_result, last_sync, linked, query, table, towers, us | Put Sources |
| PUT | `/api/v1/clients/{tid}/transition/sources/kb` | bearer | platform | handler |  | 200 400 401 403 404 422 429 | 200 application/json | answered, articles, error, last_read, linked, query | The client's ServiceNow knowledge articles as a KT answer source (read only, with the filter that selects this client's articles only). Platform admins: it reads with the console's integration cred... |
| GET | `/api/v1/clients/{tid}/transition/status-report` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | baselines, can, periods, previous, report | Report Now |
| GET | `/api/v1/clients/{tid}/transition/status-report/draft.{fmt}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/vnd.openxmlformats-officedocument.presentationml.presentation | file | Report Now File |
| GET | `/api/v1/clients/{tid}/transition/status-reports` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | can, max, reports | Reports |
| POST | `/api/v1/clients/{tid}/transition/status-reports` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | record, report | Issue |
| GET | `/api/v1/clients/{tid}/transition/status-reports/{rid}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/json | record, report | One Report |
| GET | `/api/v1/clients/{tid}/transition/status-reports/{rid}/report.{fmt}` | bearer |  | none |  | 200 401 403 404 422 429 | 200 application/vnd.openxmlformats-officedocument.presentationml.presentation | file | One Report File |
| POST | `/api/v1/clients/{tid}/transition/sync` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | job | Sync |
| POST | `/api/v1/clients/{tid}/transition/tasks` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Add Task |
| PATCH | `/api/v1/clients/{tid}/transition/tasks/{rid}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Patch Task |
| POST | `/api/v1/clients/{tid}/transition/templates` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | id, name, stats | This client's set-up saved as a template: scrubbed of client data before it is kept. |
| POST | `/api/v1/clients/{tid}/transition/templates/{pid}/apply` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | done, end_date, notes, start_date, template | Apply Template |
| PATCH | `/api/v1/clients/{tid}/transition/towers/{tower}` | bearer |  | handler |  | 200 400 401 403 404 422 429 | 200 application/json | in_scope, tower | Patch Tower |
| POST | `/api/v1/clients/{tid}/transition/towers/{tower}/advance` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Advance |
| GET | `/api/v1/clients/{tid}/transition/variance` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | baseline, line, rows, summary | Variance |
| GET | `/api/v1/clients/{tid}/transition/variance.csv` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 text/csv | file | Variance Csv |
| GET | `/api/v1/clients/{tid}/transition/variance.xlsx` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/vnd.openxmlformats-officedocument.spreadsheetml.sheet | file | Variance Xlsx |
| GET | `/api/v1/transition/portfolio` | bearer | read | none |  | 200 401 403 429 | 200 application/json | programmes, sample | Status only (numbers, phases, dates) per client. Platform admins: every client with a transition; a client's own people: their own client only. Never another client's content. |
| DELETE | `/api/v1/transition/sample` | bearer | platform | none |  | 200 400 401 403 409 429 | 200 application/json | removed, rows, tables | The sample client removed with everything it holds (its transition, its Knowledge, its sign-offs in Approvals ...), in one action; the audit trail keeps what happened. Platform admins only, never a... |
| GET | `/api/v1/transition/sample` | bearer | read | none |  | 200 401 403 429 | 200 application/json | built, exists, jobs, name, possible, removable, tenant | The dedicated sample client: whether it exists and has its sample programme, and what the caller may do. A client's own people see that it exists only (it is not theirs). |
| POST | `/api/v1/transition/sample` | bearer | platform | handler |  | 200 401 403 409 422 429 | 200 application/json | job, link, made, tenant | "Show a sample transition", on any console: the dedicated sample client is made when there is none (sample.py: marked as made by this module, left out of billing and usage) and its sample programme... |
| GET | `/api/v1/transition/templates` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | templates | List Templates |
| DELETE | `/api/v1/transition/templates/{pid}` | bearer | platform | none |  | 200 400 401 403 404 422 429 | 200 application/json | removed | Remove Template |
| GET | `/api/v1/transition/templates/{pid}` | bearer |  | none |  | 200 400 401 403 404 422 429 | 200 application/json | builtin, created_at, created_by, id, intact, name, note, stats, summary | One Template |

## twin

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| POST | `/api/v1/twin/buildings/{bid}/floors` | bearer |  | handler | digital_twin_builder (on, client); digital_twin_module (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | floor | Floor Create |
| GET | `/api/v1/twin/buildings/{bid}/model` | bearer |  | none | digital_twin_module (on, client) | 200 401 403 404 409 422 429 | 200 application/json | building, floors, site | Model |
| DELETE | `/api/v1/twin/floors/{fid}` | bearer |  | none | digital_twin_builder (on, client); digital_twin_module (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | removed | Floor Delete |
| GET | `/api/v1/twin/floors/{fid}` | bearer |  | none | digital_twin_builder (on, client); digital_twin_module (on, client) | 200 401 403 404 409 422 429 | 200 application/json | building, files, floor, layout, library, links, may, site, versions, zone_kinds | Floor |
| PATCH | `/api/v1/twin/floors/{fid}` | bearer |  | handler | digital_twin_builder (on, client); digital_twin_module (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | floor | Floor Update |
| GET | `/api/v1/twin/floors/{fid}/export` | bearer |  | none | digital_twin_module (on, client) | 200 400 401 403 404 409 422 429 | 200 image/vnd.dxf | file | Export |
| POST | `/api/v1/twin/floors/{fid}/import` | bearer |  | handler | digital_twin_builder (on, client); digital_twin_module (on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json | kept, layout | Plan Import |
| POST | `/api/v1/twin/floors/{fid}/layout` | bearer |  | handler | digital_twin_builder (on, client); digital_twin_module (on, client) | 200 400 401 403 404 409 413 422 429 | 200 application/json | changes, version | Layout Save |
| GET | `/api/v1/twin/library` | bearer |  | none | digital_twin_module (on, client) | 200 401 403 404 409 422 429 | 200 application/json | library, zone_kinds | Library |
| POST | `/api/v1/twin/scale` | bearer |  | handler | digital_twin_module (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | layout | Scale |
| GET | `/api/v1/twin/sites` | bearer |  | none | digital_twin_builder (on, client); digital_twin_module (on, client) | 200 401 403 404 409 422 429 | 200 application/json | may, sites | Sites |
| POST | `/api/v1/twin/sites` | bearer |  | handler | digital_twin_builder (on, client); digital_twin_module (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | site | Site Create |
| DELETE | `/api/v1/twin/sites/{sid}` | bearer |  | none | digital_twin_builder (on, client); digital_twin_module (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | removed | Site Delete |
| POST | `/api/v1/twin/sites/{sid}/buildings` | bearer |  | handler | digital_twin_builder (on, client); digital_twin_module (on, client) | 200 400 401 403 404 409 422 429 | 200 application/json | building | Building Create |
| GET | `/api/v1/twin/status` | bearer |  | none | digital_twin_builder (on, client); digital_twin_module (on, client) | 200 401 403 404 409 422 429 | 200 application/json | formats, industries, limits, may, scope, switches | Status |

## txtrace

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/txtrace` | bearer | platform | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | adapters, attention, candidates, elapsed_ms, errors, facts, found, hops, ids, lab, lookups, owner, process, query, read_only, sources, started_at, summary, task, truncated, verdict, verdict_label | Run Trace |
| GET | `/api/v1/txtrace/adapters` | bearer | platform | none |  | 200 401 403 429 | 200 application/json | adapters, kinds, labs, read_only | List Adapters |
| GET | `/api/v1/txtrace/samples` | bearer |  | none |  | 200 401 403 429 | 200 application/json | items | Samples |

## vendorassets

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/clients/{tid}/vendors-assets` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | assets, can, counts, documents, due, no_prices, options, sample_available, settings, tenant | Tab |
| GET | `/api/v1/clients/{tid}/vendors-assets/alerts` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | alerts, due, settings | Alerts |
| POST | `/api/v1/clients/{tid}/vendors-assets/alerts/check` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | cleared, due, raised | Alerts Check |
| GET | `/api/v1/clients/{tid}/vendors-assets/assets` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | filtered, items, offset, summary, total | Assets |
| POST | `/api/v1/clients/{tid}/vendors-assets/assets` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | asset_class, asset_tag, ci_id, ci_missing, cloud, contract, coverage, covered, end_of_life, end_of_sale, end_of_support, flags, hardware, id, in_cmdb, manufacturer, model, name, notes, owner, owner_fr | Asset Add |
| GET | `/api/v1/clients/{tid}/vendors-assets/assets.csv` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 text/csv | file | Assets Csv |
| POST | `/api/v1/clients/{tid}/vendors-assets/assets/import` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | added, dry_run, ignored_columns, refused, refused_count, rows, updated | Assets Import |
| DELETE | `/api/v1/clients/{tid}/vendors-assets/assets/{aid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | ci_id, removed | Asset Remove |
| GET | `/api/v1/clients/{tid}/vendors-assets/assets/{aid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Asset |
| PATCH | `/api/v1/clients/{tid}/vendors-assets/assets/{aid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | asset_class, asset_tag, ci_id, ci_missing, cloud, contract, coverage, covered, end_of_life, end_of_sale, end_of_support, flags, hardware, id, in_cmdb, manufacturer, model, name, notes, owner, owner_fr | Asset Update |
| GET | `/api/v1/clients/{tid}/vendors-assets/contracts` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | contracts | Contracts |
| POST | `/api/v1/clients/{tid}/vendors-assets/contracts` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 500 | 200 application/json | assets, coverage, covers_hardware, days_left, document, end_date, entitlement_id, hours, hours_name, id, notes, number, renewal_owner, response, services, start_date, state, state_name, status, type,  | Contract Add |
| GET | `/api/v1/clients/{tid}/vendors-assets/contracts/{cid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | assets, coverage, covers_hardware, days_left, document, end_date, entitlement_id, hours, hours_name, id, notes, number, renewal_owner, response, services, start_date, state, state_name, status, type,  | Contract |
| PATCH | `/api/v1/clients/{tid}/vendors-assets/contracts/{cid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | assets, coverage, covers_hardware, days_left, document, end_date, entitlement_id, hours, hours_name, id, notes, number, renewal_owner, response, services, start_date, state, state_name, status, type,  | Contract Update |
| GET | `/api/v1/clients/{tid}/vendors-assets/contracts/{cid}/renewal` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | days_left, due, markdown, record_id, renewal_owner, task, title | Contract Renewal |
| GET | `/api/v1/clients/{tid}/vendors-assets/licences` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | licences | Licences |
| POST | `/api/v1/clients/{tid}/vendors-assets/licences` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 500 | 200 application/json | contract, contract_id, days_left, document, entitled, expiry_date, id, in_use, licence_type, licence_type_name, notes, over, product, renewal_owner, status, true_up_date, true_up_days, updated_at, upd | Licence Add |
| GET | `/api/v1/clients/{tid}/vendors-assets/licences/{lid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Licence |
| PATCH | `/api/v1/clients/{tid}/vendors-assets/licences/{lid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | contract, contract_id, days_left, document, entitled, expiry_date, id, in_use, licence_type, licence_type_name, notes, over, product, renewal_owner, status, true_up_date, true_up_days, updated_at, upd | Licence Update |
| GET | `/api/v1/clients/{tid}/vendors-assets/licences/{lid}/renewal` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | days_left, due, markdown, record_id, renewal_owner, task, title | Licence Renewal |
| PUT | `/api/v1/clients/{tid}/vendors-assets/licences/{lid}/usage` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | contract, contract_id, days_left, document, entitled, expiry_date, id, in_use, licence_type, licence_type_name, notes, over, product, renewal_owner, status, true_up_date, true_up_days, updated_at, upd | Licence Usage |
| POST | `/api/v1/clients/{tid}/vendors-assets/sample` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | assets, contracts, licences, vendors | Sample |
| PUT | `/api/v1/clients/{tid}/vendors-assets/settings` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | alerts, updated_at, updated_by | Settings |
| GET | `/api/v1/clients/{tid}/vendors-assets/vendors` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | vendors | Vendors |
| POST | `/api/v1/clients/{tid}/vendors-assets/vendors` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 500 | 200 application/json | accounts, contacts, contracts, engagement, escalation, escalation_ref, id, kind, kind_name, licences, name, notes, portal, status, updated_at, updated_by | Vendor Add |
| GET | `/api/v1/clients/{tid}/vendors-assets/vendors/{vid}` | bearer |  | none |  | 200 400 401 403 404 409 422 429 | 200 application/json | accounts, contacts, contracts, engagement, escalation, escalation_ref, id, kind, kind_name, licences, name, notes, portal, status, updated_at, updated_by | Vendor |
| PATCH | `/api/v1/clients/{tid}/vendors-assets/vendors/{vid}` | bearer |  | handler |  | 200 400 401 403 404 409 422 429 | 200 application/json | accounts, contacts, contracts, engagement, escalation, escalation_ref, id, kind, kind_name, licences, name, notes, portal, status, updated_at, updated_by | Vendor Update |

## vuln

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/vuln/assets` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of values | Assets |
| GET | `/api/v1/vuln/assets/{aid:path}/detail` | bearer |  | none |  | 200 401 403 404 409 422 429 502 | 200 application/json | account_id, created_at, decision, env, facts, findings, id, ip, kernel, kind, lab_id, last_scan_at, last_scan_id, lifecycle, location, name, os_family, os_name, os_product, os_version, quarantines, re | Asset |
| POST | `/api/v1/vuln/assets/{aid:path}/isolate` | bearer |  | handler |  | 200 401 403 404 409 422 429 502 | 200 application/json | run_id | Isolate |
| POST | `/api/v1/vuln/assets/{aid:path}/release` | bearer |  | none |  | 200 401 403 404 409 422 429 502 | 200 application/json (not captured) | (not captured) | Release |
| POST | `/api/v1/vuln/assets/{aid:path}/remediate` | bearer |  | none |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Remediate |
| GET | `/api/v1/vuln/defender` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | available, cost_note, reason | Defender |
| POST | `/api/v1/vuln/defender/disable` | bearer | platform | handler |  | 200 401 403 404 409 422 429 502 | 200 application/json (not captured) | (not captured) | Defender Disable |
| POST | `/api/v1/vuln/defender/enable` | bearer | platform | handler |  | 200 401 403 404 409 422 429 502 | 200 application/json (not captured) | (not captured) | Defender Enable |
| POST | `/api/v1/vuln/defender/sync` | bearer |  | none |  | 200 401 403 404 409 429 502 | 200 application/json | assets, counts, errors, finished_at, id, requested_by, scope, source, started_at, status | Defender Sync |
| POST | `/api/v1/vuln/estate/reset` | bearer |  | none |  | 200 401 403 429 | 200 application/json | assets, counts, errors, finished_at, id, requested_by, scope, source, started_at, status | Estate Reset |
| GET | `/api/v1/vuln/findings` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | items, total | Findings |
| POST | `/api/v1/vuln/findings/{fid}/accept` | bearer |  | handler |  | 200 401 403 404 409 422 429 502 | 200 application/json | id, status, until | Accept |
| POST | `/api/v1/vuln/findings/{fid}/reopen` | bearer |  | none |  | 200 401 403 404 409 422 429 502 | 200 application/json | id, status | Reopen |
| GET | `/api/v1/vuln/integrations` | bearer |  | none |  | 200 401 403 429 | 200 application/json | array of configured, connector, id, keys_missing, keys_set, last_test, name, signup, used_for | Integrations |
| GET | `/api/v1/vuln/lifecycle` | bearer |  | none |  | 200 401 403 429 | 200 application/json | reference, rows | Lifecycle |
| GET | `/api/v1/vuln/overview` | bearer |  | none |  | 200 401 403 429 | 200 application/json | assets, assets_affected, by_source, catalog, counts, defender, eol_assets, eos_assets, exploited_open, fixed_30d, last_scan, mttr_hours, policy, quarantined, runs, scanned_ever, scanning | Overview |
| GET | `/api/v1/vuln/policy` | bearer |  | none |  | 200 401 403 429 | 200 application/json | autonomous, autonomy, demo_estate, exceptions, isolation, kinds, patch, release_after_verify, retire_eol_runtime, rules, scan_every_min | Get Policy |
| PUT | `/api/v1/vuln/policy` | bearer | platform | handler |  | 200 400 401 403 422 429 | 200 application/json | autonomous, autonomy, demo_estate, exceptions, isolation, kinds, patch, release_after_verify, retire_eol_runtime, rules, scan_every_min | Put Policy |
| GET | `/api/v1/vuln/quarantine-state` | bearer | read | none |  | 200 401 403 422 429 | 200 application/json | ref, state | Quarantine State |
| GET | `/api/v1/vuln/runs` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of approval_id, asset_id, asset_name, autonomy, created_at, decision, env_id, fault_id, faults, findings, finished_at, id, kind, lab_id, quarantine_id, reason, requested_by, simulated, status, s | Runs |
| GET | `/api/v1/vuln/runs/{rid}` | bearer |  | none |  | 200 401 403 404 409 422 429 502 | 200 application/json | approval_id, asset_id, asset_name, autonomy, created_at, decision, env_id, fault_id, faults, findings, finished_at, id, kind, lab_id, quarantine_id, reason, requested_by, simulated, status, steps, tas | Run |
| POST | `/api/v1/vuln/runs/{rid}/decide` | bearer | decide | handler |  | 200 401 403 404 409 422 429 502 | 200 application/json (not captured) | (not captured) | Decide |
| POST | `/api/v1/vuln/scan` | bearer |  | handler |  | 200 401 403 404 409 422 429 502 | 200 application/json | assets, counts, errors, finished_at, id, requested_by, scope, source, started_at, status | Scan |
| GET | `/api/v1/vuln/scans` | bearer |  | none |  | 200 401 403 422 429 | 200 application/json | array of assets, counts, errors, finished_at, id, requested_by, scope, source, started_at, status | Scans |
| GET | `/api/v1/vuln/segmentation` | bearer |  | none |  | 200 401 403 429 | 200 application/json | flows, zones | Segmentation |

## wireless

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/wireless` | bearer | read | none |  | 200 401 403 429 | 200 application/json | checks, read_only, systems, tower | Overview |
| GET | `/api/v1/wireless/checks/{check}` | bearer | read | none |  | 200 401 403 404 422 429 | 200 application/json (not captured) | (not captured) | Last |
| POST | `/api/v1/wireless/checks/{check}/run` | bearer | labs | handler |  | 200 401 403 404 422 429 | 200 application/json | at, check, errors, events, findings, notes, read_only, report, rows, summary, systems, tasks, title | Run |

## wiz

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| POST | `/api/v1/wiz/check` | bearer |  | none |  | 200 401 403 409 429 | 200 application/json (not captured) | (not captured) | Check Now |
| GET | `/api/v1/wiz/findings` | bearer |  | none | wiz_findings (on, platform); wiz_fix_apply (off: 409 until turned on, platform) | 200 401 403 409 422 429 | 200 application/json | apply_on, configured, counts, hour_utc, items, last_daily_at, last_run, on, runs | List Findings |
| POST | `/api/v1/wiz/fixes/{fix_id}/apply` | bearer |  | none | wiz_findings (on, platform); wiz_fix_apply (off: 409 until turned on, platform) | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Apply |
| POST | `/api/v1/wiz/fixes/{fix_id}/decision` | bearer |  | handler |  | 200 401 403 404 409 422 429 | 200 application/json (not captured) | (not captured) | Decide |

## xpacks

| Method | Path | Auth | Permission | Body | Switch | Responses | Answer | Answer fields | Summary |
|---|---|---|---|---|---|---|---|---|---|
| GET | `/api/v1/x-packs/checks` | bearer |  | none |  | 200 401 403 429 | 200 application/json | checks, tasks, towers | Checks |

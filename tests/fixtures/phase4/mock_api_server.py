"""Phase 4 mock API server — isolated identity-aware fixture.

Routes:
  GET /accounts/{account_id}          — owner-checked (BOLA)
  GET /accounts/{account_id}/profile  — BOPLA: sensitive field only for owner/admin
  GET /admin/users                    — role-checked (BFLA)
  GET /tenants/{tenant_id}/data       — tenant-checked (cross-tenant BOLA)

Auth: Bearer token -> identity via identity_config.TOKEN_TO_IDENTITY.
Anonymous -> role=anonymous, tenant=public.

Runs on an ephemeral port. Start via start_server(0) -> (server, host, port).
"""
from __future__ import annotations

import http.server
import json
import threading
from urllib.parse import urlparse

from tests.fixtures.phase4.identity_config import (
    IDENTITIES,
    identity_for_token,
)


ACCOUNTS = {
    "acct-a": {"account_id": "acct-a", "owner": "user_a", "tenant": "tenant_a", "balance": 100},
    "acct-b": {"account_id": "acct-b", "owner": "user_b", "tenant": "tenant_b", "balance": 200},
}


def _auth_identity(handler) -> object | None:
    auth = handler.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        token = auth[len("Bearer "):].strip()
        return identity_for_token(token)
    return None


class Phase4Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):  # silence
        return

    def _send(self, status: int, body: dict):
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        path = urlparse(self.path).path
        ident = _auth_identity(self)
        role = ident.role if ident else "anonymous"
        tenant = ident.tenant if ident else "public"
        owner_id = ident.identity_id if ident else None

        # GET /accounts/{id}
        if path.startswith("/accounts/") and not path.endswith("/profile"):
            parts = path.strip("/").split("/")
            if len(parts) == 2:
                acct_id = parts[1]
                acct = ACCOUNTS.get(acct_id)
                if not acct:
                    return self._send(404, {"error": "not found"})
                if owner_id != acct["owner"] and role != "admin":
                    return self._send(403, {"error": "forbidden"})
                return self._send(200, acct)

        # GET /accounts/{id}/profile  (BOPLA — sensitive field only for owner/admin)
        if path.startswith("/accounts/") and path.endswith("/profile"):
            parts = path.strip("/").split("/")
            if len(parts) == 3:
                acct_id = parts[1]
                acct = ACCOUNTS.get(acct_id)
                if not acct:
                    return self._send(404, {"error": "not found"})
                if owner_id != acct["owner"] and role != "admin":
                    return self._send(403, {"error": "forbidden"})
                profile = {
                    "account_id": acct_id,
                    "owner": acct["owner"],
                    "balance": acct["balance"],
                }
                # Sensitive field only for owner or admin
                if owner_id == acct["owner"] or role == "admin":
                    profile["internal_risk_score"] = 42
                return self._send(200, profile)

        # GET /admin/users  (BFLA — admin only)
        if path == "/admin/users":
            if role != "admin":
                return self._send(403, {"error": "forbidden"})
            return self._send(200, {"users": [i.identity_id for i in IDENTITIES.values()]})

        # GET /tenants/{tenant_id}/data  (cross-tenant BOLA)
        if path.startswith("/tenants/") and path.endswith("/data"):
            parts = path.strip("/").split("/")
            if len(parts) == 3:
                req_tenant = parts[1]
                if tenant != req_tenant and role != "admin":
                    return self._send(403, {"error": "forbidden"})
                return self._send(200, {"tenant": req_tenant, "data": "tenant-secret"})

        return self._send(404, {"error": "unknown route"})


def start_server(port: int = 0):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Phase4Handler)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, host, port


if __name__ == "__main__":
    server, host, port = start_server(0)
    print(f"Phase 4 mock API on http://{host}:{port}")
    try:
        import time
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        server.shutdown()

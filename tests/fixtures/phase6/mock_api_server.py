"""Phase 6 mock API — idempotency endpoints.

POST /payments/checkout   — NOT idempotent: every call -> 200
POST /payments/idempotent — idempotent: second call -> 409 Conflict
"""
from __future__ import annotations

import http.server
import json
import threading
from urllib.parse import urlparse


class Phase6Handler(http.server.BaseHTTPRequestHandler):
    _seen: dict[str, set] = {}

    def log_message(self, format, *args):
        return

    def _send(self, status: int, body: dict):
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_POST(self):
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(length).decode("utf-8") if length else ""
        if path == "/payments/checkout":
            return self._send(200, {"ok": True, "idempotent": False})
        if path == "/payments/idempotent":
            key = self.headers.get("Idempotency-Key") or raw
            seen = Phase6Handler._seen.setdefault(path, set())
            if key in seen:
                return self._send(409, {"error": "conflict", "idempotent": True})
            seen.add(key)
            return self._send(200, {"ok": True, "idempotent": True})
        return self._send(404, {"error": "unknown route"})


def start_server(port: int = 0):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Phase6Handler)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, host, port

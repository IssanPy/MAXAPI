"""Phase 7 mock API — SSRF canary endpoints.

GET /vuln/fetch?url=<u>    — echoes SSRF_CANARY_VALUE when url is present
GET /secure/fetch?url=<u>  — rejects any non-http scheme with 400, never leaks
"""
from __future__ import annotations

import http.server
import json
import threading
from urllib.parse import parse_qs, urlparse


class Phase7Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send(self, status: int, body: dict):
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        u = (parse_qs(parsed.query).get("url", [""])[0]) or ""

        if path == "/vuln/fetch":
            if u:
                return self._send(200, {"fetched": "SSRF_CANARY_VALUE", "url": u})
            return self._send(200, {"fetched": None})
        if path == "/secure/fetch":
            if not u.startswith("http://") and not u.startswith("https://"):
                return self._send(400, {"error": "unsupported scheme"})
            return self._send(200, {"fetched": "ok"})
        return self._send(404, {"error": "unknown route"})


def start_server(port: int = 0):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Phase7Handler)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, host, port

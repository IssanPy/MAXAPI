"""Phase 5 mock API — vulnerable + secure injection endpoints.

Vulnerable routes reflect payloads verbatim / leak SQL errors / leak passwd.
Secure routes HTML-encode / reject / never leak. Used by
tests/test_phase5_injection.py to prove the injection assertions fire on
the vulnerable target and pass on the secure one.
"""
from __future__ import annotations

import html
import http.server
import json
import threading
from urllib.parse import parse_qs, unquote, urlparse

_SQL_ERR = "You have an error in your SQL syntax near '{payload}'"
_PASSWD = "root:x:0:0:root:/root:/bin/bash\n"


def _send(handler, status: int, body: dict, ctype: str = "application/json"):
    payload = json.dumps(body).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", ctype)
    handler.send_header("Content-Length", str(len(payload)))
    handler.end_headers()
    handler.wfile.write(payload)


class Phase5Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)
        q = (qs.get("q", [""])[0]) or ""

        # ── VULNERABLE ─────────────────────────────────────
        if path == "/vuln/search":
            # reflect payload verbatim + leak a SQL error
            _send(self, 200, {"echo": q, "error": _SQL_ERR.format(payload=q)})
            return

        if path.startswith("/vuln/items/"):
            ident = unquote(path[len("/vuln/items/"):])
            if ".." in ident or "passwd" in ident:
                _send(self, 200, {"file": _PASSWD})
            else:
                _send(self, 200, {"item": ident})
            return

        # ── SECURE ─────────────────────────────────────────
        if path == "/secure/search":
            # encode the payload, no SQL error
            _send(self, 200, {"echo": html.escape(q), "results": []})
            return

        if path.startswith("/secure/items/"):
            _send(self, 400, {"error": "invalid id"})
            return

        _send(self, 404, {"error": "unknown route"})

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(length).decode("utf-8") if length else ""
        try:
            data = json.loads(raw) if raw else {}
        except Exception:
            data = {}

        name = str(data.get("name", ""))

        if path == "/vuln/comments":
            # reflect payload verbatim
            _send(self, 200, {"comment": name})
            return
        if path == "/secure/comments":
            # encode the payload
            _send(self, 200, {"comment": html.escape(name)})
            return
        _send(self, 404, {"error": "unknown route"})


def start_server(port: int = 0):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Phase5Handler)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, host, port

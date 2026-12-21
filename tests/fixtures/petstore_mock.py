"""Petstore-serving mock — 200 responses for the paths the L3 plan hits.

No security headers on purpose (MISCONF-HEADERS/CORS findings become real on
200s). /pet/{id} enforces ownership: pet-1 -> user_a, pet-2 -> user_b
(BOLA signal once the ownership map exists).
"""
from __future__ import annotations
import http.server, json, re, threading
from urllib.parse import urlparse

PET_OWNER = {"pet-1": "user_a", "pet-2": "user_b"}


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): return

    def _send(self, status, body):
        p = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(p)))
        self.end_headers()          # <-- no security headers (intentional)
        self.wfile.write(p)

    def _ident(self):
        a = self.headers.get("Authorization", "")
        return a.split("Bearer ", 1)[1].strip() if a.startswith("Bearer ") else None

    def do_GET(self):
        path = urlparse(self.path).path
        who = self._ident()

        if path == "/pet/findByStatus":
            return self._send(200, [{"id": k, "owner": v} for k, v in PET_OWNER.items()])
        if path == "/pet/findByTags":
            return self._send(200, [{"id": "pet-1", "owner": "user_a"}])
        m = re.fullmatch(r"/pet/([^/]+)", path)
        if m:
            pid = m.group(1)
            if pid not in PET_OWNER:
                return self._send(404, {"error": "no such pet"})
            # ownership check — BOLA signal for user_b hitting pet-1
            return self._send(200, {"id": pid, "owner": PET_OWNER[pid]})
        if path == "/store/inventory":
            return self._send(200, {"available": 5})
        m = re.fullmatch(r"/store/order/([^/]+)", path)
        if m:
            return self._send(200, {"id": m.group(1), "status": "placed"})
        if path == "/user/login":
            return self._send(200, {"ok": True})
        if path == "/user/logout":
            return self._send(200, {"ok": True})
        m = re.fullmatch(r"/user/([^/]+)", path)
        if m:
            return self._send(200, {"username": m.group(1)})
        return self._send(404, {"error": "unknown route"})

    def do_POST(self):
        path = urlparse(self.path).path
        n = int(self.headers.get("Content-Length", "0") or 0)
        if n: self.rfile.read(n)
        if path in ("/pet", "/store/order", "/user", "/user/createWithList"):
            return self._send(200, {"ok": True})
        if re.fullmatch(r"/pet/[^/]+/uploadImage", path):
            return self._send(200, {"ok": True})
        if re.fullmatch(r"/pet/[^/]+", path):
            return self._send(200, {"ok": True})
        return self._send(404, {"error": "unknown route"})

    def do_PUT(self):
        path = urlparse(self.path).path
        n = int(self.headers.get("Content-Length", "0") or 0)
        if n: self.rfile.read(n)
        if path in ("/pet",) or re.fullmatch(r"/user/[^/]+", path):
            return self._send(200, {"ok": True})
        return self._send(404, {"error": "unknown route"})

    def do_DELETE(self):
        path = urlparse(self.path).path
        if re.fullmatch(r"/pet/[^/]+", path) or re.fullmatch(r"/store/order/[^/]+", path) \
           or re.fullmatch(r"/user/[^/]+", path):
            return self._send(200, {"ok": True})
        return self._send(404, {"error": "unknown route"})


def start_server(port: int = 0):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), H)
    host, port = srv.server_address
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, host, port

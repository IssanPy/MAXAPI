"""Phase 8 mock GraphQL server.

POST /vuln/graphql   — introspection ON, no depth limit, accepts 50 aliases
POST /secure/graphql — introspection OFF, depth limit 400, rejects 50 aliases
"""
from __future__ import annotations

import http.server
import json
import threading
from urllib.parse import urlparse


class Phase8Handler(http.server.BaseHTTPRequestHandler):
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
        try:
            data = json.loads(raw) if raw else {}
        except Exception:
            data = {}
        query = str(data.get("query", ""))
        probe = self.headers.get("X-MAXAPI-GraphQL-Probe", "")

        if path == "/vuln/graphql":
            if probe == "graphql_introspection" or "__schema" in query:
                return self._send(200, {"data": {
                    "__schema": {"queryType": {"name": "Query"},
                                 "types": [{"name": "Query", "kind": "OBJECT"}]}}})
            if probe == "graphql_deep_query" or query.count("a {") >= 5:
                return self._send(200, {"data": {"a": {"a": {"__typename": "X"}}}})
            if probe == "graphql_alias_overload" or query.count("__typename") >= 10:
                return self._send(200, {"data": {"ok": True}})
            return self._send(200, {"data": {"ok": True}})

        if path == "/secure/graphql":
            if probe == "graphql_introspection" or "__schema" in query:
                return self._send(200, {"errors": [{"message": "introspection disabled"}]})
            if probe == "graphql_deep_query" or query.count("a {") >= 5:
                return self._send(400, {"errors": [{"message": "Query depth exceeds maximum"}]})
            if probe == "graphql_alias_overload" or query.count("__typename") >= 10:
                return self._send(400, {"errors": [{"message": "too many aliases"}]})
            return self._send(200, {"data": {"ok": True}})

        return self._send(404, {"error": "unknown route"})


def start_server(port: int = 0):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Phase8Handler)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, host, port

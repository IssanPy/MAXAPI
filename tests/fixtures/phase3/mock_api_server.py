"""Phase 3 mock API server — one endpoint per new test case.

Each endpoint is INTENTIONALLY vulnerable to one test case:
- /users/1 (BOPLA-001) — returns password_hash + token (excessive data)
- /items (RESOURCE-001) — accepts page_size=100000 and returns all items (no cap)
- /payment (FLOW-001) — accepts duplicate POST with 200 (no idempotency)
- /fetch?url=X (SSRF-001) — accepts file:// scheme without validation
- /v1/old (INVENTORY-001) — v1 endpoint in the inventory (passive check)
- /submit (UNSAFE-CONSUME-001) — accepts text/plain body when JSON expected
"""
import http.server
import json
import threading


class Phase3Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = self.path.split("?")[0]

        if path == "/users/1":
            # BOPLA — excessive data exposure
            body = json.dumps({
                "id": 1, "name": "Alice",
                "password_hash": "$2b$12$...",
                "token": "eyJ.admin.super.secret",
                "api_key": "sk_live_hidden",
            }).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        elif path == "/items":
            # RESOURCE — accepts oversized page_size without cap
            count = 500  # would be 100000 in a real exploit; we return 500 for speed
            items = [{"id": i, "name": f"item-{i}"} for i in range(count)]
            body = json.dumps({"items": items, "count": count}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        elif path == "/fetch":
            # SSRF — accepts file:// scheme
            self.send_response(200)
            self.send_header("Content-Length", "20")
            self.end_headers()
            self.wfile.write(b"SSRF_CANARY_VALUE xx")

        elif path == "/v1/old":
            # INVENTORY — deprecated endpoint (passive check)
            body = b'{"version":"v1","deprecated":true}'
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        elif path == "/submit":
            # UNSAFE-CONSUME — accepts text/plain when JSON expected
            # This GET returns 200; the POST test sends text/plain
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"{}")

        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        path = self.path.split("?")[0]
        length = int(self.headers.get("Content-Length") or 0)
        _ = self.rfile.read(length) if length else b""

        if path == "/payment":
            # FLOW — accepts duplicate POST with 200 (no idempotency)
            body = b'{"status":"ok","id":"txn-123"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        elif path == "/submit":
            # UNSAFE-CONSUME — accepts text/plain body (no content-type check)
            body = b'{"status":"accepted"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        else:
            self.send_response(404)
            self.end_headers()


def start_server(port: int = 0):
    """Start the server on an ephemeral port. Returns (server, host, port)."""
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Phase3Handler)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, host, port


if __name__ == "__main__":
    server, host, port = start_server(0)
    print(f"Phase 3 mock API on http://{host}:{port}")
    try:
        import time
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        server.shutdown()

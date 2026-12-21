"""Phase 10 mock — a 302 redirect endpoint that must NOT be followed."""
from __future__ import annotations
import http.server, threading

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): return
    def do_GET(self):
        self.send_response(302)
        self.send_header("Location", "http://127.0.0.1:1/never")
        self.send_header("Content-Length", "0")
        self.end_headers()

def start_server(port: int = 0):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), H)
    host, port = srv.server_address
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, host, port

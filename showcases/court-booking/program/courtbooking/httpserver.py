"""http.server glue between sockets and ApiHandler.

Implements: Runtime components (HTTP server and ApiHandler); localhost only.
Trace: REQ-001, REQ-016
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit

from .api import ApiHandler


class _Server(ThreadingHTTPServer):
    allow_reuse_address = False  # never share a port another program already serves
    daemon_threads = True
    api: ApiHandler


class _Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server: _Server  # type: ignore[assignment]

    def _serve(self) -> None:
        parts = urlsplit(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length > 0 else b""
        request: dict[str, Any] = {
            "method": self.command,
            "path": unquote(parts.path),
            "query": {k: v[0] for k, v in parse_qs(parts.query).items()},
            "headers": {k.lower(): v for k, v in self.headers.items()},
            "body": body,
        }
        status, headers, payload = self.server.api.handle(request)
        self.send_response(status)
        for key, value in headers.items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(payload)

    do_GET = do_POST = do_DELETE = do_HEAD = _serve

    def log_message(self, format: str, *args: Any) -> None:
        return None


def create_server(api: ApiHandler, host: str, port: int) -> ThreadingHTTPServer:
    """Bind a server to host:port; raises OSError when the port is taken."""
    server = _Server((host, port), _Handler)
    server.api = api
    return server

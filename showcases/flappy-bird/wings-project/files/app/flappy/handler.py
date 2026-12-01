"""GameRequestHandler: one handler instance per HTTP request.

Design element: class GameRequestHandler (package "Server").
Trace: REQ-001, REQ-011
"""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler

from .catalog import PLAIN_MEDIA_TYPE, AssetCatalog

NOT_FOUND_BODY = b"404 Not Found\n"


class GameRequestHandler(BaseHTTPRequestHandler):
    """Answers GET/HEAD for packaged assets and nothing else."""

    server_version = "FlappyServer/2.0"
    protocol_version = "HTTP/1.1"

    def __init__(self, request, client_address, server, catalog: AssetCatalog | None = None) -> None:
        # The catalog must be in place before super().__init__ serves the request.
        self.catalog = catalog if catalog is not None else AssetCatalog()
        super().__init__(request, client_address, server)

    def do_GET(self) -> None:
        self.sendAsset(self.path)

    def do_HEAD(self) -> None:
        self.sendAsset(self.path, head_only=True)

    def sendAsset(self, path: str, head_only: bool = False) -> None:
        """Serve one catalog asset, or a small 404 body when it is not packaged."""
        asset = self.catalog.resolve(path)
        if not asset.found:
            self._respond(404, PLAIN_MEDIA_TYPE, NOT_FOUND_BODY, head_only)
            return
        self._respond(200, asset.mediaType, asset.body, head_only)

    def _respond(self, status: int, media_type: str, body: bytes, head_only: bool) -> None:
        self.send_response(status)
        self.send_header("Content-Type", media_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

"""GameServer: the local HTTP server that serves the game page and its assets.

Design element: class GameServer (package "Server").
Trace: REQ-001, REQ-011
"""

from __future__ import annotations

from functools import partial
from http.server import ThreadingHTTPServer

from .catalog import AssetCatalog
from .config import AppConfig
from .handler import GameRequestHandler


class GameServer:
    """Owns the listening socket; one GameRequestHandler instance per request."""

    def __init__(self, config: AppConfig) -> None:
        self.host = config.host
        self.port = config.port
        self.catalog = AssetCatalog()
        self._httpd: ThreadingHTTPServer | None = None
        self._serving = False

    def start(self) -> None:
        """Bind the socket (port 0 becomes the port the OS picked)."""
        if self._httpd is not None:
            return
        handler = partial(GameRequestHandler, catalog=self.catalog)
        httpd = ThreadingHTTPServer((self.host, self.port), handler)
        httpd.daemon_threads = True
        self._httpd = httpd
        self.port = int(httpd.server_address[1])

    def serveForever(self) -> None:
        """Blocking accept loop; returns after stop()."""
        httpd = self._httpd
        if httpd is None:
            raise RuntimeError("start() must be called before serveForever()")
        self._serving = True
        try:
            httpd.serve_forever(poll_interval=0.2)
        finally:
            self._serving = False

    def stop(self) -> None:
        """Stop serving and release the port."""
        httpd = self._httpd
        if httpd is None:
            return
        if self._serving:
            httpd.shutdown()
        httpd.server_close()
        self._httpd = None

    def url(self) -> str:
        """The URL a player should open in the browser."""
        host = "127.0.0.1" if self.host in ("", "0.0.0.0", "::") else self.host
        return f"http://{host}:{self.port}/"

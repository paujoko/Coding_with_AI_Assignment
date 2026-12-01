"""Helpers shared by the tests: a real GameServer on a free port plus a small HTTP client."""

from __future__ import annotations

import http.client
import socket
import threading
import time
from pathlib import Path

from flappy.config import AppConfig
from flappy.server import GameServer

REPO_ROOT = Path(__file__).resolve().parents[1]


def start_server(host: str = "127.0.0.1", port: int = 0) -> tuple[GameServer, threading.Thread]:
    """Bind a server on a free port and serve it from a background thread."""
    server = GameServer(AppConfig(host=host, port=port))
    server.start()
    thread = threading.Thread(target=server.serveForever, name="flappy-test", daemon=True)
    thread.start()
    _wait_until_listening(server.host, server.port)
    return server, thread


def stop_server(server: GameServer, thread: threading.Thread) -> None:
    server.stop()
    thread.join(timeout=5)


def _wait_until_listening(host: str, port: int, timeout: float = 5.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.25):
                return
        except OSError:
            time.sleep(0.02)
    raise RuntimeError(f"server did not start listening on {host}:{port}")


def request(server: GameServer, path: str = "/", method: str = "GET") -> tuple[int, dict, bytes]:
    """Send one request to the running server and return status, headers and body."""
    conn = http.client.HTTPConnection(server.host, server.port, timeout=5)
    try:
        conn.request(method, path)
        response = conn.getresponse()
        body = response.read()
        headers = {name.lower(): value for name, value in response.getheaders()}
        return response.status, headers, body
    finally:
        conn.close()

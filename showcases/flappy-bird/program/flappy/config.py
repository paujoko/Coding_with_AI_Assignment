"""AppConfig: command-line configuration for the local Flappy Bird server.

Design element: class AppConfig (package "Server").
Trace: REQ-001, REQ-011
"""

from __future__ import annotations

import argparse

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000


class AppConfig:
    """Host, port and the --check smoke-test flag for one server run."""

    def __init__(self, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT, check: bool = False) -> None:
        self.host = host
        self.port = port
        self.check = check

    @staticmethod
    def defaultPort() -> int:
        """Port used when the player passes no --port argument."""
        return DEFAULT_PORT

    @staticmethod
    def parse(argv: list[str]) -> "AppConfig":
        """Build a config from command-line arguments (program name excluded)."""
        parser = argparse.ArgumentParser(
            prog="python -m flappy",
            description="Serve the Flappy Bird clone on localhost (standard library only).",
        )
        parser.add_argument(
            "--host",
            default=DEFAULT_HOST,
            help="interface to bind (default: %(default)s)",
        )
        parser.add_argument(
            "--port",
            type=int,
            default=AppConfig.defaultPort(),
            help="TCP port to listen on, 0 picks a free one (default: %(default)s)",
        )
        parser.add_argument(
            "--check",
            action="store_true",
            help="start the server, request the game page once, print the status and exit",
        )
        args = parser.parse_args(argv)
        port = args.port
        if args.check and port == AppConfig.defaultPort():
            port = 0  # --check binds a free port so a smoke test never clashes
        return AppConfig(host=args.host, port=port, check=args.check)

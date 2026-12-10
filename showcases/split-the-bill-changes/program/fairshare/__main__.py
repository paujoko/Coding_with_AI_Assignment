"""Entry point: python -m fairshare.

Trace: REQ-001, REQ-002, REQ-017
"""
from __future__ import annotations

import argparse
from pathlib import Path

from .ledger import Ledger
from .server import WebServer
from .store import Store


def main() -> None:
    parser = argparse.ArgumentParser(prog="fairshare", description="Shared expenses for a friend group")
    parser.add_argument("--port", default=None, help="use exactly this port on 127.0.0.1 (default: try 8000 to 8009)")
    parser.add_argument("--data", default=str(Path.cwd() / "fairshare_data.json"), help="data file")
    parser.add_argument("--check", action="store_true", help="start on a free port, request the main page, exit")
    args = parser.parse_args()
    ledger = Ledger(Store(args.data))
    WebServer(ledger, args.check).start(args.port)


if __name__ == "__main__":
    main()

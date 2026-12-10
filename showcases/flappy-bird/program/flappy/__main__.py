"""Entry point: ``python -m flappy`` starts the local game server.

Design elements: flappy.__main__ (component "entry point + port argument");
the --check path exercises the Playfield class mirror once.
Trace: REQ-001, REQ-002, REQ-003, REQ-005, REQ-006, REQ-011, REQ-013
"""

from __future__ import annotations

import sys
import threading
import urllib.error
import urllib.request

from .config import AppConfig
from .constants import PLAYFIELD_HEIGHT
from .game import Game, GameMode, GameState, MatchResult
from .pipes import PipePair
from .server import GameServer


def main(argv: list[str] | None = None) -> int:
    config = AppConfig.parse(list(sys.argv[1:]) if argv is None else argv)
    server = GameServer(config)
    if config.check:
        return _smoke_test(server)
    server.start()
    print(f"Flappy Bird is running at {server.url()}")
    print("Open that URL in a browser. Press Ctrl+C to stop.")
    try:
        server.serveForever()
    except KeyboardInterrupt:
        print("\nStopping server.")
    finally:
        server.stop()
    return 0


def _smoke_test(server: GameServer) -> int:
    """--check: verify the playfield rules, then request the game page once."""
    rules_ok = _verify_rules()
    print(f"playfield rules: {'ok' if rules_ok else 'FAILED'}")
    server.start()
    worker = threading.Thread(target=server.serveForever, name="flappy-check", daemon=True)
    worker.start()
    url = server.url()
    status = 0
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            status = int(response.status)
            body = response.read()
        print(f"GET {url} -> {status} ({len(body)} bytes)")
    except (urllib.error.URLError, OSError) as exc:
        print(f"GET {url} failed: {exc}")
    finally:
        server.stop()
        worker.join(timeout=5)
    return 0 if status == 200 and rules_ok else 1


def _verify_rules() -> bool:
    """In-process check of the mirrored playfield rules (mode, flap routing, scoring)."""
    try:
        versus = Game()
        versus.selectMode(GameMode.VERSUS)
        assert versus.activePlayerCount() == 2
        versus.handleFlap(1)
        assert versus.getState() is GameState.PLAYING
        assert versus.birds[1].velocity < 0
        assert versus.birds[0].velocity == 0

        single = Game()
        single.handleFlap(0)
        assert single.getState() is GameState.PLAYING
        single.birds[0].y = PLAYFIELD_HEIGHT * 2
        single.step(1 / 60)
        assert single.isOver()
        assert single.winner() is MatchResult.NONE

        versus.birds[0].die()
        versus.endRun(0)
        assert versus.getState() is GameState.PLAYING
        versus.birds[1].die()
        versus.endRun(1)
        assert versus.isOver()

        pipe = PipePair(0.0, 100.0)
        assert pipe.markScored(0) is True
        assert pipe.markScored(0) is False
        assert pipe.markScored(1) is True
    except AssertionError:
        return False
    return True


if __name__ == "__main__":
    raise SystemExit(main())

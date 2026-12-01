"""The served client: modules load locally, hints exist, no persistence, no remote calls.

These are source-level checks only; the running game is not executed here.
"""

from __future__ import annotations

import pytest

from flappy.catalog import AssetCatalog

from support import request

MODULES = [
    "static/js/main.js",
    "static/js/game.js",
    "static/js/bird.js",
    "static/js/pipes.js",
    "static/js/collision.js",
    "static/js/scoreboard.js",
    "static/js/renderer.js",
    "static/js/input.js",
    "static/js/constants.js",
]

PERSISTENCE_MARKERS = ("localstorage", "sessionstorage", "document.cookie", "indexeddb")
REMOTE_MARKERS = ("fetch(", "xmlhttprequest", "websocket", "http://", "https://")


def _source(relative: str) -> str:
    asset = AssetCatalog().resolve("/" + relative)
    assert asset.found is True, relative
    return asset.body.decode("utf-8")


@pytest.mark.parametrize("relative", MODULES)
def test_req_001_every_client_module_is_served_as_javascript(server, relative):
    status, headers, body = request(server, "/" + relative)
    assert status == 200
    assert headers["content-type"].startswith("text/javascript")
    assert body


def test_req_001_page_boots_the_client_and_animation_loop():
    page = _source("static/index.html")
    main = _source("static/js/main.js")
    assert 'type="module"' in page
    assert "getElementById(\"playfield\")" in main
    assert "requestAnimationFrame" in main


def test_req_001_renderer_draws_a_start_state():
    renderer = _source("static/js/renderer.js")
    assert "drawStartHint" in renderer
    assert "READY" in renderer
    assert "GameState" in renderer


def test_req_009_control_hints_are_part_of_the_served_client():
    renderer = _source("static/js/renderer.js")
    assert "drawControls" in renderer
    upper = renderer.upper()
    assert "FLAP" in upper
    assert "RESTART" in upper
    assert "SPACE" in upper
    assert "CLICK" in upper
    assert "ENTER" in upper
    # drawn in both the play and the game-over screens
    assert renderer.count("drawControls") >= 2


def test_req_007_client_never_persists_the_score():
    for relative in MODULES:
        text = _source(relative).lower()
        for marker in PERSISTENCE_MARKERS:
            assert marker not in text, f"{relative} uses {marker}"


def test_req_011_client_makes_no_remote_requests():
    for relative in MODULES:
        text = _source(relative).lower()
        for marker in REMOTE_MARKERS:
            assert marker not in text, f"{relative} contains {marker}"


def test_req_007_scoreboard_starts_at_zero_and_supports_reset():
    scoreboard = _source("static/js/scoreboard.js")
    assert "this.score = 0" in scoreboard
    assert "reset()" in scoreboard
    assert "increment()" in scoreboard
    assert "current()" in scoreboard

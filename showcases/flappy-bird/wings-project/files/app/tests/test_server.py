"""REQ-001 / REQ-011: the standard-library server starts, prints its URL and serves the game."""

from __future__ import annotations

import sys
import urllib.request

from flappy.__main__ import main
from flappy.catalog import AssetCatalog
from flappy.config import DEFAULT_PORT, AppConfig
from flappy.server import GameServer

from support import request, start_server, stop_server

SERVER_MODULES = ("catalog", "config", "handler", "server", "__main__")
SERVED_ASSETS = (
    "static/index.html",
    "static/style.css",
    "static/js/main.js",
    "static/js/game.js",
    "static/js/renderer.js",
    "static/js/input.js",
    "static/js/bird.js",
    "static/js/pipes.js",
    "static/js/collision.js",
    "static/js/scoreboard.js",
    "static/js/constants.js",
)


def test_req_001_default_port_is_8000():
    assert AppConfig.defaultPort() == DEFAULT_PORT == 8000
    assert AppConfig.parse([]).port == 8000
    assert AppConfig.parse([]).host == "127.0.0.1"


def test_req_001_port_argument_is_accepted():
    config = AppConfig.parse(["--port", "8123"])
    assert config.port == 8123
    assert config.check is False


def test_req_001_started_server_reports_url_and_answers_page(server):
    assert server.url() == f"http://127.0.0.1:{server.port}/"
    status, headers, body = request(server, "/")
    text = body.decode("utf-8")
    assert status == 200
    assert headers["content-type"].startswith("text/html")
    assert 'id="playfield"' in text
    assert "<canvas" in text
    assert "static/js/main.js" in text  # the client that draws the start state is loaded


def test_req_001_main_check_mode_prints_url_and_returns_zero(capsys):
    """The same start()/serveForever()/url() path as `python -m flappy`, on a free port."""
    assert main(["--check"]) == 0
    printed = capsys.readouterr().out
    assert "http://127.0.0.1:" in printed
    assert "-> 200" in printed


def test_req_001_check_mode_picks_a_free_port():
    config = AppConfig.parse(["--check"])
    assert config.check is True
    assert config.port == 0


def test_req_001_url_maps_wildcard_host_to_loopback():
    server = GameServer(AppConfig(host="0.0.0.0", port=0))
    try:
        server.start()
        assert server.url().startswith("http://127.0.0.1:")
        assert server.port > 0
    finally:
        server.stop()


def test_req_001_second_server_run_still_serves_the_page():
    fresh, thread = start_server()
    try:
        assert request(fresh, "/")[0] == 200
    finally:
        stop_server(fresh, thread)


def test_req_011_only_standard_library_imports():
    allowed = set(sys.stdlib_module_names)
    for name in SERVER_MODULES:
        module = __import__(f"flappy.{name}", fromlist=["_"])
        with open(module.__file__, encoding="utf-8") as handle:
            source = handle.read()
        for line in source.splitlines():
            stripped = line.strip()
            if stripped.startswith("from ") and " import " in stripped:
                target = stripped.split()[1]
            elif stripped.startswith("import "):
                target = stripped.split()[1]
            else:
                continue
            if target.startswith("."):
                continue  # intra-package import
            root = target.split(".")[0]
            assert root in allowed, f"flappy/{name}.py imports third-party {target}"


def test_req_011_all_client_assets_are_packaged_and_local():
    catalog = AssetCatalog()
    for relative in SERVED_ASSETS:
        asset = catalog.resolve("/" + relative)
        assert asset.found is True, relative
        text = asset.body.decode("utf-8").lower()
        for marker in ("http://", "https://", "//cdn"):
            assert marker not in text, f"{relative} references {marker}"


def test_req_011_page_references_only_local_relative_assets(server):
    status, _, page = request(server, "/")
    assert status == 200
    text = page.decode("utf-8")
    assert 'href="static/style.css"' in text
    assert 'src="static/js/main.js"' in text
    assert "http://" not in text and "https://" not in text


def test_req_011_every_referenced_asset_is_served_ok(server):
    """No request the page makes can need the internet: all of them answer 200 locally."""
    with urllib.request.urlopen(server.url(), timeout=5) as response:
        assert response.status == 200
        page = response.read().decode("utf-8")
    assert "static/style.css" in page
    assert "static/js/main.js" in page
    for path in ("/static/style.css", "/static/js/main.js", "/static/js/game.js"):
        status, headers, body = request(server, path)
        assert status == 200
        assert body
        assert headers["content-length"] == str(len(body))

"""AssetCatalog / Asset / GameRequestHandler: path safety, MIME types and HTTP answers."""

from __future__ import annotations

import pytest

from flappy.catalog import (
    DEFAULT_MEDIA_TYPE,
    INDEX_PAGE,
    PLAIN_MEDIA_TYPE,
    Asset,
    AssetCatalog,
)
from flappy.handler import NOT_FOUND_BODY, GameRequestHandler

from support import request


@pytest.mark.parametrize(
    "path",
    ["/../config.py", "/static/../catalog.py", "/static/js/../../handler.py",
     "/flappy/static/index.html", "/config.py"],
)
def test_req_011_catalog_refuses_paths_outside_the_static_folder(path):
    assert AssetCatalog().resolve(path).found is False


def test_req_011_catalog_serves_only_packaged_static_files():
    catalog = AssetCatalog()
    for name in ("static/index.html", "static/style.css", "static/js/game.js"):
        asset = catalog.resolve("/" + name)
        assert asset.found is True
        assert asset.body


def test_req_011_content_types_by_suffix():
    catalog = AssetCatalog()
    assert catalog.contentType("static/index.html").startswith("text/html")
    assert catalog.contentType("static/style.css").startswith("text/css")
    assert catalog.contentType("static/js/main.js").startswith("text/javascript")
    assert catalog.contentType("static/icon.svg") == "image/svg+xml"
    assert catalog.contentType("static/blob.bin") == DEFAULT_MEDIA_TYPE


def test_req_011_windows_style_separators_do_not_escape_root():
    assert AssetCatalog().resolve("/static\\..\\..\\config.py").found is False


def test_req_011_a_directory_is_not_served():
    assert AssetCatalog().resolve("/static/").found is False


def test_req_001_root_path_maps_to_index_page():
    catalog = AssetCatalog()
    asset = catalog.resolve("/")
    assert isinstance(asset, Asset)
    assert asset.found is True
    assert asset.mediaType.startswith("text/html")
    assert b"<canvas" in asset.body
    assert catalog.resolve(INDEX_PAGE).body == asset.body


def test_req_001_query_string_is_ignored():
    catalog = AssetCatalog()
    assert catalog.resolve("/?x=1").body == catalog.resolve("/").body
    assert catalog.resolve("/static/style.css?v=2").found is True


def test_req_001_missing_asset_is_not_found():
    asset = AssetCatalog().resolve("/static/does-not-exist.js")
    assert asset.found is False
    assert asset.body == b""
    assert asset.mediaType == PLAIN_MEDIA_TYPE


def test_req_001_handler_class_is_standard_library_base():
    from http.server import BaseHTTPRequestHandler

    assert issubclass(GameRequestHandler, BaseHTTPRequestHandler)
    assert GameRequestHandler.server_version.startswith("FlappyServer")


def test_req_001_server_answers_404_for_missing_path(server):
    status, headers, body = request(server, "/static/nope.js")
    assert status == 404
    assert body == NOT_FOUND_BODY
    assert headers["content-length"] == str(len(NOT_FOUND_BODY))


def test_req_001_server_answers_head_without_body(server):
    status, headers, body = request(server, "/", method="HEAD")
    assert status == 200
    assert body == b""
    assert int(headers["content-length"]) > 0


def test_req_001_served_javascript_uses_module_imports(server):
    status, headers, body = request(server, "/static/js/bird.js")
    assert status == 200
    assert headers["content-type"].startswith("text/javascript")
    text = body.decode("utf-8")
    assert "export class Bird" in text
    assert 'from "./constants.js"' in text

"""AssetCatalog and Asset: read-only, path-safe access to the packaged web assets.

Design elements: class AssetCatalog, class Asset (package "Server").
Trace: REQ-001, REQ-011
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent
STATIC_PREFIX = "static/"
INDEX_PAGE = "static/index.html"

_MEDIA_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
}
DEFAULT_MEDIA_TYPE = "application/octet-stream"
PLAIN_MEDIA_TYPE = "text/plain; charset=utf-8"


@dataclass(frozen=True)
class Asset:
    """One file served to the browser, or the not-found marker."""

    body: bytes
    mediaType: str
    found: bool


class AssetCatalog:
    """Resolves request paths to package files; never writes, never leaves the package."""

    def __init__(self, root: Path | str = PACKAGE_ROOT) -> None:
        self.root = Path(root).resolve()

    def resolve(self, path: str) -> Asset:
        """Return the asset for a request path, or a not-found Asset."""
        relative = _normalise(path)
        if relative is None:
            return Asset(b"", PLAIN_MEDIA_TYPE, False)
        target = (self.root / relative).resolve()
        if self.root not in target.parents or not target.is_file():
            return Asset(b"", PLAIN_MEDIA_TYPE, False)
        try:
            body = target.read_bytes()
        except OSError:
            return Asset(b"", PLAIN_MEDIA_TYPE, False)
        return Asset(body, self.contentType(relative), True)

    def contentType(self, path: str) -> str:
        """Media type for a file path, by suffix."""
        return _MEDIA_TYPES.get(Path(path).suffix.lower(), DEFAULT_MEDIA_TYPE)


def _normalise(path: str) -> str | None:
    """Map a request path to a package-relative static file, or None if not allowed."""
    raw = path.split("?", 1)[0].split("#", 1)[0].strip().replace("\\", "/").lstrip("/")
    parts: list[str] = []
    for part in raw.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            return None
        parts.append(part)
    relative = "/".join(parts)
    if not relative:
        return INDEX_PAGE
    if not relative.startswith(STATIC_PREFIX):
        return None
    return relative

"""Shared fixture: a real GameServer listening on a free localhost port."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from support import start_server, stop_server  # noqa: E402


@pytest.fixture
def server():
    """A started GameServer on 127.0.0.1 with an OS-assigned port; stopped afterwards."""
    srv, thread = start_server()
    try:
        yield srv
    finally:
        stop_server(srv, thread)

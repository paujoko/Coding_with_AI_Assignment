"""InputController: routes keyboard and pointer events to one player's flap.

Design element: class InputController (package "Playfield"), mirrored by
static/js/input.js. This headless mirror takes events as plain mappings so the
routing rules can be checked without a browser. The extra `mode` field simply
remembers the current mode so pointer and key events resolve the same way.
Trace: REQ-003, REQ-008, REQ-012, REQ-013
"""

from __future__ import annotations

from typing import Callable

from .game import GameMode

_FLAP_KEYS_P1 = ("Space", "ArrowUp", "Up", " ")
_FLAP_KEYS_P2 = ("KeyW", "w", "W")
_MODE_KEYS_SINGLE = ("Digit1", "Numpad1", "1")
_MODE_KEYS_VERSUS = ("Digit2", "Numpad2", "2")


class InputController:
    """Turns one event into one player's flap, a restart, or a mode choice."""

    def __init__(self) -> None:
        self.target: object | None = None
        self.mode: GameMode = GameMode.SINGLE
        self._flapHandler: Callable[[int], None] | None = None
        self._restartHandler: Callable[[], None] | None = None
        self._modeSelectHandler: Callable[[GameMode], None] | None = None

    def attach(self, target: object) -> None:
        """Bind the input target (the canvas)."""
        self.target = target

    def onFlap(self, handler: Callable[[int], None]) -> None:
        self._flapHandler = handler

    def onRestart(self, handler: Callable[[], None]) -> None:
        self._restartHandler = handler

    def onModeSelect(self, handler: Callable[[GameMode], None]) -> None:
        self._modeSelectHandler = handler

    def resolveFlapPlayer(self, event: dict, mode: GameMode) -> int:
        """Which player a flap event belongs to: 0, 1, or -1 when it is no flap."""
        kind = str(event.get("type", "keydown"))
        if kind == "pointerdown":
            if mode is not GameMode.VERSUS:
                return 0  # solo: a click anywhere flaps
            ratio = float(event.get("ratio", 0.0))
            return 0 if ratio < 0.5 else 1
        code = str(event.get("code", event.get("key", "")))
        if code in _FLAP_KEYS_P1:
            return 0
        if code in _FLAP_KEYS_P2:
            return 1 if mode is GameMode.VERSUS else -1
        return -1

    def modeKey(self, event: dict) -> GameMode | None:
        """Mode keys: 1 for solo play, 2 for two players."""
        code = str(event.get("code", event.get("key", "")))
        if code in _MODE_KEYS_SINGLE:
            return GameMode.SINGLE
        if code in _MODE_KEYS_VERSUS:
            return GameMode.VERSUS
        return None

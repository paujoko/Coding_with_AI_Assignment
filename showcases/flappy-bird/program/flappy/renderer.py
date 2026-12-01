"""Renderer: headless mirror of the canvas view (playfield, scores, controls, results).

Design element: class Renderer (package "Playfield"), mirrored by
static/js/renderer.js where the real drawing happens on a canvas.
Trace: REQ-006, REQ-007, REQ-009, REQ-013
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - typing only
    from .bird import Bird
    from .game import GameMode, GameState, MatchResult
    from .pipes import PipePair
    from .scoreboard import ScoreBoard

_MAX_FRAMES = 8


class Renderer:
    """Keeps the last few frames as records so the view code runs without a browser."""

    def __init__(self, canvas: object | None = None) -> None:
        self._canvas = canvas
        self._scale = 1.0
        self._frames: list[dict[str, object]] = []

    def draw(
        self,
        birds: list["Bird"],
        pipes: list["PipePair"],
        scoreBoards: list["ScoreBoard"],
        state: "GameState",
        mode: "GameMode",
    ) -> None:
        """Record one frame of play: birds, pipes, scores, state and mode."""
        self._remember(
            {
                "kind": "frame",
                "state": state,
                "mode": mode,
                "birds": [bird.playerIndex for bird in birds],
                "alive": [bird.isAlive() for bird in birds],
                "scores": [board.current() for board in scoreBoards],
                "pipes": len(pipes),
            }
        )
        self.drawControls(mode)
        if state.name == "READY":
            self.drawStartHint()

    def drawStartHint(self) -> None:
        """The start state: choose a mode (1 / 2) and flap to begin."""
        self._remember({"kind": "startHint"})

    def drawGameOver(self, scoreBoards: list["ScoreBoard"], winner: "MatchResult") -> None:
        """The results screen: current-game scores plus the winner or a tie."""
        self._remember(
            {
                "kind": "gameOver",
                "scores": [board.current() for board in scoreBoards],
                "labels": [board.label() for board in scoreBoards],
                "winner": winner,
            }
        )

    def drawControls(self, mode: "GameMode | None") -> None:
        """The on-screen control legend for the active mode."""
        self._remember({"kind": "controls", "mode": mode})

    def resize(self, scale: float) -> None:
        """Remember the device scale used for the canvas."""
        self._scale = max(1.0, min(float(scale), 3.0))

    def _remember(self, frame: dict[str, object]) -> None:
        self._frames.append(frame)
        del self._frames[:-_MAX_FRAMES]

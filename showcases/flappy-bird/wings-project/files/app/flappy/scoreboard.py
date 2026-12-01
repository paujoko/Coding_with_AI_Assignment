"""ScoreBoard: the current game's score for one player, never persisted.

Design element: class ScoreBoard (package "Playfield"), mirrored by
static/js/scoreboard.js.
Trace: REQ-006, REQ-007, REQ-013
"""

from __future__ import annotations


class ScoreBoard:
    """One player's score; one instance per bird."""

    def __init__(self, playerIndex: int = 0) -> None:
        self.playerIndex = playerIndex
        self.score = 0

    def increment(self) -> None:
        self.score += 1

    def reset(self) -> None:
        self.score = 0

    def current(self) -> int:
        return self.score

    def label(self) -> str:
        return "P1" if self.playerIndex == 0 else "P2"

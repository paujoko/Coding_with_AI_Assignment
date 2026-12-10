"""PipePair and PipeSpawner: scrolling obstacle pairs shared by both birds.

Design elements: class PipePair, class PipeSpawner (package "Playfield"),
mirrored by static/js/pipes.js.
Trace: REQ-004, REQ-006, REQ-013
"""

from __future__ import annotations

import random

from .constants import (
    GAP_BOTTOM_MARGIN,
    MIN_GAP_TOP,
    PIPE_GAP,
    PIPE_SPEED,
    PIPE_WIDTH,
    PLAYFIELD_HEIGHT,
    PLAYFIELD_WIDTH,
    GROUND_HEIGHT,
    SPAWN_INTERVAL,
)

GROUND_LINE = PLAYFIELD_HEIGHT - GROUND_HEIGHT


class PipePair:
    """One top/bottom pipe pair with a gap both birds must fly through."""

    def __init__(
        self,
        x: float,
        gapTop: float,
        gapHeight: int = PIPE_GAP,
        speed: float = PIPE_SPEED,
    ) -> None:
        self.x = x
        self.gapTop = gapTop
        self.gapHeight = gapHeight
        self.speed = speed
        # Per-player scoring: a pair counts once per bird that passes it.
        self.scored: set[int] = set()

    def update(self, dt: float) -> None:
        self.x -= self.speed * dt

    def bounds(self) -> list[dict[str, float]]:
        """The top and bottom rectangles of the pair."""
        return [
            {"x": self.x, "y": 0.0, "w": PIPE_WIDTH, "h": self.gapTop},
            {
                "x": self.x,
                "y": self.gapTop + self.gapHeight,
                "w": PIPE_WIDTH,
                "h": max(0, GROUND_LINE - (self.gapTop + self.gapHeight)),
            },
        ]

    def isOffScreen(self) -> bool:
        return self.x + PIPE_WIDTH < 0

    def markScored(self, player: int = 0) -> bool:
        """True only on the first pass for that player."""
        if player in self.scored:
            return False
        self.scored.add(player)
        return True


class PipeSpawner:
    """Spawns pipe pairs at the right edge at a fixed interval and scrolls them left."""

    def __init__(self) -> None:
        self.spawnTimer = 0.0
        self.interval = SPAWN_INTERVAL
        self.speed = PIPE_SPEED
        self.active: list[PipePair] = []

    def update(self, dt: float) -> None:
        self.spawnTimer += dt
        if self.spawnTimer >= self.interval:
            self.spawnTimer -= self.interval
            self.spawn()
        for pipe in self.active:
            pipe.update(dt)
        self.active = [pipe for pipe in self.active if not pipe.isOffScreen()]

    def spawn(self) -> PipePair:
        """One pair at the right edge with a randomly placed gap."""
        maxGapTop = GROUND_LINE - PIPE_GAP - GAP_BOTTOM_MARGIN
        span = max(1, maxGapTop - MIN_GAP_TOP)
        gapTop = MIN_GAP_TOP + random.random() * span
        pipe = PipePair(PLAYFIELD_WIDTH, gapTop, PIPE_GAP, self.speed)
        self.active.append(pipe)
        return pipe

    def pipes(self) -> list[PipePair]:
        return self.active

    def reset(self) -> None:
        self.active = []
        self.spawnTimer = 0.0

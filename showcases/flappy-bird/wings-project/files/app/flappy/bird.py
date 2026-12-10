"""Bird: gravity-driven vertical motion, flap impulse and per-player life state.

Design element: class Bird (package "Playfield"), mirrored by static/js/bird.js.
A bird whose run ended keeps its last position and ignores flap().
Trace: REQ-002, REQ-003, REQ-005, REQ-013
"""

from __future__ import annotations

from .constants import (
    BIRD_RADIUS,
    BIRD_X,
    FLAP_SPEED,
    GRAVITY,
    MAX_FALL_SPEED,
    PLAYFIELD_HEIGHT,
)


class Bird:
    """One player's bird; both birds use identical physics."""

    def __init__(self, playerIndex: int = 0) -> None:
        self.playerIndex = playerIndex
        self.y = PLAYFIELD_HEIGHT * 0.45
        self.velocity = 0.0
        self.radius = BIRD_RADIUS
        self.alive = True

    def flap(self) -> None:
        """One flap: velocity reverses to upward, then gravity decays it."""
        if not self.alive:
            return
        self.velocity = -FLAP_SPEED

    def update(self, dt: float) -> None:
        """Apply gravity and move; a downed bird freezes at its collision point."""
        if not self.alive:
            return
        self.velocity = min(self.velocity + GRAVITY * dt, MAX_FALL_SPEED)
        self.y += self.velocity * dt

    def bounds(self) -> dict[str, float]:
        """Axis-aligned box around the bird for collision tests."""
        return {
            "x": BIRD_X - self.radius,
            "y": self.y - self.radius,
            "w": self.radius * 2,
            "h": self.radius * 2,
        }

    def die(self) -> None:
        """End this bird's run; its position stays where the collision happened."""
        self.alive = False
        self.velocity = 0.0

    def isAlive(self) -> bool:
        return self.alive

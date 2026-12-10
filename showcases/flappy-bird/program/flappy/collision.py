"""CollisionDetector and CollisionOutcome: what ends one bird's run.

Design elements: class CollisionDetector, enum CollisionOutcome (package "Playfield"),
mirrored by static/js/collision.js.
Trace: REQ-005
"""

from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover - typing only
    from .bird import Bird
    from .pipes import PipePair


class CollisionOutcome(Enum):
    """Result of one collision query."""

    NONE = "NONE"
    PIPE = "PIPE"
    GROUND = "GROUND"
    CEILING = "CEILING"


class CollisionDetector:
    """Decides whether a bird touches a pipe, the ground or the ceiling."""

    def detect(
        self,
        bird: "Bird",
        pipes: list["PipePair"],
        playfieldHeight: float,
    ) -> CollisionOutcome:
        box = bird.bounds()
        if box["y"] <= 0:
            return CollisionOutcome.CEILING
        if box["y"] + box["h"] >= playfieldHeight:
            return CollisionOutcome.GROUND
        for pipe in pipes:
            for rect in pipe.bounds():
                if _overlaps(box, rect):
                    return CollisionOutcome.PIPE
        return CollisionOutcome.NONE


def _overlaps(a: dict[str, float], b: dict[str, float]) -> bool:
    return (
        a["x"] < b["x"] + b["w"]
        and a["x"] + a["w"] > b["x"]
        and a["y"] < b["y"] + b["h"]
        and a["y"] + a["h"] > b["y"]
    )

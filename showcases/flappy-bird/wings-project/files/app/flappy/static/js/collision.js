/**
 * CollisionDetector and CollisionOutcome: what ends one bird's run.
 * Design elements: class CollisionDetector, enum CollisionOutcome (package "Playfield").
 * Trace: REQ-005, REQ-013
 */

export const CollisionOutcome = Object.freeze({
  NONE: "NONE",
  PIPE: "PIPE",
  GROUND: "GROUND",
  CEILING: "CEILING",
});

export class CollisionDetector {
  detect(bird, pipes, playfieldHeight) {
    const box = bird.bounds();
    if (box.y <= 0) {
      return CollisionOutcome.CEILING;
    }
    if (box.y + box.h >= playfieldHeight) {
      return CollisionOutcome.GROUND;
    }
    for (const pipe of pipes) {
      for (const rect of pipe.bounds()) {
        if (_overlaps(box, rect)) {
          return CollisionOutcome.PIPE;
        }
      }
    }
    return CollisionOutcome.NONE;
  }
}

function _overlaps(a, b) {
  return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
}

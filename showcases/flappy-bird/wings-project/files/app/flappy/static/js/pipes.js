/**
 * PipePair and PipeSpawner: scrolling obstacles shared by both birds.
 * Design elements: class PipePair, class PipeSpawner (package "Playfield").
 * Trace: REQ-004, REQ-006, REQ-013
 */

import {
  GAP_BOTTOM_MARGIN,
  MIN_GAP_TOP,
  PIPE_GAP,
  PIPE_SPEED,
  PIPE_WIDTH,
  PLAYFIELD_HEIGHT,
  PLAYFIELD_WIDTH,
  GROUND_HEIGHT,
  SPAWN_INTERVAL,
} from "./constants.js";

const GROUND_LINE = PLAYFIELD_HEIGHT - GROUND_HEIGHT;

export class PipePair {
  constructor(x, gapTop, gapHeight = PIPE_GAP, speed = PIPE_SPEED) {
    this.x = x;
    this.gapTop = gapTop;
    this.gapHeight = gapHeight;
    this.speed = speed;
    this.scored = new Set(); // one count per player that passed the pair
  }

  update(dt) {
    this.x -= this.speed * dt;
  }

  bounds() {
    return [
      { x: this.x, y: 0, w: PIPE_WIDTH, h: this.gapTop },
      {
        x: this.x,
        y: this.gapTop + this.gapHeight,
        w: PIPE_WIDTH,
        h: Math.max(0, GROUND_LINE - (this.gapTop + this.gapHeight)),
      },
    ];
  }

  isOffScreen() {
    return this.x + PIPE_WIDTH < 0;
  }

  markScored(player = 0) {
    if (this.scored.has(player)) {
      return false;
    }
    this.scored.add(player);
    return true;
  }
}

export class PipeSpawner {
  constructor() {
    this.spawnTimer = 0;
    this.interval = SPAWN_INTERVAL;
    this.speed = PIPE_SPEED;
    this.active = [];
  }

  update(dt) {
    this.spawnTimer += dt;
    if (this.spawnTimer >= this.interval) {
      this.spawnTimer -= this.interval;
      this.spawn();
    }
    for (const pipe of this.active) {
      pipe.update(dt);
    }
    this.active = this.active.filter((pipe) => !pipe.isOffScreen());
  }

  spawn() {
    const maxGapTop = GROUND_LINE - PIPE_GAP - GAP_BOTTOM_MARGIN;
    const span = Math.max(1, maxGapTop - MIN_GAP_TOP);
    const gapTop = MIN_GAP_TOP + Math.random() * span;
    const pipe = new PipePair(PLAYFIELD_WIDTH, gapTop, PIPE_GAP, this.speed);
    this.active.push(pipe);
    return pipe;
  }

  pipes() {
    return this.active;
  }

  reset() {
    this.active = [];
    this.spawnTimer = 0;
  }
}

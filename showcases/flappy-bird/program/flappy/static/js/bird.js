/**
 * Bird: gravity-driven vertical motion, flap impulse and per-player life state.
 * Design element: class Bird (package "Playfield").
 * Trace: REQ-002, REQ-003, REQ-005, REQ-013
 */

import {
  BIRD_RADIUS,
  BIRD_X,
  FLAP_SPEED,
  GRAVITY,
  MAX_FALL_SPEED,
  PLAYFIELD_HEIGHT,
} from "./constants.js";

export class Bird {
  constructor(playerIndex = 0) {
    this.playerIndex = playerIndex;
    this.y = PLAYFIELD_HEIGHT * 0.45;
    this.velocity = 0;
    this.radius = BIRD_RADIUS;
    this.alive = true;
  }

  flap() {
    if (!this.alive) {
      return;
    }
    this.velocity = -FLAP_SPEED;
  }

  update(dt) {
    if (!this.alive) {
      return;
    }
    this.velocity = Math.min(this.velocity + GRAVITY * dt, MAX_FALL_SPEED);
    this.y += this.velocity * dt;
  }

  bounds() {
    return {
      x: BIRD_X - this.radius,
      y: this.y - this.radius,
      w: this.radius * 2,
      h: this.radius * 2,
    };
  }

  die() {
    this.alive = false;
    this.velocity = 0;
  }

  isAlive() {
    return this.alive;
  }
}

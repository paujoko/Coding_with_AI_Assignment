/**
 * ScoreBoard: the score of the current game only, one per bird.
 * Design element: class ScoreBoard (package "Playfield").
 * Trace: REQ-006, REQ-007, REQ-013
 */

export class ScoreBoard {
  constructor(playerIndex = 0) {
    this.playerIndex = playerIndex;
    this.score = 0;
  }

  increment() {
    this.score += 1;
  }

  reset() {
    this.score = 0;
  }

  current() {
    return this.score;
  }

  label() {
    return this.playerIndex === 0 ? "P1" : "P2";
  }
}

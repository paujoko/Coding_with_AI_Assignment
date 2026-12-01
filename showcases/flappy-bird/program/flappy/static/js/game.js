/**
 * Game and the lifecycle enums: mode choice, start, flap routing, per-bird runs, winner.
 * Design elements: class Game, enum GameState, enum GameMode, enum MatchResult
 * (package "Playfield").
 * Trace: REQ-002, REQ-003, REQ-005, REQ-006, REQ-007, REQ-008, REQ-013
 */

import { Bird } from "./bird.js";
import { PipeSpawner } from "./pipes.js";
import { CollisionDetector, CollisionOutcome } from "./collision.js";
import { ScoreBoard } from "./scoreboard.js";
import {
  BIRD_X,
  GROUND_HEIGHT,
  PIPE_WIDTH,
  PLAYFIELD_HEIGHT,
  PLAYFIELD_WIDTH,
} from "./constants.js";

export const GameState = Object.freeze({
  READY: "READY",
  PLAYING: "PLAYING",
  OVER: "OVER",
});

export const GameMode = Object.freeze({
  SINGLE: "SINGLE",
  VERSUS: "VERSUS",
});

export const MatchResult = Object.freeze({
  NONE: "NONE",
  PLAYER1: "PLAYER1",
  PLAYER2: "PLAYER2",
  TIE: "TIE",
});

export class Game {
  constructor(renderer, width = PLAYFIELD_WIDTH, height = PLAYFIELD_HEIGHT) {
    this.state = GameState.READY;
    this.mode = GameMode.SINGLE;
    this.width = width;
    this.height = height;
    this.birds = [];
    this.scoreBoards = [];
    this.pipeSpawner = new PipeSpawner();
    this.collisionDetector = new CollisionDetector();
    this.renderer = renderer;
    this._buildPlayers();
    this.reset();
    this._draw();
  }

  selectMode(mode) {
    this.mode = mode === GameMode.VERSUS ? GameMode.VERSUS : GameMode.SINGLE;
    this._buildPlayers();
    this.reset();
    if (this.renderer) {
      this.renderer.drawControls(this.mode);
      this.renderer.drawStartHint();
    }
    this._draw();
  }

  start() {
    this.state = GameState.PLAYING;
    for (const board of this.scoreBoards) {
      board.reset();
    }
    this.pipeSpawner.reset();
  }

  handleFlap(player) {
    if (this.state === GameState.OVER) {
      this.handleRestart();
      return;
    }
    if (this.state === GameState.READY) {
      this.reset();
      this.start();
    }
    const bird = this._birdFor(player);
    if (!bird || !bird.isAlive()) {
      return;
    }
    bird.flap();
    this._draw();
  }

  handleRestart() {
    if (this.state !== GameState.OVER) {
      return;
    }
    this.reset();
    this.start();
    for (const bird of this.birds) {
      bird.flap();
    }
    this._draw();
  }

  step(dt) {
    if (this.state !== GameState.PLAYING) {
      return;
    }
    for (const bird of this.birds) {
      bird.update(dt);
    }
    this.pipeSpawner.update(dt);
    const pipes = this.pipeSpawner.pipes();
    for (const bird of this.birds) {
      if (!bird.isAlive()) {
        continue;
      }
      for (const pipe of pipes) {
        if (pipe.x + PIPE_WIDTH < BIRD_X && pipe.markScored(bird.playerIndex)) {
          this.scoreBoards[bird.playerIndex].increment();
        }
      }
      const outcome = this.collisionDetector.detect(
        bird,
        pipes,
        this.height - GROUND_HEIGHT,
      );
      if (outcome !== CollisionOutcome.NONE) {
        bird.die();
        this.endRun(bird.playerIndex);
      }
    }
    if (this.state === GameState.PLAYING) {
      this._draw();
    }
  }

  reset() {
    this.state = GameState.READY;
    const spawn = this._spawnHeights();
    this.birds.forEach((bird, index) => {
      bird.y = spawn[index];
      bird.velocity = 0;
      bird.alive = true;
    });
    for (const board of this.scoreBoards) {
      board.reset();
    }
    this.pipeSpawner.reset();
  }

  endRun(player) {
    const bird = this._birdFor(player);
    if (bird && bird.isAlive()) {
      bird.die();
    }
    if (!this.birds.some((other) => other.isAlive())) {
      this.endGame();
    }
  }

  endGame() {
    this.state = GameState.OVER;
    if (this.renderer) {
      this._draw();
      this.renderer.drawGameOver(this.scoreBoards, this.winner());
    }
  }

  getState() {
    return this.state;
  }

  isOver() {
    return this.state === GameState.OVER;
  }

  activePlayerCount() {
    return this.birds.length;
  }

  winner() {
    if (this.mode !== GameMode.VERSUS || this.scoreBoards.length < 2) {
      return MatchResult.NONE;
    }
    const first = this.scoreBoards[0].current();
    const second = this.scoreBoards[1].current();
    if (first > second) {
      return MatchResult.PLAYER1;
    }
    if (second > first) {
      return MatchResult.PLAYER2;
    }
    return MatchResult.TIE;
  }

  _buildPlayers() {
    const count = this.mode === GameMode.VERSUS ? 2 : 1;
    this.birds = [];
    this.scoreBoards = [];
    for (let index = 0; index < count; index += 1) {
      this.birds.push(new Bird(index));
      this.scoreBoards.push(new ScoreBoard(index));
    }
    const spawn = this._spawnHeights();
    this.birds.forEach((bird, index) => {
      bird.y = spawn[index];
    });
  }

  _spawnHeights() {
    if (this.mode === GameMode.VERSUS) {
      return [this.height * 0.34, this.height * 0.56];
    }
    return [this.height * 0.45];
  }

  _birdFor(player) {
    if (player >= 0 && player < this.birds.length) {
      return this.birds[player];
    }
    return null;
  }

  _draw() {
    if (!this.renderer) {
      return;
    }
    this.renderer.draw(
      this.birds,
      this.pipeSpawner.pipes(),
      this.scoreBoards,
      this.state,
      this.mode,
    );
  }
}

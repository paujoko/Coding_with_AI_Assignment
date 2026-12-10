/**
 * Renderer: draws the playfield, both birds, pipes, per-player scores and the
 * on-screen hints (controls, start state, results).
 * Design element: class Renderer (package "Playfield", browser JavaScript).
 * Trace: REQ-006, REQ-007, REQ-009, REQ-010, REQ-013
 */

import { GROUND_HEIGHT, PLAYFIELD_HEIGHT, PLAYFIELD_WIDTH } from "./constants.js";
import { GameState, GameMode, MatchResult } from "./game.js";

const SKY_HIGH = "#4ec0ca";
const SKY_LOW = "#86d8dc";
const PIPE_BODY = "#5db83c";
const PIPE_EDGE = "#3d7f26";
const PIPE_HIGHLIGHT = "#7ddb55";
const GROUND_FILL = "#ded895";
const GROUND_EDGE = "#c9bf6a";
const BIRD_BODY_P1 = "#f7d51d";
const BIRD_BODY_P2 = "#7fb8ff";
const BIRD_EDGE = "#40471a";
const INK = "#1b2733";
const GROUND_TOP = PLAYFIELD_HEIGHT - GROUND_HEIGHT;

export class Renderer {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d");
    this.scale = 1;
    this.resize(Math.min(window.devicePixelRatio || 1, 3));
    window.addEventListener("resize", () =>
      this.resize(Math.min(window.devicePixelRatio || 1, 3)),
    );
  }

  draw(birds, pipes, scoreBoards, state, mode) {
    this._drawSky();
    this._drawPipes(pipes);
    this._drawGround();
    for (const bird of birds) {
      this._drawBird(bird, mode);
    }
    if (state !== GameState.OVER) {
      this._drawScores(scoreBoards, mode);
    }
    this.drawControls(mode);
    if (state === GameState.READY) {
      this.drawStartHint();
    }
  }

  drawStartHint() {
    const ctx = this.ctx;
    const cx = PLAYFIELD_WIDTH / 2;
    const cy = PLAYFIELD_HEIGHT * 0.3;
    ctx.save();
    ctx.fillStyle = "rgba(12, 28, 36, 0.78)";
    _roundRect(ctx, cx - 196, cy - 76, 392, 152, 16);
    ctx.fill();
    ctx.textAlign = "center";
    ctx.fillStyle = "#7ddb55";
    ctx.font = "bold 20px ui-monospace, SFMono-Regular, monospace";
    ctx.fillText("1 = SOLO     2 = TWO PLAYERS", cx, cy - 36);
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 22px system-ui, sans-serif";
    ctx.fillText("First flap starts the game", cx, cy + 2);
    ctx.font = "16px ui-monospace, SFMono-Regular, monospace";
    ctx.fillText("P1 SPACE / \u2191 / LEFT CLICK", cx, cy + 32);
    ctx.fillText("P2 W / RIGHT CLICK (versus)", cx, cy + 56);
    ctx.restore();
  }

  drawGameOver(scoreBoards, winner) {
    const ctx = this.ctx;
    const cx = PLAYFIELD_WIDTH / 2;
    const cy = PLAYFIELD_HEIGHT * 0.3;
    ctx.save();
    ctx.fillStyle = "rgba(8, 16, 22, 0.72)";
    ctx.fillRect(0, 0, PLAYFIELD_WIDTH, PLAYFIELD_HEIGHT);
    ctx.textAlign = "center";
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 42px system-ui, sans-serif";
    ctx.fillText("GAME OVER", cx, cy - 40);
    if (scoreBoards.length > 1) {
      ctx.font = "bold 30px ui-monospace, SFMono-Regular, monospace";
      ctx.fillText(
        `P1 ${scoreBoards[0].current()}   –   P2 ${scoreBoards[1].current()}`,
        cx,
        cy + 12,
      );
      ctx.fillStyle = "#7ddb55";
      ctx.font = "bold 26px system-ui, sans-serif";
      ctx.fillText(_winnerText(winner), cx, cy + 54);
    } else {
      ctx.font = "bold 30px ui-monospace, SFMono-Regular, monospace";
      ctx.fillText(`SCORE ${scoreBoards[0].current()}`, cx, cy + 12);
    }
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 18px ui-monospace, SFMono-Regular, monospace";
    ctx.fillText("ENTER / SPACE / CLICK to play again", cx, cy + 104);
    ctx.font = "16px ui-monospace, SFMono-Regular, monospace";
    ctx.fillStyle = "rgba(255, 255, 255, 0.85)";
    ctx.fillText("press 1 or 2 to change mode", cx, cy + 130);
    ctx.restore();
  }

  drawControls(mode) {
    const ctx = this.ctx;
    ctx.save();
    ctx.textAlign = "center";
    ctx.fillStyle = INK;
    if (mode === GameMode.VERSUS) {
      ctx.font = "bold 13px ui-monospace, SFMono-Regular, monospace";
      ctx.fillText("P1 FLAP: SPACE / \u2191 / LEFT CLICK", PLAYFIELD_WIDTH / 2, GROUND_TOP + 26);
      ctx.fillText("P2 FLAP: W / RIGHT CLICK", PLAYFIELD_WIDTH / 2, GROUND_TOP + 48);
      ctx.font = "13px ui-monospace, SFMono-Regular, monospace";
      ctx.fillText("RESTART: ENTER / SPACE   MODE: 1 SOLO / 2 VERSUS", PLAYFIELD_WIDTH / 2, GROUND_TOP + 72);
    } else {
      ctx.font = "bold 14px ui-monospace, SFMono-Regular, monospace";
      ctx.fillText("FLAP: SPACE / \u2191 / CLICK", PLAYFIELD_WIDTH / 2, GROUND_TOP + 28);
      ctx.fillText("RESTART: ENTER / SPACE", PLAYFIELD_WIDTH / 2, GROUND_TOP + 52);
      ctx.font = "14px ui-monospace, SFMono-Regular, monospace";
      ctx.fillText("MODE: 1 SOLO / 2 TWO PLAYERS", PLAYFIELD_WIDTH / 2, GROUND_TOP + 76);
    }
    ctx.restore();
  }

  resize(scale) {
    const next = Math.max(1, Math.min(scale, 3));
    this.scale = next;
    this.canvas.width = Math.round(PLAYFIELD_WIDTH * next);
    this.canvas.height = Math.round(PLAYFIELD_HEIGHT * next);
    this.ctx.setTransform(next, 0, 0, next, 0, 0);
  }

  _drawSky() {
    const ctx = this.ctx;
    const sky = ctx.createLinearGradient(0, 0, 0, PLAYFIELD_HEIGHT);
    sky.addColorStop(0, SKY_HIGH);
    sky.addColorStop(1, SKY_LOW);
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, PLAYFIELD_WIDTH, PLAYFIELD_HEIGHT);
  }

  _drawGround() {
    const ctx = this.ctx;
    ctx.fillStyle = GROUND_FILL;
    ctx.fillRect(0, GROUND_TOP, PLAYFIELD_WIDTH, GROUND_HEIGHT);
    ctx.fillStyle = GROUND_EDGE;
    ctx.fillRect(0, GROUND_TOP, PLAYFIELD_WIDTH, 8);
    if (true) {
      ctx.strokeStyle = "rgba(27, 39, 51, 0.12)";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(PLAYFIELD_WIDTH / 2, GROUND_TOP + 8);
      ctx.lineTo(PLAYFIELD_WIDTH / 2, PLAYFIELD_HEIGHT);
      ctx.stroke();
    }
  }

  _drawPipes(pipes) {
    const ctx = this.ctx;
    for (const pipe of pipes) {
      for (const rect of pipe.bounds()) {
        if (rect.h <= 0) {
          continue;
        }
        ctx.fillStyle = PIPE_BODY;
        ctx.fillRect(rect.x, rect.y, rect.w, rect.h);
        ctx.fillStyle = PIPE_HIGHLIGHT;
        ctx.fillRect(rect.x + 9, rect.y, 10, rect.h);
        ctx.strokeStyle = PIPE_EDGE;
        ctx.lineWidth = 4;
        ctx.strokeRect(rect.x + 2, rect.y + 2, rect.w - 4, rect.h - 4);
      }
    }
  }

  _drawBird(bird, mode) {
    const ctx = this.ctx;
    const box = bird.bounds();
    const cx = box.x + box.w / 2;
    const cy = box.y + box.h / 2;
    const body = mode === GameMode.VERSUS && bird.playerIndex === 1 ? BIRD_BODY_P2 : BIRD_BODY_P1;
    ctx.save();
    ctx.globalAlpha = bird.isAlive() ? 1 : 0.4; // a downed bird is drawn dimmed
    ctx.fillStyle = body;
    ctx.strokeStyle = BIRD_EDGE;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.ellipse(cx, cy, box.w / 2, box.h / 2, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.arc(cx + box.w * 0.18, cy - box.h * 0.18, 5, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = INK;
    ctx.beginPath();
    ctx.arc(cx + box.w * 0.2, cy - box.h * 0.18, 2.4, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#f08a24";
    ctx.beginPath();
    ctx.moveTo(cx + box.w * 0.42, cy + box.h * 0.02);
    ctx.lineTo(cx + box.w * 0.78, cy + box.h * 0.14);
    ctx.lineTo(cx + box.w * 0.42, cy + box.h * 0.26);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  _drawScores(scoreBoards, mode) {
    const ctx = this.ctx;
    ctx.save();
    ctx.textAlign = "center";
    if (mode === GameMode.VERSUS && scoreBoards.length > 1) {
      this._drawOneScore(scoreBoards[0], 110, "#f7d51d");
      this._drawOneScore(scoreBoards[1], PLAYFIELD_WIDTH - 110, "#7fb8ff");
    } else if (scoreBoards.length > 0) {
      this._drawOneScore(scoreBoards[0], PLAYFIELD_WIDTH / 2, "#ffffff", true);
    }
    ctx.restore();
  }

  _drawOneScore(board, x, color, big = false) {
    const ctx = this.ctx;
    ctx.textAlign = "center";
    ctx.font = "bold 14px ui-monospace, SFMono-Regular, monospace";
    ctx.fillStyle = color;
    ctx.fillText(board.label(), x, 40);
    ctx.font = big ? "bold 56px system-ui, sans-serif" : "bold 42px system-ui, sans-serif";
    ctx.lineWidth = 7;
    ctx.strokeStyle = "rgba(10, 26, 34, 0.85)";
    ctx.strokeText(String(board.current()), x, big ? 96 : 84);
    ctx.fillStyle = color;
    ctx.fillText(String(board.current()), x, big ? 96 : 84);
  }
}

function _winnerText(winner) {
  if (winner === MatchResult.PLAYER1) {
    return "PLAYER 1 WINS!";
  }
  if (winner === MatchResult.PLAYER2) {
    return "PLAYER 2 WINS!";
  }
  if (winner === MatchResult.TIE) {
    return "IT'S A TIE";
  }
  return "";
}

function _roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

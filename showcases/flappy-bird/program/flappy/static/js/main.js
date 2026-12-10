/**
 * main: bootstraps the client, keeps the mode buttons in sync and runs the loop.
 * Design element: component "Game client flappy.js: game loop, canvas rendering".
 * Trace: REQ-001, REQ-008, REQ-009, REQ-010, REQ-012, REQ-013
 */

import { Game, GameMode } from "./game.js";
import { Renderer } from "./renderer.js";
import { InputController } from "./input.js";

const canvas = document.getElementById("playfield");
const buttons = Array.from(document.querySelectorAll("[data-mode]"));
const restartButton = document.getElementById("restart");

const renderer = new Renderer(canvas);
const game = new Game(renderer);
const input = new InputController();

function syncButtons(mode) {
  for (const button of buttons) {
    const active = button.dataset.mode === mode;
    button.classList.toggle("active", active);
    button.setAttribute("aria-pressed", active ? "true" : "false");
  }
}

input.onFlap((player) => game.handleFlap(player));
input.onRestart(() => game.handleRestart());
input.onModeSelect((mode) => {
  syncButtons(mode);
  game.selectMode(mode);
});
input.attach(canvas);

for (const button of buttons) {
  button.addEventListener("click", () => {
    const mode = button.dataset.mode === "VERSUS" ? GameMode.VERSUS : GameMode.SINGLE;
    input.mode = mode;
    syncButtons(mode);
    game.selectMode(mode);
  });
}

restartButton.addEventListener("click", () => game.handleRestart());

let lastTime = performance.now();

function frame(now) {
  const dt = Math.min((now - lastTime) / 1000, 0.05);
  lastTime = now;
  game.step(dt);
  requestAnimationFrame(frame);
}

requestAnimationFrame(frame);

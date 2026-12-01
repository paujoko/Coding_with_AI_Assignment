/**
 * InputController: turns keyboard and pointer events into per-player flap,
 * restart and mode-select calls.
 * Design element: class InputController (package "Playfield").
 * Trace: REQ-003, REQ-008, REQ-012, REQ-013
 */

import { GameMode } from "./game.js";

const P1_KEYS = new Set(["Space", "ArrowUp", "Up"]);
const P2_KEYS = new Set(["KeyW"]);
const SOLO_KEYS = new Set(["Digit1", "Numpad1"]);
const VERSUS_KEYS = new Set(["Digit2", "Numpad2"]);

export class InputController {
  constructor() {
    this.target = null;
    this.mode = GameMode.SINGLE;
    this.flapHandler = null;
    this.restartHandler = null;
    this.modeSelectHandler = null;
  }

  attach(target) {
    this.target = target;
    window.addEventListener("keydown", (event) => this._onKeyDown(event));
    target.addEventListener("pointerdown", (event) => {
      event.preventDefault();
      this._onPointerDown(event);
    });
    target.addEventListener("contextmenu", (event) => event.preventDefault());
  }

  onFlap(handler) {
    this.flapHandler = handler;
  }

  onRestart(handler) {
    this.restartHandler = handler;
  }

  onModeSelect(handler) {
    this.modeSelectHandler = handler;
  }

  resolveFlapPlayer(event, mode) {
    if (event.type === "pointerdown") {
      if (mode !== GameMode.VERSUS) {
        return 0; // solo: a click anywhere flaps
      }
      return event.ratio < 0.5 ? 0 : 1;
    }
    const code = event.code || event.key || "";
    if (P1_KEYS.has(code) || code === " ") {
      return 0;
    }
    if (P2_KEYS.has(code)) {
      return mode === GameMode.VERSUS ? 1 : -1;
    }
    return -1;
  }

  _onKeyDown(event) {
    if (event.repeat) {
      return; // one flap per key press
    }
    const code = event.code || "";
    if (SOLO_KEYS.has(code) || event.key === "1") {
      event.preventDefault();
      this._selectMode(GameMode.SINGLE);
      return;
    }
    if (VERSUS_KEYS.has(code) || event.key === "2") {
      event.preventDefault();
      this._selectMode(GameMode.VERSUS);
      return;
    }
    if (code === "Enter") {
      event.preventDefault();
      if (this.restartHandler) {
        this.restartHandler();
      }
      return;
    }
    const player = this.resolveFlapPlayer(
      { type: "keydown", code, key: event.key },
      this.mode,
    );
    if (player < 0) {
      return;
    }
    event.preventDefault();
    if (this.flapHandler) {
      this.flapHandler(player);
    }
  }

  _onPointerDown(event) {
    const rect = this.target.getBoundingClientRect();
    const ratio = rect.width > 0 ? (event.clientX - rect.left) / rect.width : 0;
    const player = this.resolveFlapPlayer({ type: "pointerdown", ratio }, this.mode);
    if (player >= 0 && this.flapHandler) {
      this.flapHandler(player);
    }
  }

  _selectMode(mode) {
    this.mode = mode;
    if (this.modeSelectHandler) {
      this.modeSelectHandler(mode);
    }
  }
}

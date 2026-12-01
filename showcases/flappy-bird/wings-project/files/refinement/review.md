# Design review

The design is coherent and well separated across views — tool checks found no syntax, consistency or coverage gaps. The main gaps are client-side: nothing in the class model owns the requestAnimationFrame loop and bootstrap wiring, and input/state handling (Space as flap, start and restart) plus the scoring predicate are under-specified.

## F1 [high] all

The frame loop is drawn in the sequence diagram but no class owns it: nobody calls Game.step(dt), no code computes dt via requestAnimationFrame, and no bootstrap wires InputController.attach, the canvas and Renderer.resize. So READY cannot even be rendered before the first flap.

Suggestion: Add a GameLoop (or Bootstrap/GameApp) class with start()/tick(timestamp) that computes clamped dt, calls Game.step and Renderer.draw per frame, and add a short startup sequence showing page load → InputController.attach → GameLoop.start → READY render.

## F2 [high] Frame loop and restart

Input routing is ambiguous: one Space key must flap in PLAYING, start in READY and restart in OVER, yet InputController calls handleFlap/handleRestart without knowing the state, and key auto-repeat is not addressed, so REQ-003 ('exactly once per press') and REQ-012 can break.

Suggestion: Replace the two callbacks with a single Game.handleInput(event) that switches on GameState, have InputController ignore repeated keydowns (event.repeat) and record which key started the game, and state this explicitly in the sequence.

## F3 [medium] Game lifecycle

The state diagram says Over --ready--> Ready on restart, while the restart section of the sequence resets and draws straight as PLAYING; the two views disagree about what restart does (REQ-008).

Suggestion: Pick one: either restart goes to READY and needs another flap to play, or Over --> Playing directly; then update the other diagram and the note so both match.

## F4 [medium] Frame loop and restart

The scoring step is not decidable from the classes: Game must detect that a pipe pair was 'just cleared', but PipePair exposes no x position or passed-check, only markScored(), and the sequence does not say which pipe pair is targeted.

Suggestion: Give PipePair a readable x/hasPassed(birdX) or let PipeSpawner.collectPassed(birdX) return newly passed pairs, and show the idempotent markScored() in the returned result — this also makes REQ-006 unit-testable without a frame loop.

## F5 [medium] Runtime parts

There is no sequence for the server side of REQ-001: startup/port parsing, printing the URL, and one GET with 404 and path-traversal rejection are only asserted by a component picture. The arrow 'Server --> Entry : prints local URL' also contradicts the class design, where GameServer.url() returns a string for __main__ to print.

Suggestion: Add a sequence 'Startup and first request' (__main__ → AppConfig.parse → GameServer.start/serveForever → print url, then Browser GET / → Handler → AssetCatalog.resolve → 200 or 404) and move the printing responsibility to __main__ in the component view.

## F6 [medium] Frame loop and restart

REQ-009 is only on paper: drawControls() and drawStartHint() exist but no sequence ever calls them, and Renderer.draw takes a state parameter that duplicates the decision of which overlay to show.

Suggestion: Show the controls and start hint in the READY step (and the restart hint in drawGameOver), or fold overlays into one Renderer.draw(scene) driven by GameState so there is a single place that decides.

## F7 [low] Domain classes

Bird has y, velocity and radius but no x, while pipe passing and horizontal collision depend on the bird's position; CollisionDetector.detect also receives no bird x. Types Rect, List, Canvas and Callable are undeclared.

Suggestion: Add bird x (or a documented fixed BIRD_X constant used by the pass check) and declare the small value types (Rect/Point, PipeList, Canvas) so the signatures are unambiguous.

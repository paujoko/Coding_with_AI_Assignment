# Change 1: The developer wants a two-player mode so they can play against a friend instead of solo.

Request: can you do it multiplyer so that I can play it against my firend?

Kind: New requirement

## Affected requirements
- REQ-003 Flap control by keyboard and mouse: Frame loop and restart, Use cases, flappy/static/js/bird.js, flappy/static/js/game.js, flappy/static/js/input.js. Latest test: not run.
- REQ-005 Collision ends the game: Domain classes, Frame loop and restart, Game lifecycle, Use cases, flappy/static/js/bird.js, flappy/static/js/collision.js, flappy/static/js/game.js. Latest test: not run.
- REQ-007 Score shown only for the current game: Domain classes, Game lifecycle, Runtime parts, Use cases, flappy/static/js/game.js, flappy/static/js/renderer.js, flappy/static/js/scoreboard.js, tests/test_client_assets.py. Latest test: passed.
- REQ-008 Start and restart the game: Frame loop and restart, Game lifecycle, Use cases, flappy/static/js/game.js, flappy/static/js/input.js, flappy/static/js/main.js. Latest test: not run.
- REQ-009 Controls are shown on screen: Domain classes, Runtime parts, Use cases, flappy/static/index.html, flappy/static/js/renderer.js, tests/test_client_assets.py. Latest test: passed.
- REQ-011 Standard library only, no internet: Domain classes, Runtime parts, Use cases, flappy/catalog.py, flappy/config.py, flappy/handler.py, flappy/__init__.py, flappy/__main__.py, flappy/server.py, flappy/static/index.html, flappy/static/style.css, tests/test_assets.py, tests/test_client_assets.py, tests/test_server.py. Latest test: passed.
- REQ-012 Keyboard-only playable: Game lifecycle, Runtime parts, Use cases, flappy/static/js/input.js, flappy/static/js/main.js. Latest test: not run.

## Requirements update
Add a new requirement REQ-013 'Two-player versus mode (must)': the page offers a two-player mode in which two birds fly in the same playfield through the same pipe pairs, each bird flapping independently (player 1: spacebar/up arrow/click on the left half; player 2: W or click on the right half), each bird's collision ends only that player's run, and the game ends when both birds are down; the game-over screen shows both scores and which player won (or a tie). Both scores reset for every game, nothing is persisted. Amend REQ-003 to list the player-2 flap inputs, REQ-005 so collision ends a single player's run rather than the whole game, REQ-007 to show both current-game scores and no best score, REQ-008 so the first flap by either player starts play and the restart input resets both birds, both scores and the pipes, REQ-009 so the controls for both players and the restart control are visible, and REQ-012 so both players can start, play and restart using only the keyboard. Keep the existing single-player behaviour available, keep unrelated requirements unchanged, and keep REQ-011 intact: the two players are on the same page from the same local server, with no networking beyond localhost and no third-party code.

## Plan
1. requirements: add REQ-013 two-player versus mode; amend REQ-003, 005, 007, 008, 009, 012
2. design: update Domain classes, Game lifecycle, Frame loop and restart, Use cases and Runtime parts diagrams
3. refinement: adjust task breakdown for a second bird, split input and dual scoring
4. code: change flappy/static/js/bird.js, game.js, input.js, collision.js, scoreboard.js, renderer.js, main.js, constants.js, flappy/static/index.html
5. tests: extend tests/test_client_assets.py for two-player mode; update tests/support.py assets; server tests unchanged

## Carried through

Complete since 2026-11-23 12:15 UTC. 8 artifact(s) updated, added or removed (computed by code):

### Requirements
- updated requirements.md: revision 1 -> 2

### Design
- updated design/domain-classes.puml: revision 1 -> 3
- updated design/game-lifecycle.puml: revision 1 -> 3
- updated design/runtime-parts.puml: revision 1 -> 3
- updated design/use-cases.puml: revision 1 -> 3
- added design/start-mode-choice-and-restart.puml (revision 2)
- added design/two-player-frame-loop.puml (revision 2)
- removed design/frame-loop-and-restart.puml
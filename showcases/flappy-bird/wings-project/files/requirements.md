# Requirements

A browser-based Flappy Bird clone served locally by `python -m <package>`. Play solo or two-player on one keyboard, flapping birds through scrolling pipes, with scores counting for the current game only.

## Functional requirements

### REQ-001 Start the game server locally (must)

Running `python -m <package>` starts a Python standard-library HTTP server on the local machine that serves the game page, so the player can open it in a browser.

- Given Python 3.12 with no third-party packages installed, when the player runs `python -m <package>` in a terminal, then the server starts and prints the local URL to open.
- Given the server is running, when the player opens the printed URL in a browser, then the game page loads and shows the start state.

### REQ-002 Bird physics with gravity (must)

Each bird is pulled downward continuously by gravity and falls faster the longer it is not flapped, giving the characteristic arcade feel. Both birds in two-player mode use the same physics.

- Given the game is running and no input is given, when a few seconds pass, then the bird moves steadily downward and eventually reaches the ground.
- Given the bird is moving downward, when the player flaps, then the bird's vertical velocity reverses to upward and then decays back to downward.

### REQ-003 Flap controls by keyboard and mouse (must)

In single-player mode, pressing the spacebar or the up arrow, or clicking the playfield, makes the bird flap once. In two-player mode, player 1 flaps with the spacebar, the up arrow, or a click on the left half of the playfield, and player 2 flaps with the W key or a click on the right half.

- Given single-player play, when the player presses the spacebar or the up arrow, then the bird flaps upward exactly once per key press.
- Given two-player play, when player 2 presses W, then only player 2's bird flaps once and player 1's bird is unaffected.
- Given two-player play, when the player clicks the left half of the playfield, then only player 1's bird flaps.

### REQ-004 Scrolling pipe obstacles (must)

Pairs of pipes with a vertical gap spawn at the right edge and move left at a constant speed, so the bird must pass through the gaps.

- Given the game is running, when time passes, then pipe pairs appear at the right edge at regular intervals and move left across the screen.
- Given a pipe pair is on screen, when it is inspected, then it has a gap the bird can fit through, and the gap position varies between pipe pairs.

### REQ-005 Collision ends a player's run (must)

A bird touching a pipe, the ground, or the top of the playfield ends that bird's run immediately. In single-player mode this ends the game; in two-player mode only that player's run ends and the other bird keeps flying until it too is down.

- Given single-player play, when the bird overlaps a pipe or reaches the ground, then the game stops and the game-over state is shown.
- Given two-player play, when one bird overlaps a pipe, then only that bird's run ends, that bird stops responding to flap input, and the other bird keeps flying.
- Given two-player play with one bird already down, when the remaining bird collides or reaches the ground, then the game ends and the game-over screen is shown.

### REQ-006 Score increases per pipe passed (must)

A bird's score increases by one each time that bird passes through a pipe pair, and is displayed during play. In two-player mode each bird has its own score, counted the same way.

- Given a game in progress with score 0, when the bird passes the first pipe pair, then the displayed score becomes 1.
- Given a game in progress, when the bird passes the same pipe pair again or hovers, then the score does not increase more than once for that pipe pair.
- Given two-player play, when player 1's bird passes a pipe pair that player 2's bird has not passed, then only player 1's score increases.

### REQ-007 Scores shown only for the current game (must)

The game-over screen shows the current game's scores: one score in single-player mode, both players' scores in two-player mode. No score is stored or shown beyond the current game.

- Given a single-player game ends with score 5, when the game-over screen appears, then it shows the score 5.
- Given a two-player game ends, when the game-over screen appears, then it shows both players' scores for that game and which player won, or that it was a tie.
- Given the player restarts or reloads the page, when a new game begins, then every score starts at 0 and no earlier or best score is shown.

### REQ-008 Start and restart the game (must)

The game begins from a start state on the first flap input: in single-player mode the player's first flap, in two-player mode the first flap by either player. After a game over the player can start a fresh game in the same mode, resetting both birds, both scores and the pipes.

- Given the page has just loaded, when the player gives the first flap input, then play begins and pipes start spawning.
- Given two-player mode is selected and no flap has been given yet, when either player flaps, then play begins for both birds and pipes start spawning.
- Given the game-over screen is shown, when the player gives the restart input, then both birds, both scores and all pipes reset and a new game begins in the same mode.

### REQ-009 Controls are shown on screen (should)

The page shows how to play: how to choose a mode, which keys or clicks flap for player 1 and for player 2, and how to restart, so a first-time player can start without guessing.

- Given the page has just loaded, when the player looks at the screen, then the mode choice, both players' flap controls and the restart control are visible.
- Given two-player mode is running, when the player looks at the screen, then both players' controls are still shown during play.

### REQ-013 Two-player versus mode (must)

The page offers a two-player versus mode in which two birds fly in the same playfield through the same pipe pairs, each flapping independently (player 1: spacebar, up arrow, or click on the left half; player 2: W or click on the right half). Each bird's collision ends only that player's run, the game ends when both birds are down, and the game-over screen shows both scores and which player won, or that it was a tie. Both scores reset for every game and nothing is persisted.

- Given the player chooses two-player mode and play starts, when pipes appear, then both birds are shown in one playfield and each must pass through the same pipe pairs.
- Given two-player play, when one bird's run ends, then that bird stops at its collision point and ignores its player's flap input while the other bird keeps flying.
- Given both birds' runs have ended, when the game-over screen appears, then it shows both scores and names the winner as the player with the higher score, or shows a tie when the scores are equal.

## Non-functional requirements

### REQ-010 Smooth real-time play (must)

The game animates smoothly in the browser, with input reacting immediately, so play feels responsive for both players at once.

- Given the game is running in a current desktop browser, when the player watches the playfield, then motion is continuous and free of visible stutter.
- Given the game is running, when the player presses the flap key, then the bird's response is visible without perceptible delay.

### REQ-011 Standard library only, no internet (must)

The game uses only Python 3.12's standard library and plain browser HTML, CSS and JavaScript, with no third-party packages, CDNs or external network requests. The two players share the one page served from the local machine; there is no networking beyond localhost.

- Given the package is installed, when the player runs it on a machine without internet access, then the game starts and is fully playable, including two-player mode.
- Given the game page is loaded, when the page's requests are inspected, then every asset comes from the local server and no external host is contacted.

### REQ-012 Keyboard-only playable (should)

Both single-player and two-player games can be chosen, started, played and restarted with the keyboard alone, without needing the mouse, and each player in two-player mode can play with their own keys only.

- Given the page is loaded, when the player uses only the keyboard, then they can choose a mode, start, play and restart a game without clicking.
- Given two-player mode is running, when both players use only their own keys, then both can play the whole game without touching the mouse.

## Assumptions

- The game runs in the browser and is served by a Python standard-library server started with `python -m <package>`; no installation step beyond running that command.
- Real-time game logic (physics, pipe spawning, collision, scoring, rendering) runs in browser JavaScript on a canvas, because a per-frame round trip to Python would not be smooth; Python's role is to serve the page and assets over local HTTP.
- Rendering uses plain HTML canvas with CSS/JavaScript and simple drawn shapes rather than sprite image files.
- The server listens on localhost at a default port (8000), with the port changeable by a command-line argument.
- Difficulty is fixed: a constant scroll speed and a constant pipe gap height, with only the gap's vertical position randomized; this applies to both modes.
- No sound effects and no music.
- No high score, leaderboard, player name or any persisted data; nothing is written to disk, and two-player results are not saved either.
- The playfield is a fixed logical size and is scaled to fit the browser window. In single-player mode a click anywhere flaps; in two-player mode the playfield is split into a left half for player 1 and a right half for player 2, so it also works with a touchscreen, though mobile apps are out of scope.
- Two-player mode is an additional mode on the same page; single-player mode remains the default and behaves exactly as before, including click-anywhere-to-flap.
- The mode is chosen on the start screen by clicking a labelled button or by pressing a key (1 for single-player, 2 for two-player), so keyboard-only play stays possible.
- The restart control restarts the current mode; to switch modes the player returns to the start screen (reload, or a mode button on the game-over screen).
- Each bird has its own score, increased once per pipe pair that bird passes; the winner is the player with the higher score and equal scores are a tie.
- Both birds use identical physics and do not collide with or affect each other.
- A bird whose run has ended freezes at its collision point, is drawn dimmed, and ignores its player's flap input for the rest of the game.
- REQ-002 and REQ-006 were given a short per-bird clarification for shared physics and scoring even though the developer only listed REQ-003, REQ-005, REQ-007, REQ-008, REQ-009 and REQ-012 for amendment.
- The earlier assumption that the game is strictly single-player is superseded: two players share one page served from the local machine, with no networking beyond localhost and no play across machines.
- The request to add REQ-013 had already been applied in the previous revision, which also left an exact duplicate as REQ-014; this revision keeps REQ-013 and drops REQ-014 so two-player versus mode is described exactly once.

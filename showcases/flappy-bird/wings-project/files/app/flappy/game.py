"""Game and the lifecycle enums: mode choice, start, flap routing, per-bird runs and winner.

Design elements: class Game, enum GameState, enum GameMode, enum MatchResult
(package "Playfield"). This module is the Python mirror of static/js/game.js.
Trace: REQ-002, REQ-003, REQ-005, REQ-006, REQ-007, REQ-008, REQ-013
"""

from __future__ import annotations

from enum import Enum

from .bird import Bird
from .collision import CollisionDetector, CollisionOutcome
from .constants import BIRD_X, GROUND_HEIGHT, PIPE_WIDTH, PLAYFIELD_HEIGHT, PLAYFIELD_WIDTH
from .pipes import PipeSpawner
from .scoreboard import ScoreBoard


class GameState(Enum):
    """READY -> PLAYING -> OVER."""

    READY = "READY"
    PLAYING = "PLAYING"
    OVER = "OVER"


class GameMode(Enum):
    """SINGLE keeps one bird, VERSUS two birds on the same pipe pairs."""

    SINGLE = "SINGLE"
    VERSUS = "VERSUS"


class MatchResult(Enum):
    """Outcome of a versus game shown on the game-over screen."""

    NONE = "NONE"
    PLAYER1 = "PLAYER1"
    PLAYER2 = "PLAYER2"
    TIE = "TIE"


class Game:
    """One game per page load; the same classes drive single and versus mode."""

    def __init__(
        self,
        renderer: object | None = None,
        width: int = PLAYFIELD_WIDTH,
        height: int = PLAYFIELD_HEIGHT,
    ) -> None:
        self.state = GameState.READY
        self.mode = GameMode.SINGLE
        self.width = width
        self.height = height
        self.birds: list[Bird] = []
        self.scoreBoards: list[ScoreBoard] = []
        self.pipeSpawner = PipeSpawner()
        self.collisionDetector = CollisionDetector()
        self.renderer = renderer
        self._buildPlayers()
        self.reset()

    # -- lifecycle ---------------------------------------------------------

    def selectMode(self, mode: GameMode) -> None:
        """Choose solo or two-player play and return to the start state."""
        self.mode = mode if mode is GameMode.VERSUS else GameMode.SINGLE
        self._buildPlayers()
        self.reset()
        if self.renderer is not None:
            self.renderer.drawControls(self.mode)
            self.renderer.drawStartHint()
            self._draw()

    def start(self) -> None:
        """Leave the start state: scores and pipes start fresh."""
        self.state = GameState.PLAYING
        for board in self.scoreBoards:
            board.reset()
        self.pipeSpawner.reset()

    def handleFlap(self, player: int) -> None:
        """Route one flap to one player's bird; it may start or restart the game."""
        if self.state is GameState.OVER:
            self.handleRestart()
            return
        if self.state is GameState.READY:
            self.reset()
            self.start()
        bird = self._birdFor(player)
        if bird is None or not bird.isAlive():
            return
        bird.flap()
        self._draw()

    def handleRestart(self) -> None:
        """Fresh game in the same mode: both birds, both scores and all pipes reset."""
        if self.state is not GameState.OVER:
            return
        self.reset()
        self.start()
        for bird in self.birds:
            bird.flap()
        self._draw()

    def reset(self) -> None:
        """Put every bird back at its spawn height with a clean score board."""
        self.state = GameState.READY
        spawn = self._spawnHeights()
        for index, bird in enumerate(self.birds):
            bird.y = spawn[index]
            bird.velocity = 0.0
            bird.alive = True
        for board in self.scoreBoards:
            board.reset()
        self.pipeSpawner.reset()

    def step(self, dt: float) -> None:
        """One animation frame: physics, pipes, scoring, then collision per bird."""
        if self.state is not GameState.PLAYING:
            return
        for bird in self.birds:
            bird.update(dt)
        self.pipeSpawner.update(dt)
        pipes = self.pipeSpawner.pipes()
        for bird in self.birds:
            if not bird.isAlive():
                continue
            for pipe in pipes:
                if pipe.x + PIPE_WIDTH < BIRD_X and pipe.markScored(bird.playerIndex):
                    self.scoreBoards[bird.playerIndex].increment()
            outcome = self.collisionDetector.detect(bird, pipes, self.height - GROUND_HEIGHT)
            if outcome is CollisionOutcome.NONE:
                continue
            bird.die()
            self.endRun(bird.playerIndex)
        if self.state is GameState.PLAYING:
            self._draw()

    def endRun(self, player: int) -> None:
        """One player's run is over; the match ends once no bird is left flying."""
        bird = self._birdFor(player)
        if bird is not None and bird.isAlive():
            bird.die()
        if not any(other.isAlive() for other in self.birds):
            self.endGame()

    def endGame(self) -> None:
        """No bird flying: show the results of the current game."""
        self.state = GameState.OVER
        if self.renderer is not None:
            self._draw()
            self.renderer.drawGameOver(self.scoreBoards, self.winner())

    # -- queries -----------------------------------------------------------

    def getState(self) -> GameState:
        return self.state

    def isOver(self) -> bool:
        return self.state is GameState.OVER

    def activePlayerCount(self) -> int:
        return len(self.birds)

    def winner(self) -> MatchResult:
        """Higher score wins in versus mode; equal scores are a tie."""
        if self.mode is not GameMode.VERSUS or len(self.scoreBoards) < 2:
            return MatchResult.NONE
        first = self.scoreBoards[0].current()
        second = self.scoreBoards[1].current()
        if first > second:
            return MatchResult.PLAYER1
        if second > first:
            return MatchResult.PLAYER2
        return MatchResult.TIE

    # -- helpers -----------------------------------------------------------

    def _buildPlayers(self) -> None:
        count = 2 if self.mode is GameMode.VERSUS else 1
        self.birds = [Bird(index) for index in range(count)]
        self.scoreBoards = [ScoreBoard(index) for index in range(count)]
        spawn = self._spawnHeights()
        for index, bird in enumerate(self.birds):
            bird.y = spawn[index]

    def _spawnHeights(self) -> list[float]:
        if self.mode is GameMode.VERSUS:
            return [self.height * 0.34, self.height * 0.56]
        return [self.height * 0.45]

    def _birdFor(self, player: int) -> Bird | None:
        if 0 <= player < len(self.birds):
            return self.birds[player]
        return None

    def _draw(self) -> None:
        if self.renderer is None:
            return
        self.renderer.draw(
            self.birds,
            self.pipeSpawner.pipes(),
            self.scoreBoards,
            self.state,
            self.mode,
        )

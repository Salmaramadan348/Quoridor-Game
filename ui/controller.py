"""GameController: the only place where the UI talks to the game rules and the AI.

Speed notes (measured with Member 1's code):
  * GameState.legal_moves() needs ~40 ms because it also checks all 128 possible walls,
    so it is NEVER called per frame. The board only needs the pawn moves
    (get_legal_pawn_moves is instant), and a wall is checked on demand with is_valid_wall.
  * The AI runs in a background thread, so the window never freezes while it thinks.
"""

import threading
import time

from game.pathfinding import has_path
from game.rules import get_legal_pawn_moves, is_valid_wall

HUMAN_VS_COMPUTER = "Human vs Computer"
AI_PLAYER = 2             # Player 1 (bottom) is the human, Player 2 (top) is the computer
AI_MIN_DELAY = 0.4        # seconds, so an instant AI answer does not look like a glitch


class _AIJob:
    """Runs an AI function on a background thread."""

    def __init__(self, ai, state):
        self.started = time.time()
        self.done = False
        self.move = None
        self.error = None
        threading.Thread(target=self._run, args=(ai, state), daemon=True).start()

    def _run(self, ai, state):
        try:
            self.move = ai(state)
        except Exception as error:          # reported on screen, the game keeps going
            self.error = error
        finally:
            self.done = True


class GameController:

    def __init__(self, game_state, config, ai_players=None, ai_notice=""):

        self.state = game_state
        self.config = config

        # difficulty name -> function(state) -> Move   (Easy / Medium / Hard)
        self.ai_players = ai_players or {}
        self.ai_notice = ai_notice            # e.g. "Hard AI is not connected yet"

        self.message = ""
        self.game_over = game_state.winner() is not None

        self._job = None
        self._cache_state = None              # caches are valid for ONE state object
        self._pawn_moves = []
        self._wall_checks = {}

    # -------------------------------------------------
    # Queries (cheap, cached per state)
    # -------------------------------------------------

    def _sync_cache(self):

        if self._cache_state is not self.state:

            self._cache_state = self.state

            player = self.state.current_player()

            self._pawn_moves = [
                ("move", position)
                for position in get_legal_pawn_moves(
                    self.state.board, player
                )
            ]

            self._wall_checks = {}

    def get_valid_moves(self):
        """Pawn moves to highlight (jumps and diagonal jumps included)."""

        if self.game_over or self.is_ai_turn():
            return []

        self._sync_cache()

        return self._pawn_moves

    def is_wall_legal(self, wall):

        self._sync_cache()

        if wall not in self._wall_checks:

            player = self.state.current_player()

            self._wall_checks[wall] = (
                self.state.walls_left(player) > 0
                and is_valid_wall(self.state.board, wall)
            )

        return self._wall_checks[wall]

    def is_move_legal(self, move):

        if self.game_over:
            return False

        self._sync_cache()

        kind, value = move

        if kind == "move":
            return move in self._pawn_moves

        if kind == "wall":
            return self.is_wall_legal(value)

        return False

    def explain_illegal(self, move):
        """A human-readable reason why a move was refused."""

        kind, value = move

        if kind == "move":
            return "You can't move there."

        player = self.state.current_player()

        if self.state.walls_left(player) == 0:
            return "You have no walls left."

        # Ask Member 1's BFS: if both players still have a path,
        # the problem is the wall's position (overlap / crossing).
        test_board = self.state.board.copy()
        test_board.walls.add(value)

        if has_path(test_board, 1) and has_path(test_board, 2):
            return "Walls cannot overlap or cross."

        return "That wall would block a player's path."

    def names(self):

        if self.config["mode"] == HUMAN_VS_COMPUTER:
            return {
                1: "You",
                AI_PLAYER: f"Computer ({self.config['difficulty']})"
            }

        return {1: "Player 1", 2: "Player 2"}

    # -------------------------------------------------
    # Moves
    # -------------------------------------------------

    def make_move(self, move):
        """Apply a legal move for the player whose turn it is."""

        if self.game_over:
            return False

        if not self.is_move_legal(move):
            self.message = self.explain_illegal(move)
            return False

        try:
            # Member 1's apply() returns a NEW GameState.
            self.state = self.state.apply(move)

        except (ValueError, RuntimeError) as error:
            self.message = str(error)
            return False

        self.message = ""

        # winner() returns 1, 2 or None.
        if self.state.winner() is not None:
            self.game_over = True

        return True

    def human_move(self, move):
        """A move that came from the mouse. Ignored while the computer plays."""

        if self.game_over:
            return False

        if self.is_ai_turn():
            self.message = "Wait for the computer's move."
            return False

        return self.make_move(move)

    # -------------------------------------------------
    # AI
    # -------------------------------------------------

    @property
    def ai_thinking(self):
        return self._job is not None

    def is_ai_turn(self):

        return (
            self.config["mode"] == HUMAN_VS_COMPUTER
            and self.state.current_player() == AI_PLAYER
            and not self.game_over
        )

    def play_ai_turn(self):
        """Call once per frame. Never blocks: starts the AI, then applies its answer."""

        if not self.is_ai_turn():
            return

        if self._job is None:

            ai = self.ai_players.get(self.config["difficulty"])

            if ai is None:
                self.message = "AI is not connected yet."
                return

            self._job = _AIJob(ai, self.state)
            return

        if not self._job.done:
            return

        if time.time() - self._job.started < AI_MIN_DELAY:
            return

        job, self._job = self._job, None

        problem = ""

        if job.error is not None:
            problem = f"AI error: {job.error}"

        elif job.move is None or not self.is_move_legal(job.move):
            problem = "AI returned an illegal move."

        if problem:
            # Never let the game stall: play a safe pawn move instead.
            self._sync_cache()
            self.make_move(self._pawn_moves[0])
            self.message = problem
            return

        self.make_move(job.move)

    # -------------------------------------------------
    # Reset / access
    # -------------------------------------------------

    def reset(self, game_state):

        self.state = game_state
        self.message = ""
        self.game_over = False
        self._job = None             # an old AI answer is simply never used

    def get_state(self):
        return self.state
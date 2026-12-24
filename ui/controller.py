"""GameController: the only place where the UI talks to the game rules and the AI.

Speed notes (measured with Member 1's code):
  * GameState.legal_moves() needs ~40 ms because it also checks all 128 possible walls,
    so it is NEVER called per frame. The board only needs the pawn moves
    (get_legal_pawn_moves is instant), and a wall is checked on demand with is_valid_wall.
  * The AI runs in a background thread, so the window never freezes while it thinks.
"""

import os
import threading
import time

from game.history import GameHistory
from game.pathfinding import has_path
from game.rules import get_legal_pawn_moves, is_valid_wall
from game.save_load import load_game, save_game

HUMAN_VS_COMPUTER = "Human vs Computer"
AI_PLAYER = 2             # Player 1 (bottom) is the human, Player 2 (top) is the computer
AI_MIN_DELAY = 0.4        # seconds, so an instant AI answer does not look like a glitch

# One save slot, stored in the project folder (add savegame.json to .gitignore)
SAVE_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "savegame.json"
)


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

        # Member 1's undo / redo stacks. self.state always equals history.current_state().
        self.history = GameHistory(game_state)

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
            # apply() returns a NEW GameState; the history keeps the old one for undo.
            self.history.apply_move(move)

        except (ValueError, RuntimeError) as error:
            self.message = str(error)
            return False

        self.state = self.history.current_state()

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
    # Undo / Redo / Save / Load
    # -------------------------------------------------

    def _vs_computer(self):
        return self.config["mode"] == HUMAN_VS_COMPUTER

    def can_undo(self):
        # Locked while the computer is thinking.
        return bool(self.history.undo_stack) and not self.is_ai_turn()

    def can_redo(self):
        return bool(self.history.redo_stack) and not self.is_ai_turn()

    def _history_changed(self, text):

        self.state = self.history.current_state()
        self.game_over = self.state.winner() is not None
        self._job = None
        self.message = text

    def undo(self):
        """Take back your last move. Against the computer its reply is taken back too,
        so it is your turn again."""

        if not self.can_undo():
            return False

        self.history.undo()

        while (
            self._vs_computer()
            and self.history.current_state().current_player() == AI_PLAYER
            and self.history.undo_stack
        ):
            self.history.undo()

        self._history_changed("Move undone.")
        return True

    def redo(self):

        if not self.can_redo():
            return False

        self.history.redo()

        while (
            self._vs_computer()
            and self.history.current_state().current_player() == AI_PLAYER
            and self.history.current_state().winner() is None
            and self.history.redo_stack
        ):
            self.history.redo()

        self._history_changed("Move redone.")
        return True

    def save(self):

        try:
            save_game(self.state, SAVE_FILE)

        except OSError as error:
            self.message = f"Could not save: {error.strerror}"
            return False

        self.message = "Game saved."
        return True

    def load(self):

        try:
            state = load_game(SAVE_FILE)

        except FileNotFoundError:
            self.message = "No saved game found."
            return False

        except (OSError, ValueError, KeyError, TypeError):
            self.message = "The save file is damaged."
            return False

        self.history = GameHistory(state)      # undo history starts fresh
        self._history_changed("Game loaded.")
        return True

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
        self.history = GameHistory(game_state)
        self.message = ""
        self.game_over = False
        self._job = None             # an old AI answer is simply never used

    def get_state(self):
        return self.state
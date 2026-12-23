
class GameController:

    def __init__(self, game_state, config, ai_players=None):

        self.state = game_state
        self.config = config

        self.ai_players = ai_players or {}

        self.message = ""
        self.game_over = False

    def get_valid_moves(self):

        if self.game_over:
            return []

        # TODO 1:
        # Call Member 1's legal_moves() implementation.
        return self.state.legal_moves()

    def make_move(self, move):

        if self.game_over:
            return False

        legal_moves = self.get_valid_moves()

        if move not in legal_moves:
            self.message = "Invalid Move!"
            return False

        try:

            # TODO 2:
            # Check whether Member 1's apply() returns
            # a new GameState or modifies the existing state.
            self.state = self.state.apply(move)

            self.message = ""

            # TODO 3:
            # Confirm winner() return format with Member 1.
            if self.state.winner() is not None:
                self.game_over = True

            return True

        except (ValueError, RuntimeError) as error:

            self.message = str(error)
            return False

    def is_ai_turn(self):

        # TODO 4:
        # Confirm player IDs and current_player()
        # with Member 1.

        return (
            self.config["mode"] == "Human vs Computer"
            and self.state.current_player() == 2
            and not self.game_over
        )

    def play_ai_turn(self):

        if not self.is_ai_turn():
            return

        difficulty = self.config["difficulty"]

        ai = self.ai_players.get(difficulty)

        if ai is None:
            self.message = "AI is not connected yet."
            return

        # TODO 5:
        # Connect this with Member 3 and Member 4 AI APIs.
        # The AI must return a Move tuple.

        move = ai(self.state)

        if move not in self.get_valid_moves():
            self.message = "AI returned an illegal move."
            return

        self.make_move(move)

    def reset(self, game_state):

        # TODO 6:
        # Create a fresh initial GameState using
        # Member 1's constructor.

        self.state = game_state
        self.message = ""
        self.game_over = False

    def get_state(self):
        return self.state

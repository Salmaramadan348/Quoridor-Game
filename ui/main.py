import sys

import pygame

from ui.menu import MainMenu
from ui.board_view import BoardView
from ui.hud import HUD
from ui.input_handler import InputHandler
from ui.controller import GameController
from ai.easy_player import easy_move
from ai.medium_player import medium_move
from ai.hard_player import hard_move


WIDTH = 1100
HEIGHT = 750
FPS = 60

# Difficulty chosen in the menu -> function(state) -> Move
AI_PLAYERS = {
    "Easy": easy_move,      # Member 4
    "Medium": medium_move,  # Member 3 (minimax)
    "Hard": hard_move,      # Member 3 (alpha-beta + iterative deepening)
}


def create_game_state():

    # GameState() builds its own Board (no argument needed).
    from game.game_state import GameState

    return GameState()


class GameSession:
    """One game: connects input, controller, board view and side panel."""

    def __init__(self, screen, config):

        self.board_view = BoardView(screen)
        self.hud = HUD(screen)
        self.input_handler = InputHandler(self.board_view)

        self.controller = GameController(
            create_game_state(),
            config,
            ai_players=AI_PLAYERS
        )

    # Keyboard shortcuts for the history / game buttons
    KEY_ACTIONS = {
        pygame.K_n: "new",
        pygame.K_z: "undo",
        pygame.K_y: "redo",
        pygame.K_s: "save",
        pygame.K_l: "load",
    }

    def new_game(self):

        self.controller.reset(create_game_state())
        self.input_handler.reset()

    def run_action(self, action):
        """Execute a button / shortcut action."""

        controller = self.controller

        if action in ("move", "wall"):
            self.input_handler.set_mode(action)

        elif action == "rotate":
            self.input_handler.rotate()

        elif action == "new":
            self.new_game()

        elif action == "undo":
            if controller.undo():
                self.input_handler.reset()

        elif action == "redo":
            if controller.redo():
                self.input_handler.reset()

        elif action == "save":
            controller.save()

        elif action == "load":
            if controller.load():
                self.input_handler.reset()

    def handle_event(self, event):
        """Return "quit", "menu" or None."""

        if event.type == pygame.QUIT:
            return "quit"

        if event.type == pygame.KEYDOWN and event.key in self.KEY_ACTIONS:
            self.run_action(self.KEY_ACTIONS[event.key])
            return None

        # Side panel buttons
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            action = self.hud.get_action(
                event.pos,
                self.input_handler.mode,
                self.controller.can_undo(),
                self.controller.can_redo()
            )

            if action == "menu":
                return "menu"

            if action is not None:
                self.run_action(action)
                return None

        # Board input (mouse and keyboard)
        move = self.input_handler.handle_event(event)

        if move is not None:

            if self.controller.human_move(move) and move[0] == "wall":
                self.input_handler.set_mode("move")

        return None

    def update(self):

        # Starts the AI in the background, then plays its answer. Never blocks.
        self.controller.play_ai_turn()

    def draw(self):

        controller = self.controller
        state = controller.get_state()

        preview = self.input_handler.get_preview()

        self.board_view.draw(
            state,
            controller.get_valid_moves()
            if self.input_handler.mode == "move" else [],
            preview,
            controller.is_wall_legal(preview) if preview else True
        )

        self.hud.draw(
            state.current_player(),
            {1: state.walls_left(1), 2: state.walls_left(2)},
            self.input_handler.mode,
            message=controller.message,
            winner=state.winner(),
            thinking=controller.ai_thinking,
            names=controller.names(),
            can_undo=controller.can_undo(),
            can_redo=controller.can_redo()
        )


def main():

    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))

    pygame.display.set_caption("Quoridor - CSE472s")

    clock = pygame.time.Clock()

    running = True

    while running:

        config = MainMenu(screen).run()

        if config is None:
            break

        session = GameSession(screen, config)

        playing = True

        while playing:

            for event in pygame.event.get():

                result = session.handle_event(event)

                if result == "quit":
                    running = playing = False

                elif result == "menu":
                    playing = False

            session.update()
            session.draw()

            pygame.display.flip()

            clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
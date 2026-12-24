
import pygame
import sys

from ui.menu import MainMenu
from ui.board_view import BoardView
from ui.input_handler import InputHandler
from ui.hud import HUD
from ui.controller import GameController
from ai.easy_player import easy_move
from ai.medium_player import medium_move
from ai.hard_player import hard_move


WIDTH = 1100
HEIGHT = 750
FPS = 60



def create_game_state():

    # TODO:
    # Import GameState from Member 1's implementation.
    # Check whether its constructor requires a Board object
    # or creates the Board internally.

    from game.game_state import GameState

    return GameState()


def main():

    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))

    pygame.display.set_caption("Quoridor - CSE472s")

    clock = pygame.time.Clock()

    menu = MainMenu(screen)

    config = menu.run()

    if config is None:
        pygame.quit()
        sys.exit()

    state = create_game_state()

    board_view = BoardView(screen)

    input_handler = InputHandler(board_view)

    hud = HUD(screen)

    controller = GameController(
        state,
        config,
        ai_players={
            "Easy": easy_move,
            "Medium": medium_move,
            "Hard": hard_move,
        }
    )

    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            # HUD events
            action = hud.handle_event(event)

            if action == "quit":
                running = False

            elif action == "reset":

                controller.reset(create_game_state())
                input_handler.reset()

            # Mouse and keyboard events
            move = input_handler.handle_event(event)

            if move is not None:
                controller.make_move(move)

        # AI turn
        if controller.is_ai_turn():
            controller.play_ai_turn()

        # Draw everything
        state = controller.get_state()

        board_view.draw(
            state,
            controller.get_valid_moves(),
            input_handler.get_preview()
        )

        hud.draw(
            state,
            controller.message
        )

        pygame.display.flip()

        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()

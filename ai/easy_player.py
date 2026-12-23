from core.interfaces import Move
from game.game_state import GameState
from ai.baselines import random_move


def easy_move(state: GameState) -> Move | None:
    """Choose a move for the Easy AI difficulty."""

    return random_move(state)
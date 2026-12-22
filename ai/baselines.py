import random

from core.interfaces import Move
from game.game_state import GameState


def random_move(state: GameState) -> Move | None:
    """Choose a random legal move."""

    moves = state.legal_moves()

    if not moves:
        return None

    return random.choice(moves)

def greedy_move(state: GameState) -> Move | None:
    """Choose a pawn move that minimizes the distance to the goal."""

    player = state.current_player()

    moves = [
        move for move in state.legal_moves()
        if move[0] == "move"
    ]

    if not moves:
        return None

    best_move = None
    best_distance = float("inf")

    for move in moves:
        new_state = state.apply(move)

        distance = new_state.shortest_path_len(player)

        if distance < best_distance:
            best_distance = distance
            best_move = move

    return best_move
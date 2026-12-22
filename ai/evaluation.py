from game.game_state import GameState
from game.rules import get_legal_pawn_moves

from ai.eval_config import (
    PATH_WEIGHT,
    WALL_WEIGHT,
    MOBILITY_WEIGHT,
    JUMP_WEIGHT,
    WIN_SCORE,
)


def jump_advantage(state: GameState, player: int) -> int:
    """Calculate the improvement in shortest path after a legal jump."""

    row, col = state.board.get_pawn_position(player)

    current_distance = state.shortest_path_len(player)
    best_distance = current_distance

    moves = get_legal_pawn_moves(state.board, player)

    for new_row, new_col in moves:
        distance = abs(new_row - row) + abs(new_col - col)

        if distance == 2:
            new_board = state.board.copy()
            new_board.move_pawn(player, (new_row, new_col))

            new_state = GameState(board=new_board)
            new_distance = new_state.shortest_path_len(player)

            best_distance = min(best_distance, new_distance)

    return current_distance - best_distance


def evaluate(state: GameState, player: int) -> float:
    """Evaluate a game state from the given player's perspective."""

    if player not in (1, 2):
        raise ValueError("Invalid player number.")

    opponent = 2 if player == 1 else 1

    # Terminal states
    winner = state.winner()

    if winner == player:
        return WIN_SCORE

    if winner == opponent:
        return -WIN_SCORE

    # 1. Shortest path difference
    path_score = (
        state.shortest_path_len(opponent)
        - state.shortest_path_len(player)
    )

    # 2. Remaining walls difference
    wall_score = (
        state.walls_left(player)
        - state.walls_left(opponent)
    )

    # 3. Mobility difference
    mobility_score = (
        len(get_legal_pawn_moves(state.board, player))
        - len(get_legal_pawn_moves(state.board, opponent))
    )

    # 4. Distance improvement after a jump
    jump_score = (
        jump_advantage(state, player)
        - jump_advantage(state, opponent)
    )

    # Weighted evaluation
    score = (
        PATH_WEIGHT * path_score
        + WALL_WEIGHT * wall_score
        + MOBILITY_WEIGHT * mobility_score
        + JUMP_WEIGHT * jump_score
    )

    return score
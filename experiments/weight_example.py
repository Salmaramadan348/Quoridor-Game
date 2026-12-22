from unittest.mock import patch

from game.game_state import GameState
from ai import evaluation


def choose_best_move(state: GameState, wall_weight: float):
    """Choose the best move using the given wall weight."""

    player = state.current_player()

    best_move = None
    best_score = float("-inf")

    with patch.object(evaluation, "WALL_WEIGHT", wall_weight):

        for move in state.legal_moves():

            new_state = state.apply(move)
            score = evaluation.evaluate(new_state, player)

            if score > best_score:
                best_score = score
                best_move = move

    return best_move, best_score


def main():

    # Create an example using legal game actions
    state = GameState()

    state = state.apply(("move", (8, 3)))
    state = state.apply(("wall", (0, 2, "H")))

    state = state.apply(("move", (8, 2)))
    state = state.apply(("move", (0, 5)))

    state = state.apply(("move", (8, 1)))
    state = state.apply(("move", (0, 4)))

    # Experiment 1: Low wall weight
    move1, score1 = choose_best_move(state, 2.0)

    # Experiment 2: High wall weight
    move2, score2 = choose_best_move(state, 20.0)

    print("Weight Changing Experiment")
    print("-" * 40)

    print("\nExperiment 1:")
    print("Wall Weight: 2.0")
    print("Best Move:", move1)
    print("Evaluation Score:", score1)

    print("\nExperiment 2:")
    print("Wall Weight: 20.0")
    print("Best Move:", move2)
    print("Evaluation Score:", score2)

    print("\nDecision Changed:", move1 != move2)


if __name__ == "__main__":
    main()
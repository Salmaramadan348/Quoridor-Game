import unittest

from game.board import Board
from game.game_state import GameState
from game.rules import get_legal_pawn_moves

from ai.evaluation import evaluate, jump_advantage
from ai.eval_config import WIN_SCORE, PATH_WEIGHT, WALL_WEIGHT, MOBILITY_WEIGHT
from ai.baselines import random_move, greedy_move
from ai.easy_player import easy_move


class TestEvaluation(unittest.TestCase):

    def test_initial_state(self):
        state = GameState()

        self.assertEqual(evaluate(state, 1), 0)
        self.assertEqual(evaluate(state, 2), 0)

    def test_shortest_path_advantage(self):
        board = Board(pawns={1: (3, 4), 2: (0, 4)})
        state = GameState(board=board)

        self.assertGreater(evaluate(state, 1), 0)
        self.assertLess(evaluate(state, 2), 0)

    def test_wall_advantage(self):
        state = GameState(
            remaining_walls={1: 10, 2: 5}
        )

        self.assertEqual(evaluate(state, 1), 5 * WALL_WEIGHT)

    def test_winning_state(self):
        board = Board(pawns={1: (0, 4), 2: (2, 4)})
        state = GameState(board=board, game_winner=1)

        self.assertEqual(evaluate(state, 1), WIN_SCORE)
        self.assertEqual(evaluate(state, 2), -WIN_SCORE)

    def test_straight_jump_advantage(self):
        board = Board(pawns={1: (5, 4), 2: (4, 4)})
        state = GameState(board=board)

        self.assertEqual(jump_advantage(state, 1), 2)

    def test_evaluation_symmetry(self):
        board = Board(pawns={1: (3, 4), 2: (0, 4)})
        state = GameState(board=board)

        self.assertEqual(
            evaluate(state, 1),
            -evaluate(state, 2)
        )

    def test_mobility_advantage(self):
        board = Board(pawns={1: (4, 4), 2: (0, 4)})
        state = GameState(board=board)

        player_moves = get_legal_pawn_moves(state.board, 1)
        opponent_moves = get_legal_pawn_moves(state.board, 2)

        self.assertEqual(len(player_moves), 4)
        self.assertEqual(len(opponent_moves), 3)

        path_difference = (
            state.shortest_path_len(2)
            - state.shortest_path_len(1)
        )

        expected_score = (
            PATH_WEIGHT * path_difference
            + MOBILITY_WEIGHT
        )

        self.assertEqual(evaluate(state, 1), expected_score)

    def test_diagonal_jump_advantage(self):
        board = Board(
            pawns={1: (5, 4), 2: (4, 4)},
            walls={(3, 4, "H")}
        )

        state = GameState(board=board)

        self.assertGreater(jump_advantage(state, 1), 0)

    def test_no_jump_advantage(self):
        state = GameState()

        self.assertEqual(jump_advantage(state, 1), 0)
        self.assertEqual(jump_advantage(state, 2), 0)

    def test_backward_jump_advantage(self):
        board = Board(pawns={1: (4, 4), 2: (5, 4)})
        state = GameState(board=board)

        self.assertEqual(jump_advantage(state, 1), 0)

    def test_jump_does_not_modify_state(self):
        board = Board(pawns={1: (5, 4), 2: (4, 4)})
        state = GameState(board=board)

        original_position = state.board.get_pawn_position(1)

        jump_advantage(state, 1)

        self.assertEqual(
            state.board.get_pawn_position(1),
            original_position
        )


class TestBaselines(unittest.TestCase):

    def test_random_legal_move(self):
        state = GameState()
        move = random_move(state)

        self.assertIn(move, state.legal_moves())

    def test_greedy_best_move(self):
        state = GameState()
        move = greedy_move(state)

        self.assertEqual(move, ("move", (7, 4)))

    def test_easy_legal_move(self):
        state = GameState()
        move = easy_move(state)

        self.assertIn(move, state.legal_moves())

    def test_terminal_state(self):
        board = Board(pawns={1: (0, 4), 2: (2, 4)})
        state = GameState(board=board, game_winner=1)

        self.assertIsNone(random_move(state))
        self.assertIsNone(greedy_move(state))
        self.assertIsNone(easy_move(state))


if __name__ == "__main__":
    unittest.main()
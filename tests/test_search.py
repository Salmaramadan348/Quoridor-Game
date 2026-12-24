"""Unit tests for Member 3 search algorithms, players, and transposition table."""

import time
import unittest

from game.board import Board
from game.game_state import GameState

from ai.alphabeta import SearchStats, alphabeta, find_best_move as ab_find_best_move
from ai.hard_player import HardPlayer, hard_move
from ai.iterative_deepening import iterative_deepening_search
from ai.medium_player import MediumPlayer, medium_move
from ai.minimax import find_best_move as minimax_find_best_move
from ai.move_ordering import apply_move_fast, order_moves
from ai.transposition_table import (
    TranspositionTable,
    compare_with_plain_alphabeta,
    state_key,
)


def _midgame_state() -> GameState:
    """Construct a mid-game position with pawns close and walls placed."""
    board = Board(
        pawns={1: (4, 4), 2: (3, 4)},
        walls={(2, 3, "H"), (5, 4, "H"), (3, 5, "V")},
    )
    return GameState(board=board, player=1, remaining_walls={1: 7, 2: 8})


def _near_win_state() -> GameState:
    """Construct a position where Player 1 is one step away from winning."""
    board = Board(pawns={1: (1, 4), 2: (6, 4)})
    return GameState(board=board, player=1, remaining_walls={1: 5, 2: 5})


def _no_walls_state() -> GameState:
    """Construct a position where neither player has walls remaining."""
    board = Board(
        pawns={1: (5, 4), 2: (3, 4)},
        walls={(4, 3, "H"), (2, 4, "H")},
    )
    return GameState(board=board, player=1, remaining_walls={1: 0, 2: 0})


class TestMoveOrdering(unittest.TestCase):
    def test_ordered_moves_are_all_legal(self):
        for state in (GameState(), _midgame_state(), _no_walls_state()):
            legal = set(state.legal_moves())
            ordered = order_moves(state, max_wall_candidates=10)
            self.assertGreater(len(ordered), 0)
            for move in ordered:
                self.assertIn(move, legal)

    def test_winning_move_ordered_first(self):
        state = _near_win_state()
        ordered = order_moves(state, max_wall_candidates=10)
        self.assertEqual(ordered[0], ("move", (0, 4)))

    def test_preferred_move_placed_first(self):
        state = GameState()
        preferred = ("move", (8, 3))
        ordered = order_moves(state, preferred_move=preferred, max_wall_candidates=6)
        self.assertEqual(ordered[0], preferred)

    def test_no_walls_left_returns_only_pawn_moves(self):
        state = _no_walls_state()
        ordered = order_moves(state, max_wall_candidates=10)
        self.assertTrue(all(move[0] == "move" for move in ordered))

    def test_apply_move_fast_matches_state_apply(self):
        state = _midgame_state()
        for move in order_moves(state, max_wall_candidates=4)[:6]:
            s_fast = apply_move_fast(state, move)
            s_ref = state.apply(move)
            self.assertEqual(s_fast.current_player(), s_ref.current_player())
            self.assertEqual(s_fast.winner(), s_ref.winner())
            self.assertEqual(s_fast.walls_left(1), s_ref.walls_left(1))
            self.assertEqual(s_fast.walls_left(2), s_ref.walls_left(2))
            self.assertEqual(s_fast.board.pawns, s_ref.board.pawns)
            self.assertEqual(s_fast.board.walls, s_ref.board.walls)


class TestMinimaxAndAlphaBeta(unittest.TestCase):
    def test_minimax_equals_alphabeta_result_depth_2(self):
        for state in (GameState(), _midgame_state(), _no_walls_state()):
            mm_move, mm_score, mm_nodes = minimax_find_best_move(
                state, depth=2, max_wall_candidates=5
            )
            ab_move, ab_score, ab_nodes = ab_find_best_move(
                state, depth=2, max_wall_candidates=5
            )
            self.assertIn(mm_move, state.legal_moves())
            self.assertIn(ab_move, state.legal_moves())
            self.assertEqual(mm_score, ab_score)
            self.assertEqual(mm_move, ab_move)
            self.assertLessEqual(ab_nodes, mm_nodes)

    def test_minimax_equals_alphabeta_result_depth_3(self):
        state = _midgame_state()
        mm_move, mm_score, mm_nodes = minimax_find_best_move(
            state, depth=3, max_wall_candidates=4
        )
        ab_move, ab_score, ab_nodes = ab_find_best_move(
            state, depth=3, max_wall_candidates=4
        )
        self.assertIn(mm_move, state.legal_moves())
        self.assertIn(ab_move, state.legal_moves())
        self.assertEqual(mm_score, ab_score)
        self.assertEqual(mm_move, ab_move)
        # Alpha-beta should strictly prune nodes at depth 3.
        self.assertLess(ab_nodes, mm_nodes)

    def test_alphabeta_node_counter_tracks_pruning(self):
        state = _midgame_state()
        stats = SearchStats()
        score, move = alphabeta(
            state,
            depth=3,
            max_wall_candidates=5,
            stats=stats,
        )
        self.assertIn(move, state.legal_moves())
        self.assertIsInstance(score, float)
        self.assertGreater(stats.nodes_visited, 0)
        self.assertGreater(stats.pruned_branches, 0)

    def test_takes_immediate_winning_move(self):
        state = _near_win_state()
        mm_move, _, _ = minimax_find_best_move(state, depth=2, max_wall_candidates=4)
        ab_move, _, _ = ab_find_best_move(state, depth=2, max_wall_candidates=4)
        self.assertEqual(mm_move, ("move", (0, 4)))
        self.assertEqual(ab_move, ("move", (0, 4)))

    def test_terminal_state_returns_none(self):
        board = Board(pawns={1: (0, 4), 2: (2, 4)})
        terminal = GameState(board=board, game_winner=1)

        mm_move, _, mm_nodes = minimax_find_best_move(terminal, depth=3)
        ab_move, _, ab_nodes = ab_find_best_move(terminal, depth=3)
        self.assertIsNone(mm_move)
        self.assertIsNone(ab_move)
        self.assertEqual(mm_nodes, 0)
        self.assertEqual(ab_nodes, 0)


class TestIterativeDeepening(unittest.TestCase):
    def test_returns_legal_move_and_records_depth(self):
        state = _midgame_state()
        result = iterative_deepening_search(state, time_limit=0.5, max_wall_candidates=8)
        self.assertIn(result.best_move, state.legal_moves())
        self.assertGreaterEqual(result.depth_reached, 1)
        self.assertGreater(result.nodes_visited, 0)
        self.assertEqual(result.depth_reached, len(result.completed_depths))

    def test_respects_time_limit(self):
        state = GameState()
        time_limit = 0.4
        start = time.perf_counter()
        result = iterative_deepening_search(state, time_limit=time_limit)
        elapsed = time.perf_counter() - start

        self.assertIn(result.best_move, state.legal_moves())
        # Allow a tiny scheduling overhead beyond time_limit.
        self.assertLess(elapsed, time_limit + 0.15)

    def test_tiny_time_limit_still_returns_legal_move(self):
        state = GameState()
        result = iterative_deepening_search(state, time_limit=0.001)
        self.assertIn(result.best_move, state.legal_moves())

    def test_two_second_limit_reaches_meaningful_depth(self):
        state = _midgame_state()
        start = time.perf_counter()
        result = iterative_deepening_search(state, time_limit=2.0)
        elapsed = time.perf_counter() - start

        self.assertIn(result.best_move, state.legal_moves())
        self.assertLess(elapsed, 2.15)
        self.assertGreaterEqual(result.depth_reached, 3)

    def test_terminal_state_returns_none(self):
        board = Board(pawns={1: (0, 4), 2: (2, 4)})
        terminal = GameState(board=board, game_winner=1)
        result = iterative_deepening_search(terminal, time_limit=0.2)
        self.assertIsNone(result.best_move)
        self.assertEqual(result.depth_reached, 0)


class TestPlayerWrappers(unittest.TestCase):
    def test_medium_player_returns_legal_move(self):
        state = _no_walls_state()
        player = MediumPlayer(depth=3)
        move = player.choose_move(state)
        self.assertIn(move, state.legal_moves())
        self.assertGreater(player.last_nodes_visited, 0)

    def test_medium_move_function(self):
        state = _near_win_state()
        move = medium_move(state, depth=3)
        self.assertEqual(move, ("move", (0, 4)))

    def test_hard_player_returns_legal_move_within_limit(self):
        state = _midgame_state()
        player = HardPlayer(time_limit=0.4)
        start = time.perf_counter()
        move = player.choose_move(state)
        elapsed = time.perf_counter() - start

        self.assertIn(move, state.legal_moves())
        self.assertLess(elapsed, 0.55)
        self.assertGreaterEqual(player.last_depth_reached, 1)

    def test_hard_move_function(self):
        state = _near_win_state()
        move = hard_move(state, time_limit=0.4)
        self.assertEqual(move, ("move", (0, 4)))


class TestTranspositionTable(unittest.TestCase):
    def test_state_key_stability(self):
        s1 = _midgame_state()
        s2 = _midgame_state()
        self.assertEqual(state_key(s1, 1), state_key(s2, 1))
        self.assertNotEqual(state_key(s1, 1), state_key(s1, 2))

    def test_tt_matches_plain_alphabeta_score(self):
        state = _midgame_state()
        comparison = compare_with_plain_alphabeta(
            state, depth=3, max_wall_candidates=5
        )
        self.assertIn(comparison["plain_move"], state.legal_moves())
        self.assertIn(comparison["tt_move"], state.legal_moves())
        self.assertEqual(comparison["plain_score"], comparison["tt_score"])
        self.assertLessEqual(comparison["tt_nodes"], comparison["plain_nodes"])

    def test_tt_reduces_nodes_across_iterative_deepening(self):
        state = _no_walls_state()
        tt = TranspositionTable()
        for depth in (1, 2, 3, 4):
            ab_find_best_move(state, depth=depth, transposition_table=tt)
        self.assertGreater(tt.hits, 0)
        self.assertGreater(len(tt), 0)


if __name__ == "__main__":
    unittest.main()

"""Medium AI player wrapper using fixed-depth Minimax (depth >= 3)."""

import time
from typing import Callable

from core.interfaces import GameState, Move
from ai.evaluation import evaluate
from ai.minimax import find_best_move


DEFAULT_DEPTH = 3
MEDIUM_MAX_WALL_CANDIDATES = 6


class MediumPlayer:
    """Medium difficulty Quoridor AI backed by fixed-depth Minimax."""

    def __init__(
        self,
        depth: int = DEFAULT_DEPTH,
        eval_fn: Callable[[GameState, int], float] = evaluate,
        max_wall_candidates: int = MEDIUM_MAX_WALL_CANDIDATES,
    ) -> None:
        if depth < 1:
            raise ValueError("Search depth must be at least 1.")
        self.depth = depth
        self.eval_fn = eval_fn
        self.max_wall_candidates = max_wall_candidates
        self.last_nodes_visited: int = 0
        self.last_score: float = 0.0
        self.last_elapsed_time: float = 0.0

    def choose_move(
        self,
        state: GameState,
        time_limit: float | None = None,
    ) -> Move | None:
        """Choose a legal move using fixed-depth Minimax."""
        start = time.perf_counter()
        move, score, nodes = find_best_move(
            state,
            depth=self.depth,
            eval_fn=self.eval_fn,
            max_wall_candidates=self.max_wall_candidates,
        )
        self.last_elapsed_time = time.perf_counter() - start
        self.last_nodes_visited = nodes
        self.last_score = score
        return move

    def __call__(
        self,
        state: GameState,
        time_limit: float | None = None,
    ) -> Move | None:
        return self.choose_move(state, time_limit=time_limit)


_default_player = MediumPlayer()


def medium_move(
    state: GameState,
    depth: int = DEFAULT_DEPTH,
    time_limit: float | None = None,
) -> Move | None:
    """Choose a move for the Medium AI difficulty (depth >= 3)."""
    if depth == _default_player.depth:
        return _default_player.choose_move(state, time_limit=time_limit)
    player = MediumPlayer(depth=depth)
    return player.choose_move(state, time_limit=time_limit)


def choose_move(
    state: GameState,
    time_limit: float | None = None,
) -> Move | None:
    """Interface-compatible entry point for Medium AI."""
    return medium_move(state, time_limit=time_limit)

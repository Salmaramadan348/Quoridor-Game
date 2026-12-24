"""Hard AI player wrapper using Iterative Deepening + Alpha-Beta + TT."""

from typing import Callable

from core.interfaces import GameState, Move
from ai.evaluation import evaluate
from ai.iterative_deepening import (
    DEFAULT_MAX_DEPTH,
    DEFAULT_TIME_LIMIT,
    IterativeDeepeningResult,
    iterative_deepening_search,
)
from ai.move_ordering import DEFAULT_MAX_WALL_CANDIDATES


class HardPlayer:
    """Hard difficulty Quoridor AI backed by time-limited iterative deepening."""

    def __init__(
        self,
        time_limit: float = DEFAULT_TIME_LIMIT,
        max_depth: int = DEFAULT_MAX_DEPTH,
        eval_fn: Callable[[GameState, int], float] = evaluate,
        max_wall_candidates: int = DEFAULT_MAX_WALL_CANDIDATES,
        use_transposition_table: bool = True,
    ) -> None:
        if time_limit <= 0:
            raise ValueError("time_limit must be positive.")
        self.time_limit = time_limit
        self.max_depth = max_depth
        self.eval_fn = eval_fn
        self.max_wall_candidates = max_wall_candidates
        self.use_transposition_table = use_transposition_table

        self.last_result: IterativeDeepeningResult | None = None
        self.last_depth_reached: int = 0
        self.last_nodes_visited: int = 0
        self.last_score: float = 0.0
        self.last_elapsed_time: float = 0.0

    def choose_move(
        self,
        state: GameState,
        time_limit: float | None = None,
    ) -> Move | None:
        """Choose a legal move within time_limit seconds (default 2s)."""
        limit = self.time_limit if time_limit is None else time_limit
        result = iterative_deepening_search(
            state,
            time_limit=limit,
            max_depth=self.max_depth,
            eval_fn=self.eval_fn,
            max_wall_candidates=self.max_wall_candidates,
            use_transposition_table=self.use_transposition_table,
        )
        self.last_result = result
        self.last_depth_reached = result.depth_reached
        self.last_nodes_visited = result.nodes_visited
        self.last_score = result.score
        self.last_elapsed_time = result.elapsed_time
        return result.best_move

    def __call__(
        self,
        state: GameState,
        time_limit: float | None = None,
    ) -> Move | None:
        return self.choose_move(state, time_limit=time_limit)


_default_player = HardPlayer()


def hard_move(
    state: GameState,
    time_limit: float = DEFAULT_TIME_LIMIT,
) -> Move | None:
    """Choose a move for the Hard AI difficulty within time limit seconds."""
    return _default_player.choose_move(state, time_limit=time_limit)


def choose_move(
    state: GameState,
    time_limit: float | None = None,
) -> Move | None:
    """Interface compatible entry point for Hard AI."""
    limit = DEFAULT_TIME_LIMIT if time_limit is None else time_limit
    return hard_move(state, time_limit=limit)

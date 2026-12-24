"""Iterative Deepening search with a strict time limit (Hard AI)."""

from dataclasses import dataclass, field
import time
from typing import Callable

from core.interfaces import GameState, Move
from ai.alphabeta import SearchStats, SearchTimeout, alphabeta
from ai.eval_config import WIN_SCORE
from ai.evaluation import evaluate
from ai.move_ordering import DEFAULT_MAX_WALL_CANDIDATES, order_moves
from ai.transposition_table import TranspositionTable


DEFAULT_TIME_LIMIT = 2.0
DEFAULT_MAX_DEPTH = 12


@dataclass
class IterativeDeepeningResult:
    """Result and telemetry from an iterative deepening search."""

    best_move: Move | None
    score: float
    depth_reached: int
    nodes_visited: int
    pruned_branches: int
    elapsed_time: float
    completed_depths: list[int] = field(default_factory=list)
    tt_hits: int = 0


def iterative_deepening_search(
    state: GameState,
    time_limit: float = DEFAULT_TIME_LIMIT,
    max_depth: int = DEFAULT_MAX_DEPTH,
    eval_fn: Callable[[GameState, int], float] = evaluate,
    max_wall_candidates: int = DEFAULT_MAX_WALL_CANDIDATES,
    use_transposition_table: bool = True,
) -> IterativeDeepeningResult:
    """Run iterative deepening alpha-beta search within time_limit seconds.

    Always returns a legal move for any non-terminal state and records the
    deepest fully completed search depth in depth_reached.
    """
    start_time = time.perf_counter()

    if state.winner() is not None:
        return IterativeDeepeningResult(
            best_move=None,
            score=float(eval_fn(state, state.current_player())),
            depth_reached=0,
            nodes_visited=0,
            pruned_branches=0,
            elapsed_time=time.perf_counter() - start_time,
        )

    # Reserve a small safety margin so wall clock time stays within time limit.
    margin = min(0.03, time_limit * 0.1) if time_limit > 0 else 0.0
    deadline = start_time + max(0.0, time_limit - margin)

    # Immediately compute a fast legal fallback move before searching deeper.
    ordered_root_moves = order_moves(state, max_wall_candidates=max_wall_candidates)
    if not ordered_root_moves:
        return IterativeDeepeningResult(
            best_move=None,
            score=float(eval_fn(state, state.current_player())),
            depth_reached=0,
            nodes_visited=0,
            pruned_branches=0,
            elapsed_time=time.perf_counter() - start_time,
        )

    best_move: Move = ordered_root_moves[0]
    best_score = float("-inf")
    depth_reached = 0
    total_nodes = 0
    total_pruned = 0
    completed_depths: list[int] = []

    tt = TranspositionTable() if use_transposition_table else None
    root_player = state.current_player()

    for depth in range(1, max_depth + 1):
        if time.perf_counter() >= deadline:
            break

        iter_stats = SearchStats()
        try:
            score, move = alphabeta(
                state,
                depth=depth,
                alpha=float("-inf"),
                beta=float("inf"),
                maximizing_player=True,
                root_player=root_player,
                eval_fn=eval_fn,
                max_wall_candidates=max_wall_candidates,
                stats=iter_stats,
                deadline=deadline,
                preferred_move=best_move,
                transposition_table=tt,
            )
            total_nodes += iter_stats.nodes_visited
            total_pruned += iter_stats.pruned_branches

            if move is not None:
                best_move = move
                best_score = score
            depth_reached = depth
            completed_depths.append(depth)

            # Stop early if a forced win is already found
            if best_score >= WIN_SCORE:
                break
        except SearchTimeout:
            # Discard incomplete iteration result, keep last completed depth's move
            total_nodes += iter_stats.nodes_visited
            total_pruned += iter_stats.pruned_branches
            break

    return IterativeDeepeningResult(
        best_move=best_move,
        score=best_score,
        depth_reached=depth_reached,
        nodes_visited=total_nodes,
        pruned_branches=total_pruned,
        elapsed_time=time.perf_counter() - start_time,
        completed_depths=completed_depths,
        tt_hits=tt.hits if tt is not None else 0,
    )

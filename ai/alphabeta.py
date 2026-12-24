"""Minimax search with Alpha-Beta pruning and a node counter."""

from dataclasses import dataclass
import time
from typing import Callable, TYPE_CHECKING

from core.interfaces import GameState, Move
from ai.eval_config import WIN_SCORE
from ai.evaluation import evaluate
from ai.move_ordering import (
    DEFAULT_MAX_WALL_CANDIDATES,
    apply_move_fast,
    order_moves,
)

if TYPE_CHECKING:
    from ai.transposition_table import TranspositionTable


EvalFn = Callable[[GameState, int], float]
MoveGenFn = Callable[[GameState], list[Move]]


class SearchTimeout(Exception):
    """Raised when a time limited search exceeds its deadline."""


@dataclass
class SearchStats:
    """Counters collected during an alpha-beta search."""

    nodes_visited: int = 0
    pruned_branches: int = 0


def _terminal_or_leaf_score(
    state: GameState,
    depth: int,
    root_player: int,
    eval_fn: EvalFn,
) -> float:
    """Evaluate a terminal or depth-0 node from root_player's perspective."""
    winner = state.winner()
    if winner is not None:
        if winner == root_player:
            return WIN_SCORE + depth
        return -(WIN_SCORE + depth)
    return float(eval_fn(state, root_player))


def alphabeta(
    state: GameState,
    depth: int,
    alpha: float = float("-inf"),
    beta: float = float("inf"),
    maximizing_player: bool = True,
    root_player: int | None = None,
    eval_fn: EvalFn = evaluate,
    move_generator: MoveGenFn | None = None,
    max_wall_candidates: int = DEFAULT_MAX_WALL_CANDIDATES,
    stats: SearchStats | dict[str, int] | None = None,
    deadline: float | None = None,
    preferred_move: Move | None = None,
    transposition_table: "TranspositionTable | None" = None,
) -> tuple[float, Move | None]:
    """Run minimax search with alpha-beta pruning.
    Returns (best_score, best_move). Raises SearchTimeout if deadline
    (a time.perf_counter() timestamp) is reached.
    """
    if deadline is not None and time.perf_counter() >= deadline:
        raise SearchTimeout()

    if root_player is None:
        root_player = state.current_player()

    if isinstance(stats, SearchStats):
        stats.nodes_visited += 1
    elif isinstance(stats, dict):
        stats["nodes_visited"] = stats.get("nodes_visited", 0) + 1

    # Terminal states bypass the transposition table (O(1) check, depth-dependent score).
    if state.winner() is not None:
        return _terminal_or_leaf_score(state, depth, root_player, eval_fn), None

    alpha_orig = alpha
    beta_orig = beta
    tt_key = None
    tt_move: Move | None = None

    if transposition_table is not None:
        from ai.transposition_table import EXACT, LOWERBOUND, UPPERBOUND, state_key

        tt_key = state_key(state, root_player)
        hit, tt_score, tt_move = transposition_table.lookup(tt_key, depth, alpha, beta)
        if hit and tt_score is not None:
            return tt_score, tt_move

    if depth <= 0:
        leaf_score = _terminal_or_leaf_score(state, depth, root_player, eval_fn)
        if transposition_table is not None and tt_key is not None:
            from ai.transposition_table import EXACT

            transposition_table.store(tt_key, 0, leaf_score, EXACT, None)
        return leaf_score, None

    hint_move = preferred_move if preferred_move is not None else tt_move

    if move_generator is not None:
        moves = list(move_generator(state))
        if hint_move is not None and hint_move in moves:
            moves.remove(hint_move)
            moves.insert(0, hint_move)
    else:
        moves = order_moves(
            state,
            preferred_move=hint_move,
            max_wall_candidates=max_wall_candidates,
        )

    if not moves:
        return _terminal_or_leaf_score(state, depth, root_player, eval_fn), None

    best_move: Move | None = moves[0]

    if maximizing_player:
        best_score = float("-inf")
        for move in moves:
            child = apply_move_fast(state, move)
            score, _ = alphabeta(
                child,
                depth - 1,
                alpha,
                beta,
                False,
                root_player=root_player,
                eval_fn=eval_fn,
                move_generator=move_generator,
                max_wall_candidates=max_wall_candidates,
                stats=stats,
                deadline=deadline,
                preferred_move=None,
                transposition_table=transposition_table,
            )
            if score > best_score:
                best_score = score
                best_move = move
            if best_score > alpha:
                alpha = best_score
            if alpha >= beta:
                if isinstance(stats, SearchStats):
                    stats.pruned_branches += 1
                elif isinstance(stats, dict):
                    stats["pruned_branches"] = stats.get("pruned_branches", 0) + 1
                break
    else:
        best_score = float("inf")
        for move in moves:
            child = apply_move_fast(state, move)
            score, _ = alphabeta(
                child,
                depth - 1,
                alpha,
                beta,
                True,
                root_player=root_player,
                eval_fn=eval_fn,
                move_generator=move_generator,
                max_wall_candidates=max_wall_candidates,
                stats=stats,
                deadline=deadline,
                preferred_move=None,
                transposition_table=transposition_table,
            )
            if score < best_score:
                best_score = score
                best_move = move
            if best_score < beta:
                beta = best_score
            if alpha >= beta:
                if isinstance(stats, SearchStats):
                    stats.pruned_branches += 1
                elif isinstance(stats, dict):
                    stats["pruned_branches"] = stats.get("pruned_branches", 0) + 1
                break

    if transposition_table is not None and tt_key is not None:
        from ai.transposition_table import EXACT, LOWERBOUND, UPPERBOUND

        if best_score <= alpha_orig:
            flag = UPPERBOUND
        elif best_score >= beta_orig:
            flag = LOWERBOUND
        else:
            flag = EXACT
        transposition_table.store(tt_key, depth, best_score, flag, best_move)

    return best_score, best_move


def find_best_move(
    state: GameState,
    depth: int = 3,
    eval_fn: EvalFn = evaluate,
    move_generator: MoveGenFn | None = None,
    max_wall_candidates: int = DEFAULT_MAX_WALL_CANDIDATES,
    deadline: float | None = None,
    preferred_move: Move | None = None,
    transposition_table: "TranspositionTable | None" = None,
) -> tuple[Move | None, float, int]:
    """Find the best move using alpha-beta pruning.
    Returns (best_move, best_score, nodes_visited).
    """
    if state.winner() is not None:
        return None, _terminal_or_leaf_score(state, depth, state.current_player(), eval_fn), 0

    stats = SearchStats()
    score, move = alphabeta(
        state,
        depth=depth,
        alpha=float("-inf"),
        beta=float("inf"),
        maximizing_player=True,
        root_player=state.current_player(),
        eval_fn=eval_fn,
        move_generator=move_generator,
        max_wall_candidates=max_wall_candidates,
        stats=stats,
        deadline=deadline,
        preferred_move=preferred_move,
        transposition_table=transposition_table,
    )
    return move, score, stats.nodes_visited

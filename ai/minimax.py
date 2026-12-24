"""Fixed depth minimax search for medium AI"""

from typing import Callable

from core.interfaces import GameState, Move
from ai.eval_config import WIN_SCORE
from ai.evaluation import evaluate
from ai.move_ordering import (
    DEFAULT_MAX_WALL_CANDIDATES,
    apply_move_fast,
    order_moves,
)


EvalFn = Callable[[GameState, int], float]
MoveGenFn = Callable[[GameState], list[Move]]


def _terminal_or_leaf_score(
    state: GameState,
    depth: int,
    root_player: int,
    eval_fn: EvalFn,
) -> float:
    """Evaluate a terminal or depth 0 node from root_player's perspective"""
    winner = state.winner()
    if winner is not None:
        if winner == root_player:
            return WIN_SCORE + depth
        return -(WIN_SCORE + depth)
    return float(eval_fn(state, root_player))


def minimax(
    state: GameState,
    depth: int,
    maximizing_player: bool,
    root_player: int | None = None,
    eval_fn: EvalFn = evaluate,
    move_generator: MoveGenFn | None = None,
    max_wall_candidates: int = DEFAULT_MAX_WALL_CANDIDATES,
    stats: dict[str, int] | None = None,
) -> tuple[float, Move | None]:
    """Run fixed-depth minimax search and return (best_score, best_move).

    Parameters:
        state:
            Current game state.
        depth:
            Remaining search depth in plies.
        maximizing_player:
            True when the current node maximizes ``root_player``'s score.
        root_player:
            Player whose perspective is being evaluated. Defaults to
            ``state.current_player()``.
        eval_fn:
            Heuristic evaluation function ``(state, player) -> float``.
        move_generator:
            Optional custom move generator ``(state) -> list[Move]``.
        max_wall_candidates:
            Maximum wall candidates per node when using default move ordering.
        stats:
            Optional dictionary updated in place with ``"nodes_visited"``.
    """
    if root_player is None:
        root_player = state.current_player()

    if stats is not None:
        stats["nodes_visited"] = stats.get("nodes_visited", 0) + 1

    if depth <= 0 or state.winner() is not None:
        return _terminal_or_leaf_score(state, depth, root_player, eval_fn), None

    if move_generator is not None:
        moves = move_generator(state)
    else:
        moves = order_moves(state, max_wall_candidates=max_wall_candidates)

    if not moves:
        return _terminal_or_leaf_score(state, depth, root_player, eval_fn), None

    best_move: Move | None = moves[0]

    if maximizing_player:
        best_score = float("-inf")
        for move in moves:
            child = apply_move_fast(state, move)
            score, _ = minimax(
                child,
                depth - 1,
                False,
                root_player=root_player,
                eval_fn=eval_fn,
                move_generator=move_generator,
                max_wall_candidates=max_wall_candidates,
                stats=stats,
            )
            if score > best_score:
                best_score = score
                best_move = move
        return best_score, best_move

    best_score = float("inf")
    for move in moves:
        child = apply_move_fast(state, move)
        score, _ = minimax(
            child,
            depth - 1,
            True,
            root_player=root_player,
            eval_fn=eval_fn,
            move_generator=move_generator,
            max_wall_candidates=max_wall_candidates,
            stats=stats,
        )
        if score < best_score:
            best_score = score
            best_move = move
    return best_score, best_move


def find_best_move(
    state: GameState,
    depth: int = 3,
    eval_fn: EvalFn = evaluate,
    move_generator: MoveGenFn | None = None,
    max_wall_candidates: int = DEFAULT_MAX_WALL_CANDIDATES,
) -> tuple[Move | None, float, int]:
    """Find the best move at a fixed minimax depth. Returns (best_move, best_score, nodes_visited)"""
    if state.winner() is not None:
        return None, _terminal_or_leaf_score(state, depth, state.current_player(), eval_fn), 0

    stats = {"nodes_visited": 0}
    score, move = minimax(
        state,
        depth=depth,
        maximizing_player=True,
        root_player=state.current_player(),
        eval_fn=eval_fn,
        move_generator=move_generator,
        max_wall_candidates=max_wall_candidates,
        stats=stats,
    )
    return move, score, stats["nodes_visited"]

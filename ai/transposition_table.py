"""Transposition table for Alpha-Beta search in Quoridor (bonus).

Caches evaluated positions keyed by canonical board state so transpositions
(the same board reached via different move orders) and iterative deepening
re-searches avoid redundant subtree evaluation.
"""

from dataclasses import dataclass
import time
from typing import Any, Callable

from core.interfaces import GameState as GameStateInterface, Move
from game.game_state import GameState
from ai.evaluation import evaluate
from ai.move_ordering import DEFAULT_MAX_WALL_CANDIDATES


EXACT = "EXACT"
LOWERBOUND = "LOWERBOUND"
UPPERBOUND = "UPPERBOUND"


@dataclass(frozen=True)
class TTEntry:
    """Single cached search result inside the transposition table."""

    depth: int
    score: float
    flag: str
    best_move: Move | None


def state_key(state: GameStateInterface, root_player: int) -> tuple[Any, ...]:
    """Compute a canonical hashable key for a Quoridor game state."""
    if isinstance(state, GameState):
        return (
            root_player,
            state.current_player(),
            state.board.get_pawn_position(1),
            state.board.get_pawn_position(2),
            state.walls_left(1),
            state.walls_left(2),
            frozenset(state.board.walls),
        )

    # Generic fallback for mock GameState implementations.
    return (
        root_player,
        state.current_player(),
        state.walls_left(1),
        state.walls_left(2),
        state.shortest_path_len(1),
        state.shortest_path_len(2),
        state.winner(),
    )


class TranspositionTable:
    """Fixed capacity transposition table with hit/miss statistics."""

    def __init__(self, max_size: int = 100_000) -> None:
        self.max_size = max_size
        self._table: dict[tuple[Any, ...], TTEntry] = {}
        self.probes: int = 0
        self.hits: int = 0
        self.misses: int = 0
        self.stores: int = 0

    def __len__(self) -> int:
        return len(self._table)

    @property
    def hit_rate(self) -> float:
        """Fraction of table probes that resulted in a usable score cutoff."""
        if self.probes == 0:
            return 0.0
        return self.hits / self.probes

    def clear(self) -> None:
        """Remove all entries and reset statistics."""
        self._table.clear()
        self.probes = 0
        self.hits = 0
        self.misses = 0
        self.stores = 0

    def get_best_move(self, key: tuple[Any, ...]) -> Move | None:
        """Return the cached best move for ``key`` if present, else None."""
        entry = self._table.get(key)
        return entry.best_move if entry is not None else None

    def lookup(
        self,
        key: tuple[Any, ...],
        depth: int,
        alpha: float,
        beta: float,
    ) -> tuple[bool, float | None, Move | None]:
        """Probe the table for key at depth within window [alpha, beta].

        Returns (is_usable_hit, score, best_move). Even when is_usable_hit is False, best_move may be non-None and can be used for move ordering.
        """
        self.probes += 1
        entry = self._table.get(key)
        if entry is None:
            self.misses += 1
            return False, None, None

        if entry.depth >= depth:
            if entry.flag == EXACT:
                self.hits += 1
                return True, entry.score, entry.best_move
            if entry.flag == LOWERBOUND and entry.score >= beta:
                self.hits += 1
                return True, entry.score, entry.best_move
            if entry.flag == UPPERBOUND and entry.score <= alpha:
                self.hits += 1
                return True, entry.score, entry.best_move

        self.misses += 1
        return False, None, entry.best_move

    def store(
        self,
        key: tuple[Any, ...],
        depth: int,
        score: float,
        flag: str,
        best_move: Move | None,
    ) -> None:
        """Store or replace an entry using depth preferred replacement."""
        existing = self._table.get(key)
        if existing is not None and existing.depth > depth:
            return

        if existing is None and len(self._table) >= self.max_size:
            # Evict the oldest entry (Python dict preserves insertion order).
            oldest_key = next(iter(self._table))
            del self._table[oldest_key]

        self._table[key] = TTEntry(
            depth=depth,
            score=score,
            flag=flag,
            best_move=best_move,
        )
        self.stores += 1


def compare_with_plain_alphabeta(
    state: GameStateInterface,
    depth: int = 3,
    eval_fn: Callable[[GameStateInterface, int], float] = evaluate,
    max_wall_candidates: int = DEFAULT_MAX_WALL_CANDIDATES,
) -> dict[str, Any]:
    """Compare plain alpha-beta against alpha-beta with a transposition table.
    Returns a dictionary of nodes visited, elapsed times, scores, and TT stats.
    """
    from ai.alphabeta import find_best_move

    t0 = time.perf_counter()
    plain_move, plain_score, plain_nodes = find_best_move(
        state,
        depth=depth,
        eval_fn=eval_fn,
        max_wall_candidates=max_wall_candidates,
        transposition_table=None,
    )
    plain_time = time.perf_counter() - t0

    tt = TranspositionTable()
    t1 = time.perf_counter()
    tt_move, tt_score, tt_nodes = find_best_move(
        state,
        depth=depth,
        eval_fn=eval_fn,
        max_wall_candidates=max_wall_candidates,
        transposition_table=tt,
    )
    tt_time = time.perf_counter() - t1

    node_reduction = (
        (plain_nodes - tt_nodes) / plain_nodes if plain_nodes > 0 else 0.0
    )

    return {
        "depth": depth,
        "plain_move": plain_move,
        "plain_score": plain_score,
        "plain_nodes": plain_nodes,
        "plain_time": plain_time,
        "tt_move": tt_move,
        "tt_score": tt_score,
        "tt_nodes": tt_nodes,
        "tt_time": tt_time,
        "tt_hits": tt.hits,
        "tt_probes": tt.probes,
        "tt_hit_rate": tt.hit_rate,
        "node_reduction_ratio": node_reduction,
    }

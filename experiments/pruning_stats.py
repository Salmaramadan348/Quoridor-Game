"""Experiment: Compare nodes visited per move with and without Alpha-Beta pruning.

Evaluates fixed-depth Minimax vs. Alpha-Beta pruning across at least 20 diverse
Quoridor board positions (early, mid, and late game) and writes CSV results to
``results/pruning_stats.csv`` and ``results/pruning_summary.csv``.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import os
import random
import statistics
import time

from ai.alphabeta import SearchStats, alphabeta
from ai.baselines import greedy_move, random_move
from ai.minimax import minimax
from game.game_state import GameState

RESULTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "results",
)


def generate_test_positions(num_positions: int = 24, seed: int = 42) -> list[dict]:
    """Generate deterministic, diverse non-terminal Quoridor positions."""
    rng = random.Random(seed)
    positions: list[dict] = []

    # Target plies spanning early (2-8), mid (12-26), and late (30-46) game.
    phase_targets = [
        ("early", 2), ("early", 4), ("early", 6), ("early", 8),
        ("early", 5), ("early", 7), ("early", 9), ("early", 10),
        ("mid", 12), ("mid", 14), ("mid", 16), ("mid", 18),
        ("mid", 20), ("mid", 22), ("mid", 24), ("mid", 26),
        ("late", 28), ("late", 30), ("late", 32), ("late", 34),
        ("late", 36), ("late", 38), ("late", 40), ("late", 44),
    ]

    while len(phase_targets) < num_positions:
        phase_targets.append(("mid", rng.randint(10, 35)))

    for idx, (phase, target_plies) in enumerate(phase_targets[:num_positions], start=1):
        state = GameState()
        actual_plies = 0
        for _ in range(target_plies):
            if state.winner() is not None:
                break
            # Mix greedy pawn advances with occasional random/wall moves so
            # positions include realistic walls and pawn races.
            if rng.random() < 0.65:
                move = greedy_move(state)
            else:
                move = random_move(state)
            if move is None:
                break
            nxt = state.apply(move)
            if nxt.winner() is not None:
                break
            state = nxt
            actual_plies += 1

        positions.append(
            {
                "position_id": idx,
                "phase": phase,
                "plies": actual_plies,
                "state": state,
            }
        )

    return positions


def _evaluate_single_position(args: tuple[dict, int, int]) -> dict:
    """Run Minimax and Alpha-Beta on one position and return metrics."""
    pos, depth, max_wall_candidates = args
    state: GameState = pos["state"]
    root_player = state.current_player()

    mm_stats: dict[str, int] = {}
    t0 = time.perf_counter()
    mm_score, _ = minimax(
        state,
        depth=depth,
        maximizing_player=True,
        root_player=root_player,
        max_wall_candidates=max_wall_candidates,
        stats=mm_stats,
    )
    mm_time = time.perf_counter() - t0
    mm_nodes = mm_stats.get("nodes_visited", 0)

    ab_stats = SearchStats()
    t1 = time.perf_counter()
    ab_score, _ = alphabeta(
        state,
        depth=depth,
        maximizing_player=True,
        root_player=root_player,
        max_wall_candidates=max_wall_candidates,
        stats=ab_stats,
    )
    ab_time = time.perf_counter() - t1
    ab_nodes = ab_stats.nodes_visited

    reduction_pct = ((mm_nodes - ab_nodes) / mm_nodes * 100.0) if mm_nodes > 0 else 0.0
    speedup = (mm_time / ab_time) if ab_time > 0 else 0.0

    return {
        "position_id": pos["position_id"],
        "phase": pos["phase"],
        "plies": pos["plies"],
        "current_player": root_player,
        "depth": depth,
        "minimax_nodes": mm_nodes,
        "alphabeta_nodes": ab_nodes,
        "pruned_branches": ab_stats.pruned_branches,
        "node_reduction_pct": round(reduction_pct, 2),
        "minimax_time_s": round(mm_time, 4),
        "alphabeta_time_s": round(ab_time, 4),
        "speedup": round(speedup, 2),
        "scores_match": abs(mm_score - ab_score) < 1e-6,
    }


def run_pruning_experiment(
    num_positions: int = 24,
    depth: int = 3,
    max_wall_candidates: int = 6,
    workers: int | None = None,
) -> tuple[list[dict], dict]:
    """Run the Minimax vs. Alpha-Beta node-count experiment and save CSVs."""
    os.makedirs(RESULTS_DIR, exist_ok=True)
    positions = generate_test_positions(num_positions=num_positions)
    tasks = [(pos, depth, max_wall_candidates) for pos in positions]

    rows: list[dict] = []
    max_workers = workers or min(os.cpu_count() or 4, 8)
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(_evaluate_single_position, task) for task in tasks]
        for fut in as_completed(futures):
            rows.append(fut.result())

    rows.sort(key=lambda r: r["position_id"])

    detail_path = os.path.join(RESULTS_DIR, "pruning_stats.csv")
    fieldnames = [
        "position_id",
        "phase",
        "plies",
        "current_player",
        "depth",
        "minimax_nodes",
        "alphabeta_nodes",
        "pruned_branches",
        "node_reduction_pct",
        "minimax_time_s",
        "alphabeta_time_s",
        "speedup",
        "scores_match",
    ]
    with open(detail_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    avg_mm_nodes = statistics.mean(r["minimax_nodes"] for r in rows)
    avg_ab_nodes = statistics.mean(r["alphabeta_nodes"] for r in rows)
    avg_reduction = (avg_mm_nodes - avg_ab_nodes) / avg_mm_nodes * 100.0 if avg_mm_nodes else 0.0
    avg_mm_time = statistics.mean(r["minimax_time_s"] for r in rows)
    avg_ab_time = statistics.mean(r["alphabeta_time_s"] for r in rows)

    summary = {
        "positions_tested": len(rows),
        "depth": depth,
        "avg_minimax_nodes": round(avg_mm_nodes, 2),
        "avg_alphabeta_nodes": round(avg_ab_nodes, 2),
        "avg_node_reduction_pct": round(avg_reduction, 2),
        "avg_minimax_time_s": round(avg_mm_time, 4),
        "avg_alphabeta_time_s": round(avg_ab_time, 4),
        "avg_speedup": round(avg_mm_time / avg_ab_time, 2) if avg_ab_time else 0.0,
        "all_scores_match": all(r["scores_match"] for r in rows),
    }

    summary_path = os.path.join(RESULTS_DIR, "pruning_summary.csv")
    with open(summary_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary.keys()))
        writer.writeheader()
        writer.writerow(summary)

    return rows, summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Minimax vs Alpha-Beta pruning stats.")
    parser.add_argument("--positions", type=int, default=24, help="Number of positions (>=20).")
    parser.add_argument("--depth", type=int, default=3, help="Fixed search depth.")
    parser.add_argument("--workers", type=int, default=None, help="Parallel worker processes.")
    args = parser.parse_args()

    _, summary = run_pruning_experiment(
        num_positions=max(20, args.positions),
        depth=args.depth,
        workers=args.workers,
    )
    print("Pruning Experiment Summary:")
    for k, v in summary.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()

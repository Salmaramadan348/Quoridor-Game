"""Experiment: Measure search depth reached by Hard AI within a 2-second limit.

Evaluates the Hard AI (Iterative Deepening + Alpha-Beta + Transposition Table)
across diverse board positions and writes CSV results to
``results/depth_stats.csv`` and ``results/depth_summary.csv``.
"""

from __future__ import annotations

import argparse
import csv
import os
import statistics

from ai.hard_player import HardPlayer
from experiments.pruning_stats import RESULTS_DIR, generate_test_positions


def run_depth_experiment(
    num_positions: int = 24,
    time_limit: float = 2.0,
) -> tuple[list[dict], dict]:
    """Run Hard AI on diverse positions and record completed search depths."""
    os.makedirs(RESULTS_DIR, exist_ok=True)
    positions = generate_test_positions(num_positions=num_positions, seed=101)

    rows: list[dict] = []
    for pos in positions:
        state = pos["state"]
        player = HardPlayer(time_limit=time_limit)
        move = player.choose_move(state, time_limit=time_limit)

        rows.append(
            {
                "position_id": pos["position_id"],
                "phase": pos["phase"],
                "plies": pos["plies"],
                "current_player": state.current_player(),
                "walls_remaining_total": state.walls_left(1) + state.walls_left(2),
                "depth_reached": player.last_depth_reached,
                "nodes_visited": player.last_nodes_visited,
                "elapsed_time_s": round(player.last_elapsed_time, 4),
                "best_move": str(move),
            }
        )

    detail_path = os.path.join(RESULTS_DIR, "depth_stats.csv")
    fieldnames = [
        "position_id",
        "phase",
        "plies",
        "current_player",
        "walls_remaining_total",
        "depth_reached",
        "nodes_visited",
        "elapsed_time_s",
        "best_move",
    ]
    with open(detail_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    depths = [r["depth_reached"] for r in rows]
    nodes = [r["nodes_visited"] for r in rows]
    times = [r["elapsed_time_s"] for r in rows]

    summary = {
        "positions_tested": len(rows),
        "time_limit_s": time_limit,
        "avg_depth": round(statistics.mean(depths), 2),
        "median_depth": round(statistics.median(depths), 2),
        "min_depth": min(depths),
        "max_depth": max(depths),
        "avg_nodes_visited": round(statistics.mean(nodes), 2),
        "avg_elapsed_time_s": round(statistics.mean(times), 4),
        "max_elapsed_time_s": round(max(times), 4),
    }

    summary_path = os.path.join(RESULTS_DIR, "depth_summary.csv")
    with open(summary_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary.keys()))
        writer.writeheader()
        writer.writerow(summary)

    return rows, summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Hard AI search depth statistics.")
    parser.add_argument("--positions", type=int, default=24, help="Number of positions.")
    parser.add_argument("--time-limit", type=float, default=2.0, help="Hard AI time limit (s).")
    args = parser.parse_args()

    _, summary = run_depth_experiment(
        num_positions=args.positions,
        time_limit=args.time_limit,
    )
    print("Depth Experiment Summary:")
    for k, v in summary.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()

"""Experiment: Automated AI Tournament across all required matchups.

Runs at least 50 games per matchup with alternating starting sides:
  - Easy vs Medium
  - Easy vs Hard
  - Medium vs Hard
  - Hard vs Random
  - Hard vs Greedy

Saves per-game logs to ``results/tournament_games.csv`` and aggregated
matchup statistics to ``results/tournament_summary.csv``.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import os
import random
import statistics
import time

from ai.baselines import greedy_move, random_move
from ai.easy_player import easy_move
from ai.hard_player import HardPlayer
from ai.medium_player import medium_move
from game.game_state import GameState

RESULTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "results",
)

MATCHUPS: list[tuple[str, str]] = [
    ("Easy", "Medium"),
    ("Easy", "Hard"),
    ("Medium", "Hard"),
    ("Hard", "Random"),
    ("Hard", "Greedy"),
]


def _make_player(name: str, hard_time_limit: float):
    """Instantiate or return the move-selection callable for an AI name."""
    if name == "Easy":
        return easy_move
    if name == "Medium":
        return medium_move
    if name == "Hard":
        return HardPlayer(time_limit=hard_time_limit)
    if name == "Random":
        return random_move
    if name == "Greedy":
        return greedy_move
    raise ValueError(f"Unknown AI player: {name}")


def _play_single_game(args: tuple[str, int, str, str, float, int, int]) -> dict:
    """Play one complete Quoridor game and return the outcome record."""
    matchup_label, game_id, p1_name, p2_name, hard_time_limit, max_plies, seed = args
    random.seed(seed)

    p1_fn = _make_player(p1_name, hard_time_limit)
    p2_fn = _make_player(p2_name, hard_time_limit)

    state = GameState()
    plies = 0
    start = time.perf_counter()

    while state.winner() is None and plies < max_plies:
        current = state.current_player()
        move_fn = p1_fn if current == 1 else p2_fn
        move = move_fn(state)
        if move is None:
            break
        state = state.apply(move)
        plies += 1

    duration_s = time.perf_counter() - start
    winner_player = state.winner()
    if winner_player == 1:
        winner_ai = p1_name
    elif winner_player == 2:
        winner_ai = p2_name
    else:
        winner_ai = "Draw"

    return {
        "matchup": matchup_label,
        "game_id": game_id,
        "p1_ai": p1_name,
        "p2_ai": p2_name,
        "winner_ai": winner_ai,
        "winner_player": winner_player if winner_player is not None else 0,
        "plies": plies,
        "duration_s": round(duration_s, 3),
    }


def run_tournament(
    games_per_matchup: int = 50,
    hard_time_limit: float = 2.0,
    max_plies: int = 200,
    workers: int | None = None,
) -> tuple[list[dict], list[dict]]:
    """Run all 5 matchups and save per-game and summary CSV files."""
    os.makedirs(RESULTS_DIR, exist_ok=True)

    tasks: list[tuple[str, int, str, str, float, int, int]] = []
    for m_idx, (ai_a, ai_b) in enumerate(MATCHUPS):
        matchup_label = f"{ai_a} vs {ai_b}"
        for g_idx in range(1, games_per_matchup + 1):
            # Alternate sides evenly so each AI plays half as Player 1 and half as Player 2.
            if g_idx % 2 == 1:
                p1_name, p2_name = ai_a, ai_b
            else:
                p1_name, p2_name = ai_b, ai_a
            seed = 1000 * m_idx + g_idx
            tasks.append(
                (matchup_label, g_idx, p1_name, p2_name, hard_time_limit, max_plies, seed)
            )

    all_games: list[dict] = []
    max_workers = workers or min(os.cpu_count() or 4, 8)
    print(f"Running {len(tasks)} tournament games across {max_workers} workers...")
    completed = 0
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(_play_single_game, task) for task in tasks]
        for fut in as_completed(futures):
            all_games.append(fut.result())
            completed += 1
            if completed % 25 == 0 or completed == len(tasks):
                print(f"  Progress: {completed}/{len(tasks)} games completed")

    all_games.sort(key=lambda r: (r["matchup"], r["game_id"]))

    games_path = os.path.join(RESULTS_DIR, "tournament_games.csv")
    game_fields = [
        "matchup",
        "game_id",
        "p1_ai",
        "p2_ai",
        "winner_ai",
        "winner_player",
        "plies",
        "duration_s",
    ]
    with open(games_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=game_fields)
        writer.writeheader()
        writer.writerows(all_games)

    summary_rows: list[dict] = []
    for ai_a, ai_b in MATCHUPS:
        label = f"{ai_a} vs {ai_b}"
        subset = [g for g in all_games if g["matchup"] == label]
        total = len(subset)
        a_wins = sum(1 for g in subset if g["winner_ai"] == ai_a)
        b_wins = sum(1 for g in subset if g["winner_ai"] == ai_b)
        draws = sum(1 for g in subset if g["winner_ai"] == "Draw")
        summary_rows.append(
            {
                "matchup": label,
                "ai_a": ai_a,
                "ai_b": ai_b,
                "games": total,
                "ai_a_wins": a_wins,
                "ai_b_wins": b_wins,
                "draws": draws,
                "ai_a_win_rate_pct": round(a_wins / total * 100.0, 2) if total else 0.0,
                "ai_b_win_rate_pct": round(b_wins / total * 100.0, 2) if total else 0.0,
                "avg_plies": round(statistics.mean(g["plies"] for g in subset), 2) if subset else 0.0,
                "avg_duration_s": round(statistics.mean(g["duration_s"] for g in subset), 2) if subset else 0.0,
            }
        )

    summary_path = os.path.join(RESULTS_DIR, "tournament_summary.csv")
    with open(summary_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)

    return all_games, summary_rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Quoridor AI tournament.")
    parser.add_argument("--games", type=int, default=50, help="Games per matchup (>=50).")
    parser.add_argument("--time-limit", type=float, default=2.0, help="Hard AI time limit (s).")
    parser.add_argument("--max-plies", type=int, default=200, help="Max plies before draw.")
    parser.add_argument("--workers", type=int, default=None, help="Parallel worker processes.")
    args = parser.parse_args()

    _, summary = run_tournament(
        games_per_matchup=max(50, args.games),
        hard_time_limit=args.time_limit,
        max_plies=args.max_plies,
        workers=args.workers,
    )
    print("\nTournament Summary:")
    for row in summary:
        print(
            f"  {row['matchup']}: {row['ai_a']} {row['ai_a_wins']} ({row['ai_a_win_rate_pct']}%) | "
            f"{row['ai_b']} {row['ai_b_wins']} ({row['ai_b_win_rate_pct']}%) | "
            f"Draws {row['draws']} | Avg Plies {row['avg_plies']}"
        )


if __name__ == "__main__":
    main()

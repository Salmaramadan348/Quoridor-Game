"""Generate matplotlib charts and summary tables from experiment CSV results."""

from __future__ import annotations

import csv
import os
import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "results",
)


def _read_csv(filename: str) -> list[dict]:
    path = os.path.join(RESULTS_DIR, filename)
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def plot_tournament_winrates() -> str:
    """Plot win rates for all 5 tournament matchups."""
    rows = _read_csv("tournament_summary.csv")
    labels = [f"{r['ai_a']}\nvs\n{r['ai_b']}" for r in rows]
    a_rates = [float(r["ai_a_win_rate_pct"]) for r in rows]
    b_rates = [float(r["ai_b_win_rate_pct"]) for r in rows]
    draw_rates = [
        round(int(r["draws"]) / int(r["games"]) * 100.0, 2) if int(r["games"]) else 0.0
        for r in rows
    ]

    x = list(range(len(labels)))
    width = 0.28

    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=150)
    bars_a = ax.bar([i - width for i in x], a_rates, width, label="First-listed AI (AI A)", color="#4C72B0")
    bars_b = ax.bar(x, b_rates, width, label="Second-listed AI (AI B)", color="#DD8452")
    bars_d = ax.bar([i + width for i in x], draw_rates, width, label="Draws", color="#8C8C8C")

    ax.set_ylabel("Percentage of Games (%)")
    ax.set_title("Quoridor AI Tournament Win Rates (50 Games per Matchup, Alternating Sides)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 112)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend()

    for bars in (bars_a, bars_b, bars_d):
        for bar in bars:
            h = bar.get_height()
            if h > 0:
                ax.annotate(
                    f"{h:.0f}%",
                    xy=(bar.get_x() + bar.get_width() / 2, h),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=8.5,
                )

    plt.tight_layout()
    out_path = os.path.join(RESULTS_DIR, "tournament_winrates.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_pruning_comparison() -> str:
    """Plot average nodes visited with and without Alpha-Beta pruning."""
    rows = _read_csv("pruning_stats.csv")
    phases = ["early", "mid", "late"]
    mm_means = []
    ab_means = []
    for phase in phases:
        sub = [r for r in rows if r["phase"] == phase]
        mm_means.append(statistics.mean(int(r["minimax_nodes"]) for r in sub))
        ab_means.append(statistics.mean(int(r["alphabeta_nodes"]) for r in sub))

    mm_means.append(statistics.mean(int(r["minimax_nodes"]) for r in rows))
    ab_means.append(statistics.mean(int(r["alphabeta_nodes"]) for r in rows))
    labels = ["Early Game", "Mid Game", "Late Game", "Overall Average"]

    x = list(range(len(labels)))
    width = 0.35

    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    b1 = ax.bar([i - width / 2 for i in x], mm_means, width, label="Minimax (No Pruning)", color="#C44E52")
    b2 = ax.bar([i + width / 2 for i in x], ab_means, width, label="Alpha-Beta Pruning", color="#55A868")

    ax.set_ylabel("Average Nodes Visited per Move")
    ax.set_title("Minimax vs. Alpha-Beta Pruning: Average Nodes Visited (Depth 3, 24 Positions)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend()

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(
                f"{h:,.0f}",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8.5,
            )

    plt.tight_layout()
    out_path = os.path.join(RESULTS_DIR, "pruning_nodes_comparison.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_depth_distribution() -> str:
    """Plot search depths reached by Hard AI within 2 seconds."""
    rows = _read_csv("depth_stats.csv")
    depths = [int(r["depth_reached"]) for r in rows]
    unique_depths = sorted(set(depths))
    counts = [depths.count(d) for d in unique_depths]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.5), dpi=150)

    bars = ax1.bar([str(d) for d in unique_depths], counts, color="#4C72B0", width=0.55)
    ax1.set_xlabel("Completed Search Depth (Plies)")
    ax1.set_ylabel("Number of Positions")
    ax1.set_title("Hard AI Depth Distribution (2s Limit)")
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for bar in bars:
        h = bar.get_height()
        ax1.annotate(
            f"{int(h)}",
            xy=(bar.get_x() + bar.get_width() / 2, h),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    phases = ["early", "mid", "late"]
    phase_labels = ["Early Game", "Mid Game", "Late Game"]
    phase_avgs = [
        statistics.mean(int(r["depth_reached"]) for r in rows if r["phase"] == p)
        for p in phases
    ]
    bars2 = ax2.bar(phase_labels, phase_avgs, color="#55A868", width=0.5)
    ax2.set_ylabel("Average Depth Reached (Plies)")
    ax2.set_title("Average Depth by Game Phase")
    ax2.set_ylim(0, max(phase_avgs) + 1.2)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for bar in bars2:
        h = bar.get_height()
        ax2.annotate(
            f"{h:.2f}",
            xy=(bar.get_x() + bar.get_width() / 2, h),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    plt.tight_layout()
    out_path = os.path.join(RESULTS_DIR, "depth_distribution.png")
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def generate_all_plots() -> list[str]:
    """Generate all available charts from the CSV outputs in results/."""
    generated = []
    if os.path.exists(os.path.join(RESULTS_DIR, "tournament_summary.csv")):
        generated.append(plot_tournament_winrates())
    if os.path.exists(os.path.join(RESULTS_DIR, "pruning_stats.csv")):
        generated.append(plot_pruning_comparison())
    if os.path.exists(os.path.join(RESULTS_DIR, "depth_stats.csv")):
        generated.append(plot_depth_distribution())
    return generated


def main() -> None:
    paths = generate_all_plots()
    print("Generated plots:")
    for p in paths:
        print(f"  {p}")


if __name__ == "__main__":
    main()

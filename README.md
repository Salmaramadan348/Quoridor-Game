# Quoridor

A Python (Pygame) implementation of the board game **Quoridor**, with Human vs Human and Human vs Computer modes and three AI difficulty levels.

Course project for **CSE472s, Fall 2026**.

**Demo video:** _TODO: add link_

## Features

- Human vs Human and Human vs Computer
- Three AI levels: Easy, Medium and Hard
- Full movement rules, including straight and diagonal jumps
- Wall validation: no overlapping or crossing, and no player can be completely cut off from their goal
- Highlighted valid moves and wall placement preview
- Turn indicator, remaining walls, game messages and reset button

## Screenshots

_TODO: add images to `assets/screenshots/`, then link them here._

<!-- ![Main menu](assets/screenshots/menu.png) -->
<!-- ![Gameplay](assets/screenshots/game.png) -->

## Installation

Requires **Python 3.10** or newer.

```bash
git clone <repository-url>
cd quoridor
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python -m ui.main
```

## How to Play

Each player starts in the middle of one side of a 9×9 board and has 10 walls. The first pawn to reach the opposite side wins.

On your turn, do **one** of the following:

- **Move** your pawn one square up, down, left or right. If the opponent is adjacent, you can jump over them, or move diagonally when the straight jump is blocked by a wall or the board edge.
- **Place a wall** spanning two squares. Every player must still have at least one path to their goal.

## Controls

| Action | Control |
|---|---|
| Move pawn | Left-click a highlighted square |
| Preview a wall | Hover between squares |
| Place a wall | Left-click the previewed position |
| Change wall orientation | _TODO_ |
| Reset game | Reset button |

## AI Levels

| Level | Approach |
|---|---|
| Easy | Random or greedy shortest-path player |
| Medium | Fixed-depth minimax (depth 3 or more) |
| Hard | Alpha-beta pruning with iterative deepening, move ordering and a 2-second time limit |

The evaluation function considers the shortest-path difference, walls left, mobility and distance after a jump. Its weights are in `ai/eval_config.py`.

## Project Structure

```
quoridor/
├── core/          # Shared interfaces
├── game/          # Board, rules, path-finding (BFS), game state
├── ui/            # Pygame interface and controller
├── ai/            # Evaluation, search algorithms, players
├── experiments/   # Tournaments, statistics, plots
├── tests/         # Unit tests
├── results/       # CSV and PNG output
├── report/        # Final report
├── assets/        # Fonts, colors, images
└── README.md
```

## Tests

```bash
python -m pytest
```

## Experiments

```bash
python -m experiments.tournament      # 50+ games per matchup, alternating sides
python -m experiments.pruning_stats   # Nodes per move with and without alpha-beta
python -m experiments.depth_stats     # Average depth reached by the Hard AI
python -m experiments.plots           # Tables and charts
```

Output is saved in `results/`.

## Report

The full report is in [`report/report.pdf`](report/report.pdf).
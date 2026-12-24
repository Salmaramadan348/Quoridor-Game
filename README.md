# Quoridor – AI Board Game

A Python-based implementation of the classic **Quoridor** strategy board game using **Pygame**, featuring **Human vs Human** and **Human vs Computer** modes with three AI difficulty levels powered by classical Artificial Intelligence search algorithms.

**Course:** CSE472s – Artificial Intelligence (Ain Shams University)  
**Semester:** Fall 2026  
**Repository:** [https://github.com/Salmaramadan348/Quoridor-Game](https://github.com/Salmaramadan348/Quoridor-Game)  
**Live Demo Video:** [Watch Demo Video on Google Drive](https://drive.google.com/file/d/1u0zm3I68YQZ_2LfAeUCjsdMgX2TK8f50/view?usp=drive_link)

---

## Project Overview

Quoridor is a two-player strategy board game played on a 9×9 grid. Each player starts at the center of opposite edges (Player 1 at row 8, Player 2 at row 0) with 10 walls and attempts to reach any square on the opponent's starting row first.

On each turn, a player may either:
1. **Move their pawn** orthogonally (or jump straight/diagonally over an adjacent opponent pawn), or
2. **Place a 2-square wall** (horizontal or vertical) to hinder the opponent's progress, provided it does not overlap/cross an existing wall and **does not completely block either player's path** to their goal (verified via Breadth-First Search).

---

## Implemented Features

- **Game Modes:** Human vs Human and Human vs Computer.
- **AI Difficulty Levels:** Easy, Medium, and Hard.
- **Complete Quoridor Rules:** Orthogonal moves, straight jumps, diagonal jumps (when blocked behind or at board edges), wall overlap/crossing checks, and BFS path-existence validation.
- **Interactive Pygame GUI:** Main menu, valid pawn move highlights, live wall placement preview, turn indicator, remaining wall counters, status messages, and winner banner.
- **Game Utilities:** Undo / Redo move history (`game/history.py`) and JSON Save / Load (`game/save_load.py`).
- **Automated Experiments & Visualization:** Tournament runner, Alpha-Beta pruning node comparison, Hard AI search depth benchmark, evaluation weight sensitivity example, and Matplotlib plots.

---

## AI Design

| Difficulty | Implementation | Key Parameters |
|---|---|---|
| **Easy** | Random legal move selection (`ai/easy_player.py`) | Uniform random choice over `legal_moves()` |
| **Medium** | Fixed-depth Minimax (`ai/minimax.py`, `ai/medium_player.py`) | `depth = 3`, `max_wall_candidates = 6` |
| **Hard** | Iterative Deepening + Alpha-Beta Pruning + Transposition Table + Move Ordering (`ai/iterative_deepening.py`, `ai/alphabeta.py`, `ai/hard_player.py`) | `time_limit = 2.0s`, `max_depth = 12`, `max_wall_candidates = 8` |
| **Baselines** | Random AI & Greedy Shortest-Path AI (`ai/baselines.py`) | Used as benchmark opponents in experiments |

### Evaluation Function (`ai/evaluation.py`, `ai/eval_config.py`)

For non-terminal states, `evaluate(state, player)` computes a weighted linear combination from the target player's perspective:

$$\text{score} = 10.0 \cdot \Delta\text{path} + 2.0 \cdot \Delta\text{walls} + 1.0 \cdot \Delta\text{mobility} + 1.0 \cdot \Delta\text{jump}$$

- **Shortest-Path Difference (`PATH_WEIGHT = 10.0`):** `shortest_path_len(opponent) - shortest_path_len(player)`
- **Remaining Walls Difference (`WALL_WEIGHT = 2.0`):** `walls_left(player) - walls_left(opponent)`
- **Mobility Difference (`MOBILITY_WEIGHT = 1.0`):** difference in number of legal pawn moves
- **Jump Advantage (`JUMP_WEIGHT = 1.0`):** improvement in shortest path length from a legal jump
- **Terminal Score (`WIN_SCORE = 100000.0`):** `+100000` for win, `-100000` for loss

---

## Project Structure

```text
Quoridor-Game/
├── core/
│   └── interfaces.py          # Frozen shared interfaces (Move, GameState)
├── game/
│   ├── board.py               # 9x9 board, pawns, walls
│   ├── rules.py               # Pawn moves, jumps, wall validation
│   ├── pathfinding.py         # BFS shortest path & path existence
│   ├── game_state.py          # Copy-on-apply GameState implementation
│   ├── history.py             # Undo / Redo stack
│   └── save_load.py           # JSON save / load
├── ui/
│   ├── main.py                # Entry point & main game loop
│   ├── menu.py                # Mode & AI difficulty selection menu
│   ├── board_view.py          # Board, pawn, wall, and highlight rendering
│   ├── input_handler.py       # Mouse & keyboard input handling
│   ├── hud.py                 # Turn indicator, walls left, action buttons
│   └── controller.py          # Connects GUI with GameState & background AI
├── ai/
│   ├── eval_config.py         # Tunable evaluation weights
│   ├── evaluation.py          # Heuristic state evaluation
│   ├── baselines.py           # Random & Greedy baseline players
│   ├── easy_player.py         # Easy AI wrapper
│   ├── minimax.py             # Fixed-depth Minimax
│   ├── medium_player.py       # Medium AI wrapper
│   ├── alphabeta.py           # Alpha-Beta pruning + node/prune counters
│   ├── move_ordering.py       # Candidate wall filtering & move ordering
│   ├── transposition_table.py # Zobrist/state-key transposition table
│   ├── iterative_deepening.py # Time-limited iterative deepening (2s)
│   └── hard_player.py         # Hard AI wrapper
├── experiments/
│   ├── tournament.py          # 50-game alternating matchups (CSV output)
│   ├── pruning_stats.py       # Minimax vs Alpha-Beta node counts (CSV)
│   ├── depth_stats.py         # Hard AI depth within 2s (CSV)
│   ├── weight_example.py      # Evaluation weight sensitivity demo
│   └── plots.py               # Matplotlib charts from CSV results
├── tests/                     # Unit tests for rules, pathfinding, search, eval
├── results/                   # Generated CSVs and PNG charts
├── report/                    # Final project report (report/report.pdf)
├── README.md
├── requirements.txt
└── .gitignore
```

---

## Installation

Requires **Python 3.10+**.

```bash
git clone https://github.com/Salmaramadan348/Quoridor-Game.git
cd Quoridor-Game

python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

---

## Running the Game

```bash
python -m ui.main
```

### Controls

| Action | Control |
|---|---|
| Move pawn | Left-click a highlighted valid square |
| Toggle Move / Wall mode | `W` key (or `M` / `Esc` to return to Move mode, or side panel button) |
| Preview wall | Hover mouse over board in Wall mode |
| Place wall | Left-click a valid wall preview |
| Rotate wall orientation | `R` key, Right-click, Mouse wheel, or `H` / `V` keys |
| New Game | `N` key or **New** button |
| Undo / Redo | `Z` / `Y` keys or **Undo** / **Redo** buttons |
| Save / Load Game | `S` / `L` keys or **Save** / **Load** buttons |

---

## Running Experiments & Plots

All experiment scripts save their CSV and PNG outputs into `results/`:

```bash
# 1. Alpha-Beta pruning node count comparison (>= 20 positions)
python -m experiments.pruning_stats

# 2. Hard AI search depth benchmark (2-second limit)
python -m experiments.depth_stats

# 3. Automated AI tournament (50 games per matchup, alternating sides)
python -m experiments.tournament

# 4. Generate Matplotlib charts from results/*.csv
python -m experiments.plots

# 5. Evaluation weight change example
python -m experiments.weight_example
```

---

## Experimental Results

### 1. Tournament Win Rates
![Tournament Win Rates](results/tournament_winrates.png)

### 2. Minimax vs. Alpha-Beta Pruning (Nodes Visited)
![Pruning Comparison](results/pruning_nodes_comparison.png)

### 3. Hard AI Search Depth Within 2 Seconds
![Depth Distribution](results/depth_distribution.png)

---

## Screenshots & Demo Video

- **Live Demo Video (3–5 minutes):** [Watch Demo Video on Google Drive](https://drive.google.com/file/d/1u0zm3I68YQZ_2LfAeUCjsdMgX2TK8f50/view?usp=drive_link)

> **Screenshots (Add GUI screenshots before final submission):**
> - Main Menu: `[INSERT SCREENSHOT: assets/menu_screenshot.png]`
> - Gameplay (Human vs AI with wall preview / move highlights): `[INSERT SCREENSHOT: assets/gameplay_screenshot.png]`
> - Win Screen: `[INSERT SCREENSHOT: assets/win_screenshot.png]`

---

## Team Members

| Role | Responsibility | Name | Student ID |
|---|---|---|---|
| **Member 1** | Game Engine (Rules & Path-finding) | Doha Mohamed Shafiq Abdelslam Habib | 2200911 |
| **Member 2** | GUI (Pygame) | salma ramadan mohamed mahmoud Ghonim | 2200381 |
| **Member 3** | Search Algorithms (Medium & Hard AI) | Nour Ali Abd ElRahman Mohamed ElHelw | 2200292 |
| **Member 4** | Evaluation Function & Easy AI | Aaesha Mahmod Bedair Ahmed Ameen | 2200510 |
| **Member 5** | Experiments, Documentation & Repository | Aya Mohamed Mohamed Kamel | 2200716 |

---

## Project Report

The complete 6–10 page project report is located at [`report/report.pdf`](report/report.pdf).

# Quoridor – AI Board Game

A Python-based implementation of the classic **Quoridor** board game using Pygame, featuring Human vs Human and Human vs Computer game modes.

The project aims to implement the standard Quoridor rules and develop a computer opponent using classical Artificial Intelligence search algorithms, including Minimax, Alpha-Beta Pruning, and Iterative Deepening.

**Course:** CSE472s – Artificial Intelligence  
**Semester:** Fall 2026  
**Project Status:** Under Development

## Project Overview

Quoridor is a two-player strategy board game played on a 9×9 grid. Each player controls a pawn and attempts to reach the opposite side of the board before the opponent.

Players can either move their pawns or place walls to block the opponent's path. However, walls must be placed carefully because they cannot completely prevent either player from reaching their goal.

This project focuses on building a playable version of the game and implementing AI opponents with different difficulty levels.

## Planned Features

The following features are planned for the project:

- Human vs Human mode.
- Human vs Computer mode.
- Three AI difficulty levels: Easy, Medium, and Hard.
- Standard Quoridor movement and jumping rules.
- Wall placement validation, including overlap and crossing prevention.
- Path validation using Breadth-First Search (BFS).
- Highlighting available pawn moves.
- Wall placement preview.
- Turn indicator and remaining wall counters.
- Game messages and winner announcement.
- Game reset functionality.

## AI Design

Three AI difficulty levels are planned:

| Difficulty | Planned Approach |
|---|---|
| Easy | Random legal moves or a greedy strategy based on the shortest path. |
| Medium | Minimax with a fixed search depth of at least 3. |
| Hard | Minimax with Alpha-Beta Pruning and Iterative Deepening, with a 2-second time limit per move. |

### Evaluation Function

A custom evaluation function is planned to estimate the quality of game states.

The proposed evaluation features include:

- Difference between the players' shortest path lengths.
- Number of remaining walls.
- Player mobility.
- Distance after a jump.

The weights of these features will be tuned and evaluated through experiments.

## Technologies

The project is planned to use:

- **Python:** Main programming language.
- **Pygame:** Graphical user interface.
- **BFS:** Path-finding and wall validation.
- **Minimax:** Game-tree search.
- **Alpha-Beta Pruning:** Search optimization.
- **Iterative Deepening:** Time-limited search.
- **Pytest:** Unit testing.
- **Matplotlib:** Experimental results and visualizations.
- **Git & GitHub:** Version control and collaboration.

## Planned Project Structure

```text
quoridor/
├── core/          # Shared interfaces
├── game/          # Board, rules, game state and path-finding
├── ui/            # Pygame interface and controller
├── ai/            # Evaluation and AI search algorithms
├── experiments/   # AI tournaments and performance analysis
├── tests/         # Unit tests
├── results/       # Experimental results and plots
├── report/        # Final project report
├── assets/        # Fonts, colors and images
├── README.md
├── requirements.txt
└── .gitignore
```

## Installation

The project will require Python 3.10 or newer.

After the repository and project files are available, the installation instructions will be:

```bash
git clone https://github.com/Salmaramadan348/Quoridor-Game.git
cd Quoridor-Game

python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

## Running the Game

The application entry point is planned to be:

```bash
python -m ui.main
```

## Controls

The following controls are planned for the game:

| Action | Control |
|---|---|
| Move pawn | Left-click an available square |
| Preview wall | Hover over a wall position |
| Place wall | Left-click a valid wall position |
| Change wall orientation | To be determined |
| Reset game | Reset button in the GUI |

*Controls may be updated during implementation.*

## Testing and Experiments

Testing and experimental evaluation are planned as part of the project.

The planned experiments include:

- AI tournament comparisons between Easy, Medium, and Hard.
- Comparisons against Random and Greedy baseline players.
- Measuring the effect of Alpha-Beta Pruning on the number of searched nodes.
- Measuring the average search depth reached by the Hard AI.
- Analyzing the effect of evaluation function weights on AI decisions.

Experimental results, tables, and charts will be added after implementation and testing.

## Screenshots and Demo

Screenshots of the game interface and gameplay will be added after the GUI implementation.

**Demo Video:** To be added after recording the completed game.

## Team

This project is developed by a team of 5 students as part of the CSE472s Artificial Intelligence course project at Ain Shams University.

Team member names and IDs will be added here.

## Project Report

The final project report will document the system architecture, game implementation, AI algorithms, evaluation function, experimental results, and implementation challenges.

The report will be added to the `report/` directory after completion.

---

**Course:** CSE472s – Artificial Intelligence  
**Semester:** Fall 2026
"""Move generation and move ordering heuristics for Quoridor search algorithms.
Orders pawn moves and relevant wall candidates so that promising moves are
explored first, maximizing alpha-beta pruning cutoffs while keeping the
branching factor tractable.
"""

from collections import deque
from typing import Iterable

from core.interfaces import GameState as GameStateInterface, Move
from game.board import Board, Position, Wall
from game.game_state import GameState
from game.pathfinding import get_neighbors, shortest_path_len
from game.rules import get_legal_pawn_moves


DEFAULT_MAX_WALL_CANDIDATES = 10


def apply_move_fast(state: GameStateInterface, move: Move) -> GameStateInterface:
    """Apply an already validated legal move without re-scanning all legal moves.
    Falls back to state.apply(move) for mock game state objects
    that do not expose the concrete game.game_state.GameState attributes.
    """
    if not isinstance(state, GameState):
        return state.apply(move)

    player = state.current_player()
    new_board = state.board.copy()
    new_walls = dict(state.remaining_walls)
    move_type, position = move

    if move_type == "move":
        new_board.move_pawn(player, position)
    elif move_type == "wall":
        new_board.add_wall(position)
        new_walls[player] -= 1
    else:
        raise ValueError(f"Unknown move type: {move_type}")

    row, _ = new_board.get_pawn_position(player)
    if player == 1 and row == 0:
        new_winner = 1
    elif player == 2 and row == Board.SIZE - 1:
        new_winner = 2
    else:
        new_winner = None

    next_player = 2 if player == 1 else 1
    return GameState(new_board, next_player, new_walls, new_winner)


def _wall_geometrically_valid(board: Board, wall: Wall) -> bool:
    """Check wall bounds, overlap, and crossing without running BFS."""
    if not Board.is_valid_wall_position(wall):
        return False

    row, col, orientation = wall
    for existing_row, existing_col, existing_orientation in board.walls:
        if orientation == existing_orientation:
            if orientation == "H":
                if row == existing_row and abs(col - existing_col) <= 1:
                    return False
            else:
                if col == existing_col and abs(row - existing_row) <= 1:
                    return False
        else:
            if row == existing_row and col == existing_col:
                return False

    return True


def _shortest_path_cells(board: Board, player: int) -> list[Position]:
    """Return one shortest path of cells from the player's pawn to their goal."""
    start = board.get_pawn_position(player)
    goal_row = 0 if player == 1 else Board.SIZE - 1

    queue = deque([start])
    parent: dict[Position, Position | None] = {start: None}

    goal_pos: Position | None = None
    while queue:
        current = queue.popleft()
        if current[0] == goal_row:
            goal_pos = current
            break
        for neighbor in get_neighbors(board, current):
            if neighbor not in parent:
                parent[neighbor] = current
                queue.append(neighbor)

    if goal_pos is None:
        return [start]

    path: list[Position] = []
    node: Position | None = goal_pos
    while node is not None:
        path.append(node)
        node = parent[node]
    path.reverse()
    return path


def _collect_candidate_walls(board: Board, player: int) -> set[Wall]:
    """Generate geometrically plausible wall candidates around tactical areas.
    Focuses on walls near the opponent's pawn, along the first few steps of the
    opponent's shortest path, near the current player's pawn, and extending existing walls.
    """
    opponent = 2 if player == 1 else 1
    opp_pos = board.get_pawn_position(opponent)
    my_pos = board.get_pawn_position(player)
    opp_path = _shortest_path_cells(board, opponent)

    focus_cells: set[Position] = {opp_pos, my_pos}
    # Focus on the next 3 steps of the opponent's shortest path.
    for cell in opp_path[:4]:
        focus_cells.add(cell)

    candidates: set[Wall] = set()
    max_idx = Board.SIZE - 2  # 7 on a 9x9 board

    for r, c in focus_cells:
        for dr in (-1, 0):
            wr = r + dr
            if not (0 <= wr <= max_idx):
                continue
            for dc in (-1, 0):
                wc = c + dc
                if not (0 <= wc <= max_idx):
                    continue
                candidates.add((wr, wc, "H"))
                candidates.add((wr, wc, "V"))

    # Add walls directly extending existing walls near the opponent.
    opp_r, opp_c = opp_pos
    for wr, wc, orient in board.walls:
        if abs(wr - opp_r) <= 3 and abs(wc - opp_c) <= 3:
            if orient == "H":
                for dc in (-2, 2):
                    nc = wc + dc
                    if 0 <= nc <= max_idx:
                        candidates.add((wr, nc, "H"))
            else:
                for dr in (-2, 2):
                    nr = wr + dr
                    if 0 <= nr <= max_idx:
                        candidates.add((nr, wc, "V"))

    return candidates


def _score_pawn_moves(
    board: Board,
    player: int,
    pawn_positions: Iterable[Position],
) -> list[tuple[float, Move]]:
    """Score legal pawn moves by goal proximity, shortest path progress, and jumps."""
    goal_row = 0 if player == 1 else Board.SIZE - 1
    cur_r, cur_c = board.get_pawn_position(player)
    cur_dist = shortest_path_len(board, player)
    scored: list[tuple[float, Move]] = []

    for pos in pawn_positions:
        move: Move = ("move", pos)
        if pos[0] == goal_row:
            # Immediate winning move always gets highest priority.
            scored.append((1_000_000.0, move))
            continue

        test_board = board.copy()
        test_board.move_pawn(player, pos)
        new_dist = shortest_path_len(test_board, player)
        progress = cur_dist - new_dist
        is_jump = 1.0 if (abs(pos[0] - cur_r) + abs(pos[1] - cur_c) == 2) else 0.0
        center_bonus = -0.05 * abs(pos[1] - (Board.SIZE // 2))
        score = 10.0 * progress + 1.5 * is_jump + center_bonus
        scored.append((score, move))

    scored.sort(key=lambda item: item[0], reverse=True)
    return scored


def _score_wall_candidates(
    board: Board,
    player: int,
    candidates: Iterable[Wall],
    max_wall_candidates: int,
) -> list[tuple[float, Move]]:
    """Validate candidate walls and score them by net shortest path impact"""
    if max_wall_candidates <= 0:
        return []

    opponent = 2 if player == 1 else 1
    base_my_dist = shortest_path_len(board, player)
    base_opp_dist = shortest_path_len(board, opponent)

    scored: list[tuple[float, Move]] = []
    for wall in sorted(candidates):
        if not _wall_geometrically_valid(board, wall):
            continue

        test_board = board.copy()
        test_board.walls.add(wall)

        # Both players must still have a valid path to their goal.
        new_my_dist = shortest_path_len(test_board, player)
        if new_my_dist == -1:
            continue
        new_opp_dist = shortest_path_len(test_board, opponent)
        if new_opp_dist == -1:
            continue

        opp_delay = new_opp_dist - base_opp_dist
        self_delay = new_my_dist - base_my_dist
        # Prefer walls that slow down the opponent without hurting ourselves.
        net_impact = 10.0 * opp_delay - 8.0 * self_delay
        scored.append((net_impact, ("wall", wall)))

    scored.sort(key=lambda item: item[0], reverse=True)
    return scored[:max_wall_candidates]


def order_moves(
    state: GameStateInterface,
    moves: list[Move] | None = None,
    preferred_move: Move | None = None,
    max_wall_candidates: int = DEFAULT_MAX_WALL_CANDIDATES,
) -> list[Move]:
    """Return legal moves ordered from most promising to least promising.

    Parameters:
        state:
            Current game state.
        moves:
            Optional explicit list of legal moves to order. When omitted, generates
            all legal pawn moves and up to ``max_wall_candidates`` tactical walls.
        preferred_move:
            Optional move (e.g., principal variation or transposition table move)
            placed first when legal.
        max_wall_candidates:
            Maximum number of wall moves to include when generating moves.
    """
    if state.winner() is not None:
        return []

    # Generic fallback for mock GameState implementations.
    if not isinstance(state, GameState):
        legal = list(moves) if moves is not None else list(state.legal_moves())
        pawn_moves = [m for m in legal if m[0] == "move"]
        wall_moves = [m for m in legal if m[0] == "wall"]
        if moves is None and max_wall_candidates >= 0:
            wall_moves = wall_moves[:max_wall_candidates]
        ordered = pawn_moves + wall_moves
        if preferred_move is not None and preferred_move in ordered:
            ordered.remove(preferred_move)
            ordered.insert(0, preferred_move)
        return ordered

    player = state.current_player()
    board = state.board

    if moves is not None:
        pawn_positions = [m[1] for m in moves if m[0] == "move"]
        wall_candidates = [m[1] for m in moves if m[0] == "wall"]
        wall_limit = len(wall_candidates)
    else:
        pawn_positions = get_legal_pawn_moves(board, player)
        if state.walls_left(player) > 0 and max_wall_candidates > 0:
            wall_candidates = _collect_candidate_walls(board, player)
            if (
                preferred_move is not None
                and preferred_move[0] == "wall"
                and preferred_move[1] not in wall_candidates
            ):
                wall_candidates.add(preferred_move[1])
            wall_limit = max_wall_candidates
        else:
            wall_candidates = []
            wall_limit = 0

    scored_pawns = _score_pawn_moves(board, player, pawn_positions)
    scored_walls = _score_wall_candidates(board, player, wall_candidates, wall_limit)

    # Winning pawn moves first, then high impact walls and pawn moves by score.
    winning_moves = [m for s, m in scored_pawns if s >= 1_000_000.0]
    other_pawns = [(s, m) for s, m in scored_pawns if s < 1_000_000.0]
    strong_walls = [(s, m) for s, m in scored_walls if s > 0.0]
    other_walls = [(s, m) for s, m in scored_walls if s <= 0.0]

    # Combine non winning pawn moves with strong tactical walls by heuristic score.
    primary = sorted(other_pawns + strong_walls, key=lambda item: item[0], reverse=True)
    ordered = (
        winning_moves
        + [m for _, m in primary]
        + [m for _, m in other_walls]
    )

    if preferred_move is not None and preferred_move in ordered:
        ordered.remove(preferred_move)
        ordered.insert(0, preferred_move)

    return ordered

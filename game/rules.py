from game.board import Board, Position
from game.pathfinding import get_neighbors,has_path


def is_valid_step(board: Board, start: Position, destination: Position) -> bool:
    """Check whether a pawn can move one square to an adjacent position."""
    return destination in get_neighbors(board, start)

def is_valid_wall(board: Board, wall: tuple[int,int,str]) -> bool:
    """Check whether a wall can be placed between two adjacent squares."""
    row,col,orientation = wall

    # Check wall boundaries and orientation.
    if not Board.is_valid_wall_position(wall):
        return False
    # Check overlap and crossing.
    for existing_wall in board.walls:
        existing_row, existing_col, existing_orientation = existing_wall

        if orientation == existing_orientation:
            # Same orientation: check overlapping segments.
            if orientation == "H":
                if row == existing_row and abs(col - existing_col) <= 1:
                    return False
            else:
                if col == existing_col and abs(row - existing_row) <= 1:
                    return False
        else:
            # Different orientations: check crossing.
            if row == existing_row and col == existing_col:
                return False

    test_board = board.copy()
    test_board.walls.add(wall)

    # Both players must retain a path to their goal.
    if not has_path(test_board, 1):
        return False

    if not has_path(test_board, 2):
        return False

    return True

def get_legal_pawn_moves(board: Board, player: int) -> list[Position]:
    """Return all legal pawn moves, including jumps and diagonal jumps."""
    if player not in (1, 2):
        raise ValueError("Invalid player number.")

    opponent = 2 if player == 1 else 1
    current_pos = board.get_pawn_position(player)
    opponent_pos = board.get_pawn_position(opponent)
    legal_moves = []
    neighbors = get_neighbors(board, current_pos) # Get all reachable adjacent squares.

    for neighbor in neighbors:
        # Normal movement: the adjacent square is not occupied.
        if neighbor != opponent_pos:  
            legal_moves.append(neighbor)   
            continue  

        # The opponent is adjacent: try jumping over them.
        row_diff = opponent_pos[0] - current_pos[0]
        col_diff = opponent_pos[1] - current_pos[1]
        straight_pos = (
            opponent_pos[0]+row_diff, 
            opponent_pos[1]+col_diff
        )

        # Check if a straight jump is possible.
        if (
            Board.is_inside(straight_pos)
            and straight_pos in get_neighbors(board, opponent_pos)
        ):
            legal_moves.append(straight_pos)

        else:
            # If a straight jump isn't possible, check diagonal jumps.
             opponent_neighbors = get_neighbors(board, opponent_pos)
             
             for diag in opponent_neighbors:
                diagonal_row_diff = diag[0] - opponent_pos[0]
                diagonal_col_diff = diag[1] - opponent_pos[1]

                if row_diff!=0 and diagonal_col_diff !=0 :
                    if diag !=current_pos:
                        legal_moves.append(diag)

                    elif col_diff!=0 and diagonal_row_diff !=0:
                        if diag !=current_pos:
                            legal_moves.append(diag)

    return legal_moves

def get_legal_moves(board: Board, player: int) -> list[tuple]:
    """Return all legal moves available to a player."""

    legal_moves = []

    # Add legal pawn movements.
    pawn_moves = get_legal_pawn_moves(board, player)

    for position in pawn_moves:
        legal_moves.append(("move", position))

    for row in range(Board.SIZE - 1):
        for col in range(Board.SIZE - 1):

            # Try horizontal and vertical walls.
            for orientation in ("H", "V"):
                wall = (row, col, orientation)

                if is_valid_wall(board, wall):
                    legal_moves.append(("wall", wall))

    return legal_moves
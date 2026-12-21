from collections import deque
from game.board import Board, Position

def get_neighbors(board: Board , position: Position):
    """Returns all adjacent positions reachable without crossing the walls."""
    row,col = position
    neighbors = []
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # Up, Down, Left, Right

    for dx, dy in directions:
        new_row, new_col = row + dx, col + dy
        
        neighbor_pos = (new_row, new_col)

        # Ignore positions outside the board
        if not Board.is_inside(neighbor_pos):
            continue

        # Check whether a wall blocks this movement
        if dx != 0:
            # Vertical movement: check horizontal walls
            wall_row = min(row, new_row)

            if (
                (wall_row, col, "H") in board.walls
                or (wall_row, col - 1, "H") in board.walls
            ):
                continue

        else:   
            # Horizontal movement: check vertical walls
            wall_col = min(col, new_col)

            if (
                (row, wall_col, "V") in board.walls
                or (row - 1, wall_col, "V") in board.walls
            ):
                continue

        neighbors.append(neighbor_pos)

    return neighbors

def shortest_path_len(board : Board, player: int)-> int:
    """Calculate the length of the shortest path from the player's position to any of their goal positions using BFS.
       Return -1 if not exist.
    """
    start = board.get_pawn_position(player)

    # Player 1 wants to reach row 0.
    # Player 2 wants to reach row 8.
    goal_row = 0 if player == 1 else Board.SIZE - 1

    queue = deque([(start, 0)])  # (position, distance)
    visited = {start}
    while queue:
        current_position, distance = queue.popleft()
        row , col = current_position
        
        #check if the goal has been reached
        if row== goal_row:
            return distance

        for neighbor in get_neighbors(board,current_position ):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, distance + 1))

    return -1  # No path found

def has_path(board: Board, player: int) -> bool:
    """Check if there is a path from the player's position to any of their goal positions."""
    return shortest_path_len(board, player) != -1

        


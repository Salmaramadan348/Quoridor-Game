from game.board import Board
from game.pathfinding import (
    shortest_path_len,
    get_neighbors,
    has_path,)

# Test 1: Initial shortest paths
board = Board()
assert shortest_path_len(board, 1) == 8 
assert shortest_path_len(board, 2) == 8

print("Test 1 passed: Initial shortest paths are correct.")

# Test 2: Player 1 moves closer to the goal
board.move_pawn(1, (7, 4))
assert shortest_path_len(board, 1) == 7

print("Test 2 passed: Shortest path after pawn movement")

# Test 3: Horizontal wall blocks vertical movement
board = Board()
board.add_wall((7, 4, "H"))
neighbors = get_neighbors(board, (8, 4))

assert (7, 4) not in neighbors
assert (8, 3) in neighbors
assert (8, 5) in neighbors

print("Test 3 passed: Horizontal wall blocking")

# Test 4: Vertical wall blocks horizontal movement
board = Board()
board.add_wall((7, 4, "V"))
neighbors = get_neighbors(board, (7, 4))

assert (7, 5) not in neighbors
assert (7, 3) in neighbors

print("Test 4 passed: Vertical wall blocking")

# Test 5: Both players still have paths
board = Board()
board.add_wall((7, 4, "H"))

assert has_path(board, 1)
assert has_path(board, 2)

print("Test 5 passed: Both players have valid paths")

# Test 6: BFS finds a longer path around a wall
board = Board()
board.add_wall((7, 4, "H"))

assert shortest_path_len(board, 1) == 9

print("Test 6 passed: BFS finds an alternative path")

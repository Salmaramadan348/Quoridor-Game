from game.board import Board, Position
from game.rules import(
get_legal_pawn_moves,
 is_valid_step,
 is_valid_wall,
 get_legal_moves
) 

board = Board()

#Test 1
assert is_valid_step(board, (8, 4), (7, 4))  # True
assert is_valid_step(board, (8, 4), (8, 5))  # True
assert not is_valid_step(board, (8, 4), (6, 4))  # False
print("Test 1 passed:  correctly identifies valid steps")
 
#Test 2
# Place players next to each other.
board.pawns[1] = (4, 4)
board.pawns[2] = (3, 4)

moves = get_legal_pawn_moves(board, 1)
print("Player 1 legal moves:", moves)

# Straight jump should be available.
assert (2, 4) in moves
print("Test 2 passed: Straight jump test.")

#Test 3
# Valid wall.
assert is_valid_wall(board, (3, 3, "H"))
# Invalid wall position.
assert not is_valid_wall(board, (8, 3, "H"))
# Add a wall.
board.walls.add((3, 3, "H"))
# Overlapping horizontal wall.
assert not is_valid_wall(board, (3, 4, "H"))
# Crossing vertical wall.
assert not is_valid_wall(board, (3, 3, "V"))
# Non-overlapping wall.
assert is_valid_wall(board, (5, 5, "V"))
print("Test 3 passed: Wall validation tests.")

#Test 4
board = Board()
moves = get_legal_moves(board, 1)
assert ("move", (7, 4)) in moves
assert ("move", (8, 3)) in moves
assert ("move", (8, 5)) in moves

# Initial position has two legal pawn moves and many wall placements.
pawn_moves = [move for move in moves if move[0] == "move"]
wall_moves = [move for move in moves if move[0] == "wall"]

print("Pawn moves:", pawn_moves)
print("Number of wall placements:", len(wall_moves))

assert len(pawn_moves) == 3
assert len(wall_moves) == 128

print("Test 4 passed: Legal move generation test.")

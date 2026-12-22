from core.interfaces import GameState
from game.game_state import GameState
from game.board import Board
from game.rules import get_legal_pawn_moves

state = GameState()

 # Test 1: Initial state
assert state.current_player() == 1
assert state.walls_left(1) == 10
assert state.walls_left(2) == 10
assert state.winner() is None
print("Test 1 passed: Initial game state.")

# Test 2: Apply a pawn movement
new_state = state.apply(("move", (7, 4)))
assert new_state.board.get_pawn_position(1) == (7, 4)
assert new_state.current_player() == 2
# Original state
assert state.board.get_pawn_position(1) == (8, 4)
assert state.current_player() == 1
print("Test 2 passed: Pawn movement applied correctly.")

# Test 3: Apply a wall placement
wall_state = state.apply(("wall", (3, 3, "H")))

assert (3, 3, "H") in wall_state.board.walls
assert wall_state.walls_left(1) == 9
assert wall_state.walls_left(2) == 10
assert wall_state.current_player() == 2
# Original state
assert len(state.board.walls) == 0
assert state.walls_left(1) == 10
print("Test 3 passed: Wall placement applied correctly.")

# Test 4: Reject an illegal move
try:
    state.apply(("move", (6, 4)))
    assert False, "Illegal move was accepted."
except ValueError:
    print("Test 4 passed: Illegal move rejected.")

# Test 5: Shortest path
assert state.shortest_path_len(1) == 8
assert state.shortest_path_len(2) == 8

print("Test 5 passed: Shortest path calculation.")

# Test 6: Winner detection
board = Board()
board.pawns[1] = (1, 4)
board.pawns[2] = (0, 0)
state = GameState(board=board, player=1)
winning_state = state.apply(("move", (0, 4)))

assert winning_state.winner() == 1
assert winning_state.legal_moves() == []

print("Test 6 passed: Winner detection.")

# Test 7: Diagonal jumping

board = Board()

board.pawns[1] = (4, 4)
board.pawns[2] = (3, 4)

# Block the straight jump with a horizontal wall.
board.walls.add((2, 4, "H"))

moves = get_legal_pawn_moves(board, 1)

assert (3, 3) in moves
assert (3, 5) in moves
assert (2, 4) not in moves

print("Test 7 passed: Diagonal jumping.")